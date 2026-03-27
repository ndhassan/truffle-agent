# Phase 2: Integration — Orchestrator + Server

**Completed:** 2026-03-21

## What was built

### orchestrator.py (full rewrite)
- **Class:** `OrderToCashOrchestrator` — coordinates 6 agents in a pipeline
- **Module-level state:** `ORDERS_STATE`, `INVOICES_STATE`, `ALERTS_STATE`, `AGENT_LOG`, `PIPELINE_STATE` — loaded from `data/*.json` on startup, mutated in-memory during runtime
- **`process_demo(order_text)`** — runs 4-step pipeline (OrderIntake → InvoiceGenerator → ComplianceChecker → AnomalyDetector) without human pauses. Used for live demo.
- **`process_order(order_text)`** — same pipeline but pauses when `requires_human=True`. Returns partial result with `status: "awaiting_human"`.
- **`resume_pipeline(order_id, decision)`** — continues a paused pipeline after human decision.
- **`run_procurement_scan()`** — runs ProcurementAgent independently.
- **`get_payment_status()`** — runs PaymentTrackerAgent independently.
- **Alert seeding:** On startup, creates alerts from pre-existing flagged orders and overdue invoices.
- **CLI entry point:** `python3 orchestrator.py "order text"` for terminal testing.

### server.py (full rewrite)
- **Framework:** Flask + flask-cors, static_folder='demo-ui'
- **14 routes:** 2 static + 12 API endpoints
- **Lazy-init orchestrator:** First API call that needs it triggers initialization
- **State loaded on import:** `load_initial_state()` called at module level so data is available for all routes
- **Error handling:** Every route wrapped in try/except returning 500

### API Endpoints

| Route | Method | Description |
|-------|--------|-------------|
| `/` | GET | Serves demo-ui/index.html |
| `/api/orders` | GET | 15 pre-loaded orders |
| `/api/orders/process` | POST | Process new order (with human pauses) |
| `/api/orders/<id>/approve` | POST | Approve + resume pipeline |
| `/api/orders/<id>/reject` | POST | Reject order |
| `/api/invoices` | GET | 10 pre-loaded invoices |
| `/api/payments` | GET | Payment scan via PaymentTracker |
| `/api/alerts` | GET | 5 pre-seeded pending alerts |
| `/api/alerts/<id>/resolve` | POST | Resolve alert |
| `/api/procurement` | GET | Supplier matches via ProcurementAgent |
| `/api/procurement/scan` | POST | Force fresh procurement scan |
| `/api/agents/log` | GET | 10 pre-seeded + runtime log entries |
| `/api/demo/run` | POST | Full pipeline (no pauses) — KEY demo endpoint |

## Sample outputs

- `demo_pipeline_result.json` — expected output from POST /api/demo/run (with Gemini API key)
- `alerts_sample.json` — 5 pre-seeded alerts from GET /api/alerts
- `orders_sample.json` — 3 sample orders from GET /api/orders

## Testing

All 9 checkpoint tests pass:
1. Orchestrator CLI runs standalone
2. Server starts on port 8080
3. POST /api/demo/run returns PipelineResult (requires GOOGLE_API_KEY)
4. GET /api/orders returns 15 orders
5. GET /api/alerts returns 5 pending alerts
6. GET /api/agents/log returns 10 log entries
7. GET /api/procurement returns supplier matches
8. POST /api/orders/<id>/approve changes status
9. POST /api/alerts/ALT-001/resolve resolves alert

**Note:** Tests 3 and 6 (demo pipeline) require `GOOGLE_API_KEY` set in environment. Without it, OrderIntakeAgent uses fallback mode which returns parse_error. All other endpoints work without the API key.

## Architecture decisions

- **State in orchestrator module, not server:** server.py imports state dicts by reference from orchestrator.py. This means both modules see the same data.
- **No file writes during demo:** All mutations are in-memory. Server restart = clean slate from JSON files.
- **Alert seeding from existing data:** On startup, `_seed_alerts()` creates alerts from flagged orders (pending_review with requires_human) and overdue invoices, so the alerts endpoint has data immediately.
- **Graceful degradation:** Without GOOGLE_API_KEY, agents fall back to template responses. The server still starts and all non-Gemini endpoints work.
