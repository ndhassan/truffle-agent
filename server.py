#!/usr/bin/env python3
"""
TartufAI API Server — Order-to-Cash multi-agent system.
UNCHAINED Hackathon 2026

Endpoints:
    GET  /                          Dashboard (demo-ui)
    GET  /api/orders                List orders
    POST /api/orders/process        Process new order (with human pauses)
    POST /api/orders/<id>/approve   Approve order (triggers cascade)
    POST /api/orders/<id>/reject    Reject order
    GET  /api/invoices              List invoices
    GET  /api/payments              Payment summary
    GET  /api/alerts                Pending alerts
    POST /api/alerts/<id>/resolve   Resolve alert
    GET  /api/procurement           Supplier matches
    POST /api/procurement/scan      Run procurement scan
    GET  /api/agents/log            Agent activity log
    POST /api/demo/run              Full pipeline (no pauses)

Usage:
    export GOOGLE_API_KEY="your-key"
    python server.py
    # Open http://localhost:8080
"""

import os
import sys
from datetime import datetime, timezone

from dotenv import load_dotenv
load_dotenv()

from flask import Flask, request, jsonify, send_from_directory
from flask_cors import CORS

import db as _db
from orchestrator import OrderToCashOrchestrator

app = Flask(__name__, static_folder="demo-ui")
CORS(app)

# Initialize DB on import
_db.init_db()

import logging
logging.basicConfig(level=logging.INFO)


@app.after_request
def log_request(response):
    """Log every API request: method, path, status."""
    if request.path.startswith("/api/"):
        app.logger.info(f"{request.method} {request.path} → {response.status_code}")
    return response

# ---------------------------------------------------------------------------
# Lazy-init orchestrator
# ---------------------------------------------------------------------------
_orchestrator = None


def get_orchestrator():
    global _orchestrator
    if _orchestrator is None:
        _orchestrator = OrderToCashOrchestrator()
    return _orchestrator


# ---------------------------------------------------------------------------
# Static routes
# ---------------------------------------------------------------------------

@app.route("/")
def index():
    return send_from_directory("demo-ui", "index.html")


@app.route("/<path:filename>")
def static_files(filename):
    return send_from_directory("demo-ui", filename)


# ---------------------------------------------------------------------------
# Dashboard & Products
# ---------------------------------------------------------------------------

@app.route("/api/dashboard", methods=["GET"])
def dashboard_stats():
    try:
        stats = _db.get_dashboard_stats()
        return jsonify(stats)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/products", methods=["GET"])
def list_products():
    try:
        products = _db.get_products()
        return jsonify({"products": products})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/products/<product_id>/update-price", methods=["POST"])
