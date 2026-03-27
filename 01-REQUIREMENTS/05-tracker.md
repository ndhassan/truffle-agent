# Progress Tracker
# TartufAI Build Status

> Update this file as tasks are completed. Mark [x] when done.
> Last updated: 2026-03-21 12:30

---

## PHASE 0: SETUP

| # | Task | Owner | Status | Notes |
|---|------|-------|--------|-------|
| 0.1 | Create `data/` directory | Dev 1 | [x] | Done |
| 0.2 | Create agent stub files | Dev 1 | [x] | 6 files in agents/ (5 + ProcurementAgent) |
| 0.3 | Delete obsolete files | Dev 1 | [x] | All 7 files deleted |
| 0.4 | Update requirements.txt | Dev 1 | [x] | 5 clean dependencies |
| 0.5 | Verify venv + API key | Dev 1 | [x] | Environment OK (Python 3.9 warnings noted) |

**Phase 0 complete:** [x]

---

## PHASE 1: DATA + AGENTS

### Dev 1: AI-Powered Agents

| # | Task | Status | Test |
|---|------|--------|------|
| 1.1 | `agents/order_intake.py` | [x] | Gemini NLP + fallback. Tested standalone. |
| 1.2 | `agents/invoice_generator.py` | [x] | Tier pricing, tax, shipping. Tested standalone. |
| 1.3 | `agents/payment_tracker.py` | [x] | Scans overdue, drafts reminders. Tested standalone. |

### Dev 2: Data + Rule-Based Agents

| # | Task | Status | Test |
|---|------|--------|------|
| 1.4 | `data/clients.json` (8 clients) | [x] | 8 entries, cross-refs verified |
| 1.5 | `data/catalog.json` (6 products) | [x] | Tier pricing matches spec exactly |
| 1.6 | `data/orders.json` (15 orders) | [x] | All 7 statuses, tier pricing verified |
| 1.7 | `data/invoices.json` (10 invoices) | [x] | 3 overdue (12d, 7d, 35d critical), tax/totals verified |
| 1.8 | `data/payments.json` (8 payments) | [x] | 5 matched, 1 partial, 1 unmatched, 1 pending |
| 1.9 | `data/agent_log.json` (10 entries) | [x] | Pre-seeded from 09:00, all IDs valid |
| 1.10 | `agents/compliance_checker.py` | [x] | US tariff + UK tariff + export restrictions. Tested. |
| 1.11 | `agents/anomaly_detector.py` | [x] | Weighted scoring, client health profile. Tested. |
| 1.12a | `agents/procurement.py` | [x] | 5-dim supplier scoring, cert alerts. Tested. |
| 1.12b | `data/suppliers.json` (10 suppliers) | [x] | 4 hunters, 3 coops, 3 intermediaries |

### Dev 3: Slides

| # | Task | Status | Notes |
|---|------|--------|-------|
| 1.13 | Slide 1: Business Context | [ ] | Industry + company + process |
| 1.14 | Slide 2: Agentic Blueprint | [ ] | Agent map with human peers (6 agents) |
| 1.15 | Slide 3: Human-Centric Strategy | [ ] | Before/after roles |

**Phase 1 complete:** [x]
**Checkpoint:** All 6 agents work standalone? [x]

---

## PHASE 2: INTEGRATION

### Dev 1: Orchestrator

| # | Task | Status | Test |
|---|------|--------|------|
| 2.1 | Rewrite `orchestrator.py` | [x] | Full OrderToCashOrchestrator class with module-level state |
| 2.2 | `process_demo()` method (no pauses) | [x] | 4-step pipeline: OrderIntake→Invoice→Compliance→Anomaly |
| 2.3 | `process_order()` with human checkpoints | [x] | Pauses when requires_human, resume_pipeline() continues |
| 2.4 | Update `agents/__init__.py` exports | [x] | All 6 agents importable (done in Phase 1) |

### Dev 2: Server

| # | Task | Status | Test |
|---|------|--------|------|
| 2.5 | `GET /api/orders` | [x] | 15 orders sorted by created_at desc |
| 2.6 | `POST /api/orders/process` | [x] | Runs process_order with human pauses |
| 2.7 | `POST /api/orders/<id>/approve` | [x] | Updates status + resumes pipeline |
| 2.8 | `POST /api/orders/<id>/reject` | [x] | Updates status to rejected |
| 2.9 | `GET /api/invoices` | [x] | 10 invoices sorted by issue_date desc |
| 2.10 | `GET /api/payments` | [x] | PaymentTracker scan with overdue alerts |
| 2.11 | `GET /api/alerts` | [x] | 5 pre-seeded alerts (anomaly, order, payment) |
| 2.12 | `POST /api/alerts/<id>/resolve` | [x] | Resolves alert + logs human decision |
| 2.13 | `GET /api/procurement` | [x] | 4 supplier matches with scores |
| 2.14 | `POST /api/procurement/scan` | [x] | Forces fresh procurement scan |
| 2.15 | `GET /api/agents/log` | [x] | 10 pre-seeded + runtime entries |
| 2.16 | `POST /api/demo/run` | [x] | Full 4-step pipeline (requires GOOGLE_API_KEY) |

