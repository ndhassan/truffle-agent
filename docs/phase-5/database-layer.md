# Phase 5 — SQLite Database Layer

**Date:** 2026-03-21
**Status:** COMPLETE

---

## Problem

Agents loaded separate JSON copies at initialization:
- `OrderIntakeAgent.__init__` → `load_data("clients.json")`, `load_data("catalog.json")`, `load_data("orders.json")`
- `InvoiceGeneratorAgent.__init__` → `load_data("clients.json")`, `load_data("catalog.json")`, `load_data("invoices.json")`
- Each agent had its own snapshot. State diverged immediately.

Consequences:
- Stock was never decremented (ordered 300g → still shows 800g in stock)
- Orders added during a session were invisible to AnomalyDetector
- No persistent state across server restarts
- No shared source of truth

## Solution

Created `db.py` — a SQLite data access layer with 8 tables, CRUD functions, and JSON column serialization.

### Schema (8 tables)

| Table | Primary Key | JSON Columns |
|-------|-------------|--------------|
| clients | client_id | — |
| products | product_id | price_per_kg, certifications, export_restrictions |
| orders | order_id | items, flags |
| invoices | invoice_id | items, compliance_docs |
| payments | payment_id | — |
| suppliers | supplier_id | species_available, avg_price_per_kg, certifications |
| alerts | id | options |
| agent_log | id (autoincrement) | — |

### Key Functions

| Function | Purpose |
|----------|---------|
| `init_db()` | Create tables, seed from JSON if empty |
| `seed_from_json(conn)` | One-time load from `data/*.json` |
| `get_orders(status=None)` | Query orders, auto-deserialize JSON columns |
| `upsert_order(order_dict)` | Insert or update order |
| `decrement_stock(product_id, quantity_g)` | Atomic stock decrement (`MAX(0, stock - qty)`) |
| `create_alert(alert_dict)` | Create alert with auto-generated ID |
| `resolve_alert(alert_id, decision)` | Resolve alert, set timestamp |
| `append_log(entry)` | Append to agent activity log |
| `generate_id(prefix, table)` | Sequential ID from DB (e.g., `ORD-2026-0156`) |
| `reset_db()` | Drop and recreate (for testing) |

### Agent Migration Pattern

Before:
```python
class InvoiceGeneratorAgent:
    def __init__(self):
        self.clients = load_data("clients.json")["clients"]  # Stale snapshot
```

After:
```python
class InvoiceGeneratorAgent:
    def __init__(self):
        pass  # No data loading

    def _get_client(self, client_id):
        return _db.get_client(client_id)  # Live query
```

### Verification

```
Clients: 8 ✓
Products: 6 ✓
Orders: 15 ✓
Invoices: 10 ✓
Payments: 8 ✓
Suppliers: 10 ✓
Log: 10 ✓
Stock decrement: 800g -> 700g ✓
All 6 agents import ✓
```

### Files Changed

| File | Change |
|------|--------|
| `db.py` | **NEW** — 680 lines, full SQLite DAL |
| `agents/utils.py` | Added project root to sys.path |
| `agents/order_intake.py` | Properties for clients/catalog/orders, db.generate_id |
| `agents/invoice_generator.py` | _get_client/_get_product → db queries |
| `agents/compliance_checker.py` | _get_product → db.get_product |
| `agents/anomaly_detector.py` | _get_client/_get_client_history → db queries |
| `agents/payment_tracker.py` | Properties for invoices/payments, _get_client → db |
| `agents/procurement.py` | Properties for suppliers/orders/catalog |
| `orchestrator.py` | Removed module-level dicts, all state through db |
| `server.py` | All endpoints query through db.py |
