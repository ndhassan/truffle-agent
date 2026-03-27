# Build Phases
# TartufAI — Implementation Roadmap

> Total build time: ~5.5 hours with 3 people
> Critical path: Agents -> Orchestrator -> Server -> UI -> Rehearsal

---

## PHASE 0: SETUP (15 min)

**Who:** Dev 1
**Goal:** Clean workspace and prepare project structure

```
Tasks:
  [_] Create data/ directory
  [_] Create agents/ new files (empty stubs with class name)
  [_] Delete obsolete files:
      - pricing_engine.py
      - mock-suppliers.json
      - truffle-suppliers-demo.json
      - foundation-agent.py
      - foundation_agent_lib.py
      - recommendation.json
      - test_orchestrator.sh
  [_] Update requirements.txt (flask, flask-cors, google-generativeai, python-dotenv)
  [_] Verify venv and API key work: python3 -c "import google.generativeai; print('OK')"
```

**Checkpoint:** Clean project structure, all stubs in place, venv working.

---

## PHASE 1: DATA + AGENTS (2 hours, parallel)

### Dev 1: AI-Powered Agents (2h)

```
Hour 1:
  [_] OrderIntakeAgent (agents/order_intake.py)
      - Gemini prompt for parsing natural language orders
      - Client lookup in clients.json (fuzzy match by name)
      - Catalog validation (product exists, stock available)
      - Escalation rules (new client, high value, low stock, urgent)
      - Fallback template if Gemini fails
      - Test: python3 -c "from agents.order_intake import OrderIntakeAgent; ..."

Hour 2:
  [_] InvoiceGeneratorAgent (agents/invoice_generator.py)
      - Load client tier, apply tier-based pricing from catalog
      - Calculate tax (22% IVA domestic, 0% export)
      - Calculate shipping (domestic/EU/international)
      - Generate invoice ID, set payment terms
      - No Gemini needed (pure calculation)
      - Test: python3 -c "from agents.invoice_generator import InvoiceGeneratorAgent; ..."

  [_] PaymentTrackerAgent (agents/payment_tracker.py)
      - Scan invoices for overdue status
      - Classify: current, due_soon, overdue, overdue_critical
      - Gemini prompt for drafting reminder emails (with tone control)
      - Escalation: VIP overdue -> human, critical -> human
      - Fallback template reminder if Gemini fails
      - Test standalone
```

### Dev 2: Data + Rule-Based Agents (2h)

```
Hour 1:
  [_] data/clients.json (8 B2B clients with tiers A/B/C)
  [_] data/catalog.json (6 truffle products with tiered pricing)
  [_] data/orders.json (12-15 orders across all pipeline states)
  [_] data/invoices.json (10 invoices: paid, issued, overdue, critical)
  [_] data/payments.json (8 payment records, some matched, some not)
  [_] data/agent_log.json (10 pre-seeded log entries for demo)

Hour 2:
  [_] ComplianceCheckerAgent (agents/compliance_checker.py)
      - Destination region classification (domestic/EU/US/UK/Asia)
      - Certification validity check (organic, PDO, phytosanitary)
      - Tariff rule lookup (hardcoded table: US +5%, UK +8%, etc.)
      - Document reference generation
      - No Gemini needed (pure rules)
      - Test standalone

  [_] AnomalyDetectorAgent (agents/anomaly_detector.py)
      - Load client order history from orders.json
      - Calculate volume/value/frequency ratios
      - Weighted scoring (volume 35%, value 30%, frequency 15%, new_client 20%)
      - Severity classification (none/low/medium/high)
      - Client health profile
      - No Gemini needed (pure scoring, reuse analyzer.py pattern)
      - Test standalone

  [_] ProcurementAgent (agents/procurement.py)
      - MOST DIRECT REUSE of existing code (scanner + analyzer + recommender)
      - Load suppliers from data/suppliers.json
      - Match suppliers to open demand from orders.json
      - Score suppliers (reliability 30%, price 25%, proximity 20%, cert 15%, recency 10%)
      - Check certifications (expiry, validity)
      - Flag price anomalies vs benchmarks
      - Gemini for procurement recommendation text
      - Always requires_human=true (human negotiates + grades quality)
      - Test standalone

  [_] data/suppliers.json (10-12 suppliers: hunters, cooperatives, intermediaries)
```

