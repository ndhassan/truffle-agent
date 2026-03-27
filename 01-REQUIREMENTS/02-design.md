# System Design Document
# TartufAI — Order-to-Cash Multi-Agent System

> Derived from 01-srs.md | Technical architecture for implementation

---

## 1. SYSTEM ARCHITECTURE

### 1.1 High-Level Overview

```
+----------------------------------------------------------------------+
|                          TartufAI System                              |
+----------------------------------------------------------------------+
|                                                                      |
|  INTERFACE LAYER                                                     |
|  +---------------------+  +------------------+  +-----------------+  |
|  | Dashboard UI        |  | Demo Trigger     |  | Agent Activity  |  |
|  | (HTML/CSS/JS)       |  | (Live Pipeline)  |  | (Real-time Log) |  |
|  +---------------------+  +------------------+  +-----------------+  |
|           |                        |                     |           |
|           +------------------------+---------------------+           |
|                                    |                                 |
|                            REST API (Flask)                          |
|                                    |                                 |
|  ORCHESTRATION LAYER               |                                 |
|  +--------------------------------------------------------------+   |
|  | OrderToСashOrchestrator                                       |   |
|  |                                                               |   |
|  |  intake --> invoice --> compliance --> anomaly --> output      |   |
|  |     |          |            |             |          |        |   |
|  |  [human?]  [human?]    [human?]      [human?]   [result]     |   |
|  +--------------------------------------------------------------+   |
|                                    |                                 |
|  AGENT LAYER                       |                                 |
|  +------------+ +------------+ +------------+ +------------------+   |
|  | OrderIntake| | InvoiceGen | | Compliance | | AnomalyDetector  |   |
|  | Agent      | | Agent      | | Checker    | | Agent            |   |
|  +-----+------+ +-----+------+ +-----+------+ +--------+---------+  |
|        |              |              |                   |           |
|  +-----+--------------+--------------+-------------------+--------+  |
|  |                     DATA LAYER                                 |  |
|  |  clients.json  catalog.json  orders.json  invoices.json  ...   |  |
|  +----------------------------------------------------------------+  |
|                                    |                                 |
|  EXTERNAL SERVICES                 |                                 |
|  +---------------------------+     |                                 |
|  | Google Gemini 2.5-flash   |-----+                                 |
|  | (NLP parsing, reasoning)  |                                       |
|  +---------------------------+                                       |
+----------------------------------------------------------------------+
```

### 1.2 Design Principles

1. **Peer model, not hierarchy** — Every agent output includes a `requires_human` flag. The orchestrator pauses when a human decision is needed. The human is not a supervisor; they handle a different class of work.

2. **Fail gracefully** — Every Gemini call has a fallback template. If the API fails, the agent returns a deterministic result and flags it for human review.

3. **Stateless agents, stateful data** — Agents are pure functions: data in, result out. All state lives in the JSON data files. This makes the system testable, restartable, and debuggable.

4. **Demo-first architecture** — The system is designed to be demonstrated live. Every agent produces human-readable reasoning. The UI shows agent work in real time.

---

## 2. COMPONENT DESIGN

### 2.1 Orchestrator

**File:** `orchestrator.py` (adapt existing)

```
Class: OrderToCashOrchestrator

    __init__(model_name)
        |-- Configure Gemini API
        |-- Initialize all 5 agents
        |-- Load data stores (JSON files)
        |-- Print readiness status

    process_order(order_text: str) -> PipelineResult
        |-- Step 1: OrderIntakeAgent.parse(order_text)
        |       |-- Returns: ParsedOrder
        |       |-- Check: requires_human?
        |       |       YES -> return partial result, status="awaiting_human"
        |       |       NO  -> continue
        |
        |-- Step 2: InvoiceGeneratorAgent.generate(parsed_order)
        |       |-- Returns: Invoice
        |       |-- Check: requires_human?
        |       |       YES -> return partial result
        |       |       NO  -> continue
        |
        |-- Step 3: ComplianceCheckerAgent.check(parsed_order)
        |       |-- Returns: ComplianceReport
        |       |-- Check: requires_human?
        |       |       YES -> return partial result
        |       |       NO  -> continue
        |
        |-- Step 4: AnomalyDetectorAgent.analyze(parsed_order, client_history)
        |       |-- Returns: AnomalyReport
        |       |-- Check: requires_human?
        |       |       YES -> return partial result
        |       |       NO  -> continue
        |
        |-- Return: complete PipelineResult with all agent outputs

    process_demo(order_text: str) -> PipelineResult
        |-- Same as process_order but skips human checkpoints
        |-- Runs all 4 agents sequentially without pausing
        |-- Used for live demo (shows full flow in one call)

    resume_pipeline(order_id: str, human_decision: str) -> PipelineResult
        |-- Load paused pipeline state from PIPELINE_STATE dict
        |-- Apply human decision
        |-- Continue from where it stopped

STATE MANAGEMENT DECISION:
    Use a global in-memory dict in server.py. No database.
    Pre-load demo state from JSON snapshot on server startup.
    Server restart resets state — acceptable for a demo.

    # In server.py at module level:
    PIPELINE_STATE = {}      # order_id -> { step, partial_result, ... }
    ORDERS_STATE = {}        # order_id -> order dict
    ALERTS_STATE = []        # list of pending alerts
    AGENT_LOG = []           # list of agent log entries

    # On startup, pre-load from JSON files:
    def load_demo_state():
        with open('data/orders.json') as f:
            for order in json.load(f)['orders']:
                ORDERS_STATE[order['order_id']] = order
        # Same for invoices, alerts, etc.

    This means:
    - All state is in-memory Python dicts
    - Mutations happen in-memory (no file writes during demo)
    - Server restart reloads from JSON files (clean slate)
    - Fast, simple, zero dependencies, zero risk
        |-- Load paused pipeline state
        |-- Apply human decision
        |-- Continue from where it stopped
```