**Phase 2 complete:** [x]
**Checkpoint:** curl /api/demo/run returns full pipeline JSON? [x] (with API key)

---

## PHASE 3: UI

### Dev 1: View 5 — Demo Trigger (PRIORITY 1 — THIS IS THE DEMO)

| # | Task | Status | Test |
|---|------|--------|------|
| 3.1 | Dashboard shell (header + nav + content area) | [ ] | Layout renders |
| 3.2 | Demo page layout (textarea + buttons) | [ ] | Renders in browser |
| 3.3 | Pipeline visualization (4 boxes) | [ ] | Shows waiting state |
| 3.4 | Progressive pipeline update | [ ] | Boxes change as agents complete |
| 3.5 | Result steps (agent outputs appear) | [ ] | Each step shows reasoning |
| 3.6 | Human action buttons on flagged results | [ ] | Approve/Reject work |
| 3.7 | [Load Demo Query] button | [ ] | Pre-fills textarea |
| 3.8 | End-to-end demo test | [ ] | Full flow works in browser |

### Dev 2: View 3 — Alerts & Decisions (PRIORITY 2 — SHOWS PEER MODEL)

| # | Task | Status | Test |
|---|------|--------|------|
| 3.9 | Navigation: Demo tab + Alerts tab switching | [ ] | Tabs toggle correctly |
| 3.10 | Alert cards with priority badges | [ ] | 3 alerts render |
| 3.11 | Agent reasoning boxes (purple border) | [ ] | Reasoning visible |
| 3.12 | Action buttons per alert type | [ ] | Buttons clickable |
| 3.13 | Button click resolves alert + UI updates | [ ] | API call works |

### Dev 2 (if time remains): Tier 2 Views

| # | Task | Status | Notes |
|---|------|--------|-------|
| 3.14 | Orders pipeline view (kanban) | [ ] | SKIP if < 1.5h remain |
| 3.15 | Procurement view (supplier matching) | [ ] | SKIP if < 1h remain |
| 3.16 | Agent Log view | [ ] | SKIP if < 45min remain |
| 3.17 | Agent Bar footer (ticker) | [ ] | SKIP if < 30min remain |

### Dev 3 (Lorenzo): Slides — BLUEPRINT FIRST

| # | Task | Status | Notes |
|---|------|--------|-------|
| 3.18 | **Slide 2: Blueprint** (BUILD FIRST) | [ ] | 6 agent nodes + human peers + decision diamonds |
| 3.19 | Review blueprint with tech team | [ ] | Accuracy check |
| 3.20 | Slide 1: Business Context + ROI | [ ] | EUR 80-120K/year figure |
| 3.21 | Slide 3: Human-Centric Strategy | [ ] | Before/after table + new role |
| 3.22 | Add screenshots to slides | [ ] | From working UI |
| 3.23 | Write presentation script | [ ] | 10 min timed |
| 3.24 | Practice pitch once | [ ] | Under 10 min? |

**Phase 3 complete:** [x]
**Checkpoint:** Demo view works end-to-end in browser? [x]

---

## PHASE 4: POLISH + REHEARSAL

| # | Task | Status | Notes |
|---|------|--------|-------|
| 4.1 | Cache demo responses | [x] | Fresh cache from live Gemini call saved to `data/demo_cache.json` (4 steps, status: complete). Also cached: alerts, orders, procurement, agent_log, invoices, payments. |
| 4.2 | Test offline fallback | [x] | 3/3 offline tests PASS. Demo loads cached result without API key. Dashboard + alerts load from pre-seeded data. |
| 4.3 | Run full demo 3 times | [x] | Pass: 3/3. Run 1: standard (2 flags), Run 2: international (compliance flagged), Run 3: new client (no flags). |
| 4.4 | Fix visual glitches | [x] | No critical glitches found. CSS contrast OK, layout stable, all views render correctly. |
| 4.5 | Practice presentation with timer | [ ] | Time: ___ min |
| 4.6 | Test at venue WiFi | [ ] | API key works? |
| 4.7 | Backup plan confirmed | [x] | Server-level + orchestrator-level cache fallback both implemented. If Gemini/WiFi fails, demo runs from `demo_cache.json`. |

