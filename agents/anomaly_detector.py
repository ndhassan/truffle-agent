"""Scores orders for anomalies based on historical patterns and thresholds."""

import json
from datetime import datetime

from .utils import load_data

import db as _db


class AnomalyDetectorAgent:
    """
    Detects anomalous orders using weighted scoring against client history.
    No Gemini needed — pure rules and scoring.
    """

    WEIGHTS = {
        "volume": 0.35,
        "value": 0.30,
        "frequency": 0.15,
        "new_client": 0.20
    }

    def __init__(self):
        pass

    def _get_client(self, client_id):
        return _db.get_client(client_id)

    def _get_client_history(self, client_id):
        """Get all past orders for a client (excluding new/processing)."""
        all_orders = _db.get_orders()
        return [
            o for o in all_orders
            if o["client_id"] == client_id
            and o["status"] not in ("new", "processing", "rejected")
        ]

    def _score_ratio(self, ratio):
        """Score based on ratio vs historical average."""
        if ratio > 3.0:
            return 0.9
        elif ratio > 2.0:
            return 0.6
        elif ratio > 1.5:
            return 0.3
        return 0.0

    def analyze(self, order, client_id=None):
        """Analyze an order for anomalies.

        Args:
            order: dict with items, subtotal, etc.
            client_id: str client identifier (uses order's client_id if not provided).

        Returns:
            dict with anomaly_score, flags, client_health, requires_human, agent_reasoning.
        """
        if client_id is None:
            client_id = order.get("client_id", "")

        client = self._get_client(client_id)
        flags = []
        today = datetime.now()

        # --- New client score ---
        if not client or client.get("total_orders", 0) == 0:
            new_client_score = 0.8
            flags.append({
                "type": "new_client",
                "detail": f"No order history for client {client_id}",
                "severity": "medium",
                "recommendation": "Verify client credentials and request credit references"
            })
        else:
            new_client_score = 0.0

        # --- Volume score ---
        order_quantity = sum(item.get("quantity_g", 0) for item in order.get("items", []))
        history = self._get_client_history(client_id)

        if history:
            avg_quantity = sum(
                sum(item.get("quantity_g", 0) for item in o.get("items", []))
                for o in history
            ) / len(history)
            volume_ratio = order_quantity / avg_quantity if avg_quantity > 0 else 0
        else:
            avg_quantity = 0
            volume_ratio = 0

        volume_score = self._score_ratio(volume_ratio)
        if volume_score >= 0.6:
            flags.append({
                "type": "volume_spike",
                "detail": f"Order quantity {volume_ratio:.1f}x historical average for this client",
                "severity": "high" if volume_score >= 0.9 else "medium",
                "recommendation": "Verify with client — could be seasonal event or data entry error"
            })

        # --- Value score ---
        order_value = order.get("subtotal", 0)
        if client and client.get("avg_monthly_order_eur", 0) > 0:
            value_ratio = order_value / client["avg_monthly_order_eur"]
        else:
            value_ratio = 0

        value_score = self._score_ratio(value_ratio)
        if value_score >= 0.6:
            flags.append({
                "type": "value_spike",
                "detail": f"Order value {value_ratio:.1f}x client's average monthly order",
                "severity": "high" if value_score >= 0.9 else "medium",
                "recommendation": "Confirm order value with client before processing"
            })

        # --- Frequency score ---
        frequency_score = 0.0
        if history:
            dates = []
            for o in history:
                try:
                    dates.append(datetime.fromisoformat(o["created_at"].replace("Z", "+00:00")))
                except (ValueError, KeyError):
                    pass
            if dates:
                dates.sort(reverse=True)
                last_order_date = dates[0].replace(tzinfo=None)
                days_since_last = (today - last_order_date).days

                # Estimate normal frequency
                if len(dates) >= 2:
                    total_span = (dates[0] - dates[-1]).days
                    normal_freq = total_span / (len(dates) - 1) if len(dates) > 1 else 30
                else:
                    normal_freq = 30

                if days_since_last < 3 and normal_freq > 14:
                    frequency_score = 0.5
                    flags.append({
                        "type": "unusual_frequency",
                        "detail": f"Order placed {days_since_last} days after last order (normal: every {normal_freq:.0f} days)",
                        "severity": "low",
                        "recommendation": "May indicate duplicate order — verify with client"
                    })

        # --- Composite score ---
        anomaly_score = round(
            volume_score * self.WEIGHTS["volume"] +
            value_score * self.WEIGHTS["value"] +
            frequency_score * self.WEIGHTS["frequency"] +
            new_client_score * self.WEIGHTS["new_client"],
            3
        )

        # --- Severity and escalation ---
        if anomaly_score > 0.7:
            severity = "high"
            requires_human = True
        elif anomaly_score > 0.4:
            severity = "medium"
            requires_human = True
        elif anomaly_score > 0.2:
            severity = "low"
            requires_human = False
        else:
            severity = "none"
            requires_human = False

        # --- Client health profile ---
        if client:
            # Determine order trend
            if len(history) >= 6:
                recent = history[-3:]
                older = history[-6:-3]
                recent_avg = sum(o.get("subtotal", 0) for o in recent) / 3
                older_avg = sum(o.get("subtotal", 0) for o in older) / 3
                if recent_avg > older_avg * 1.1:
                    order_trend = "increasing"
                elif recent_avg < older_avg * 0.9:
                    order_trend = "declining"
                else:
                    order_trend = "stable"
            else:
                order_trend = "insufficient_data"

            lifetime_value = round(sum(o.get("subtotal", 0) for o in history), 2)
            reliability = client.get("payment_reliability", 0)

            client_health = {
                "payment_reliability": reliability,
                "order_trend": order_trend,
                "risk_level": "low" if reliability > 0.9 else "medium" if reliability > 0.7 else "high",
                "lifetime_value": lifetime_value
            }
        else:
            client_health = {
                "payment_reliability": 0.0,
                "order_trend": "new",
                "risk_level": "high",
                "lifetime_value": 0
            }

        # --- Build reasoning ---
        if not flags:
            reasoning = f"Order within normal parameters. Anomaly score: {anomaly_score}"
        else:
            flag_summary = ", ".join(f["type"] for f in flags)
            if client and client.get("payment_reliability", 0) > 0.9:
                reasoning = (
                    f"Anomalies detected ({flag_summary}) but client has strong payment history "
                    f"({client['payment_reliability']:.0%}). Recommend verification call."
                )
            else:
                reasoning = (
                    f"Anomalies detected: {flag_summary}. "
                    f"Anomaly score: {anomaly_score}. Severity: {severity}."
                )

        return {
            "order_id": order.get("order_id", ""),
            "anomaly_score": anomaly_score,
            "severity": severity,
            "flags": flags,
            "client_health": client_health,
            "requires_human": requires_human,
            "agent_reasoning": reasoning
        }


if __name__ == "__main__":
    agent = AnomalyDetectorAgent()
    # Test with the volume-spike order (Hotel Cipriani)
    test_order = {
        "order_id": "ORD-2026-0148",
        "client_id": "CLI-005",
        "items": [
            {"product_id": "CAT-001", "species": "Tuber magnatum", "quantity_g": 400},
            {"product_id": "CAT-002", "species": "Tuber melanosporum", "quantity_g": 1800},
            {"product_id": "CAT-004", "species": "Tuber aestivum", "quantity_g": 2500}
        ],
        "subtotal": 5084
    }
    result = agent.analyze(test_order, "CLI-005")
    print(json.dumps(result, indent=2))