**Pipeline result structure:**

```json
{
  "pipeline_id": "PL-2026-0089",
  "status": "complete | awaiting_human | error",
  "current_step": 4,
  "total_steps": 4,
  "steps": [
    {
      "agent": "OrderIntake",
      "status": "complete",
      "duration_ms": 2340,
      "result": { "...parsed order..." },
      "requires_human": false
    },
    {
      "agent": "InvoiceGenerator",
      "status": "complete",
      "duration_ms": 180,
      "result": { "...invoice..." },
      "requires_human": false
    },
    {
      "agent": "ComplianceChecker",
      "status": "complete",
      "duration_ms": 150,
      "result": { "...compliance report..." },
      "requires_human": true
    },
    {
      "agent": "AnomalyDetector",
      "status": "complete",
      "duration_ms": 120,
      "result": { "...anomaly report..." },
      "requires_human": true
    }
  ],
  "human_actions_required": [
    {
      "agent": "ComplianceChecker",
      "reason": "New US tariff affects margin",
      "options": ["absorb_cost", "update_pricing"]
    },
    {
      "agent": "AnomalyDetector",
      "reason": "Volume 3.2x historical average",
      "options": ["approve", "call_first", "reject"]
    }
  ]
}
```

### 2.2 Agent Design Pattern

All agents follow the same interface:

```
Class: BaseAgent

    __init__()
        |-- Load required data files
        |-- Initialize Gemini model (if agent uses AI)
        |-- Print readiness status

    process(input: dict) -> AgentResult
        |-- Validate input
        |-- Execute core logic (deterministic or AI-powered)
        |-- Determine if human is needed
        |-- Return structured result with reasoning

    AgentResult:
        result: dict           # Agent-specific output
        requires_human: bool   # Does this need a human decision?
        reasoning: str         # Why the agent made this decision
        confidence: float      # 0.0-1.0 confidence score
        escalation: dict|None  # Details for human if requires_human=true
```

### 2.3 Individual Agent Designs

#### OrderIntakeAgent

```
File: agents/order_intake.py
Depends on: Gemini API, data/clients.json, data/catalog.json

    parse(order_text: str) -> ParsedOrder
        |
        |-- 1. Call Gemini with extraction prompt
        |       Input:  "Da Vittorio needs 500g black truffle by March 25"
        |       Output: { client, items, delivery_date, destination }
        |
        |-- 2. Validate client
        |       |-- Lookup in clients.json by name (fuzzy match)
        |       |-- If not found: flag as new_client, requires_human=true
        |       |-- If found: load tier, history, payment reliability
        |
        |-- 3. Validate items
        |       |-- Lookup each product in catalog.json
        |       |-- Check current_stock_g >= requested quantity
        |       |-- If out of stock: flag, requires_human=true
        |       |-- Apply tier-based pricing (A/B/C)
        |
        |-- 4. Apply escalation rules
        |       |-- total > 5000 EUR       -> requires_human
        |       |-- new client             -> requires_human
        |       |-- quantity > 3x average  -> requires_human
        |       |-- delivery < 24h         -> requires_human
        |
        |-- 5. Generate order_id (ORD-YYYY-NNNN)
        |-- 6. Save to orders.json with status
        |-- 7. Return ParsedOrder with reasoning

    Gemini prompt pattern (reused from orchestrator._parse_query):
        "Extract order details from this text. Return ONLY valid JSON.
         Text: {order_text}
         Extract: client_name, items (product, quantity_g), delivery_date,
                  destination, special_instructions
         Return JSON: { ... }"

    Fallback (if Gemini fails):
        Return order with status="parse_error", requires_human=true
        Reasoning: "Could not parse order automatically. Manual review needed."
```

#### InvoiceGeneratorAgent