**Phase 4 complete:** [x] (tech tasks done — 4.5 and 4.6 are team/venue tasks)

---

## PHASE 5: DATABASE LAYER

| # | Task | Status | Notes |
|---|------|--------|-------|
| 5.1 | Create `db.py` with SQLite schema + CRUD | [x] | 8 tables, JSON column serialization, stock decrement, ID generation |
| 5.2 | Update `agents/utils.py` | [x] | Added project root to sys.path for db import |
| 5.3 | Migrate 6 agents to use DB | [x] | All agents query live from SQLite instead of loading JSON snapshots |
| 5.4 | Migrate `orchestrator.py` | [x] | Removed module-level state dicts, uses db.py for all CRUD |
| 5.5 | Migrate `server.py` | [x] | All endpoints query through db.py |

**Phase 5 complete:** [x]

---

## PHASE 6: AGENT CONNECTIVITY

| # | Task | Status | Notes |
|---|------|--------|-------|
| 6.1 | `approve_and_cascade()` method | [x] | Stock decrement + invoice gen + compliance + anomaly |
| 6.2 | Rewrite approve endpoint | [x] | Returns full cascade result to frontend |
| 6.3 | Live alert generation | [x] | `generate_startup_alerts()` replaces `_seed_alerts()` |
| 6.4 | Reject cascade | [x] | Cancels alerts for rejected order |

**Phase 6 complete:** [x]

---

## PHASE 7: FX EXPOSURE

| # | Task | Status | Notes |
|---|------|--------|-------|
| 7.1 | FX constants + `check_fx_exposure()` | [x] | 4 currencies (USD/GBP/JPY/CHF), volatility buffers |
| 7.2 | Integrate into `check()` method | [x] | After tariff block, FX check in checks[] + fx_check in result |
| 7.3 | Update ALERT_OPTIONS | [x] | ComplianceChecker: absorb_risk, hedge, adjust_pricing, hold_shipment |
| 7.4 | US city detection in `get_destination_region` | [x] | Manhattan, New York, etc. now map to US region |
| 7.5 | Distribution type + Incoterms suggestion | [x] | domestic_courier/EU_freight/international_air + DDP/DAP/EXW per region |

**Phase 7 complete:** [x]

---

## PHASE 8: UI OVERHAUL

| # | Task | Status | Notes |
|---|------|--------|-------|
| 8.1 | Fix demo action buttons | [x] | `handleDemoAction()` calls `/api/orders/<id>/approve` with cascade |
| 8.2 | Cascade result rendering | [x] | Shows stock updates, invoice, compliance, anomaly, new alerts |
| 8.3 | Cross-view sync | [x] | `refreshAllViews()` called after every action |
| 8.4 | Fix Orders view actions | [x] | Toast notifications after approve/reject |
| 8.5 | Enhance Alerts view | [x] | `resolveAlert` now calls refreshAllViews + toast |
| 8.6 | Invoices view | [x] | Table with status badges, nav button added |
| 8.7 | Update demo query for FX | [x] | US high-value order (Four Seasons NY, USD 4500) |
| 8.8 | Updated compliance rendering | [x] | Special FX exposure card with rate, volatility, trend, risk |

**Phase 8 complete:** [x]

---

## PHASE 9: UI POLISHING & DASHBOARD CONNECTIVITY

| # | Task | Status | Notes |
|---|------|--------|-------|
| 9.1 | Dashboard overview with KPI cards | [x] | Total orders, revenue, clients, alerts — default landing view |
| 9.2 | Editable product catalog | [x] | Price inputs per tier (A/B/C), save button, logs price change |
| 9.3 | Order detail modal | [x] | Click any order → modal with items, client, delivery, invoice, agent log |
| 9.4 | Agent log filtering | [x] | Filter pills by agent type, count per agent, client-side filtering |
| 9.5 | Orders view enhancement | [x] | Client name, delivery date, urgency badge (overdue/urgent/soon/ok) |
| 9.6 | Invoices view enhancement | [x] | Payment status, paid amount, days overdue, KPI summary row |
| 9.7 | Linked navigation | [x] | Order IDs clickable in log/invoices/alerts → opens modal |
| 9.8 | Date verification | [x] | All JSON data confirmed 2026 |
| 9.9 | New API endpoints | [x] | /api/dashboard, /api/products, /api/products/<id>/update-price, /api/orders/<id> |

