"""Checks export rules, tariffs, and regulatory compliance for orders."""

import json
from datetime import datetime

from .utils import load_data, get_destination_region

import db as _db


class ComplianceCheckerAgent:
    """
    Checks export compliance, tariff rules, and certification validity.
    No Gemini needed — hardcoded rules and lookup tables.
    """

    TARIFF_RULES = {
        "US":  {"rate": 0.12, "changed": "2026-03-01", "prev_rate": 0.07},
        "UK":  {"rate": 0.08, "changed": "2025-01-01", "prev_rate": 0.00},
        "JP":  {"rate": 0.05, "changed": None,         "prev_rate": 0.05},
        "EU":  {"rate": 0.00, "changed": None,         "prev_rate": 0.00},
        "CH":  {"rate": 0.03, "changed": None,         "prev_rate": 0.03},
        "domestic": {"rate": 0.00, "changed": None,    "prev_rate": 0.00},
        "international": {"rate": 0.05, "changed": None, "prev_rate": 0.05}
    }

    CERT_REQUIREMENTS = {
        "US":  ["phytosanitary", "fda_registration", "organic_nop"],
        "UK":  ["phytosanitary", "health_certificate"],
        "JP":  ["phytosanitary", "organic_jas"],
        "EU":  ["eur1_form"],
        "CH":  ["phytosanitary"],
        "domestic": [],
        "international": ["phytosanitary"]
    }

    # --- FX Exposure constants ---
    FX_RATES = {
        "USD": {"rate": 1.08, "30d_volatility": "medium", "trend": "weakening"},
        "GBP": {"rate": 0.86, "30d_volatility": "low",    "trend": "stable"},
        "JPY": {"rate": 162.5, "30d_volatility": "high",  "trend": "volatile"},
        "CHF": {"rate": 0.97, "30d_volatility": "low",    "trend": "stable"},
    }

    REGION_CURRENCY = {
        "US": "USD",
        "UK": "GBP",
        "JP": "JPY",
        "CH": "CHF",
    }

    VOLATILITY_BUFFER = {
        "low": 0.02,
        "medium": 0.05,
        "high": 0.10,
    }

    # --- Distribution & Incoterms ---
    DISTRIBUTION_TYPE = {
        "domestic":      "domestic_courier",
        "EU":            "EU_freight",
        "US":            "international_air",
        "UK":            "international_air",
        "JP":            "international_air",
        "CH":            "EU_freight",
        "international": "international_air",
    }

    INCOTERMS = {
        "domestic":      "DDP",   # Delivered Duty Paid — seller handles everything
        "EU":            "DAP",   # Delivered At Place — buyer handles import clearance
        "US":            "DAP",   # Delivered At Place — buyer handles US customs
        "UK":            "DAP",   # Delivered At Place — buyer handles UK customs
        "JP":            "EXW",   # Ex Works — buyer arranges all transport (complex JP regs)
        "CH":            "DAP",   # Delivered At Place
        "international": "EXW",   # Ex Works — safest default for unknown destinations
    }

    def __init__(self):
        pass

    def _get_product(self, product_id):
        return _db.get_product(product_id)

    def check_fx_exposure(self, order, region):
        """Check FX exposure for non-EUR destinations.

        Returns None for EUR/domestic destinations (no exposure).
        Returns fx_check dict for non-EUR destinations.
        """
        currency = self.REGION_CURRENCY.get(region)
        if not currency:
            return None  # EUR destinations — no FX exposure

        fx = self.FX_RATES[currency]
        subtotal = order.get("subtotal", 0)

        order_value_foreign = round(subtotal * fx["rate"], 2)
        volatility = fx["30d_volatility"]
        buffer = self.VOLATILITY_BUFFER[volatility]
        fx_risk_eur = round(subtotal * buffer, 2)

        # Escalation logic
        requires_human = False
        if fx["trend"] == "volatile":
            # JPY: always escalate due to high volatility
            requires_human = True
            recommendation = (
                f"{currency} is highly volatile (30-day trend: {fx['trend']}). "
                f"Estimated FX risk: EUR {fx_risk_eur:.2f}. "
                f"CFO must decide: hedge with forward contract, absorb risk, or adjust pricing."
            )
        elif fx_risk_eur >= 50 and subtotal >= 2000:
            requires_human = True
            recommendation = (
                f"{currency} {fx['trend']} vs EUR (volatility: {volatility}). "
                f"Estimated FX risk: EUR {fx_risk_eur:.2f} on EUR {subtotal:.2f} order. "
                f"Recommend forward contract or pricing adjustment."
            )
        elif fx_risk_eur >= 50:
            recommendation = (
                f"Minor FX exposure ({currency}, risk EUR {fx_risk_eur:.2f}). "
                f"Below EUR 2,000 order threshold. Monitor but no action needed."
            )
        else:
            recommendation = (
                f"Minimal FX exposure ({currency}, risk EUR {fx_risk_eur:.2f}). Log only."
            )

        return {
            "transaction_currency": currency,
            "fx_rate": fx["rate"],
            "order_value_foreign": order_value_foreign,
            "volatility": volatility,
            "trend": fx["trend"],
            "fx_risk_eur": fx_risk_eur,
            "recommendation": recommendation,
            "requires_human": requires_human,
        }

    def check(self, order):
        """Check compliance for an order.

        Args:
            order: dict with destination, items, subtotal, etc.

        Returns:
            dict with compliance_status, checks, documents_prepared,
            requires_human, agent_reasoning.
        """
        requires_human = False
        checks = []
        documents = []
        reasoning_parts = []

        destination = order.get("destination", "")
        region = get_destination_region(destination)
        today = datetime.now()

        # --- Distribution & Incoterms ---
        distribution_type = self.DISTRIBUTION_TYPE.get(region, "international_air")
        incoterms_suggestion = self.INCOTERMS.get(region, "EXW")

        checks.append({
            "check": "distribution_routing",
            "status": "ok",
            "detail": (
                f"Distribution: {distribution_type.replace('_', ' ')} | "
                f"Incoterms: {incoterms_suggestion}"
            ),
            "distribution_type": distribution_type,
            "incoterms": incoterms_suggestion,
        })
        reasoning_parts.append(
            f"Distribution: {distribution_type.replace('_', ' ')}, Incoterms: {incoterms_suggestion}"
        )

        # --- Tariff check ---
        tariff = self.TARIFF_RULES.get(region, self.TARIFF_RULES["international"])
        subtotal = order.get("subtotal", 0)
        tariff_impact = round(subtotal * tariff["rate"], 2)

        tariff_check = {
            "check": "tariff_rate",
            "region": region,
            "rate": tariff["rate"],
            "impact_eur": tariff_impact
        }

        if tariff["changed"]:
            rate_change = tariff["rate"] - tariff["prev_rate"]
            tariff_check["status"] = "warning"
            tariff_check["detail"] = (
                f"{region} tariff changed from {tariff['prev_rate']*100:.0f}% to "
                f"{tariff['rate']*100:.0f}% on {tariff['changed']}. "
                f"Impact: EUR {tariff_impact:.2f}"
            )
            reasoning_parts.append(
                f"Tariff change detected for {region}: +{rate_change*100:.0f}%"
            )
            if tariff_impact > 50:
                requires_human = True
                reasoning_parts.append(
                    f"Tariff impact EUR {tariff_impact:.2f} exceeds EUR 50 threshold"
                )
        else:
            tariff_check["status"] = "ok"
            tariff_check["detail"] = f"Standard {region} tariff {tariff['rate']*100:.0f}%"

        checks.append(tariff_check)

        # --- FX Exposure check ---
        fx_check = self.check_fx_exposure(order, region)
        if fx_check:
            fx_status = "action_required" if fx_check["requires_human"] else "warning"
            checks.append({
                "check": "fx_exposure",
                "status": fx_status,
                "detail": fx_check["recommendation"],
                "transaction_currency": fx_check["transaction_currency"],
                "fx_rate": fx_check["fx_rate"],
                "order_value_foreign": fx_check["order_value_foreign"],
                "volatility": fx_check["volatility"],
                "trend": fx_check["trend"],
                "fx_risk_eur": fx_check["fx_risk_eur"],
                "requires_human": fx_check["requires_human"],
            })
            reasoning_parts.append(
                f"FX exposure: {fx_check['transaction_currency']}, "
                f"risk EUR {fx_check['fx_risk_eur']:.2f}, "
                f"volatility {fx_check['volatility']}"
            )
            if fx_check["requires_human"]:
                requires_human = True
                reasoning_parts.append(
                    "FX risk requires CFO decision: hedge, absorb risk, or adjust pricing"
                )

        # --- Certification checks ---
        required_certs = self.CERT_REQUIREMENTS.get(
            region, self.CERT_REQUIREMENTS["international"]
        )

        for cert_name in required_certs:
            cert_check = {
                "check": cert_name,
                "status": "valid",
                "detail": f"{cert_name} available for {region} export"
            }

            # Check product-level certifications for expiry
            for item in order.get("items", []):
                product = self._get_product(item.get("product_id", ""))
                if product:
                    for cert in product.get("certifications", []):
                        if isinstance(cert, dict):
                            try:
                                expires = datetime.strptime(cert["expires"], "%Y-%m-%d")
                                if expires < today:
                                    cert_check["status"] = "expired"
                                    cert_check["detail"] = (
                                        f"{cert['type']} expired on {cert['expires']}"
                                    )
                                    requires_human = True
                                    reasoning_parts.append(
                                        f"Expired certification: {cert['type']} ({cert['expires']})"
                                    )
                                elif (expires - today).days < 30:
                                    if cert_check["status"] != "expired":
                                        cert_check["status"] = "warning"
                                        cert_check["detail"] = (
                                            f"{cert['type']} expires soon ({cert['expires']})"
                                        )
                                        cert_check["expires"] = cert["expires"]
                                        reasoning_parts.append(
                                            f"Certification expiring soon: {cert['type']} ({cert['expires']})"
                                        )
                            except (ValueError, KeyError):
                                pass

            checks.append(cert_check)
            documents.append(
                f"{cert_name.upper().replace(' ', '-')}-{region.upper()}-2026-{len(documents)+1:03d}"
            )

        # --- Export restriction checks (deduplicated by product) ---
        seen_products = set()
        for item in order.get("items", []):
            pid = item.get("product_id", "")
            if pid in seen_products:
                continue
            seen_products.add(pid)
            product = self._get_product(pid)
            if product and product.get("export_restrictions"):
                for restriction in product["export_restrictions"]:
                    if region not in ["domestic", "EU"]:
                        restriction_check = {
                            "check": "export_restriction",
                            "product": product["common_name"],
                            "status": "warning",
                            "detail": f"{restriction} applies to {product['common_name']} for {region} export"
                        }
                        checks.append(restriction_check)
                        reasoning_parts.append(
                            f"Export restriction on {product['common_name']}: {restriction}"
                        )
                        requires_human = True

        # --- Determine overall status ---
        has_warning = any(c.get("status") == "warning" for c in checks)
        has_expired = any(c.get("status") == "expired" for c in checks)

        if has_expired:
            compliance_status = "action_required"
            requires_human = True
        elif has_warning or requires_human:
            compliance_status = "action_required"
        else:
            compliance_status = "compliant"

        if not reasoning_parts:
            reasoning_parts.append(
                f"All compliance checks passed for {region} destination"
            )

        result = {
            "order_id": order.get("order_id", ""),
            "destination": destination,
            "destination_region": region,
            "region": region,
            "distribution_type": distribution_type,
            "incoterms_suggestion": incoterms_suggestion,
            "compliance_status": compliance_status,
            "checks": checks,
            "documents_prepared": documents,
            "requires_human": requires_human,
            "agent_reasoning": " | ".join(reasoning_parts)
        }
        if fx_check:
            result["fx_check"] = fx_check
        return result


if __name__ == "__main__":
    agent = ComplianceCheckerAgent()
    # Test with a UK export order
    test_order = {
        "order_id": "ORD-2026-0145",
        "destination": "London, United Kingdom",
        "subtotal": 2920,
        "items": [
            {"product_id": "CAT-002", "species": "Tuber melanosporum", "quantity_g": 2000},
            {"product_id": "CAT-004", "species": "Tuber aestivum", "quantity_g": 1500}
        ]
    }
    result = agent.check(test_order)
    print(json.dumps(result, indent=2))
