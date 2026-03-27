#!/usr/bin/env python3
"""
OrderToCashOrchestrator — Multi-agent pipeline for B2B truffle order processing.
UNCHAINED Hackathon 2026 — TartufAI

Pipeline: OrderIntake → InvoiceGenerator → ComplianceChecker → AnomalyDetector
Standalone agents: PaymentTracker, Procurement

Usage:
    python orchestrator.py "Da Vittorio needs 500g black truffle, Bergamo, March 25"
"""

import os
import sys
import json
import time
from datetime import datetime, timezone

import google.generativeai as genai

from agents import (
    OrderIntakeAgent,
    InvoiceGeneratorAgent,
    ComplianceCheckerAgent,
    AnomalyDetectorAgent,
    PaymentTrackerAgent,
    ProcurementAgent,
)

import db as _db


# ---------------------------------------------------------------------------
# In-memory pipeline state (transient per session, not persisted)
# ---------------------------------------------------------------------------
PIPELINE_STATE = {}    # pipeline_id -> PipelineResult dict


# ---------------------------------------------------------------------------
# Alert options per agent
# ---------------------------------------------------------------------------
ALERT_OPTIONS = {
    "OrderIntake": ["approve", "call_first", "reject"],
    "InvoiceGenerator": ["approve", "adjust_discount", "reject"],
    "ComplianceChecker": ["absorb_risk", "hedge", "adjust_pricing", "hold_shipment"],
    "AnomalyDetector": ["approve", "call_first", "reject"],
    "PaymentTracker": ["approve", "contact_client", "escalate"],
    "Procurement": ["approve", "negotiate", "reject"],
}

ALERT_TYPE_MAP = {
    "OrderIntake": "order",
    "InvoiceGenerator": "invoice",
    "ComplianceChecker": "compliance",
    "AnomalyDetector": "anomaly",
    "PaymentTracker": "payment",
    "Procurement": "procurement",
}


def generate_startup_alerts():
    """Generate live alerts from existing data (replaces old _seed_alerts)."""
    orders = _db.get_orders()
    invoices = _db.get_invoices(status=None)

    for order in orders:
        if order.get("requires_human") and order.get("status") in ("pending_review", "new"):
            flags = order.get("flags", [])
            if isinstance(flags, str):
                try:
                    flags = json.loads(flags)
                except (json.JSONDecodeError, ValueError):
                    flags = []

            if "volume_spike" in flags or "high_value" in flags:
                agent = "AnomalyDetector"
            elif "new_client" in flags:
                agent = "OrderIntake"
            elif "compliance_issue" in flags or "export_uk" in flags:
                agent = "ComplianceChecker"
            else:
                agent = "OrderIntake"

            severity_map = {
                "AnomalyDetector": "high",
                "ComplianceChecker": "high",
            }

            _db.create_alert({
                "type": ALERT_TYPE_MAP.get(agent, "order"),
                "severity": severity_map.get(agent, "medium"),
                "source_agent": agent,
                "related_entity": order["order_id"],
                "summary": (order.get("agent_reasoning") or "Flagged for review")[:200],
                "detail": order.get("agent_reasoning", ""),
                "options": ALERT_OPTIONS.get(agent, ["approve", "reject"]),
                "created_at": order.get("created_at", ""),
                "status": "pending",
            })

    for inv in invoices:
        if inv.get("status") in ("overdue", "overdue_critical"):
            sev = "high" if inv.get("status") == "overdue_critical" else "medium"
            _db.create_alert({
                "type": "payment",
                "severity": sev,
                "source_agent": "PaymentTracker",
                "related_entity": inv["invoice_id"],
                "summary": f"Invoice {inv['invoice_id']} is {inv['status']} — EUR {inv.get('total', 0):.2f}",
                "detail": f"Due date: {inv.get('due_date', '?')}. Client: {inv.get('client_name', '?')}.",
                "options": ["contact_client", "escalate", "write_off"],
                "created_at": (inv.get("issue_date", "") + "T00:00:00Z") if inv.get("issue_date") else "",
                "status": "pending",
            })