```
File: agents/invoice_generator.py
Depends on: data/catalog.json, data/clients.json

    generate(order: dict) -> Invoice
        |
        |-- 1. Load client profile from clients.json
        |       |-- Get tier (A/B/C)
        |       |-- Get default payment_terms
        |
        |-- 2. Calculate line items
        |       |-- For each item in order:
        |       |     price = catalog[product].price_per_kg[tier]
        |       |     line_total = price * quantity_g / 1000
        |       |-- Sum subtotal
        |
        |-- 3. Calculate tax
        |       |-- Domestic (Italy): 22% IVA
        |       |-- EU export: 0% (reverse charge)
        |       |-- Non-EU export: 0% (export exempt)
        |
        |-- 4. Calculate shipping
        |       |-- domestic: 15 EUR (free above 500 EUR)
        |       |-- EU: 35 EUR
        |       |-- international: 65 EUR
        |
        |-- 5. Apply discount rules
        |       |-- Tier A clients: 5% volume discount auto-applied
        |       |-- Discount > 10%: requires_human=true
        |
        |-- 6. Attach compliance document references
        |       |-- Lot certificate ID
        |       |-- EUR1 form reference (if export)
        |
        |-- 7. Generate invoice_id (INV-YYYY-NNNN)
        |-- 8. Save to invoices.json
        |-- 9. Return Invoice with reasoning

    No Gemini needed — pure deterministic calculation.
    Reuses: scanner.py pattern (load JSON, filter, calculate, return).
```

#### ComplianceCheckerAgent

```
File: agents/compliance_checker.py
Depends on: data/compliance_rules.json (embedded in agent)

    check(order: dict) -> ComplianceReport
        |
        |-- 1. Determine destination region
        |       |-- Italy -> domestic (minimal checks)
        |       |-- EU member -> EU export rules
        |       |-- US -> FDA + tariff checks
        |       |-- UK -> post-Brexit rules
        |       |-- Asia -> phytosanitary + certification
        |
        |-- 2. Check certifications per product
        |       |-- organic_status: valid/expired/not_certified
        |       |-- pdo_status: valid/expired
        |       |-- Check expiry dates against order date
        |       |-- If expired: requires_human=true
        |
        |-- 3. Check tariff rules
        |       |-- Lookup destination in tariff table
        |       |-- Compare current rate vs rate at last order
        |       |-- If changed: flag as warning, calculate impact
        |       |-- If impact > 50 EUR: requires_human=true
        |
        |-- 4. Prepare document references
        |       |-- Phytosanitary cert ID
        |       |-- EUR1 form ID (EU/partner countries)
        |       |-- Certificate of origin
        |
        |-- 5. Return ComplianceReport with all checks

    Compliance rules (hardcoded data, no JSON file needed):

    TARIFF_RULES = {
        "US":  {"rate": 0.12, "changed": "2026-03-01", "prev_rate": 0.07},
        "UK":  {"rate": 0.08, "changed": "2025-01-01", "prev_rate": 0.00},
        "JP":  {"rate": 0.05, "changed": None,         "prev_rate": 0.05},
        "EU":  {"rate": 0.00, "changed": None,         "prev_rate": 0.00},
        "CH":  {"rate": 0.03, "changed": None,         "prev_rate": 0.03}
    }

    CERT_REQUIREMENTS = {
        "US":  ["phytosanitary", "fda_registration", "organic_nop"],
        "UK":  ["phytosanitary", "health_certificate"],
        "JP":  ["phytosanitary", "organic_jas"],
        "EU":  ["eur1_form"],
        "domestic": []
    }

    No Gemini needed — pure rule-based checks.
    Reuses: analyzer.py pattern (evaluate against rules, flag issues).
```

#### AnomalyDetectorAgent

```
File: agents/anomaly_detector.py
Depends on: data/clients.json, data/orders.json (historical)

    analyze(order: dict, client_id: str) -> AnomalyReport
        |
        |-- 1. Load client history from orders.json
        |       |-- Filter orders by client_id
        |       |-- Calculate: avg_order_value, avg_quantity, order_frequency
        |
        |-- 2. Score anomalies (0.0 = normal, 1.0 = extreme)
        |       |
        |       |-- volume_score:
        |       |     ratio = order_quantity / avg_quantity
        |       |     if ratio > 3.0: score = 0.9 (high)
        |       |     if ratio > 2.0: score = 0.6 (medium)
        |       |     if ratio > 1.5: score = 0.3 (low)
        |       |     else:           score = 0.0 (normal)
        |       |
        |       |-- value_score:
        |       |     ratio = order_total / avg_order_value
        |       |     Same thresholds as volume
        |       |
        |       |-- frequency_score:
        |       |     days_since_last = today - last_order_date
        |       |     if days_since_last < 3 and normal_freq > 14: score = 0.5
        |       |     else: score = 0.0
        |       |
        |       |-- new_client_score:
        |       |     if client not found: score = 0.8
        |       |     else: score = 0.0
        |
        |-- 3. Weighted composite score
        |       anomaly_score = (
        |           volume_score   * 0.35 +
        |           value_score    * 0.30 +
        |           frequency_score * 0.15 +
        |           new_client_score * 0.20
        |       )
        |
        |-- 4. Determine escalation
        |       |-- score > 0.7: requires_human=true,  severity="high"
        |       |-- score > 0.4: requires_human=true,  severity="medium"
        |       |-- score > 0.2: requires_human=false, severity="low" (log only)
        |       |-- score <= 0.2: requires_human=false, severity="none"
        |
        |-- 5. Build client health profile
        |       |-- payment_reliability from clients.json
        |       |-- order_trend: increasing/stable/declining
        |       |-- lifetime_value: sum of all historical orders
        |
        |-- 6. Return AnomalyReport with reasoning

    No Gemini needed — pure deterministic scoring.
    Reuses: analyzer.py pattern (weighted scoring, normalization).
```

