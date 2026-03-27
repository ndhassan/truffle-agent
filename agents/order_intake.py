"""Parses natural language orders into structured order data using Gemini."""

import json
import os
from datetime import datetime

import google.generativeai as genai

from .utils import load_data, strip_json_fences, generate_id, fuzzy_match_client

import db as _db


class OrderIntakeAgent:
    """
    Parses natural language order text into structured order data.
    Uses Gemini for NLP extraction, then validates against client and catalog data.
    """

    def __init__(self, model_name="gemini-2.5-flash"):
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(model_name)
        else:
            self.model = None
            print("Warning: GOOGLE_API_KEY not set. OrderIntakeAgent will use fallback mode.")

    @property
    def clients(self):
        return _db.get_clients()

    @property
    def catalog(self):
        return _db.get_products()

    @property
    def orders(self):
        return _db.get_orders()

    def _match_product(self, product_name):
        """Match a product name to a catalog entry by best keyword overlap."""
        name_lower = product_name.lower()
        # Exact substring match first
        for product in self.catalog:
            if (name_lower in product["common_name"].lower() or
                name_lower in product["species"].lower() or
                product["species"].lower() in name_lower or
                product["common_name"].lower() in name_lower):
                return product
        # Score-based keyword match (best match wins, not first match)
        keywords = [kw for kw in name_lower.split() if len(kw) > 3 and kw != "truffle"]
        if not keywords:
            keywords = [kw for kw in name_lower.split() if len(kw) > 2]
        best_product = None
        best_score = 0
        for product in self.catalog:
            combined = (product["common_name"] + " " + product["species"]).lower()
            score = sum(1 for kw in keywords if kw in combined)
            if score > best_score:
                best_score = score
                best_product = product
        return best_product if best_score > 0 else None

    def parse(self, order_text):
        """Parse natural language order text into structured order data.

        Args:
            order_text: str, free-form order text (email, message, etc.)

        Returns:
            dict with order details, flags, requires_human, agent_reasoning.
        """
        order_id = _db.generate_id("ORD", "orders")
        now = datetime.now()

        # Step 1: Extract structured data from text using Gemini
        extracted = self._extract_with_gemini(order_text)
        if extracted is None:
            return {
                "order_id": order_id,
                "status": "parse_error",
                "raw_text": order_text,
                "requires_human": True,
                "agent_reasoning": "Could not parse order automatically. Manual review needed.",
                "flags": ["parse_error"]
            }

        # Step 2: Validate client
        requires_human = False
        flags = []
        reasoning_parts = []

        client_name = extracted.get("client_name", "")
        client = fuzzy_match_client(client_name, self.clients)

        if client:
            client_id = client["client_id"]
            tier = client["tier"]
            reasoning_parts.append(f"Client matched: {client['name']} (Tier {tier})")
        else:
            client_id = "NEW"
            tier = "C"
            requires_human = True
            flags.append("new_client")
            reasoning_parts.append(f"New client: '{client_name}' not found in database")

        # Step 3: Validate and price items
        items = []
        subtotal = 0
        for raw_item in extracted.get("items", []):
            product_name = raw_item.get("product", raw_item.get("product_name", ""))
            quantity_g = raw_item.get("quantity_g", 0)

            product = self._match_product(product_name)
            if product:
                unit_price = product["price_per_kg"].get(tier, product["price_per_kg"]["C"])

                # Check stock
                if quantity_g > product["current_stock_g"]:
                    flags.append("out_of_stock")
                    requires_human = True
                    reasoning_parts.append(
                        f"{product['common_name']}: requested {quantity_g}g but only "
                        f"{product['current_stock_g']}g in stock"
                    )

                line_total = round(unit_price * quantity_g / 1000, 2)
                items.append({
                    "product_id": product["product_id"],
                    "species": product["species"],
                    "quantity_g": quantity_g,
                    "unit_price_kg": unit_price,
                    "line_total": line_total
                })
                subtotal += line_total
            else:
                flags.append("unknown_product")
                requires_human = True
                reasoning_parts.append(f"Unknown product: '{product_name}'")
                items.append({
                    "product_id": "UNKNOWN",
                    "species": product_name,
                    "quantity_g": quantity_g,
                    "unit_price_kg": 0,
                    "line_total": 0
                })

        subtotal = round(subtotal, 2)

        # Step 4: Parse delivery date
        delivery_date = extracted.get("delivery_date", "")
        if delivery_date:
            try:
                delivery_dt = datetime.strptime(delivery_date, "%Y-%m-%d")
                hours_until = (delivery_dt - now).total_seconds() / 3600
                if hours_until < 24:
                    flags.append("urgent_delivery")
                    requires_human = True
                    reasoning_parts.append(
                        f"Delivery requested within 24 hours ({delivery_date})"
                    )
            except ValueError:
                pass

        # Step 5: Escalation rules
        if subtotal > 5000:
            flags.append("high_value")
            requires_human = True
            reasoning_parts.append(f"Order total EUR {subtotal:.2f} exceeds EUR 5,000 threshold")

        if client and client.get("avg_monthly_order_eur", 0) > 0:
            total_quantity = sum(item["quantity_g"] for item in items)
            # Use avg_monthly_order as a proxy (rough heuristic for demo)
            if subtotal > 3 * client["avg_monthly_order_eur"]:
                flags.append("volume_spike")
                requires_human = True
                ratio = subtotal / client["avg_monthly_order_eur"]
                reasoning_parts.append(
                    f"Order value {ratio:.1f}x client's average monthly order"
                )

        # Step 6: Determine status
        destination = extracted.get("destination", "")
        if not destination and client:
            destination = f"{client['city']}, {client['country']}"

        status = "pending_review" if requires_human else "approved"

        if not reasoning_parts:
            reasoning_parts.append("Standard order. All validations passed.")

        return {
            "order_id": order_id,
            "client_id": client_id,
            "client_name": client["name"] if client else client_name,
            "items": items,
            "subtotal": subtotal,
            "delivery_date": delivery_date,
            "destination": destination,
            "special_instructions": extracted.get("special_instructions", ""),
            "status": status,
            "created_at": now.isoformat() + "Z",
            "flags": flags,
            "requires_human": requires_human,
            "agent_reasoning": " | ".join(reasoning_parts)
        }

    def _extract_with_gemini(self, order_text):
        """Use Gemini to extract structured data from order text."""
        if not self.model:
            return self._extract_fallback(order_text)

        prompt = f"""Extract order details from this text. Return ONLY valid JSON, no explanation.

Text: "{order_text}"

Extract these fields:
- client_name: the company or restaurant name
- items: array of objects, each with "product" (truffle product name) and "quantity_g" (quantity in grams)
- delivery_date: in YYYY-MM-DD format (if mentioned)
- destination: city and country (if mentioned)
- special_instructions: any special requests

Return JSON:
{{
  "client_name": "...",
  "items": [{{"product": "...", "quantity_g": 0}}],
  "delivery_date": "YYYY-MM-DD",
  "destination": "city, country",
  "special_instructions": ""
}}"""

        try:
            response = self.model.generate_content(prompt)
            text = strip_json_fences(response.text)
            return json.loads(text)
        except Exception as e:
            print(f"Warning: Gemini extraction failed: {e}")
            return self._extract_fallback(order_text)

    def _extract_fallback(self, order_text):
        """Basic regex extraction when Gemini is unavailable."""
        import re
        text_lower = order_text.lower()

        # Try to extract client name
        client_name = ""
        for client in self.clients:
            if client["name"].lower() in text_lower:
                client_name = client["name"]
                break

        # Split text into segments to match products with their quantities
        # e.g., "300g white Alba truffle and 1kg black winter truffle"
        segments = re.split(r'\band\b|,', text_lower)

        items = []
        matched_products = set()
        for segment in segments:
            segment = segment.strip()
            if not segment:
                continue

            # Find best matching product by keyword score
            best_product = None
            best_score = 0
            for product in self.catalog:
                if product["product_id"] in matched_products:
                    continue
                common = product["common_name"].lower()
                # Score = number of matching significant words (exclude generic "truffle", "premium")
                product_words = [w for w in common.split() if len(w) > 3 and w not in ("truffle", "premium", "infused")]
                score = sum(1 for pw in product_words if pw in segment)
                # Also check species name
                if product["species"].lower() in segment:
                    score += 3
                if score > best_score:
                    best_score = score
                    best_product = product

            if best_product:
                matched_products.add(best_product["product_id"])
                # Extract quantity from THIS segment
                qty_match = re.search(r'(\d+(?:\.\d+)?)\s*kg', segment)
                if qty_match:
                    quantity_g = int(float(qty_match.group(1)) * 1000)
                else:
                    qty_match = re.search(r'(\d+)\s*(?:g|gram)', segment)
                    quantity_g = int(qty_match.group(1)) if qty_match else 500
                items.append({"product": best_product["common_name"], "quantity_g": quantity_g})

        # If no products AND no client found, this is truly invalid input
        if not items and not client_name:
            return None

        # If no items but client found, return with empty items (will be flagged)
        if not items:
            return None

        # If no client found, try capitalized words
        if not client_name:
            match = re.match(r'([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)', order_text)
            client_name = match.group(1) if match else ""

        # Extract delivery date
        date_match = re.search(r'(?:march|mar)\s+(\d{1,2})', text_lower)
        delivery_date = ""
        if date_match:
            delivery_date = f"2026-03-{int(date_match.group(1)):02d}"

        # Extract destination
        dest_match = re.search(r'(?:to|in|deliver\w*\s+to)\s+([A-Z][a-z]+(?:\s+[A-Z][a-z]+)*)', order_text)
        destination = dest_match.group(1) if dest_match else ""

        return {
            "client_name": client_name,
            "items": items,
            "delivery_date": delivery_date,
            "destination": destination,
            "special_instructions": "",
        }


if __name__ == "__main__":
    agent = OrderIntakeAgent()
    result = agent.parse(
        "Da Vittorio needs 500g of black winter truffle and 200g of white Alba "
        "truffle delivered to Bergamo by March 25. Please ensure premium grade."
    )
    print(json.dumps(result, indent=2, ensure_ascii=False))