# ---------------------------------------------------------------------------
# Orchestrator
# ---------------------------------------------------------------------------
class OrderToCashOrchestrator:
    """Coordinates the Order-to-Cash agent pipeline."""

    def __init__(self, model_name="gemini-2.5-flash"):
        # Initialize DB
        _db.init_db()

        # Generate startup alerts only if the alerts table is completely empty
        # (not just no pending — check ALL alerts including resolved)
        all_alerts = _db.get_alerts(status=None)
        if not all_alerts:
            generate_startup_alerts()

        # Configure Gemini once
        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
        else:
            print("Warning: GOOGLE_API_KEY not set. Agents will use fallback mode.")

        # Initialize agents
        self.order_intake = OrderIntakeAgent(model_name=model_name)
        self.invoice_generator = InvoiceGeneratorAgent()
        self.compliance_checker = ComplianceCheckerAgent()
        self.anomaly_detector = AnomalyDetectorAgent()
        self.payment_tracker = PaymentTrackerAgent(model_name=model_name)
        self.procurement_agent = ProcurementAgent(model_name=model_name)

        orders = _db.get_orders()
        invoices = _db.get_invoices(status=None)
        log = _db.get_log()
        print(f"[TartufAI] Orchestrator ready  model={model_name}")
        print(f"[TartufAI] DB loaded: {len(orders)} orders, "
              f"{len(invoices)} invoices, {len(log)} log entries")

    # ------------------------------------------------------------------
    # Core pipeline helpers
    # ------------------------------------------------------------------

    def _now_iso(self):
        return datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S") + "Z"

    def _log(self, agent_name, action, order_id, detail, result_tag, requires_human, duration_ms):
        entry = {
            "timestamp": self._now_iso(),
            "agent": agent_name,
            "action": action,
            "order_id": order_id,
            "detail": detail,
            "result": result_tag,
            "requires_human": requires_human,
            "duration_ms": duration_ms,
        }
        _db.append_log(entry)

    def _create_alert(self, agent_name, related_entity, reason, detail=None):
        severity_map = {
            "AnomalyDetector": "high",
            "ComplianceChecker": "high",
            "PaymentTracker": "medium",
            "OrderIntake": "medium",
            "InvoiceGenerator": "low",
            "Procurement": "low",
        }
        alert = {
            "type": ALERT_TYPE_MAP.get(agent_name, "other"),
            "severity": severity_map.get(agent_name, "medium"),
            "source_agent": agent_name,
            "related_entity": related_entity,
            "summary": (reason or "")[:200],
            "detail": detail or reason or "",
            "options": ALERT_OPTIONS.get(agent_name, ["approve", "reject"]),
            "created_at": self._now_iso(),
            "status": "pending",
        }
        return _db.create_alert(alert)

    def _run_step(self, step_num, agent_name, fn, *args, **kwargs):
        """Run a single pipeline step, measuring time and logging."""
        start = time.time()
        try:
            result = fn(*args, **kwargs)
        except Exception as e:
            duration_ms = int((time.time() - start) * 1000)
            return {
                "step": step_num,
                "agent": agent_name,
                "status": "error",
                "duration_ms": duration_ms,
                "result": {"error": str(e)},
                "requires_human": True,
            }
        duration_ms = int((time.time() - start) * 1000)
        requires_human = result.get("requires_human", False)
        reasoning = result.get("agent_reasoning", "")

        self._log(
            agent_name=agent_name,
            action=f"Processed step {step_num}",
            order_id=result.get("order_id", ""),
            detail=reasoning[:120] if reasoning else f"{agent_name} completed",
            result_tag="flagged_for_human" if requires_human else "auto_approved",
            requires_human=requires_human,
            duration_ms=duration_ms,
        )

        return {
            "step": step_num,
            "agent": agent_name,
            "status": "complete",
            "duration_ms": duration_ms,
            "result": result,
            "requires_human": requires_human,
        }

    # ------------------------------------------------------------------
    # process_demo — full pipeline, NO human pauses
    # ------------------------------------------------------------------

    def process_demo(self, order_text, auto_approve=True):
        """Run the full 4-step pipeline without human pauses (for live demo)."""
        pipeline_id = _db.generate_id("PL", "orders")  # just use orders table for counter
        steps = []
        human_actions = []

        # Step 1 — OrderIntake
        step1 = self._run_step(1, "OrderIntake", self.order_intake.parse, order_text)
        steps.append(step1)
        parsed_order = step1["result"]

        # Guard: if parse failed, try demo_cache.json fallback
        if step1["status"] == "error" or parsed_order.get("status") == "parse_error":
            cache_path = os.path.join(os.path.dirname(__file__), "data", "demo_cache.json")
            if os.path.exists(cache_path):
                try:
                    with open(cache_path, "r") as f:
                        cached = json.load(f)
                    cached["pipeline_id"] = pipeline_id
                    cached["_cached"] = True
                    PIPELINE_STATE[pipeline_id] = cached
                    return cached
                except Exception:
                    pass
            result = self._build_pipeline_result(
                pipeline_id, order_text, "error", 1, steps, human_actions,
                "Order parsing failed. Manual review required."
            )
            PIPELINE_STATE[pipeline_id] = result
            return result

        order_id = parsed_order.get("order_id", "")

        if step1["requires_human"]:
            human_actions.append({
                "agent": "OrderIntake",
                "order_id": order_id,
                "reason": parsed_order.get("agent_reasoning", "Flagged by intake"),
                "options": ALERT_OPTIONS["OrderIntake"],
            })
            self._create_alert("OrderIntake", order_id, parsed_order.get("agent_reasoning", ""))

        # Save order to DB
        _db.upsert_order(parsed_order)

        # Step 2 — InvoiceGenerator
        step2 = self._run_step(2, "InvoiceGenerator", self.invoice_generator.generate, parsed_order)
        steps.append(step2)
        invoice = step2["result"]

        if step2["status"] == "complete" and not invoice.get("error"):
            invoice_id = invoice.get("invoice_id", "")
            if invoice_id:
                _db.upsert_invoice(invoice)
            if step2["requires_human"]:
                human_actions.append({
                    "agent": "InvoiceGenerator",
                    "order_id": order_id,
                    "reason": invoice.get("agent_reasoning", "Invoice flagged"),
                    "options": ALERT_OPTIONS["InvoiceGenerator"],
                })
                self._create_alert("InvoiceGenerator", order_id, invoice.get("agent_reasoning", ""))

        # Step 3 — ComplianceChecker
        step3 = self._run_step(3, "ComplianceChecker", self.compliance_checker.check, parsed_order)
        steps.append(step3)
        compliance = step3["result"]

        if step3["requires_human"]:
            human_actions.append({
                "agent": "ComplianceChecker",
                "order_id": order_id,
                "reason": compliance.get("agent_reasoning", "Compliance issue"),
                "options": ALERT_OPTIONS["ComplianceChecker"],
            })
            self._create_alert("ComplianceChecker", order_id, compliance.get("agent_reasoning", ""))

        # Step 4 — AnomalyDetector
        client_id = parsed_order.get("client_id", "")
        step4 = self._run_step(4, "AnomalyDetector", self.anomaly_detector.analyze, parsed_order, client_id)
        steps.append(step4)
        anomaly = step4["result"]

        if step4["requires_human"]:
            human_actions.append({
                "agent": "AnomalyDetector",
                "order_id": order_id,
                "reason": anomaly.get("agent_reasoning", "Anomaly detected"),
                "options": ALERT_OPTIONS["AnomalyDetector"],
            })
            self._create_alert("AnomalyDetector", order_id, anomaly.get("agent_reasoning", ""))

        # Step 5 — Procurement (find suppliers for items, especially low-stock ones)
        # Build demand from order items — focus on items with low stock
        demand = {}
        for item in parsed_order.get("items", []):
            species = item.get("species", "")
            if species and species != "N/A":
                if species not in demand:
                    demand[species] = {"total_g": 0, "order_ids": [order_id]}
                demand[species]["total_g"] += item.get("quantity_g", 0)

        step5 = self._run_step(5, "Procurement", self.procurement_agent.scan_and_match, demand if demand else None)
        steps.append(step5)
        procurement = step5["result"]

        if step5["requires_human"]:
            human_actions.append({
                "agent": "Procurement",
                "order_id": order_id,
                "reason": procurement.get("agent_reasoning", "Supplier selection needed"),
                "options": ALERT_OPTIONS["Procurement"],
            })

        # Build summary
        invoice_id = invoice.get("invoice_id", "N/A") if step2["status"] == "complete" else "N/A"
        n_flags = len(human_actions)
        if n_flags == 0:
            summary = f"Order processed. Invoice {invoice_id} issued. No flags."
        else:
            summary = f"Order processed. Invoice {invoice_id} issued. {n_flags} item(s) flagged for human review."

        result = self._build_pipeline_result(
            pipeline_id, order_text, "complete", 5, steps, human_actions, summary
        )
        PIPELINE_STATE[pipeline_id] = result
        return result

    # ------------------------------------------------------------------
    # process_order — with human pauses
    # ------------------------------------------------------------------

    def process_order(self, order_text):
        """Run the pipeline, pausing when an agent requires human input."""
        pipeline_id = _db.generate_id("PL", "orders")
        steps = []
        human_actions = []

        # Step 1 — OrderIntake
        step1 = self._run_step(1, "OrderIntake", self.order_intake.parse, order_text)
        steps.append(step1)
        parsed_order = step1["result"]

        if step1["status"] == "error" or parsed_order.get("status") == "parse_error":
            result = self._build_pipeline_result(
                pipeline_id, order_text, "error", 1, steps, human_actions,
                "Order parsing failed. Manual review required."
            )
            PIPELINE_STATE[pipeline_id] = result
            return result

        order_id = parsed_order.get("order_id", "")
        _db.upsert_order(parsed_order)

        if step1["requires_human"]:
            human_actions.append({
                "agent": "OrderIntake",
                "order_id": order_id,
                "reason": parsed_order.get("agent_reasoning", "Flagged by intake"),
                "options": ALERT_OPTIONS["OrderIntake"],
            })
            self._create_alert("OrderIntake", order_id, parsed_order.get("agent_reasoning", ""))
            result = self._build_pipeline_result(
                pipeline_id, order_text, "awaiting_human", 1, steps, human_actions,
                "Paused: OrderIntake requires human decision."
            )
            result["_remaining_steps"] = [2, 3, 4]
            result["_parsed_order"] = parsed_order
            PIPELINE_STATE[pipeline_id] = result
            return result

        # Step 2 — InvoiceGenerator
        step2 = self._run_step(2, "InvoiceGenerator", self.invoice_generator.generate, parsed_order)
        steps.append(step2)
        invoice = step2["result"]
        if step2["status"] == "complete" and not invoice.get("error"):
            invoice_id = invoice.get("invoice_id", "")
            if invoice_id:
                _db.upsert_invoice(invoice)

        if step2["requires_human"]:
            human_actions.append({
                "agent": "InvoiceGenerator",
                "order_id": order_id,
                "reason": invoice.get("agent_reasoning", "Invoice flagged"),
                "options": ALERT_OPTIONS["InvoiceGenerator"],
            })
            self._create_alert("InvoiceGenerator", order_id, invoice.get("agent_reasoning", ""))
            result = self._build_pipeline_result(
                pipeline_id, order_text, "awaiting_human", 2, steps, human_actions,
                "Paused: InvoiceGenerator requires human decision."
            )
            result["_remaining_steps"] = [3, 4]
            result["_parsed_order"] = parsed_order
            PIPELINE_STATE[pipeline_id] = result
            return result

        # Step 3 — ComplianceChecker
        step3 = self._run_step(3, "ComplianceChecker", self.compliance_checker.check, parsed_order)
        steps.append(step3)
        compliance = step3["result"]

        if step3["requires_human"]:
            human_actions.append({
                "agent": "ComplianceChecker",
                "order_id": order_id,
                "reason": compliance.get("agent_reasoning", "Compliance issue"),
                "options": ALERT_OPTIONS["ComplianceChecker"],
            })
            self._create_alert("ComplianceChecker", order_id, compliance.get("agent_reasoning", ""))
            result = self._build_pipeline_result(
                pipeline_id, order_text, "awaiting_human", 3, steps, human_actions,
                "Paused: ComplianceChecker requires human decision."
            )
            result["_remaining_steps"] = [4]
            result["_parsed_order"] = parsed_order
            PIPELINE_STATE[pipeline_id] = result
            return result

        # Step 4 — AnomalyDetector
        client_id = parsed_order.get("client_id", "")
        step4 = self._run_step(4, "AnomalyDetector", self.anomaly_detector.analyze, parsed_order, client_id)
        steps.append(step4)
        anomaly = step4["result"]

        if step4["requires_human"]:
            human_actions.append({
                "agent": "AnomalyDetector",
                "order_id": order_id,
                "reason": anomaly.get("agent_reasoning", "Anomaly detected"),
                "options": ALERT_OPTIONS["AnomalyDetector"],
            })
            self._create_alert("AnomalyDetector", order_id, anomaly.get("agent_reasoning", ""))

        invoice_id = invoice.get("invoice_id", "N/A") if step2["status"] == "complete" else "N/A"
        n_flags = len(human_actions)
        if n_flags == 0:
            summary = f"Order processed. Invoice {invoice_id} issued. No flags."
        else:
            summary = f"Order processed. Invoice {invoice_id} issued. {n_flags} item(s) flagged for human review."

        result = self._build_pipeline_result(
            pipeline_id, order_text, "complete", 4, steps, human_actions, summary
        )
        PIPELINE_STATE[pipeline_id] = result
        return result

    # ------------------------------------------------------------------
    # approve_and_cascade — THE KEY NEW METHOD
    # ------------------------------------------------------------------

    def approve_and_cascade(self, order_id, decision="approve", notes=""):
        """
        Approve an order and cascade: stock decrement, invoice generation,
        compliance check, anomaly check. Returns full cascade result.
        """
        order = _db.get_order(order_id)
        if not order:
            return {"error": f"Order {order_id} not found"}

        cascade_log = []
        alerts_created = []

        # 1. Update order status
        if decision in ("reject",):
            _db.update_order_status(order_id, "rejected")
            self._log("Human", f"Rejected order", order_id, notes or "Rejected", "rejected", False, 0)
            # Cancel related alerts
            _db.delete_alerts_for_entity(order_id)
            return {
                "order": _db.get_order(order_id),
                "action": "rejected",
                "cascade_log": [{"step": "reject", "detail": f"Order {order_id} rejected"}],
            }

        _db.update_order_status(order_id, "approved")
        self._log("Human", f"Approved order ({decision})", order_id,
                  notes or f"Decision: {decision}", decision, False, 0)
        cascade_log.append({"step": "approve", "detail": f"Order {order_id} approved ({decision})"})

        # 2. Decrement stock
        stock_updates = []
        items = order.get("items", [])
        if isinstance(items, str):
            items = json.loads(items)
        for item in items:
            pid = item.get("product_id", "")
            qty = item.get("quantity_g", 0)
            if pid and pid != "UNKNOWN" and qty > 0:
                old_stock = _db.get_stock(pid)
                new_stock = _db.decrement_stock(pid, qty)
                stock_updates.append({
                    "product_id": pid,
                    "quantity_g": qty,
                    "old_stock_g": old_stock,
                    "new_stock_g": new_stock,
                })
                self._log("System", "Stock decremented", order_id,
                          f"{pid}: {old_stock}g -> {new_stock}g (-{qty}g)",
                          "auto", False, 0)
        cascade_log.append({"step": "stock", "detail": f"{len(stock_updates)} product(s) updated",
                           "stock_updates": stock_updates})

        # 3. Generate invoice
        invoice_result = None
        step_inv = self._run_step(2, "InvoiceGenerator", self.invoice_generator.generate, order)
        if step_inv["status"] == "complete" and not step_inv["result"].get("error"):
            invoice_result = step_inv["result"]
            _db.upsert_invoice(invoice_result)
            _db.update_order_status(order_id, "invoiced")
            cascade_log.append({"step": "invoice", "detail": f"Invoice {invoice_result.get('invoice_id')} generated",
                               "invoice": invoice_result})
            if step_inv["requires_human"]:
                alert = self._create_alert("InvoiceGenerator", order_id,
                                           invoice_result.get("agent_reasoning", "Invoice flagged"))
                alerts_created.append(alert)
        else:
            cascade_log.append({"step": "invoice", "detail": "Invoice generation failed",
                               "error": step_inv.get("result", {}).get("error", "Unknown")})

        # 4. Compliance check
        compliance_result = None
        step_comp = self._run_step(3, "ComplianceChecker", self.compliance_checker.check, order)
        if step_comp["status"] == "complete":
            compliance_result = step_comp["result"]
            cascade_log.append({"step": "compliance", "detail": compliance_result.get("compliance_status", ""),
                               "compliance": compliance_result})
            if step_comp["requires_human"]:
                alert = self._create_alert("ComplianceChecker", order_id,
                                           compliance_result.get("agent_reasoning", "Compliance issue"))
                alerts_created.append(alert)

        # 5. Anomaly check
        anomaly_result = None
        client_id = order.get("client_id", "")
        step_anom = self._run_step(4, "AnomalyDetector", self.anomaly_detector.analyze, order, client_id)
        if step_anom["status"] == "complete":
            anomaly_result = step_anom["result"]
            cascade_log.append({"step": "anomaly",
                               "detail": f"Score: {anomaly_result.get('anomaly_score', 0)}",
                               "anomaly": anomaly_result})
            if step_anom["requires_human"]:
                alert = self._create_alert("AnomalyDetector", order_id,
                                           anomaly_result.get("agent_reasoning", "Anomaly detected"))
                alerts_created.append(alert)

        # Resolve original alerts for this order
        _db.delete_alerts_for_entity(order_id)
        # Re-add any new alerts created during cascade
        for a in alerts_created:
            _db.create_alert(a)

        return {
            "order": _db.get_order(order_id),
            "action": decision,
            "invoice": invoice_result,
            "compliance": compliance_result,
            "anomaly": anomaly_result,
            "stock_updates": stock_updates,
            "alerts_created": alerts_created,
            "cascade_log": cascade_log,
        }

    # ------------------------------------------------------------------
    # resume_pipeline — continue after human decision
    # ------------------------------------------------------------------

    # ------------------------------------------------------------------
    # execute_alert_decision — Make alert decisions DO something
    # ------------------------------------------------------------------

    def execute_alert_decision(self, alert, decision):
        """Execute the business logic behind an alert decision.

        Returns dict with actions taken.
        """
        source = alert.get("source_agent", "")
        entity_id = alert.get("related_entity", "")
        actions_taken = []

        # --- OrderIntake / AnomalyDetector decisions ---
        if source in ("OrderIntake", "AnomalyDetector"):
            if decision == "approve":
                if entity_id.startswith("ORD"):
                    result = self.approve_and_cascade(entity_id, "approve")
                    actions_taken.append({
                        "action": "order_approved_cascade",
                        "detail": f"Order {entity_id} approved. Invoice generated. Stock decremented.",
                        "result": result,
                    })
            elif decision == "reject":
                if entity_id.startswith("ORD"):
                    _db.update_order_status(entity_id, "rejected")
                    _db.delete_alerts_for_entity(entity_id)
                    self._log("Human", "Rejected order", entity_id, f"Order {entity_id} rejected", "rejected", False, 0)
                    actions_taken.append({"action": "order_rejected", "detail": f"Order {entity_id} rejected"})
            elif decision == "call_first":
                if entity_id.startswith("ORD"):
                    _db.update_order_status(entity_id, "pending_review")
                    self._log("Human", "Call first", entity_id, f"Human will call client before deciding on {entity_id}", "call_first", False, 0)
                    actions_taken.append({"action": "call_scheduled", "detail": f"Order {entity_id} on hold — call client first"})

        # --- ComplianceChecker decisions ---
        elif source == "ComplianceChecker":
            order = _db.get_order(entity_id) if entity_id.startswith("ORD") else None

            if decision == "adjust_pricing":
                # Increase product prices by tariff+FX percentage to protect margin
                if order:
                    for item in (order.get("items") or []):
                        if isinstance(item, str):
                            import json as _json
                            item = _json.loads(item) if item.startswith("{") else {}
                        pid = item.get("product_id", "")
                        product = _db.get_product(pid)
                        if product:
                            old_prices = product.get("price_per_kg", {})
                            # Increase all tiers by 15% to cover tariff + FX
                            new_prices = {k: round(v * 1.15) for k, v in old_prices.items()}
                            _db.update_product_price(pid, new_prices)
                            self._log("System", f"Price adjusted for {pid}", entity_id,
                                      f"Prices increased 15% (tariff+FX): A={new_prices.get('A')}, B={new_prices.get('B')}, C={new_prices.get('C')}",
                                      "price_adjusted", False, 0)
                            actions_taken.append({"action": "price_adjusted", "product": pid,
                                                  "old_prices": old_prices, "new_prices": new_prices})

            elif decision == "absorb_risk":
                self._log("Human", "Absorb risk", entity_id,
                          f"CFO decided to absorb tariff/FX risk on {entity_id}. No price change.",
                          "risk_absorbed", False, 0)
                actions_taken.append({"action": "risk_absorbed", "detail": f"Margin risk accepted on {entity_id}"})

            elif decision == "hedge":
                self._log("Human", "Hedge FX exposure", entity_id,
                          f"CFO initiated FX hedge for {entity_id}. Forward contract recommended.",
                          "hedge_initiated", False, 0)
                actions_taken.append({"action": "hedge_initiated", "detail": f"FX forward contract initiated for {entity_id}"})

            elif decision == "hold_shipment":
                if order:
                    _db.update_order_status(entity_id, "on_hold")
                    self._log("Human", "Hold shipment", entity_id,
                              f"Shipment held pending compliance resolution for {entity_id}",
                              "shipment_held", False, 0)
                    actions_taken.append({"action": "shipment_held", "detail": f"Order {entity_id} on hold"})

        # --- InvoiceGenerator decisions ---
        elif source == "InvoiceGenerator":
            if decision == "adjust_discount":
                invoice = _db.get_invoice_by_order(entity_id)
                if invoice:
                    # Apply additional 5% discount
                    old_total = invoice.get("total", 0)
                    extra_discount = round(invoice.get("subtotal", 0) * 0.05, 2)
                    new_total = round(old_total - extra_discount, 2)
                    invoice["discount"] = round((invoice.get("discount", 0) + extra_discount), 2)
                    invoice["total"] = new_total
                    _db.upsert_invoice(invoice)
                    self._log("Human", "Adjusted discount", entity_id,
                              f"Extra 5% discount applied. Total: EUR {old_total} → EUR {new_total}",
                              "discount_adjusted", False, 0)
                    actions_taken.append({"action": "discount_adjusted", "old_total": old_total, "new_total": new_total})

        # --- PaymentTracker decisions ---
        elif source == "PaymentTracker":
            if decision == "contact_client":
                self._log("Human", "Contact client", entity_id,
                          f"Human will contact client about {entity_id}",
                          "contact_scheduled", False, 0)
                actions_taken.append({"action": "contact_scheduled", "detail": f"Follow-up scheduled for {entity_id}"})
            elif decision == "escalate":
                self._log("Human", "Escalate payment", entity_id,
                          f"Payment issue escalated to management for {entity_id}",
                          "escalated", False, 0)
                actions_taken.append({"action": "escalated", "detail": f"Escalated to management: {entity_id}"})
            elif decision == "write_off":
                self._log("Human", "Write off", entity_id,
                          f"Invoice {entity_id} written off as bad debt",
                          "written_off", False, 0)
                actions_taken.append({"action": "written_off", "detail": f"Bad debt write-off: {entity_id}"})

        # --- Procurement decisions ---
        elif source == "Procurement":
            if decision == "negotiate":
                self._log("Human", "Negotiate with supplier", entity_id,
                          f"Human will negotiate pricing for {entity_id}",
                          "negotiation_started", False, 0)
                actions_taken.append({"action": "negotiation_started", "detail": f"Supplier negotiation started for {entity_id}"})

        return {"actions_taken": actions_taken, "decision": decision, "alert_id": alert.get("id")}

    def resume_pipeline(self, order_id, decision):
        """Resume a paused pipeline after a human decision."""
        target = None
        for pid, pstate in PIPELINE_STATE.items():
            if pstate.get("status") == "awaiting_human":
                for step in pstate.get("steps", []):
                    if step.get("result", {}).get("order_id") == order_id:
                        target = pstate
                        break
                if target is None and pstate.get("_parsed_order", {}).get("order_id") == order_id:
                    target = pstate
            if target:
                break

        if not target:
            return {"error": f"No paused pipeline found for order {order_id}"}

        self._log("Human", f"Decision: {decision}", order_id,
                  f"Human decided to {decision} for order {order_id}",
                  decision, False, 0)

        order = _db.get_order(order_id)
        if order:
            if decision in ("approve", "absorb_cost", "absorb_risk", "hedge",
                            "adjust_pricing", "update_pricing"):
                _db.update_order_status(order_id, "approved")
            elif decision == "reject":
                _db.update_order_status(order_id, "rejected")
                target["status"] = "rejected"
                target["summary"] = f"Order {order_id} rejected by human."
                return target

        parsed_order = target.get("_parsed_order") or _db.get_order(order_id) or {}
        remaining = target.get("_remaining_steps", [])
        steps = target["steps"]
        human_actions = target["human_actions_required"]

        for step_num in remaining:
            if step_num == 2:
                s = self._run_step(2, "InvoiceGenerator", self.invoice_generator.generate, parsed_order)
                steps.append(s)
                inv = s["result"]
                if s["status"] == "complete" and not inv.get("error"):
                    inv_id = inv.get("invoice_id", "")
                    if inv_id:
                        _db.upsert_invoice(inv)
                if s["requires_human"]:
                    human_actions.append({
                        "agent": "InvoiceGenerator",
                        "order_id": order_id,
                        "reason": inv.get("agent_reasoning", "Invoice flagged"),
                        "options": ALERT_OPTIONS["InvoiceGenerator"],
                    })
            elif step_num == 3:
                s = self._run_step(3, "ComplianceChecker", self.compliance_checker.check, parsed_order)
                steps.append(s)
                if s["requires_human"]:
                    human_actions.append({
                        "agent": "ComplianceChecker",
                        "order_id": order_id,
                        "reason": s["result"].get("agent_reasoning", "Compliance issue"),
                        "options": ALERT_OPTIONS["ComplianceChecker"],
                    })
            elif step_num == 4:
                client_id = parsed_order.get("client_id", "")
                s = self._run_step(4, "AnomalyDetector", self.anomaly_detector.analyze, parsed_order, client_id)
                steps.append(s)
                if s["requires_human"]:
                    human_actions.append({
                        "agent": "AnomalyDetector",
                        "order_id": order_id,
                        "reason": s["result"].get("agent_reasoning", "Anomaly detected"),
                        "options": ALERT_OPTIONS["AnomalyDetector"],
                    })

        target["status"] = "complete"
        target["current_step"] = 4
        target["steps"] = steps
        target["human_actions_required"] = human_actions

        inv_id = "N/A"
        for s in steps:
            if s["agent"] == "InvoiceGenerator" and s["status"] == "complete":
                inv_id = s["result"].get("invoice_id", "N/A")
        n_flags = len(human_actions)
        target["summary"] = (
            f"Pipeline resumed. Invoice {inv_id} issued. "
            f"{n_flags} flag(s) total." if n_flags else
            f"Pipeline resumed. Invoice {inv_id} issued. No flags."
        )

        target.pop("_remaining_steps", None)
        target.pop("_parsed_order", None)

        return target

    # ------------------------------------------------------------------
    # Standalone agent methods
    # ------------------------------------------------------------------

    def run_procurement_scan(self, requirements=None):
        """Run ProcurementAgent independently."""
        start = time.time()
        try:
            result = self.procurement_agent.scan_and_match(requirements)
        except Exception as e:
            return {"error": str(e)}
        duration_ms = int((time.time() - start) * 1000)

        self._log(
            agent_name="Procurement",
            action="Procurement scan",
            order_id="",
            detail=f"Scanned suppliers, found {len(result.get('supplier_matches', []))} matches",
            result_tag="flagged_for_human" if result.get("requires_human") else "all_clear",
            requires_human=result.get("requires_human", False),
            duration_ms=duration_ms,
        )
        return result

    def get_payment_status(self):
        """Run PaymentTrackerAgent independently."""
        start = time.time()
        try:
            result = self.payment_tracker.scan()
        except Exception as e:
            return {"error": str(e)}
        duration_ms = int((time.time() - start) * 1000)

        self._log(
            agent_name="PaymentTracker",
            action="Payment scan",
            order_id="",
            detail=f"Scanned payments: {result.get('payment_status', {}).get('overdue_count', 0)} overdue",
            result_tag="flagged_for_human" if result.get("requires_human") else "all_clear",
            requires_human=result.get("requires_human", False),
            duration_ms=duration_ms,
        )

        for alert_data in result.get("alerts", []):
            if alert_data.get("requires_human", alert_data.get("type") in ("overdue_critical", "unmatched_payment")):
                self._create_alert(
                    "PaymentTracker",
                    alert_data.get("invoice_id", ""),
                    alert_data.get("agent_reasoning", alert_data.get("type", "Payment alert")),
                )

        return result

    # ------------------------------------------------------------------
    # Helpers
    # ------------------------------------------------------------------

    def _build_pipeline_result(self, pipeline_id, order_text, status, current_step, steps, human_actions, summary, order_id=None):
        if order_id is None and steps:
            order_id = steps[0].get("result", {}).get("order_id", "")
        return {
            "pipeline_id": pipeline_id,
            "order_id": order_id or "",
            "order_text": order_text,
            "status": status,
            "created_at": self._now_iso(),
            "current_step": current_step,
            "total_steps": 4,
            "steps": steps,
            "human_actions_required": human_actions,
            "summary": summary,
        }

    def format_output(self, result):
        """CLI-friendly formatted output."""
        lines = []
        lines.append("")
        lines.append("=" * 70)
        lines.append(f"  PIPELINE {result.get('pipeline_id', '?')}  —  Status: {result.get('status', '?')}")
        lines.append("=" * 70)
        lines.append(f"  Order: {result.get('order_text', '')[:80]}")
        lines.append("")

        for step in result.get("steps", []):
            flag = " [HUMAN]" if step.get("requires_human") else ""
            status_icon = "OK" if step["status"] == "complete" else "!!"
            lines.append(
                f"  Step {step['step']}/4  [{status_icon}]  {step['agent']:<20s}  "
                f"{step['duration_ms']:>5d}ms{flag}"
            )

        lines.append("")
        if result.get("human_actions_required"):
            lines.append("  Flags requiring human decision:")
            for ha in result["human_actions_required"]:
                lines.append(f"    - {ha['agent']}: {ha['reason'][:80]}")
                lines.append(f"      Options: {', '.join(ha['options'])}")
            lines.append("")

        lines.append(f"  Summary: {result.get('summary', '')}")
        lines.append("=" * 70)
        lines.append("")
        return "\n".join(lines)


# ---------------------------------------------------------------------------
# CLI entry point
# ---------------------------------------------------------------------------
def main():
    query = " ".join(sys.argv[1:]) if len(sys.argv) > 1 else \
        "Da Vittorio needs 500g black truffle, Bergamo, March 25"

    try:
        orchestrator = OrderToCashOrchestrator()
        result = orchestrator.process_demo(query)
        print(orchestrator.format_output(result))

        with open("orchestrator-result.json", "w") as f:
            json.dump(result, f, indent=2, ensure_ascii=False)
        print("Full result saved to orchestrator-result.json")

    except KeyboardInterrupt:
        print("\nInterrupted.")
        sys.exit(0)
    except Exception as e:
        print(f"Error: {e}")
        import traceback
        traceback.print_exc()
        sys.exit(1)


if __name__ == "__main__":
    main()