#### PaymentTrackerAgent

```
File: agents/payment_tracker.py
Depends on: Gemini API, data/invoices.json, data/payments.json, data/clients.json

    scan() -> PaymentStatus
        |
        |-- 1. Load all invoices with status != "paid"
        |
        |-- 2. For each outstanding invoice:
        |       |-- Calculate days_overdue = today - due_date
        |       |-- Match against payments.json (by invoice_id or amount)
        |       |-- Classify:
        |       |     days_overdue <= 0:  status = "current"
        |       |     days_overdue 1-7:   status = "due_soon"
        |       |     days_overdue 8-30:  status = "overdue"
        |       |     days_overdue > 30:  status = "overdue_critical"
        |
        |-- 3. Generate alerts for overdue invoices
        |       |-- overdue (8-30 days):
        |       |     Load client tier from clients.json
        |       |     If tier C (standard): auto-send reminder
        |       |     If tier A/B (VIP): requires_human=true
        |       |
        |       |-- overdue_critical (> 30 days):
        |       |     Always requires_human=true
        |       |     Draft escalation brief
        |
        |-- 4. Draft reminder email (for auto-send cases)
        |       |-- Call Gemini with reminder prompt
        |       |-- Tone based on client tier and overdue severity
        |       |-- Fallback: template reminder if Gemini fails
        |
        |-- 5. Aggregate cash flow summary
        |       |-- total_outstanding, overdue_count, overdue_total
        |       |-- collected_this_month (from payments.json)
        |
        |-- 6. Return PaymentStatus with alerts

    Gemini prompt (for reminder drafting):
        "Draft a payment reminder email for an Italian luxury food company.
         Client: {name}, Tier: {tier}, Invoice: {id}, Amount: EUR {amount},
         Days overdue: {days}. Tone: {professional|firm|gentle}.
         Keep it under 100 words. Write in English."

    Fallback reminder template:
        "Dear {contact}, this is a friendly reminder that invoice {id}
         for EUR {amount} was due on {due_date}. Please arrange payment
         at your earliest convenience."
```

#### ProcurementAgent

```
File: agents/procurement.py
Depends on: Gemini API, data/suppliers.json, data/orders.json, data/catalog.json

    scan_and_match() -> ProcurementReport
        |
        |-- 1. Load open demand
        |       |-- Filter orders.json for status in ["approved", "invoiced"]
        |       |     where delivery_date is upcoming and no supplier assigned
        |       |-- Group demand by species + quantity needed
        |
        |-- 2. Load supplier network from suppliers.json
        |       |-- 10-12 suppliers (hunters, cooperatives, intermediaries)
        |       |-- Each has: zone, species, reliability, price, certifications
        |
        |-- 3. Score and match suppliers to demand
        |       |-- For each open demand item:
        |       |     Find suppliers with matching species
        |       |     Score each supplier:
        |       |       reliability_score * 0.30
        |       |       price_score      * 0.25  (lower = better, vs benchmark)
        |       |       proximity_score  * 0.20  (same region = bonus)
        |       |       cert_score       * 0.15  (valid certs = bonus)
        |       |       recency_score    * 0.10  (recent delivery = bonus)
        |       |     Rank by composite match_score
        |       |     Return top 3 matches per demand item
        |
        |-- 4. Check certifications
        |       |-- For each matched supplier:
        |       |     If cert expired: flag, requires_human=true
        |       |     If cert expires within 30 days: flag as warning
        |
        |-- 5. Check price anomalies
        |       |-- Compare supplier price_per_kg vs catalog benchmark
        |       |-- If > +10% above benchmark: flag as price_anomaly
        |       |-- If > -5% below benchmark: flag as potential quality concern
        |
        |-- 6. Generate weather outlook (mock data)
        |       |-- Piedmont/Umbria/Perigord rain forecast
        |       |-- Impact on truffle availability
        |
        |-- 7. Use Gemini to generate procurement recommendation
        |       |-- Prompt: "Given these supplier matches and demand,
        |       |     recommend optimal procurement strategy."
        |       |-- Fallback: return top-scored supplier per demand item
        |
        |-- 8. Return ProcurementReport
        |       |-- Always requires_human=true (human negotiates price + grades quality)

    Reuses: scanner.py (load + filter + score), analyzer.py (weighted scoring),
            recommender.py (Gemini explanation generation).

    This is the most direct reuse of existing prototype code.
    The old truffle sourcing pipeline IS procurement — just reframed.
```

---

## 3. DATA LAYER DESIGN

### 3.1 File Structure