### Dev 3: Slides (started in parallel)

```
  [_] Slide 1: Business Context
      - Italian luxury truffle SME, B2B, EUR 5M revenue
      - Pain point: 60% time on mechanical tasks
      - Process: order-to-cash cycle

  [_] Slide 2: Agentic Blueprint
      - Visual agent map: 5 agents + human peers
      - Arrow flow with handoff points
      - Color coding: blue=agent, green=human

  [_] Slide 3: Human-Centric Strategy
      - Before/after role table (4 roles)
      - New role: AI Workflow Supervisor
      - Key message: "eliminates mechanical layer, not jobs"
```

**Checkpoint:** All 6 agents work standalone. All data files created. Slides drafted.

```
Test each agent independently:
  python3 -c "
  from agents.order_intake import OrderIntakeAgent
  agent = OrderIntakeAgent()
  result = agent.parse('Da Vittorio needs 500g black truffle by March 25')
  print(result)
  "
```

---

## PHASE 2: INTEGRATION (1.5 hours, sequential)

### Dev 1: Orchestrator (45 min)

```
  [_] Rewrite orchestrator.py as OrderToCashOrchestrator
      - __init__: initialize all 6 agents + load data
      - process_order(text): sequential pipeline with human checkpoints
      - process_demo(text): full pipeline without pauses (for live demo)
      - resume_pipeline(order_id, decision): continue after human action

  [_] Test orchestrator end-to-end:
      python3 orchestrator.py "Da Vittorio needs 500g black truffle, Bergamo, March 25"

  Expected output:
      Step 1/4: OrderIntake... DONE (parsed order)
      Step 2/4: InvoiceGen... DONE (EUR 597.80)
      Step 3/4: Compliance... DONE (domestic, all clear)
      Step 4/4: Anomaly... DONE (score 0.08, normal)
      Pipeline complete. No human actions required.

      # Test procurement separately:
      python3 -c "
      from agents.procurement import ProcurementAgent
      agent = ProcurementAgent()
      result = agent.scan_and_match()
      print(f'Matched {len(result[\"supplier_matches\"])} suppliers to open demand')
      "
```

### Dev 2: Server (45 min)

```
  [_] Rewrite server.py with all API endpoints:
      GET  /                       -> serve dashboard
      GET  /api/orders             -> list orders from orders.json
      POST /api/orders/process     -> run OrderIntakeAgent on new order text
      POST /api/orders/<id>/approve -> approve order, continue pipeline
      POST /api/orders/<id>/reject  -> reject order
      GET  /api/invoices           -> list invoices
      GET  /api/payments           -> payment summary from PaymentTracker
      GET  /api/alerts             -> pending human decisions
      POST /api/alerts/<id>/resolve -> resolve alert
      GET  /api/procurement          -> supplier matches + alerts
      POST /api/procurement/scan    -> run procurement scan
      GET  /api/agents/log         -> agent activity log
      POST /api/demo/run           -> full demo pipeline (no pauses)

  [_] Test with curl:
      curl http://localhost:8080/api/orders
      curl -X POST http://localhost:8080/api/demo/run \
           -H "Content-Type: application/json" \
           -d '{"order_text":"Da Vittorio needs 500g black truffle"}'
```

**Checkpoint:** Full pipeline works via API. curl returns correct JSON for all endpoints.

---

## PHASE 3: UI (1.5 hours, parallel)

### STRICT PRIORITY: View 5 + View 3 are the only views that matter for scoring.

### Dev 1: View 5 — Demo Trigger (1.5h) — THIS IS THE DEMO

