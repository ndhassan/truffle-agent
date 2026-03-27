# Phase 6 — Agent Connectivity

**Date:** 2026-03-21
**Status:** COMPLETE

---

## Problem

Approving an order did nothing beyond setting `status = "approved"`:
- No stock decrement (two orders could both consume the same stock)
- No invoice generated (invoice only existed from the initial demo pipeline)
- No compliance re-check after approval
- Alerts were pre-seeded from JSON (`_seed_alerts()`), not created live by agents
- The human-agent peer model was invisible: human clicks approve, nothing cascades

## Solution

### `approve_and_cascade(order_id, decision, notes)`

New orchestrator method that triggers a full cascade when a human approves an order:

```
1. Update order status → "approved"
2. Decrement stock for each item → db.decrement_stock()
3. Run InvoiceGeneratorAgent.generate(order) → save invoice to DB
4. Update order status → "invoiced"
5. Run ComplianceCheckerAgent.check(order) → create alert if flagged
6. Run AnomalyDetectorAgent.analyze(order) → create alert if scored high
7. Log all agent actions to agent_log
8. Return full cascade result
```

### Cascade Result Format

```json
{
  "order": { "order_id": "ORD-2026-0149", "status": "invoiced" },
  "action": "hedge",
  "invoice": { "invoice_id": "INV-2026-0088", "total": 8092.50 },
  "compliance": { "compliance_status": "action_required", "fx_check": {...} },
  "anomaly": { "anomaly_score": 0.235, "severity": "low" },
  "stock_updates": [
    { "product_id": "CAT-001", "old_stock_g": 800, "new_stock_g": 500, "quantity_g": 300 }
  ],
  "alerts_created": [],
  "cascade_log": [
    { "step": "approve", "detail": "Order approved (hedge)" },
    { "step": "stock", "detail": "2 product(s) updated" },
    { "step": "invoice", "detail": "Invoice INV-2026-0088 generated" },
    { "step": "compliance", "detail": "action_required" },
    { "step": "anomaly", "detail": "Score: 0.235" }
  ]
}
```

### Live Alert Generation

Replaced `_seed_alerts()` (hardcoded from JSON) with `generate_startup_alerts()`:
- Scans DB for orders with `requires_human=True` and `status in (pending_review, new)`
- Scans DB for invoices with `status in (overdue, overdue_critical)`
- Creates real alerts in the `alerts` table
- Alerts are only created by agent pipeline steps or this startup scan

### Reject Cascade

When a human rejects an order:
- Set order status to "rejected"
- Delete pending alerts for the order (`db.delete_alerts_for_entity`)
- Log the rejection

### Verification

```
Cascade on ORD-2026-0149:
  Invoice: INV-2026-0088 ✓
  Stock updates: 2 ✓
  Compliance: compliant ✓
  Anomaly score: 0.235 ✓
  Alerts created: 0 ✓
```

### Files Changed

| File | Change |
|------|--------|
| `orchestrator.py` | Added `approve_and_cascade()`, `generate_startup_alerts()`, removed `_seed_alerts()` |
| `server.py` | `/api/orders/<id>/approve` now calls `approve_and_cascade()` |
| `db.py` | Added `delete_alerts_for_entity()` |
