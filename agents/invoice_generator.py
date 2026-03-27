"""Generates invoices from parsed order data with pricing and tax calculations."""

import json
from datetime import datetime, timedelta

from .utils import load_data, generate_id

import db as _db


class InvoiceGeneratorAgent:
    """
    Calculates invoice from approved order.
    Applies tier-based pricing, tax, shipping, and discount rules.
    No Gemini needed — pure calculation.
    """

    EU_COUNTRIES = [
        "germany", "france", "spain", "netherlands", "belgium", "austria",
        "portugal", "greece", "sweden", "denmark", "finland", "ireland",
        "poland", "czech republic", "hungary", "romania", "croatia",
        "slovakia", "slovenia", "estonia", "latvia", "lithuania",
        "luxembourg", "malta", "cyprus", "bulgaria"
    ]

    def __init__(self):
        pass

    def _get_client(self, client_id):
        return _db.get_client(client_id)

    def _get_product(self, product_id):
        return _db.get_product(product_id)

    def _get_region(self, destination):
        dest_lower = destination.lower()
        if "italy" in dest_lower or "italia" in dest_lower:
            return "domestic"
        for country in self.EU_COUNTRIES:
            if country in dest_lower:
                return "eu"
        return "international"

    def generate(self, order):
        """Generate an invoice from an approved order dict.

        Args:
            order: dict with client_id, items, destination, etc.

        Returns:
            dict with invoice details, requires_human, agent_reasoning.
        """
        requires_human = False
        flags = []
        reasoning_parts = []

        client = self._get_client(order["client_id"])
        if not client:
            return {
                "status": "error",
                "requires_human": True,
                "agent_reasoning": f"Client {order['client_id']} not found in database."
            }

        tier = client["tier"]
        payment_terms = client["payment_terms"]

        # Calculate line items with tier pricing
        items = []
        subtotal = 0
        for item in order["items"]:
            product = self._get_product(item["product_id"])
            if product:
                unit_price = product["price_per_kg"].get(tier, product["price_per_kg"]["C"])
            else:
                unit_price = item.get("unit_price_kg", 0)

            line_total = round(unit_price * item["quantity_g"] / 1000, 2)
            items.append({
                "product_id": item["product_id"],
                "species": item.get("species", ""),
                "quantity_g": item["quantity_g"],
                "unit_price_kg": unit_price,
                "line_total": line_total
            })
            subtotal += line_total

        subtotal = round(subtotal, 2)

        # Apply discount
        discount_rate = 0
        if tier == "A":
            discount_rate = 0.05
            reasoning_parts.append(f"Tier A: 5% volume discount applied")

        if discount_rate > 0.10:
            requires_human = True
            flags.append("discount_exceeds_10pct")
            reasoning_parts.append("Discount exceeds 10% — requires human approval")

        discount = round(subtotal * discount_rate, 2)
        subtotal_after_discount = subtotal - discount

        # Determine region and calculate tax
        region = self._get_region(order.get("destination", "Italy"))
        if region == "domestic":
            tax_rate = 0.22
            tax_note = "22% IVA (domestic)"
        elif region == "eu":
            tax_rate = 0.0
            tax_note = "0% (EU reverse charge)"
        else:
            tax_rate = 0.0
            tax_note = "0% (export exempt)"

        tax = round(subtotal_after_discount * tax_rate, 2)
        reasoning_parts.append(tax_note)

        # Calculate shipping
        if region == "domestic":
            shipping = 0 if subtotal_after_discount > 500 else 15
            if shipping == 0:
                reasoning_parts.append("Free domestic shipping (order > EUR 500)")
        elif region == "eu":
            shipping = 35
        else:
            shipping = 65

        total = round(subtotal_after_discount + tax + shipping, 2)

        # Generate invoice ID
        invoice_id = _db.generate_id("INV", "invoices")

        # Calculate due date
        today = datetime.now()
        terms_days = int(payment_terms.replace("net_", "")) if "net_" in payment_terms else 30
        issue_date = today.strftime("%Y-%m-%d")
        due_date = (today + timedelta(days=terms_days)).strftime("%Y-%m-%d")

        # Compliance docs
        compliance_docs = [f"CERT-LOT-2026-{int(invoice_id.split('-')[-1]):03d}"]
        if region != "domestic":
            compliance_docs.append(f"EUR1-{region.upper()}-2026-{int(invoice_id.split('-')[-1]):03d}")

        reasoning_parts.insert(0, f"Applied Tier {tier} pricing for {client['name']}")
        reasoning_parts.append(f"Payment terms: {payment_terms}")

        return {
            "invoice_id": invoice_id,
            "order_id": order.get("order_id", ""),
            "client_id": order["client_id"],
            "client_name": client["name"],
            "items": items,
            "subtotal": subtotal,
            "discount": discount,
            "tax": tax,
            "shipping": shipping,
            "total": total,
            "payment_terms": payment_terms,
            "issue_date": issue_date,
            "due_date": due_date,
            "status": "draft",
            "compliance_docs": compliance_docs,
            "requires_human": requires_human,
            "agent_reasoning": " | ".join(reasoning_parts)
        }


if __name__ == "__main__":
    agent = InvoiceGeneratorAgent()
    # Test with a sample order
    test_order = {
        "order_id": "ORD-2026-0147",
        "client_id": "CLI-001",
        "items": [
            {"product_id": "CAT-002", "species": "Tuber melanosporum", "quantity_g": 500, "unit_price_kg": 980},
            {"product_id": "CAT-006", "species": "N/A", "quantity_g": 1000, "unit_price_kg": 140}
        ],
        "destination": "Bergamo, Italy"
    }
    result = agent.generate(test_order)
    print(json.dumps(result, indent=2))
