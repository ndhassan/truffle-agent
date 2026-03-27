"""Monitors payment status and drafts reminder communications using Gemini."""

import json
import os
from datetime import datetime

import google.generativeai as genai

from .utils import load_data

import db as _db


class PaymentTrackerAgent:
    """
    Scans all outstanding invoices, classifies overdue status,
    drafts reminders, and escalates VIP/critical cases to humans.
    """

    def __init__(self, model_name="gemini-2.5-flash"):
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
            self.model = genai.GenerativeModel(model_name)
        else:
            self.model = None
            print("Warning: GOOGLE_API_KEY not set. PaymentTracker will use template reminders.")

    @property
    def invoices(self):
        return _db.get_invoices(status=None)

    @property
    def payments(self):
        return _db.get_payments()

    def _get_client(self, client_id):
        return _db.get_client(client_id)

    def _get_payments_for_invoice(self, invoice_id):
        return [p for p in self.payments if p.get("invoice_id") == invoice_id]

    def scan(self):
        """Scan all invoices and generate payment status report.

        Returns:
            dict with payment_status summary, alerts list,
            requires_human, agent_reasoning.
        """
        today = datetime.now()
        alerts = []
        any_requires_human = False
        total_outstanding = 0
        overdue_count = 0
        overdue_total = 0
        collected_this_month = 0

        # Calculate collected this month
        for payment in self.payments:
            if payment["status"] in ("matched", "pending"):
                try:
                    pay_date = datetime.strptime(payment["date"], "%Y-%m-%d")
                    if pay_date.year == today.year and pay_date.month == today.month:
                        collected_this_month += payment["amount"]
                except (ValueError, KeyError):
                    pass

        # Check unmatched payments
        unmatched = [p for p in self.payments if p["status"] == "unmatched"]
        for payment in unmatched:
            alerts.append({
                "type": "unmatched_payment",
                "payment_id": payment["payment_id"],
                "amount": payment["amount"],
                "reference": payment["reference"],
                "action_taken": "flagged_for_human",
                "requires_human": True,
                "agent_reasoning": f"Payment of EUR {payment['amount']:.2f} (ref: {payment['reference']}) cannot be matched to any invoice. Manual investigation needed."
            })
            any_requires_human = True

        # Scan outstanding invoices
        for invoice in self.invoices:
            if invoice["status"] == "paid":
                continue

            total_outstanding += invoice["total"]

            if invoice["status"] == "draft":
                continue

            # Calculate days overdue
            try:
                due_date = datetime.strptime(invoice["due_date"], "%Y-%m-%d")
            except (ValueError, KeyError):
                continue

            days_overdue = (today - due_date).days

            # Check for partial payments
            inv_payments = self._get_payments_for_invoice(invoice["invoice_id"])
            paid_amount = sum(
                p["amount"] for p in inv_payments
                if p["status"] in ("matched", "partial")
            )
            remaining = round(invoice["total"] - paid_amount, 2)

            client = self._get_client(invoice["client_id"])
            client_tier = client["tier"] if client else "C"
            client_name = client["name"] if client else invoice.get("client_name", "Unknown")
            contact = client["contact_person"] if client else "Sir/Madam"

            if days_overdue <= 0:
                # Current — no action needed
                continue
            elif days_overdue <= 7:
                status_class = "due_soon"
            elif days_overdue <= 30:
                status_class = "overdue"
                overdue_count += 1
                overdue_total += remaining
            else:
                status_class = "overdue_critical"
                overdue_count += 1
                overdue_total += remaining

            # Determine action based on tier and severity
            if status_class == "overdue_critical":
                # Always escalate critical
                requires_human = True
                action = "escalation_flagged"
                reasoning = (
                    f"Strategic account {client_name}, {days_overdue} days overdue. "
                    f"EUR {remaining:.2f} outstanding. Recommend personal call, not automated reminder."
                )
            elif status_class == "overdue" and client_tier in ("A", "B"):
                # VIP overdue — human calls
                requires_human = True
                action = "flagged_for_human"
                reasoning = (
                    f"VIP client {client_name} (Tier {client_tier}) overdue {days_overdue} days. "
                    f"EUR {remaining:.2f}. Human should call personally."
                )
            elif status_class == "overdue":
                # Standard client overdue — auto-draft reminder
                requires_human = False
                reminder = self._draft_reminder(
                    client_name, contact, invoice["invoice_id"],
                    remaining, invoice["due_date"], days_overdue, client_tier
                )
                action = "reminder_drafted"
                reasoning = f"Auto-drafted reminder for {client_name}. {days_overdue} days overdue."
            elif status_class == "due_soon":
                requires_human = False
                action = "monitoring"
                reasoning = f"Invoice due soon ({days_overdue} days past due). Monitoring."
            else:
                continue

            alert = {
                "type": status_class,
                "invoice_id": invoice["invoice_id"],
                "client": client_name,
                "client_tier": client_tier,
                "amount": remaining,
                "days_overdue": days_overdue,
                "action_taken": action,
                "requires_human": requires_human,
                "agent_reasoning": reasoning
            }

            if action == "reminder_drafted":
                alert["reminder_draft"] = reminder

            alerts.append(alert)
            if requires_human:
                any_requires_human = True

        # Build summary reasoning
        reasoning_parts = []
        if overdue_count > 0:
            reasoning_parts.append(f"{overdue_count} overdue invoices totaling EUR {overdue_total:.2f}")
        if unmatched:
            reasoning_parts.append(f"{len(unmatched)} unmatched payment(s) need investigation")
        if not reasoning_parts:
            reasoning_parts.append("All payments on track")

        return {
            "payment_status": {
                "total_outstanding": round(total_outstanding, 2),
                "overdue_count": overdue_count,
                "overdue_total": round(overdue_total, 2),
                "collected_this_month": round(collected_this_month, 2)
            },
            "alerts": alerts,
            "requires_human": any_requires_human,
            "agent_reasoning": " | ".join(reasoning_parts)
        }

    def _draft_reminder(self, client_name, contact, invoice_id, amount, due_date, days_overdue, tier):
        """Draft a payment reminder email."""
        if days_overdue > 20:
            tone = "firm"
        elif days_overdue > 10:
            tone = "professional"
        else:
            tone = "gentle"

        if self.model:
            try:
                prompt = (
                    f"Draft a payment reminder email for an Italian luxury food company.\n"
                    f"Client: {client_name}, Tier: {tier}, Invoice: {invoice_id}, "
                    f"Amount: EUR {amount:.2f}, Days overdue: {days_overdue}. "
                    f"Tone: {tone}. Keep it under 100 words. Write in English."
                )
                response = self.model.generate_content(prompt)
                return response.text.strip()
            except Exception as e:
                print(f"Warning: Gemini reminder draft failed: {e}")

        # Fallback template
        return (
            f"Dear {contact},\n\n"
            f"This is a {'friendly ' if tone == 'gentle' else ''}reminder that invoice {invoice_id} "
            f"for EUR {amount:.2f} was due on {due_date}. "
            f"{'Please arrange payment at your earliest convenience.' if tone != 'firm' else 'Immediate attention to this matter is required.'}\n\n"
            f"Best regards,\n"
            f"TartufAI — Accounts Receivable"
        )


if __name__ == "__main__":
    agent = PaymentTrackerAgent()
    result = agent.scan()
    print(json.dumps(result, indent=2, ensure_ascii=False))