```
data/
  clients.json       # 8 B2B client profiles
  catalog.json       # Truffle product catalog (6 products)
  suppliers.json     # 10-12 truffle suppliers (hunters, cooperatives)
  orders.json        # 12-15 orders in various pipeline states
  invoices.json      # 10 invoices (paid, issued, overdue)
  payments.json      # Payment transaction records
  agent_log.json     # Agent activity log (append-only)
```

### 3.2 Entity Relationships

```
CLIENT  ----< ORDER  ----< ORDER_ITEM >---- CATALOG_PRODUCT
  |              |                               |
  |              +----< INVOICE ----< PAYMENT    |
  |                                              |
  +---- tier, payment_terms, reliability     SUPPLIER ----< SUPPLY_OFFER
                                                |
                                                +---- zone, reliability, certifications

Legend: ----<  = one-to-many
        >----  = many-to-one
```

### 3.3 Data Schemas

#### clients.json

```json
{
  "clients": [
    {
      "client_id": "CLI-001",
      "name": "Ristorante Da Vittorio",
      "type": "restaurant",
      "tier": "B",
      "city": "Bergamo",
      "country": "Italy",
      "contact_person": "Enrico Cerea",
      "payment_terms": "net_30",
      "avg_monthly_order_eur": 1200,
      "payment_reliability": 0.97,
      "relationship_since": "2019",
      "total_orders": 42,
      "notes": "3-star Michelin. Prefers melanosporum. Orders monthly."
    }
  ]
}
```

#### catalog.json

```json
{
  "products": [
    {
      "product_id": "CAT-001",
      "species": "Tuber melanosporum",
      "common_name": "Black Winter Truffle",
      "grade": "premium",
      "price_per_kg": { "A": 900, "B": 980, "C": 1100 },
      "current_stock_g": 3200,
      "origin": "Norcia, Umbria",
      "certifications": ["DOP Norcia", "EU Organic"],
      "season": "November - March",
      "export_restrictions": []
    }
  ]
}
```

#### suppliers.json

```json
{
  "suppliers": [
    {
      "supplier_id": "SUP-001",
      "name": "Giovanni Ferraro",
      "type": "hunter",
      "zone": "Langhe",
      "region": "Piedmont",
      "species_available": ["Tuber magnatum", "Tuber melanosporum"],
      "avg_price_per_kg": { "Tuber magnatum": 6800, "Tuber melanosporum": 950 },
      "reliability_score": 0.92,
      "last_delivery_date": "2026-03-18",
      "certifications": [
        { "type": "PDO Alba", "status": "valid", "expires": "2026-12-01" }
      ],
      "contact_method": "phone",
      "relationship_years": 15,
      "notes": "Top hunter in Langhe. Only works with trusted buyers."
    }
  ]
}
```

#### orders.json

```json
{
  "orders": [
    {
      "order_id": "ORD-2026-0147",
      "client_id": "CLI-003",
      "items": [
        {
          "product_id": "CAT-001",
          "species": "Tuber melanosporum",
          "quantity_g": 500,
          "unit_price_kg": 980,
          "line_total": 490
        }
      ],
      "subtotal": 490,
      "delivery_date": "2026-03-25",
      "destination": "Bergamo, Italy",
      "status": "approved",
      "created_at": "2026-03-21T09:15:00Z",
      "flags": [],
      "agent_reasoning": "Standard order. Auto-approved.",
      "requires_human": false
    }
  ]
}
```

#### invoices.json

```json
{
  "invoices": [
    {
      "invoice_id": "INV-2026-0089",
      "order_id": "ORD-2026-0147",
      "client_id": "CLI-003",
      "client_name": "Ristorante Da Vittorio",
      "items": [],
      "subtotal": 490,
      "tax": 107.80,
      "shipping": 0,
      "total": 597.80,
      "payment_terms": "net_30",
      "issue_date": "2026-03-21",
      "due_date": "2026-04-20",
      "status": "issued",
      "compliance_docs": ["CERT-LOT-2026-034"]
    }
  ]
}
```

#### payments.json

```json
{
  "payments": [
    {
      "payment_id": "PAY-2026-0034",
      "invoice_id": "INV-2026-0078",
      "amount": 1250.00,
      "date": "2026-03-15",
      "method": "bank_transfer",
      "reference": "BNTRF-20260315-DV",
      "status": "matched"
    }
  ]
}
```

#### agent_log.json

```json
{
  "log": [
    {
      "timestamp": "2026-03-21T11:42:00Z",
      "agent": "OrderIntake",
      "action": "parsed_order",
      "order_id": "ORD-2026-0148",
      "detail": "Parsed order from Le Sirenuse. 200g white truffle, Milan.",
      "result": "auto_approved",
      "requires_human": false,
      "duration_ms": 2340
    }
  ]
}
```

---

## 4. SERVER DESIGN

### 4.1 Route Architecture

**File:** `server.py` (rewrite from existing)