```
Build this FIRST. If nothing else gets built, this alone can win.

  [_] Dashboard shell: header + sidebar nav + content area
  [_] Demo page layout: textarea + [Process Order] + [Load Demo Query]
  [_] Pipeline visualization: 4 boxes (Intake -> Invoice -> Compliance -> Anomaly)
  [_] Progressive update: boxes change state as agents complete
  [_] Result steps: each agent output appears below pipeline as it completes
  [_] Agent reasoning displayed in purple-bordered boxes
  [_] Human action buttons on flagged results (Approve/Reject/Escalate)
  [_] Test: full demo flow works end-to-end in browser
```

### Dev 2: View 3 — Alerts & Decisions (1h) — THIS SHOWS THE PEER MODEL

```
This is what scores on C3 (30% of total). Build it second.

  [_] Navigation: tab switching (at minimum: Demo tab + Alerts tab)
  [_] Alert cards with priority badges (compliance, anomaly, payment)
  [_] Agent reasoning boxes (purple border, explains why flagged)
  [_] Action buttons per alert type (Approve/Call/Absorb Cost/etc.)
  [_] Pre-load 3 alerts from demo data (compliance + anomaly + payment)
  [_] Human clicks button -> alert resolves -> UI updates
```

### Dev 2 (if time remains): Tier 2 views

```
  [_] Orders pipeline view (kanban columns)
  [_] Procurement view (supplier matching)
  [_] Agent Log view (scrolling list)
```

### Dev 3 (Lorenzo): Slides — BLUEPRINT FIRST

```
BUILD THE BLUEPRINT SLIDE FIRST. It carries ~30% of the human-centric score.

  [_] Slide 2: Agentic Blueprint (build FIRST, in Miro or on paper)
      - Each agent as a named node (6 agents)
      - Each agent's human peer named explicitly alongside it
      - Decision diamond at every human intervention point
      - Escalation paths shown (what happens when agent flags something)
      - Procurement agent included as a node (strongest peer example)
      - Review with tech team for accuracy before finalizing

  [_] Slide 1: Business Context
      - Company: Italian truffle SME, EUR 5M revenue, 25 employees
      - Process: B2B order-to-cash cycle
      - ROI: EUR 80,000-120,000/year in recovered value
      - Sources: McKinsey automation benchmarks, Billentis 2023

  [_] Slide 3: Human-Centric Strategy
      - Before/after role table (4 roles transformed)
      - New role: AI Workflow Supervisor
      - Key message: "eliminates mechanical layer, not jobs"

  [_] Finalize with screenshots from working UI
  [_] Write presentation script (10 min timed)
  [_] Practice pitch with timer
  [_] Prepare backup: what to say if demo fails
```

**Checkpoint:** Demo view (View 5) works end-to-end. Alerts view (View 3) shows 3 alerts with working action buttons. Blueprint slide reviewed by tech team.

---

## PHASE 4: POLISH + REHEARSAL (30 min)

```
All team members together:

  [_] Cache demo responses (POST /api/demo/cache)
  [_] Test offline fallback (disconnect WiFi, run demo)
  [_] Run full demo flow 3 times to check stability
  [_] Fix any visual glitches in UI
  [_] Practice 10-minute presentation:
      - 0:00-2:00  Slides (3 slides)
      - 2:00-8:00  Live demo (6 min)
      - 8:00-10:00 Wrap-up + Q&A prep
  [_] Verify API key works at venue WiFi
  [_] Have backup plan ready:
      - If demo crashes: show cached JSON output
      - If WiFi fails: run from cached data
      - If Gemini fails: agents use fallback templates
```

**Checkpoint:** Team can deliver 10-minute presentation smoothly. Demo runs 3/3 times without error.

---

## DEPENDENCY GRAPH

