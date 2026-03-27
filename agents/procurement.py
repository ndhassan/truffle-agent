"""Scans supplier catalogs and matches procurement needs with available inventory."""

import json
import os
from datetime import datetime

import google.generativeai as genai

from .utils import load_data

import db as _db


class ProcurementAgent:
    """
    Matches open demand (approved orders) with supplier inventory.
    Scores suppliers on reliability, price, proximity, certification, and recency.
    Always requires human approval (human negotiates and grades quality).
    """

    WEIGHTS = {
        "reliability": 0.30,
        "price": 0.25,
        "proximity": 0.20,
        "certification": 0.15,
        "recency": 0.10
    }

    # Company HQ regions for proximity scoring
    HOME_REGIONS = ["piedmont", "umbria"]

    def __init__(self, model_name="gemini-2.5-flash"):
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(model_name)
        else:
            self.model = None
            print("Warning: GOOGLE_API_KEY not set. ProcurementAgent will use fallback recommendations.")

    @property
    def suppliers(self):
        return _db.get_suppliers()

    @property
    def orders(self):
        return _db.get_orders()

    @property
    def catalog(self):
        return _db.get_products()

    def _get_open_demand(self):
        """Get aggregated demand from approved/invoiced orders by species."""
        demand = {}
        for order in self.orders:
            if order["status"] in ("approved", "processing", "new"):
                for item in order.get("items", []):
                    species = item.get("species", "")
                    if species and species != "N/A":
                        if species not in demand:
                            demand[species] = {"total_g": 0, "order_ids": []}
                        demand[species]["total_g"] += item.get("quantity_g", 0)
                        if order["order_id"] not in demand[species]["order_ids"]:
                            demand[species]["order_ids"].append(order["order_id"])
        return demand

    def _get_catalog_benchmark(self, species):
        """Get average catalog price for a species as benchmark."""
        prices = []
        for product in self.catalog:
            if product["species"] == species:
                # Use Tier B as benchmark
                prices.append(product["price_per_kg"].get("B", 0))
        return sum(prices) / len(prices) if prices else 0

    def _score_supplier(self, supplier, species, benchmark_price):
        """Score a supplier on 5 dimensions for a given species."""
        today = datetime.now()
        scores = {}

        # 1. Reliability (direct from data)
        scores["reliability"] = supplier.get("reliability_score", 0)

        # 2. Price (lower is better vs benchmark)
        supplier_price = supplier.get("avg_price_per_kg", {}).get(species, 0)
        if benchmark_price > 0 and supplier_price > 0:
            ratio = supplier_price / benchmark_price
            scores["price"] = max(0, min(1, 1.5 - ratio))  # 1.0 at 50% of benchmark, 0 at 150%
        else:
            scores["price"] = 0.5

        # 3. Proximity (closer to home regions is better)
        region_lower = supplier.get("region", "").lower()
        if region_lower in self.HOME_REGIONS:
            scores["proximity"] = 1.0
        elif "italy" in region_lower or region_lower in ["tuscany", "lazio", "veneto"]:
            scores["proximity"] = 0.7
        elif region_lower == "france":
            scores["proximity"] = 0.4
        else:
            scores["proximity"] = 0.2

        # 4. Certification (all valid = 1.0, expired = 0.0)
        certs = supplier.get("certifications", [])
        if not certs:
            scores["certification"] = 0.3
        else:
            valid_count = 0
            expiring_soon = 0
            for cert in certs:
                if cert.get("status") == "valid":
                    try:
                        expires = datetime.strptime(cert["expires"], "%Y-%m-%d")
                        days_until = (expires - today).days
                        if days_until < 30:
                            expiring_soon += 1
                        else:
                            valid_count += 1
                    except (ValueError, KeyError):
                        valid_count += 1
                # expired certs don't count
            total = len(certs)
            scores["certification"] = (valid_count + 0.5 * expiring_soon) / total if total > 0 else 0

        # 5. Recency (more recent delivery = better)
        try:
            last_delivery = datetime.strptime(supplier["last_delivery_date"], "%Y-%m-%d")
            days_since = (today - last_delivery).days
            scores["recency"] = max(0, 1 - days_since / 60)  # Decays over 60 days
        except (ValueError, KeyError):
            scores["recency"] = 0.0

        # Weighted composite
        composite = sum(
            scores[dim] * self.WEIGHTS[dim]
            for dim in self.WEIGHTS
        )

        return {
            "scores": {k: round(v, 3) for k, v in scores.items()},
            "composite": round(composite, 3),
            "price_per_kg": supplier_price
        }

    def scan_and_match(self, requirements=None):
        """Match suppliers to open demand or specific requirements.

        Args:
            requirements: optional dict with specific species/quantity needs.
                         If None, scans open orders for demand.

        Returns:
            dict with supplier_matches, alerts, requires_human, agent_reasoning.
        """
        today = datetime.now()
        alerts = []

        # Get demand
        if requirements:
            demand = requirements
        else:
            demand = self._get_open_demand()

        if not demand:
            return {
                "supplier_matches": [],
                "demand_summary": {},
                "alerts": [],
                "requires_human": False,
                "agent_reasoning": "No open demand found. All orders are fulfilled."
            }

        # Match suppliers to demand
        supplier_matches = []
        for species, demand_info in demand.items():
            if isinstance(demand_info, dict):
                total_needed = demand_info.get("total_g", 0)
                order_ids = demand_info.get("order_ids", [])
            else:
                total_needed = demand_info
                order_ids = []

            benchmark_price = self._get_catalog_benchmark(species)

            # Find matching suppliers
            matches = []
            for supplier in self.suppliers:
                if species in supplier.get("species_available", []):
                    score_result = self._score_supplier(supplier, species, benchmark_price)

                    match = {
                        "supplier_id": supplier["supplier_id"],
                        "supplier_name": supplier["name"],
                        "type": supplier["type"],
                        "zone": supplier["zone"],
                        "region": supplier["region"],
                        "match_score": score_result["composite"],
                        "dimension_scores": score_result["scores"],
                        "price_per_kg": score_result["price_per_kg"]
                    }
                    matches.append(match)

                    # Check for alerts
                    # Price anomaly
                    if benchmark_price > 0 and score_result["price_per_kg"] > 0:
                        price_ratio = score_result["price_per_kg"] / benchmark_price
                        if price_ratio > 1.10:
                            alerts.append({
                                "type": "price_above_benchmark",
                                "supplier": supplier["name"],
                                "species": species,
                                "detail": f"Price EUR {score_result['price_per_kg']}/kg is {(price_ratio-1)*100:.0f}% above catalog benchmark"
                            })

                    # Certification alerts
                    for cert in supplier.get("certifications", []):
                        if cert.get("status") == "expired":
                            alerts.append({
                                "type": "expired_certification",
                                "supplier": supplier["name"],
                                "certification": cert["type"],
                                "expired": cert["expires"],
                                "detail": f"{cert['type']} expired on {cert['expires']}"
                            })
                        elif cert.get("status") == "valid":
                            try:
                                exp_date = datetime.strptime(cert["expires"], "%Y-%m-%d")
                                if (exp_date - today).days < 30:
                                    alerts.append({
                                        "type": "cert_expiring_soon",
                                        "supplier": supplier["name"],
                                        "certification": cert["type"],
                                        "expires": cert["expires"],
                                        "detail": f"{cert['type']} expires {cert['expires']} (< 30 days)"
                                    })
                            except ValueError:
                                pass

            # Sort by score and take top 3
            matches.sort(key=lambda x: x["match_score"], reverse=True)
            top_matches = matches[:3]

            supplier_matches.append({
                "species": species,
                "total_needed_g": total_needed,
                "order_ids": order_ids,
                "top_suppliers": top_matches,
                "benchmark_price_kg": benchmark_price
            })

        # Generate recommendation text
        recommendation = self._generate_recommendation(supplier_matches, alerts)

        # Deduplicate alerts
        seen = set()
        unique_alerts = []
        for alert in alerts:
            key = (alert["type"], alert.get("supplier", ""), alert.get("species", ""), alert.get("certification", ""))
            if key not in seen:
                seen.add(key)
                unique_alerts.append(alert)

        return {
            "supplier_matches": supplier_matches,
            "demand_summary": {
                species: info if isinstance(info, dict) else {"total_g": info}
                for species, info in demand.items()
            },
            "alerts": unique_alerts,
            "recommendation": recommendation,
            "weather_outlook": {
                "piedmont_rain_7d": "above_average",
                "impact": "Positive for white truffle availability in Langhe/Monferrato zones"
            },
            "requires_human": True,
            "agent_reasoning": (
                f"Matched {len(supplier_matches)} species to suppliers. "
                f"{len(unique_alerts)} alert(s) flagged. "
                f"Human review required for negotiation and quality grading."
            )
        }

    def _generate_recommendation(self, matches, alerts):
        """Generate a procurement recommendation summary."""
        if self.model:
            try:
                summary = json.dumps(matches, indent=2, default=str)[:2000]
                alert_summary = json.dumps(alerts[:5], indent=2) if alerts else "None"

                prompt = (
                    f"You are a procurement advisor for an Italian luxury truffle company. "
                    f"Based on this supplier matching data, write a brief (3-4 sentences) "
                    f"procurement recommendation.\n\n"
                    f"Supplier matches:\n{summary}\n\n"
                    f"Alerts:\n{alert_summary}\n\n"
                    f"Focus on: which suppliers to prioritize, any risks to watch, "
                    f"and suggested negotiation approach."
                )
                response = self.model.generate_content(prompt)
                return response.text.strip()
            except Exception as e:
                print(f"Warning: Gemini recommendation failed: {e}")

        # Fallback
        if matches:
            top = matches[0]
            if top["top_suppliers"]:
                best = top["top_suppliers"][0]
                return (
                    f"Recommend prioritizing {best['supplier_name']} for {top['species']} "
                    f"(match score: {best['match_score']:.2f}). "
                    f"{'Alert: ' + str(len(alerts)) + ' issue(s) require attention. ' if alerts else ''}"
                    f"Human review needed for final supplier selection and quality verification."
                )
        return "Insufficient data for automated recommendation. Human review required."


if __name__ == "__main__":
    agent = ProcurementAgent()
    result = agent.scan_and_match()
    print(json.dumps(result, indent=2, ensure_ascii=False))