```
Flask App
  |
  +-- Static routes
  |     GET /                    -> serve dashboard (demo-ui/index.html)
  |     GET /<path:filename>     -> serve static assets (CSS, JS)
  |
  +-- Order routes
  |     GET  /api/orders              -> list_orders()
  |     POST /api/orders/process      -> process_new_order()
  |     POST /api/orders/<id>/approve -> approve_order()
  |     POST /api/orders/<id>/reject  -> reject_order()
  |
  +-- Invoice routes
  |     GET /api/invoices             -> list_invoices()
  |
  +-- Payment routes
  |     GET /api/payments             -> payment_summary()
  |
  +-- Alert routes
  |     GET  /api/alerts              -> list_pending_alerts()
  |     POST /api/alerts/<id>/resolve -> resolve_alert()
  |
  +-- Procurement routes
  |     GET  /api/procurement         -> procurement_overview()
  |     POST /api/procurement/scan    -> run_procurement_scan()
  |
  +-- Agent routes
  |     GET /api/agents/log           -> agent_activity_log()
  |
  +-- Demo routes
        POST /api/demo/run            -> run_full_demo_pipeline()
```

### 4.2 Key Endpoint Designs

#### POST /api/orders/process

```
Request:  { "order_text": "Da Vittorio needs 500g black truffle..." }

Flow:
  1. orchestrator.process_order(order_text)
  2. Agent runs intake parsing
  3. If requires_human: save partial state, return with actions needed
  4. If auto-approved: run full pipeline, return complete result

Response: PipelineResult (see section 2.1)
```

#### POST /api/demo/run

```
Request:  { "order_text": "..." }

Flow:
  1. orchestrator.process_demo(order_text)
  2. All agents run sequentially, no human pauses
  3. Each agent result collected with timing
  4. Return complete pipeline with all 4 agent outputs

Response: PipelineResult with all steps complete
```

#### POST /api/orders/<id>/approve

```
Request:  { "decision": "approve", "notes": "Verified by phone" }

Flow:
  1. Load order from orders.json
  2. Update status: "pending_review" -> "approved"
  3. Run remaining pipeline agents (invoice, compliance, anomaly)
  4. Log human decision to agent_log.json
  5. Return updated order + pipeline continuation

Response: { "order": {...}, "pipeline_continuation": {...} }
```

#### GET /api/alerts

```
Response:
{
  "alerts": [
    {
      "id": "ALT-001",
      "type": "compliance",
      "source_agent": "ComplianceChecker",
      "related_entity": "ORD-2026-0145",
      "summary": "US tariff increased 5%",
      "detail": "...",
      "options": ["absorb_cost", "update_pricing"],
      "created_at": "2026-03-21T11:41:00Z",
      "status": "pending"
    },
    {
      "id": "ALT-002",
      "type": "anomaly",
      "source_agent": "AnomalyDetector",
      "related_entity": "ORD-2026-0143",
      "summary": "Volume 3.2x average",
      "detail": "...",
      "options": ["approve", "call_first", "reject"],
      "created_at": "2026-03-21T11:38:00Z",
      "status": "pending"
    }
  ],
  "total_pending": 2
}
```

---

## 5. FRONTEND DESIGN

### 5.1 Technology

- Vanilla HTML, CSS, JavaScript (no framework — hackathon speed)
- Single-page application with tab-based navigation
- Fetch API for all backend calls
- CSS Grid + Flexbox for layout

### 5.2 File Structure

```
demo-ui/
  index.html        # Dashboard shell (nav + content area + agent bar)
  styles.css         # Full stylesheet (reuse base styles from existing)
  app.js             # Main application logic
  views/             # (optional: inline in app.js for hackathon speed)
```

### 5.3 Application State

```javascript
const APP_STATE = {
  currentView: "orders",        // orders | invoices | alerts | agents | demo
  orders: [],                   // loaded from /api/orders
  invoices: [],                 // loaded from /api/invoices
  alerts: [],                   // loaded from /api/alerts
  agentLog: [],                 // loaded from /api/agents/log
  pipelineResult: null,         // result from /api/demo/run
  refreshInterval: null         // auto-refresh timer
};
```

### 5.4 Navigation System

```javascript
function switchView(viewName) {
    // 1. Update nav highlight
    // 2. Hide all view containers
    // 3. Show selected view container
    // 4. Load data for that view
    // 5. Render view content
}

// Nav items map to views:
// "orders"   -> renderOrdersView()
// "invoices" -> renderInvoicesView()
// "alerts"   -> renderAlertsView()
// "agents"   -> renderAgentLogView()
// "demo"     -> renderDemoView()
```

### 5.5 Component Rendering

#### Order Card Component

```javascript
function renderOrderCard(order) {
    // Returns HTML string:
    // +---------------------+
    // | ORD-0147            |
    // | Da Vittorio         |
    // | EUR 490 | 500g      |
    // | Status: APPROVED    |
    // | [Approve] [Reject]  |  <-- only if status == "pending_review"
    // +---------------------+
}
```

#### Alert Card Component