```
Phase 0: Setup
    |
    +---> Phase 1 (parallel)
    |       |
    |       +--- Dev 1: AI agents (OrderIntake, Invoice, Payment)
    |       |
    |       +--- Dev 2: Data files + Rule agents (Compliance, Anomaly, Procurement)
    |       |
    |       +--- Dev 3: Slides (independent, no code dependency)
    |
    +---> Phase 2 (sequential, needs Phase 1 complete)
    |       |
    |       +--- Dev 1: Orchestrator (needs all 6 agents)
    |       |       |
    |       +--- Dev 2: Server (needs orchestrator)
    |
    +---> Phase 3 (parallel, needs Phase 2 complete)
    |       |
    |       +--- Dev 1: Demo View (needs /api/demo/run working)
    |       |
    |       +--- Dev 2: Dashboard Views (needs all /api/ endpoints)
    |       |
    |       +--- Dev 3: Final slides + pitch practice
    |
    +---> Phase 4: Polish + Rehearsal (needs everything)
```

---

## CRITICAL PATH

```
OrderIntakeAgent -> Orchestrator -> Server /api/demo/run -> Demo View (View 5)
```

If time is short, cut in this order:
1. Skip Invoices view (View 2) — show data in Agent Log instead
2. Skip Orders kanban — show orders as a simple list
3. Skip Agent Bar footer — nice to have, not essential
4. Skip responsive design — demo is on a laptop
5. NEVER skip Demo View (View 5) — this is the presentation

---

## TIMELINE SUMMARY

```
Hour 0:00 - 0:15   Phase 0: Setup
Hour 0:15 - 2:15   Phase 1: Data + Agents (parallel, 3 devs)
Hour 2:15 - 3:45   Phase 2: Integration (orchestrator + server)
Hour 3:45 - 5:15   Phase 3: UI (demo view + dashboard)
Hour 5:15 - 5:45   Phase 4: Polish + Rehearsal
Hour 5:45 - 6:00   Buffer for emergencies
```

---

## PHASE 5: DATABASE LAYER (45 min)

**Who:** Dev 1
**Goal:** Replace JSON-per-agent loading with a shared SQLite database. Single source of truth for all agents and the server.

**Why:** Agents were loading separate JSON copies at init, so state diverged. Stock was never decremented. Orders added during a session were invisible to other agents.

```
Tasks:
  [x] Create db.py — SQLite data access layer
      - 8 tables: clients, products, orders, invoices, payments, suppliers, alerts, agent_log
      - JSON column serialization (items, flags, certifications → json.dumps/loads)
      - CRUD functions: get_orders(), upsert_order(), decrement_stock(), create_alert(), etc.
      - generate_id() reads max ID from DB instead of scanning JSON
      - seed_from_json() — one-time load from data/*.json into SQLite
      - DB file: data/tartufai.db

  [x] Update agents/utils.py
      - Added project root to sys.path so agents can import db module

  [x] Migrate 6 agents to use DB
      - OrderIntakeAgent: clients, catalog, orders as @property → db queries
      - InvoiceGeneratorAgent: _get_client(), _get_product() → db.get_client/product()
      - ComplianceCheckerAgent: _get_product() → db.get_product()
      - AnomalyDetectorAgent: _get_client(), _get_client_history() → db queries
      - PaymentTrackerAgent: invoices, payments as @property → db queries
      - ProcurementAgent: suppliers, orders, catalog as @property → db queries

  [x] Migrate orchestrator.py
      - Removed module-level state dicts (ORDERS_STATE, INVOICES_STATE, ALERTS_STATE, AGENT_LOG)
      - Removed load_initial_state() and _seed_alerts()
      - All state reads/writes through db.py
      - generate_startup_alerts() replaces _seed_alerts() — creates alerts from DB data

  [x] Migrate server.py
      - Removed imports of module-level state dicts
      - All endpoints query through db.py functions
```

**Files modified:** `db.py` (new), `agents/utils.py`, `agents/order_intake.py`, `agents/invoice_generator.py`, `agents/compliance_checker.py`, `agents/anomaly_detector.py`, `agents/payment_tracker.py`, `agents/procurement.py`, `orchestrator.py`, `server.py`