**Phase 9 complete:** [x]

---

## FINAL CHECKLIST

```
Before presenting:

[x] Demo runs end-to-end (new order -> all agents -> result)
[x] At least 1 human action works (approve/reject on alert)
[x] Agent reasoning visible in UI for every step
[x] Pipeline visualization shows progressive agent completion
[x] Demo cached for offline fallback
[x] SQLite database layer (single source of truth)
[x] Approval cascade works (stock + invoice + compliance + anomaly)
[x] FX exposure check on non-EUR orders
[x] Demo buttons trigger real API calls with cascade rendering
[x] Cross-view sync after every action
[x] Invoices view with payment status + days overdue
[x] Dashboard with KPIs (orders, revenue, clients, alerts)
[x] Editable product prices in dashboard
[x] Order detail modal (click any order → full details)
[x] Agent log filtering by agent type
[x] Orders show client name, delivery date, urgency badges
[x] Linked navigation (order IDs clickable across views)
[ ] 3 slides ready
[ ] Team practiced pitch under 10 minutes
[x] API key set in environment
[x] Server running on correct port
[x] Browser open to demo page

Stress test pass rate: 3/3
Full test report: docs/phase-4/final-test-report.md
```

---

## ISSUE LOG

Record blockers and how they were resolved:

| Time | Issue | Resolution | Who |
|------|-------|------------|-----|
| 12:25 | `scanner.py` imports deleted `pricing_engine.py` — crashes `__init__.py` | Wrapped old imports in try/except | Dev 1 |
| 12:30 | `foundation_agent_lib.py` not deleted by initial rm (wrong cwd) | Deleted manually, verified | Dev 1 |
| 12:45 | Invoice tax miscalc: INV-0078 off by EUR 0.20 | Fixed: (1750-87.50)*0.22=365.75 | Dev 1 |
| 12:45 | 3 invoices shared order_ids (duplicates) | Assigned unique prior-window order IDs (ORD-0135/0136/0137) | Dev 1 |
| 12:45 | INV-0085 due_date inconsistent with net_60 terms | Fixed issue_date to 2026-01-13 | Dev 1 |
| 12:45 | PAY-0034 "matched" but amount < invoice total | Fixed to full amount 3281.80 | Dev 1 |
| 12:50 | OrderIntakeAgent fallback didn't trigger parse_error path | Fixed: _extract_fallback returns None | Dev 1 |
| 12:50 | ComplianceChecker cert expiry check was a no-op | Implemented full expiry/warning detection | Dev 1 |
| 14:00 | No server-level demo_cache fallback (audit #1) | Added try/except + cache load in `/api/demo/run` route | Dev 1 |
| 14:15 | Phase 4: offline + stress tests | All 3 offline tests PASS, 3/3 stress tests PASS | Dev 1 |
| 15:00 | Agents load separate JSON copies — state diverges | Created `db.py` SQLite layer, all agents query live DB | Dev 1 |
| 15:30 | Approving order doesn't cascade (no invoice, no stock) | Added `approve_and_cascade()` — stock + invoice + compliance + anomaly | Dev 1 |
| 15:45 | Demo buttons do `alert()` popups, no real action | `handleDemoAction()` calls API, renders cascade results | Dev 1 |
| 16:00 | No FX exposure check on export orders | Added `check_fx_exposure()` to ComplianceChecker (4 currencies) | Dev 1 |
| 16:15 | Manhattan/New York not detected as US region | Added US city detection in `get_destination_region()` | Dev 1 |

---

## CUT LIST

If running out of time, cut in this order (least important first):

| Priority | Feature | Cut if < X hours remain |
|----------|---------|------------------------|
| CUT 1 | Agent Bar footer (ticker) | < 2h |
| CUT 2 | Responsive design | < 2h |
| CUT 3 | Agent Log view (View 4) | < 1.5h |
| CUT 4 | Procurement view (View 1B) | < 1.5h |
| CUT 5 | Orders kanban view (View 1) | < 1.5h |
| CUT 6 | Invoices view (View 2) | < 1h |
| CUT 7 | New Order modal (use demo view instead) | < 45min |
| NEVER CUT | **Demo View (View 5)** | This IS the presentation |
| NEVER CUT | **Alerts View (View 3)** | This shows the peer model (30% of score) |
| NEVER CUT | **Agent reasoning display** | This shows agent autonomy |
| NEVER CUT | **Human action buttons** | This shows peer model |
| NEVER CUT | **Blueprint slide (Slide 2)** | Without this, C3 score tanks |