```javascript
function renderAlertCard(alert) {
    // Returns HTML string:
    // +-- ANOMALY ----------------------+
    // | ORD-0143: 3.2x volume spike    |
    // | Agent: "Likely seasonal..."     |
    // | [Approve] [Call First] [Reject] |
    // +---------------------------------+
}
```

#### Pipeline Visualization Component

```javascript
function renderPipeline(pipelineResult) {
    // Shows 4 agent boxes with status:
    // [Intake: DONE] -> [Invoice: RUNNING] -> [Compliance: WAITING] -> [Anomaly: WAITING]
    //
    // Updates progressively as agents complete
    // Each completed agent shows its output below
}
```

### 5.6 Real-Time Updates

```javascript
// Poll agent log every 3 seconds during demo
function startAgentPolling() {
    APP_STATE.refreshInterval = setInterval(async () => {
        const log = await fetch('/api/agents/log').then(r => r.json());
        renderAgentBar(log.entries);
    }, 3000);
}

// Agent activity bar at bottom of dashboard
function renderAgentBar(entries) {
    // Shows latest 3 agent actions as a ticker:
    // "11:42 OrderIntake parsed ORD-0148 | 11:41 Compliance checked ORD-0145 | ..."
}
```

---

## 6. HUMAN-AGENT INTERACTION FLOW

### 6.1 Decision Flow Diagram

```
                     ORDER ARRIVES
                          |
                          v
                 +------------------+
                 |  OrderIntakeAgent |
                 |  (Gemini parse)   |
                 +--------+---------+
                          |
                    requires_human?
                    /            \
                  NO              YES
                  |                |
                  v                v
           auto-approve    +---------------+
                  |        | HUMAN REVIEWS  |
                  |        | - Read reason  |
                  |        | - Check flags  |
                  |        | [Approve]      |
                  |        | [Reject]       |
                  |        | [Escalate]     |
                  |        +-------+-------+
                  |                |
                  +--------+------+
                           |
                           v
                 +------------------+
                 | InvoiceGenerator  |
                 | (deterministic)   |
                 +--------+---------+
                          |
                    requires_human?
                    /            \
                  NO              YES (discount > 10%)
                  |                |
                  v                v
             auto-issue     HUMAN APPROVES DISCOUNT
                  |                |
                  +--------+------+
                           |
                           v
                 +------------------+
                 | ComplianceChecker |
                 | (rule-based)      |
                 +--------+---------+
                          |
                    requires_human?
                    /            \
                  NO              YES (tariff change)
                  |                |
                  v                v
              docs ready    HUMAN DECIDES PRICING
                  |                |
                  +--------+------+
                           |
                           v
                 +------------------+
                 | AnomalyDetector   |
                 | (scoring)         |
                 +--------+---------+
                          |
                    requires_human?
                    /            \
                  NO              YES (score > 0.4)
                  |                |
                  v                v
              log + done    HUMAN INVESTIGATES
                                   |
                                   v
                          ORDER COMPLETE
```

### 6.2 What Makes This "Peer" Not "Supervisor"

The speaker emphasized: humans and AI are peers, not hierarchy.

**Wrong approach (supervisor):**
- Agent does ALL the work
- Human just clicks "approve" on everything
- Human is a rubber stamp

**Our approach (peer):**
- Agent handles ORDER CONFIRMATION (mechanical)
- Human handles PRICE NEGOTIATION (relationship)
- Agent handles INVOICE CALCULATION (arithmetic)
- Human handles DISCOUNT STRATEGY (judgment)
- Agent handles TARIFF LOOKUP (data retrieval)
- Human handles HEDGING DECISION (risk assessment)
- Agent handles ANOMALY SCORING (pattern matching)
- Human handles CLIENT CALL (empathy, trust)

Each does work the other cannot. Neither supervises the other. They operate on different dimensions of the same process.

The Procurement Agent is the strongest example:
- Agent handles SUPPLIER SCORING (data aggregation, reliability math)
- Human handles PRICE NEGOTIATION (decades-old trust relationships)
- Agent handles CERTIFICATION TRACKING (expiry dates, compliance rules)
- Human handles QUALITY GRADING (smell, texture, visual inspection)
- Agent handles DEMAND MATCHING (open orders vs available supply)
- Human handles SPECULATIVE BUYING (market intuition + cash flow judgment)

No amount of AI can replace a truffle hunter's trust in a buyer they have known for 15 years. No human can efficiently cross-reference 12 supplier certifications against 50 export rules daily. True peers.

---

## 7. ERROR HANDLING STRATEGY

### 7.1 Gemini API Failures

```
try:
    response = model.generate_content(prompt)
    result = parse_json(response.text)
except GeminiError:
    result = FALLBACK_TEMPLATES[agent_name]
    result["_fallback"] = True
    result["requires_human"] = True
    result["agent_reasoning"] = "AI service unavailable. Using template. Manual review required."
```

Every agent that uses Gemini (OrderIntake, PaymentTracker) has a hardcoded fallback that:
1. Returns a valid result structure
2. Sets `requires_human = true`
3. Explains that it fell back to a template

### 7.2 Data File Errors