**Checkpoint:** `python3 -c "import db; db.init_db(); print(len(db.get_orders()), 'orders')"` → 15 orders

---

## PHASE 6: AGENT CONNECTIVITY (45 min)

**Who:** Dev 1
**Goal:** Make agents truly collaborative. Human approval cascades: stock decrements, invoice generates, compliance runs, alerts created live.

**Why:** Previously, approving an order just set `status = "approved"` — no downstream effects. Alerts were pre-seeded from JSON, not created by agents. The human-agent peer model was invisible.

```
Tasks:
  [x] New orchestrator method: approve_and_cascade(order_id, decision, notes)
      1. Update order status to "approved" in DB
      2. Decrement stock for each item (db.decrement_stock)
      3. Run InvoiceGeneratorAgent.generate(order) → save invoice to DB
      4. Update order status to "invoiced"
      5. Run ComplianceCheckerAgent.check(order) → create alert if flagged
      6. Run AnomalyDetectorAgent.analyze(order) → create alert if scored high
      7. Log all agent actions
      8. Return: {order, invoice, compliance, anomaly, stock_updates, alerts_created, cascade_log}

  [x] Rewrite POST /api/orders/<id>/approve in server.py
      - Calls orch.approve_and_cascade() instead of simple status update
      - Returns full cascade result to frontend

  [x] Live alert generation
      - generate_startup_alerts() scans DB for flagged orders and overdue invoices
      - Creates real alerts in DB (not hardcoded list)
      - Alerts created ONLY by agent pipeline steps or startup scan

  [x] Reject cascade
      - Set order status to "rejected"
      - Delete pending alerts for the order (db.delete_alerts_for_entity)
```

**Files modified:** `orchestrator.py`, `server.py`

**Checkpoint:** Approve an order → invoice generated, stock decremented, compliance checked

---

## PHASE 7: FX EXPOSURE (30 min)

**Who:** Dev 1
**Goal:** Add currency exposure analysis for non-EUR export orders to ComplianceCheckerAgent.

**Why:** Export orders in USD/GBP/JPY/CHF create FX risk. The agent calculates exposure, but only the CFO can decide whether to hedge. This is one of the clearest human-AI peer moments — the agent prepares data, the human acts.

```
Tasks:
  [x] Add FX constants to ComplianceCheckerAgent
      FX_RATES:
        USD: rate=1.08, volatility=medium, trend=weakening
        GBP: rate=0.86, volatility=low, trend=stable
        JPY: rate=162.5, volatility=high, trend=volatile
        CHF: rate=0.97, volatility=low, trend=stable
      REGION_CURRENCY: US→USD, UK→GBP, JP→JPY, CH→CHF
      VOLATILITY_BUFFER: low=2%, medium=5%, high=10%

  [x] Add check_fx_exposure(self, order, region) method
      - Skip EUR/domestic destinations (return None)
      - Calculate: fx_risk_eur = subtotal * volatility_buffer
      - Escalation:
        • JPY: always requires_human (volatile)
        • fx_risk >= 50 AND subtotal >= 2000: requires_human (CFO hedge decision)
        • fx_risk >= 50 AND subtotal < 2000: warning, monitor
        • fx_risk < 50: log only
      - Returns: {transaction_currency, fx_rate, order_value_foreign, volatility,
                   trend, fx_risk_eur, recommendation, requires_human}

  [x] Integrate into check() method
      - After tariff check block
      - Appends fx_exposure check to checks[] list
      - Adds reasoning parts
      - Sets requires_human if FX triggers it
      - Adds fx_check to top-level result

  [x] Update ALERT_OPTIONS in orchestrator.py
      - ComplianceChecker: ["absorb_risk", "hedge", "adjust_pricing", "hold_shipment"]

  [x] Add US city detection in agents/utils.py
      - Manhattan, New York, Los Angeles, etc. → "US" region
```