def update_price(product_id):
    try:
        data = request.get_json(force=True)
        price_per_kg = data.get("price_per_kg")
        if not price_per_kg:
            return jsonify({"error": "price_per_kg is required"}), 400
        product = _db.get_product(product_id)
        if not product:
            return jsonify({"error": f"Product {product_id} not found"}), 404
        _db.update_product_price(product_id, price_per_kg)

        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S") + "Z"
        _db.append_log({
            "timestamp": now,
            "agent": "Human",
            "action": f"Updated pricing for {product_id}",
            "order_id": "",
            "detail": f"New prices: A={price_per_kg.get('A')}, B={price_per_kg.get('B')}, C={price_per_kg.get('C')}",
            "result": "price_updated",
            "requires_human": False,
            "duration_ms": 0,
        })

        return jsonify({"product": _db.get_product(product_id)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/products/<product_id>/add-stock", methods=["POST"])
def add_stock(product_id):
    try:
        data = request.get_json(force=True)
        quantity_g = data.get("quantity_g", 0)
        if not quantity_g or quantity_g <= 0:
            return jsonify({"error": "quantity_g must be positive"}), 400
        product = _db.get_product(product_id)
        if not product:
            return jsonify({"error": f"Product {product_id} not found"}), 404

        old_stock = product.get("current_stock_g", 0)
        new_stock = _db.add_stock(product_id, quantity_g)

        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S") + "Z"
        _db.append_log({
            "timestamp": now,
            "agent": "Human",
            "action": f"Production intake: {product_id}",
            "order_id": "",
            "detail": f"Added {quantity_g}g of {product.get('common_name','')}. Stock: {old_stock}g → {new_stock}g",
            "result": "production_logged",
            "requires_human": False,
            "duration_ms": 0,
        })

        return jsonify({
            "product": _db.get_product(product_id),
            "added_g": quantity_g,
            "old_stock_g": old_stock,
            "new_stock_g": new_stock,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------------------------------
# Orders
# ---------------------------------------------------------------------------

@app.route("/api/orders", methods=["GET"])
def list_orders():
    try:
        orders = _db.get_orders()
        # Enrich with client name if missing
        clients_cache = {}
        for order in orders:
            if not order.get("client_name") and order.get("client_id"):
                cid = order["client_id"]
                if cid not in clients_cache:
                    client = _db.get_client(cid)
                    clients_cache[cid] = client.get("name", cid) if client else cid
                order["client_name"] = clients_cache[cid]
        return jsonify({"orders": orders, "count": len(orders)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/orders/<order_id>", methods=["GET"])
def get_order_detail(order_id):
    try:
        order = _db.get_order(order_id)
        if not order:
            return jsonify({"error": f"Order {order_id} not found"}), 404
        # Get related invoice
        invoice = _db.get_invoice_by_order(order_id)
        # Get related log entries
        conn = _db.get_db()
        log_rows = conn.execute(
            "SELECT * FROM agent_log WHERE order_id=? ORDER BY timestamp DESC", (order_id,)
        ).fetchall()
        log_entries = [dict(r) for r in log_rows]
        for entry in log_entries:
            if "requires_human" in entry:
                entry["requires_human"] = bool(entry["requires_human"])
        # Get client info
        client = _db.get_client(order.get("client_id", ""))
        return jsonify({
            "order": order,
            "invoice": invoice,
            "client": client,
            "log_entries": log_entries,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/orders/process", methods=["POST"])
def process_order():
    try:
        data = request.get_json(force=True)
        order_text = data.get("order_text", "")
        if not order_text:
            return jsonify({"error": "order_text is required"}), 400
        result = get_orchestrator().process_order(order_text)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/orders/<order_id>/approve", methods=["POST"])
def approve_order(order_id):
    try:
        data = request.get_json(force=True) if request.data else {}
        decision = data.get("decision", "approve")
        notes = data.get("notes", "")

        order = _db.get_order(order_id)
        if not order:
            return jsonify({"error": f"Order {order_id} not found"}), 404

        # Use the cascade method
        orch = get_orchestrator()
        result = orch.approve_and_cascade(order_id, decision, notes)
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/orders/<order_id>/reject", methods=["POST"])
def reject_order(order_id):
    try:
        order = _db.get_order(order_id)
        if not order:
            return jsonify({"error": f"Order {order_id} not found"}), 404

        _db.update_order_status(order_id, "rejected")
        _db.delete_alerts_for_entity(order_id)

        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S") + "Z"
        _db.append_log({
            "timestamp": now,
            "agent": "Human",
            "action": f"Rejected order {order_id}",
            "order_id": order_id,
            "detail": f"Order {order_id} rejected by human",
            "result": "rejected",
            "requires_human": False,
            "duration_ms": 0,
        })

        return jsonify({"order": _db.get_order(order_id)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------------------------------
# Invoices
# ---------------------------------------------------------------------------

@app.route("/api/invoices", methods=["GET"])
def list_invoices():
    try:
        invoices = _db.get_invoices(status=None)
        payments = _db.get_payments()
        today = datetime.now()

        # Enrich each invoice with payment info and days overdue
        total_outstanding = 0
        total_overdue = 0
        total_paid = 0
        for inv in invoices:
            # Payment status
            inv_payments = [p for p in payments if p.get("invoice_id") == inv["invoice_id"]]
            paid_amount = sum(p["amount"] for p in inv_payments if p["status"] in ("matched", "partial"))
            inv["paid_amount"] = round(paid_amount, 2)
            inv["remaining"] = round((inv.get("total") or 0) - paid_amount, 2)

            # Days overdue
            due = inv.get("due_date", "")
            if due and inv.get("status") not in ("paid", "draft"):
                try:
                    due_dt = datetime.strptime(due, "%Y-%m-%d")
                    days = (today - due_dt).days
                    inv["days_overdue"] = max(0, days)
                except ValueError:
                    inv["days_overdue"] = 0
            else:
                inv["days_overdue"] = 0

            # Accumulate totals
            if inv.get("status") == "paid":
                total_paid += inv.get("total", 0)
            elif inv.get("status") in ("overdue", "overdue_critical"):
                total_overdue += inv.get("remaining", 0)
                total_outstanding += inv.get("remaining", 0)
            elif inv.get("status") in ("issued",):
                total_outstanding += inv.get("remaining", 0)

        summary = {
            "total_outstanding": round(total_outstanding, 2),
            "total_overdue": round(total_overdue, 2),
            "total_paid": round(total_paid, 2),
        }
        return jsonify({"invoices": invoices, "count": len(invoices), "summary": summary})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------------------------------
# Payments
# ---------------------------------------------------------------------------

@app.route("/api/payments", methods=["GET"])
def payment_summary():
    try:
        result = get_orchestrator().get_payment_status()
        return jsonify(result)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------------------------------
# Alerts
# ---------------------------------------------------------------------------

@app.route("/api/alerts", methods=["GET"])
def list_alerts():
    try:
        pending = _db.get_alerts(status="pending")
        return jsonify({"alerts": pending, "total_pending": len(pending)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/alerts/<alert_id>/resolve", methods=["POST"])
def resolve_alert(alert_id):
    try:
        data = request.get_json(force=True) if request.data else {}
        decision = data.get("decision", "approve")

        # Get alert BEFORE resolving (need source_agent and related_entity)
        conn = _db.get_db()
        row = conn.execute("SELECT * FROM alerts WHERE id=?", (alert_id,)).fetchone()
        if not row:
            return jsonify({"error": f"Alert {alert_id} not found"}), 404
        alert_data = dict(row)
        if alert_data.get("options"):
            try:
                import json as _json
                alert_data["options"] = _json.loads(alert_data["options"])
            except (ValueError, TypeError):
                pass

        # Resolve the alert in DB
        alert = _db.resolve_alert(alert_id, decision)

        # Execute the business logic for this decision
        orch = get_orchestrator()
        execution_result = orch.execute_alert_decision(alert_data, decision)

        return jsonify({
            "alert": alert,
            "action_taken": decision,
            "execution": execution_result,
        })
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------------------------------
# Procurement
# ---------------------------------------------------------------------------

_last_procurement = None


@app.route("/api/procurement", methods=["GET"])
def procurement_overview():
    global _last_procurement
    try:
        if _last_procurement is None:
            _last_procurement = get_orchestrator().run_procurement_scan()
        return jsonify(_last_procurement)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


@app.route("/api/procurement/scan", methods=["POST"])
def run_procurement_scan():
    global _last_procurement
    try:
        _last_procurement = get_orchestrator().run_procurement_scan()
        return jsonify(_last_procurement)
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------------------------------
# Agent Log
# ---------------------------------------------------------------------------

@app.route("/api/agents/log", methods=["GET"])
def agent_activity_log():
    try:
        limit = request.args.get("limit", 50, type=int)
        log = _db.get_log(limit)
        return jsonify({"log": log, "count": len(log)})
    except Exception as e:
        return jsonify({"error": str(e)}), 500


# ---------------------------------------------------------------------------
# Demo
# ---------------------------------------------------------------------------

@app.route("/api/demo/run", methods=["POST"])
def run_demo():
    try:
        data = request.get_json(force=True)
        order_text = data.get("order_text", "")
        if not order_text:
            return jsonify({"error": "order_text is required"}), 400
        result = get_orchestrator().process_demo(order_text)
        if result.get("status") == "error":
            raise Exception("Pipeline failed")
        return jsonify(result)
    except Exception:
        # Fallback to cached demo result
        cache_path = os.path.join(os.path.dirname(__file__), "data", "demo_cache.json")
        if os.path.exists(cache_path):
            import json as _json
            with open(cache_path) as f:
                result = _json.load(f)
            result["_cached"] = True
            return jsonify(result)
        return jsonify({"error": "Demo failed and no cache available"}), 500


# ---------------------------------------------------------------------------
# Chat (Business Assistant)
# ---------------------------------------------------------------------------

@app.route("/api/chat", methods=["POST"])
def chat():
    """Gemini-powered business assistant. Understands data and can take actions."""
    try:
        data = request.get_json(force=True)
        message = data.get("message", "").strip()
        if not message:
            return jsonify({"error": "message is required"}), 400

        import json as _json
        import google.generativeai as genai

        # Gather business context
        stats = _db.get_dashboard_stats()
        products = _db.get_products()
        orders = _db.get_orders()
        invoices = _db.get_invoices(status=None)
        alerts = _db.get_alerts(status="pending")
        clients = _db.get_clients()
        recent_log = _db.get_log(limit=10)

        # Build context data
        products_summary = _json.dumps(
            [{"name": p["common_name"], "id": p["product_id"],
              "stock_g": p["current_stock_g"], "prices": p["price_per_kg"]} for p in products], indent=2)
        clients_summary = _json.dumps(
            [{"name": c["name"], "id": c["client_id"], "tier": c["tier"],
              "city": c["city"], "country": c["country"],
              "reliability": c.get("payment_reliability", 0)} for c in clients], indent=2)
        alerts_summary = _json.dumps(
            [{"id": a["id"], "type": a["type"], "entity": a["related_entity"],
              "summary": a["summary"][:100]} for a in alerts[:5]], indent=2)
        orders_summary = _json.dumps(
            [{"id": o["order_id"], "client": o.get("client_name") or o.get("client_id"),
              "status": o["status"], "subtotal": o.get("subtotal", 0)} for o in orders[:5]], indent=2)
        overdue_summary = _json.dumps(
            [{"id": i["invoice_id"], "client": i.get("client_name", ""),
              "total": i.get("total", 0), "due": i.get("due_date", "")}
             for i in invoices if i.get("status") in ("overdue", "overdue_critical")], indent=2)

        context = (
            "You are TartufAI, a business assistant for an Italian luxury truffle B2B company.\n\n"
            "CURRENT BUSINESS STATE:\n"
            f"- Total orders: {stats['total_orders']}\n"
            f"- Total clients: {stats['total_clients']}\n"
            f"- Revenue invoiced: EUR {stats['revenue_total']}\n"
            f"- Revenue paid: EUR {stats['revenue_paid']}\n"
            f"- Overdue: EUR {stats['overdue_total']}\n"
            f"- Pending alerts: {stats['pending_alerts']}\n\n"
            f"PRODUCTS (current stock):\n{products_summary}\n\n"
            f"CLIENTS:\n{clients_summary}\n\n"
            f"PENDING ALERTS ({len(alerts)}):\n{alerts_summary}\n\n"
            f"RECENT ORDERS (last 5):\n{orders_summary}\n\n"
            f"OVERDUE INVOICES:\n{overdue_summary}\n\n"
            "Answer the user's question using this data. Be concise and specific with numbers. "
            "Reference specific order IDs, client names, and amounts. "
            "If they ask to take an action, explain what would happen and tell them to use the dashboard."
        )

        api_key = os.getenv("GOOGLE_API_KEY")
        if api_key:
            genai.configure(api_key=api_key)
            model = genai.GenerativeModel("gemini-2.5-flash")
            response = model.generate_content(f"{context}\n\nUser: {message}")
            answer = response.text.strip()
        else:
            # Fallback without Gemini
            msg_lower = message.lower()
            if "stock" in msg_lower or "inventory" in msg_lower:
                lines = [f"- {p['common_name']}: {p['current_stock_g']}g" for p in products]
                answer = "Current stock levels:\n" + "\n".join(lines)
            elif "revenue" in msg_lower or "money" in msg_lower or "sales" in msg_lower:
                answer = f"Revenue invoiced: EUR {stats['revenue_total']:.2f}\nRevenue collected: EUR {stats['revenue_paid']:.2f}\nOverdue: EUR {stats['overdue_total']:.2f}"
            elif "overdue" in msg_lower or "unpaid" in msg_lower:
                overdue = [i for i in invoices if i.get('status') in ('overdue', 'overdue_critical')]
                if overdue:
                    lines = [f"- {i['invoice_id']}: {i.get('client_name','')} EUR {i.get('total',0):.2f} (due {i.get('due_date','')})" for i in overdue]
                    answer = f"{len(overdue)} overdue invoice(s):\n" + "\n".join(lines)
                else:
                    answer = "No overdue invoices."
            elif "client" in msg_lower:
                lines = [f"- {c['name']} (Tier {c['tier']}, {c['city']}, reliability {c.get('payment_reliability',0):.0%})" for c in clients]
                answer = f"{len(clients)} clients:\n" + "\n".join(lines)
            elif "alert" in msg_lower:
                if alerts:
                    lines = [f"- {a['id']}: {a['type']} — {a['summary'][:60]}" for a in alerts]
                    answer = f"{len(alerts)} pending alert(s):\n" + "\n".join(lines)
                else:
                    answer = "No pending alerts."
            elif "order" in msg_lower:
                recent = orders[:5]
                lines = [f"- {o['order_id']}: {o.get('client_name') or o.get('client_id','')} EUR {o.get('subtotal',0):.2f} ({o['status']})" for o in recent]
                answer = f"Recent orders:\n" + "\n".join(lines)
            else:
                answer = f"I can help with: stock levels, revenue, overdue invoices, clients, alerts, and orders. Total orders: {stats['total_orders']}, Revenue: EUR {stats['revenue_total']:.2f}, Alerts: {stats['pending_alerts']} pending."

        # Log the chat interaction
        now = datetime.now(timezone.utc).strftime("%Y-%m-%dT%H:%M:%S") + "Z"
        _db.append_log({
            "timestamp": now,
            "agent": "ChatAssistant",
            "action": "Business query",
            "order_id": "",
            "detail": f"Q: {message[:80]}",
            "result": "answered",
            "requires_human": False,
            "duration_ms": 0,
        })

        return jsonify({"response": answer, "context_stats": stats})
    except Exception as e:
        return jsonify({"response": f"Sorry, I couldn't process that: {str(e)}", "error": True})


# ---------------------------------------------------------------------------
# Main
# ---------------------------------------------------------------------------

if __name__ == "__main__":
    if not os.getenv("GOOGLE_API_KEY"):
        print("Warning: GOOGLE_API_KEY not set. Agents will use fallback mode.")
        print("  To enable Gemini: export GOOGLE_API_KEY='your-key-here'")

    os.chdir(os.path.dirname(os.path.abspath(__file__)))
    print("Starting TartufAI Server...")
    print("Open http://localhost:8080")
    app.run(host="0.0.0.0", port=8080, debug=False)