```
try:
    with open(data_path) as f:
        data = json.load(f)
except FileNotFoundError:
    data = DEFAULT_DATA[file_name]
    log_warning(f"Data file {data_path} not found. Using defaults.")
```

### 7.3 Invalid JSON from Gemini

Reuse existing pattern from `orchestrator._parse_query()`:

```python
text = response.text.strip()
if "```json" in text:
    text = text.split("```json")[1].split("```")[0].strip()
elif "```" in text:
    text = text.split("```")[1].split("```")[0].strip()

try:
    return json.loads(text)
except json.JSONDecodeError:
    return fallback_result
```

---

## 8. DEMO CACHING STRATEGY

### 8.1 Pre-Cache Demo Responses

Before the live presentation, run the demo pipeline once and cache the results:

```python
# In server.py
DEMO_CACHE = {}

@app.route('/api/demo/cache', methods=['POST'])
def cache_demo():
    """Run pipeline and cache result for offline demo."""
    result = orchestrator.process_demo(DEMO_ORDER_TEXT)
    DEMO_CACHE['default'] = result
    save_to_file('data/demo_cache.json', result)
    return jsonify({"status": "cached"})

@app.route('/api/demo/run', methods=['POST'])
def run_demo():
    order_text = request.json.get('order_text', DEMO_ORDER_TEXT)
    try:
        result = orchestrator.process_demo(order_text)
    except Exception:
        # Fallback to cached result
        result = DEMO_CACHE.get('default') or load_file('data/demo_cache.json')
    return jsonify(result)
```

### 8.2 Offline Mode

If WiFi fails at the venue:
1. Server serves cached demo result from `data/demo_cache.json`
2. UI renders exactly the same pipeline visualization
3. Human actions work against local JSON files (no API needed)
4. Agent log shows pre-cached entries

---

## 9. FILE MAP — WHAT TO CREATE AND MODIFY

### New Files

```
agents/
  order_intake.py           # OrderIntakeAgent (Gemini + validation)
  invoice_generator.py      # InvoiceGeneratorAgent (deterministic)
  compliance_checker.py     # ComplianceCheckerAgent (rule-based)
  anomaly_detector.py       # AnomalyDetectorAgent (scoring)
  payment_tracker.py        # PaymentTrackerAgent (rules + Gemini)
  procurement.py            # ProcurementAgent (scanner+analyzer+recommender reuse)
  __init__.py               # Update exports

data/
  clients.json              # 8 B2B client profiles
  catalog.json              # 6 truffle products with tiered pricing
  suppliers.json            # 10-12 truffle suppliers (hunters, cooperatives)
  orders.json               # 12-15 orders in various states
  invoices.json             # 10 invoices (paid, overdue, issued)
  payments.json             # Payment transaction records
  agent_log.json            # Agent activity log (starts empty)
  demo_cache.json           # Pre-cached demo result (generated)

demo-ui/
  index.html                # Full rewrite: dashboard layout
  styles.css                # Rewrite: dashboard styles (keep base reset/fonts)
  app.js                    # Full rewrite: multi-view SPA logic
```

### Modified Files

```
orchestrator.py             # Rewrite: OrderToCashOrchestrator
server.py                   # Rewrite: new routes, multi-endpoint API
agents/__init__.py          # Update: export new agent classes
```

### Deleted Files

```
pricing_engine.py           # No longer needed
mock-suppliers.json         # Replaced by data/
truffle-suppliers-demo.json # Replaced by data/
foundation-agent.py         # Replaced by new orchestrator
foundation_agent_lib.py     # Replaced by new orchestrator
recommendation.json         # No longer generated
test_orchestrator.sh        # Will need new test script
```

---

## 10. BUILD ORDER

```
Phase 1: Data + Agents (parallel, 2 hours)
  |
  |-- Dev 1: OrderIntakeAgent + InvoiceGeneratorAgent + PaymentTrackerAgent
  |-- Dev 2: Synthetic data (5 JSON files) + ComplianceCheckerAgent + AnomalyDetectorAgent
  |-- Dev 3: 3 slides (can start immediately, no code dependency)
  |
  +-- Checkpoint: all 5 agents work standalone (python agents/order_intake.py)

Phase 2: Integration (sequential, 2 hours)
  |
  |-- Dev 1: New orchestrator (wire agents together) + demo pipeline
  |-- Dev 2: New server.py (API endpoints) + connect to orchestrator
  |
  +-- Checkpoint: POST /api/demo/run returns full pipeline result

Phase 3: UI + Polish (parallel, 1.5 hours)
  |
  |-- Dev 1: Demo Trigger view (View 5) — the live demo page
  |-- Dev 2: Dashboard views (Orders, Alerts, Agent Log)
  |-- Dev 3: Finalize slides + practice pitch
  |
  +-- Checkpoint: full demo runs end-to-end in browser

Phase 4: Rehearsal (30 min)
  |
  |-- Cache demo responses
  |-- Practice 10-minute presentation
  |-- Test offline fallback
  |
  +-- Ready to present
```