**Files modified:** `agents/compliance_checker.py`, `orchestrator.py`, `agents/utils.py`

**Checkpoint:** US order (EUR 3500) → FX check: USD, risk EUR 175, requires_human=True

---

## PHASE 8: UI OVERHAUL (1 hour)

**Who:** Dev 1
**Goal:** Make the demo visibly show agents and humans as peers. Approval cascades are visible. Views sync. FX exposure card in compliance results.

**Why:** The demo buttons did `alert('Action: ...')` — browser popup, no real action. Views didn't sync. The human-agent peer model was invisible to judges.

```
Tasks:
  [x] Fix demo action buttons (app.js line 234)
      - Replaced onclick="alert('Action: ...')" with onclick="handleDemoAction(orderId, opt)"
      - handleDemoAction() calls POST /api/orders/{id}/approve with decision
      - Shows cascade animation while waiting
      - Renders cascade results

  [x] Add renderCascadeResults(data, container)
      - Stock update card (product_id: old_stock → new_stock)
      - Invoice card (reuses renderInvoiceResult)
      - Compliance card (reuses renderComplianceResult, includes FX)
      - Anomaly card (reuses renderAnomalyResult)
      - New alerts created
      - Summary line

  [x] Update renderComplianceResult()
      - Special FX exposure rendering: rate, volatility, trend, risk amount
      - Color-coded risk (red if requires_human, amber if warning)
      - Fixed check rendering (was using c.type/c.value, now uses c.check/c.detail)

  [x] Cross-view sync: refreshAllViews()
      - Called after every action (approve, reject, resolve alert, process order)
      - Refreshes alert badge count, agent bar, active view

  [x] Toast notifications
      - showToast(message) — green toast in bottom-right
      - Shown after approve/reject/resolve

  [x] Fix approveOrder() and rejectOrder()
      - Now call refreshAllViews() and show toast
      - approveOrder shows invoice ID from cascade result

  [x] Invoices view
      - New nav button (€ icon)
      - New view-invoices div in index.html
      - loadInvoices() function — table with status badges
      - Added to switchView()

  [x] Update demo query
      - Changed to US high-value order (Four Seasons NY, USD 4500)
      - Triggers tariff + FX exposure + export restrictions

  [x] CSS additions
      - .toast-notification: green accent, bottom-right, animated
      - .cascade-indicator: blue border, loading spinner
      - .invoices-table: dark theme table with hover
```

**Files modified:** `demo-ui/app.js`, `demo-ui/index.html`, `demo-ui/styles.css`

**Checkpoint:** Demo buttons trigger real API calls → cascade visible → FX exposure card shown

---

## UPDATED DEPENDENCY GRAPH

```
Phase 0: Setup
    |
    +---> Phase 1: Data + Agents
    |
    +---> Phase 2: Integration (orchestrator + server)
    |
    +---> Phase 3: UI (demo view + dashboard)
    |
    +---> Phase 4: Polish + Rehearsal
    |
    +---> Phase 5: Database Layer (SQLite replaces JSON-per-agent)
    |
    +---> Phase 6: Agent Connectivity (approval cascade)
    |
    +---> Phase 7: FX Exposure (ComplianceChecker addition)
    |
    +---> Phase 8: UI Overhaul (demo buttons + cascade rendering + FX card)
```

---

## UPDATED TIMELINE

```
Hour 0:00 - 0:15   Phase 0: Setup
Hour 0:15 - 2:15   Phase 1: Data + Agents
Hour 2:15 - 3:45   Phase 2: Integration
Hour 3:45 - 5:15   Phase 3: UI
Hour 5:15 - 5:45   Phase 4: Polish + Rehearsal
Hour 5:45 - 6:30   Phase 5: Database Layer
Hour 6:30 - 7:15   Phase 6: Agent Connectivity
Hour 7:15 - 7:45   Phase 7: FX Exposure
Hour 7:45 - 8:45   Phase 8: UI Overhaul
```
