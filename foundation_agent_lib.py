"""
Importable version of the TruffleAgent for use by the Flask server.
"""

import os
import json
from typing import Dict, List, Any
import google.generativeai as genai

GEMINI_MODEL = "gemini-2.5-flash"
GOOGLE_API_KEY = os.getenv("GOOGLE_API_KEY")

if GOOGLE_API_KEY:
    genai.configure(api_key=GOOGLE_API_KEY)


class TruffleAgent:
    def __init__(self):
        if not GOOGLE_API_KEY:
            raise ValueError("GOOGLE_API_KEY environment variable not set")
        self.model = genai.GenerativeModel(GEMINI_MODEL)
        self._last_matches = []
        print(f"Initialized Gemini {GEMINI_MODEL}")

    def process_query(self, user_query):
        print(f"\nProcessing query: {user_query}")
        parsed = self._parse_query(user_query)
        print(f"Parsed: {json.dumps(parsed, indent=2)}")
        matches = self._search_suppliers(parsed)
        self._last_matches = matches
        print(f"Found {len(matches)} supplier matches")
        recommendation = self._recommend(matches, parsed)
        return recommendation

    def _parse_query(self, query):
        prompt = (
            'Extract truffle purchase details from this query. Return ONLY valid JSON.\n\n'
            f'Query: "{query}"\n\n'
            'Extract:\n'
            '- species: "Tuber melanosporum" (black winter), "Tuber magnatum" (white), "Tuber aestivum" (summer), "Tuber uncinatum" (burgundy), or "any"\n'
            '- quantity_g: number in grams (if not specified, use 100)\n'
            '- delivery_location: city or region\n'
            '- urgency: "same_day", "within_24h", "within_week", or "flexible"\n'
            '- max_budget: number in euros (if mentioned), otherwise null\n'
            '- quality_preference: "premium", "balanced", or "budget"\n\n'
            'Return JSON format:\n'
            '{"species": "...", "quantity_g": ..., "delivery_location": "...", "urgency": "...", "max_budget": ..., "quality_preference": "..."}'
        )
        response = self.model.generate_content(prompt)
        try:
            text = response.text.strip()
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()
            return json.loads(text)
        except (json.JSONDecodeError, IndexError):
            return {
                "species": "any", "quantity_g": 100, "delivery_location": "Italy",
                "urgency": "flexible", "max_budget": None, "quality_preference": "balanced"
            }

    def _search_suppliers(self, criteria):
        mock_suppliers = [
            {"supplier": "Urbani Tartufi", "product_id": "TR-U001", "species": "Tuber melanosporum", "origin": "Norcia, Umbria", "price_per_kg": 980, "quantity_available_g": 1200, "delivery_days": 1, "quality_rating": 4.6, "certification": "DOP Norcia", "in_stock": True},
            {"supplier": "Tartufi Morra", "product_id": "TR-M002", "species": "Tuber melanosporum", "origin": "Alba, Piedmont", "price_per_kg": 1300, "quantity_available_g": 850, "delivery_days": 1, "quality_rating": 4.9, "certification": "DOP Piedmont", "in_stock": True},
            {"supplier": "Plantin Truffes", "product_id": "TR-P003", "species": "Tuber melanosporum", "origin": "Perigord, France", "price_per_kg": 1150, "quantity_available_g": 2000, "delivery_days": 2, "quality_rating": 4.7, "certification": "IGP Perigord", "in_stock": True},
            {"supplier": "Arotz Truffes", "product_id": "TR-A004", "species": "Tuber melanosporum", "origin": "Navarra, Spain", "price_per_kg": 820, "quantity_available_g": 1500, "delivery_days": 3, "quality_rating": 4.3, "certification": "DOP Navarra", "in_stock": True},
            {"supplier": "Tartufi Morra Premium", "product_id": "TR-M005", "species": "Tuber magnatum", "origin": "Alba, Piedmont", "price_per_kg": 7200, "quantity_available_g": 1500, "delivery_days": 1, "quality_rating": 5.0, "certification": "DOP Alba", "in_stock": True},
            {"supplier": "Alba Premium Truffles", "product_id": "TR-A101", "species": "Tuber magnatum", "origin": "Alba, Piedmont", "price_per_kg": 4500, "quantity_available_g": 2000, "delivery_days": 1, "quality_rating": 4.9, "certification": "Alba Fair Authenticated", "in_stock": True},
            {"supplier": "Tartufi Morra White", "product_id": "TR-M201", "species": "Tuber magnatum", "origin": "Alba, Piedmont", "price_per_kg": 5200, "quantity_available_g": 1200, "delivery_days": 1, "quality_rating": 5.0, "certification": "DOP Piedmont", "in_stock": True},
        ]

        species = criteria.get("species", "any")
        if species != "any":
            mock_suppliers = [s for s in mock_suppliers if s["species"] == species]

        quantity_needed = criteria.get("quantity_g", 100)
        mock_suppliers = [s for s in mock_suppliers if s["in_stock"] and s["quantity_available_g"] >= quantity_needed]

        for supplier in mock_suppliers:
            supplier["total_cost"] = round((supplier["price_per_kg"] * quantity_needed / 1000), 2)

        mock_suppliers.sort(key=lambda x: x["total_cost"])
        return mock_suppliers[:5]

    def _recommend(self, options, user_prefs):
        if not options:
            return {"error": "No suppliers found matching criteria", "suggestion": "Try expanding search (different species, higher budget, longer delivery time)"}

        options_summary = "\n".join([
            f"{i+1}. {opt['supplier']} - EUR {opt['total_cost']} - {opt['delivery_days']} days - Quality: {opt['quality_rating']}/5 - {opt['certification']}"
            for i, opt in enumerate(options)
        ])

        prompt = (
            'You are a truffle purchasing advisor. Analyze these supplier options and recommend the best choice.\n\n'
            f'User Request:\n'
            f'- Species: {user_prefs.get("species", "any")}\n'
            f'- Quantity: {user_prefs.get("quantity_g")}g\n'
            f'- Location: {user_prefs.get("delivery_location")}\n'
            f'- Urgency: {user_prefs.get("urgency", "flexible")}\n'
            f'- Budget: {user_prefs.get("max_budget", "not specified")}\n'
            f'- Quality preference: {user_prefs.get("quality_preference", "balanced")}\n\n'
            f'Available Options:\n{options_summary}\n\n'
            'Scoring criteria:\n'
            '- Quality: 40% (higher rating = better)\n'
            '- Price: 30% (lower price = better)\n'
            '- Delivery speed: 20% (faster = better)\n'
            '- Certification: 10% (DOP/IGP = bonus)\n\n'
            'Return as JSON:\n'
            '{"recommended_option": 1, "supplier_name": "...", "total_cost": ..., "delivery_days": ..., "quality_rating": ..., "reason": "...", "alternative": {"option": 2, "supplier_name": "...", "reason": "..."}}'
        )

        response = self.model.generate_content(prompt)
        try:
            text = response.text.strip()
            if "```json" in text:
                text = text.split("```json")[1].split("```")[0].strip()
            elif "```" in text:
                text = text.split("```")[1].split("```")[0].strip()

            recommendation = json.loads(text)
            recommended_idx = recommendation.get("recommended_option", 1) - 1
            if 0 <= recommended_idx < len(options):
                recommendation["details"] = options[recommended_idx]

            alt = recommendation.get("alternative", {})
            if alt:
                alt_idx = alt.get("option", 2) - 1
                if 0 <= alt_idx < len(options):
                    alt_details = options[alt_idx]
                    alt["supplier_name"] = alt.get("supplier_name", alt_details["supplier"])
                    alt["details"] = alt_details

            return recommendation
        except (json.JSONDecodeError, IndexError):
            best = options[0]
            return {
                "recommended_option": 1, "supplier_name": best["supplier"],
                "total_cost": best["total_cost"], "delivery_days": best["delivery_days"],
                "quality_rating": best["quality_rating"],
                "reason": f"Best value at EUR {best['total_cost']} with {best['delivery_days']}-day delivery",
                "details": best
            }
