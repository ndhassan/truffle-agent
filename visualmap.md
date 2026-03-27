# TartufAI — Agent Architecture Visual Map

## System Layout

```
+========================================================================+
|                    TartufAI — Order-to-Cash System                      |
|                    B2B Luxury Truffle Producer                          |
+========================================================================+

+------------------------------------------------------------------------+
| ORCHESTRATOR: OrderToCash                                              |
| Pipeline controller | Human checkpoint | Decision executor | Cascade   |
|                                                        [Gemini 2.5 Flash]
+------------------------------------------------------------------------+
       |         |            |            |            |
       v         v            v            v            v

 +---------+ +----------+ +----------+ +---------+ +-----------+
 |  Order  | | Invoice  | |Compliance| | Anomaly | |Procurement|
 |  Intake | |Generator | | Checker  | |Detector | |  Agent    |
 |  [AI]   | |  [DET]   | |  [DET]   | |  [DET]  | |   [AI]    |
 |         | |          | |          | |         | |           |
 | Parse   | | Pricing  | | Tariffs  | | Volume  | | Supplier  |
 | order   | | Tax/IVA  | | FX risk  | | Value   | | matching  |
 | Client  | | Shipping | | Certs    | | Scoring | | Demand    |
 | Stock   | | Discount | | Incoterms| | Client  | | Ranking   |
 +---------+ +----------+ +----------+ | health  | +-----------+
     |            |            |        +---------+      |
     +---> 5-STEP PIPELINE FLOW -----> requires_human? --+
                                            |
                                            v
                                 +------------------+
                                 |   HUMAN PEER     |
                                 | Price negotiation |
                                 | Quality grading   |
                                 | Hedging decisions |
                                 | Production logging|
                                 +------------------+

 +-----------------+                     +------------------+
 |PaymentTracker   |                     | Chat Assistant   |
 |[AI] Background  |                     | [AI] Interactive |
 |                 |                     |                  |
 | Overdue detect  |                     | Business queries |
 | Reminder draft  |                     | Revenue insights |
 | Cash flow       |                     | Stock status     |
 | Tier-aware      |                     | Client analysis  |
 +-----------------+                     +------------------+

+------------------------------------------------------------------------+
| DASHBOARD: B2B Producer Business Overview                              |
|                                                                        |
| KPIs: Orders | Revenue | Clients | Alerts                             |
| Production: Today's intake + stock levels + editable prices            |
| Order Pipeline: Kanban (New → Processing → Review → Completed)         |
| Invoices: Payment status, days overdue, outstanding totals             |
| Alerts: Agent-generated, clickable order IDs, action buttons           |
| Agent Log: Filterable by agent type, full audit trail                  |
| Procurement: Supplier matching linked to order demand                  |
| Chat: Natural language business insights via Gemini                    |
+------------------------------------------------------------------------+

+------------------------------------------------------------------------+
| DATA LAYER: SQLite (tartufai.db)                                       |
|                                                                        |
| clients | products | orders | invoices | payments | suppliers          |
| 9 B2B   | 6 items  | 15+    | 10+      | txns     | 10                |
| profiles| + stock  | orders | invoices |          | hunters            |
|         | + prices |        |          |          |                    |
| + alerts table | + agent_log table (full audit trail)                  |
+------------------------------------------------------------------------+
```

## Component Summary

| # | Component          | Type         | AI?  | Role                              |
|---|--------------------|-------------|------|-----------------------------------|
| 1 | OrderIntakeAgent   | Pipeline     | Yes  | Step 1: Parse order, validate     |
| 2 | InvoiceGenerator   | Pipeline     | No   | Step 2: Calculate invoice         |
| 3 | ComplianceChecker  | Pipeline     | No   | Step 3: Tariffs, FX, certs        |
| 4 | AnomalyDetector    | Pipeline     | No   | Step 4: Score anomalies           |
| 5 | ProcurementAgent   | Pipeline     | Yes  | Step 5: Match suppliers           |
| 6 | PaymentTracker     | Background   | Yes  | Monitor overdue invoices          |
| 7 | ChatAssistant      | Interactive  | Yes  | Business insights via chat        |
| 8 | Orchestrator       | Controller   | —    | Pipeline + cascade + decisions    |

## Two Flows

### Order Flow (Pipeline)
```
Order text → Intake (AI parse) → Invoice (calc) → Compliance (rules + FX)
→ Anomaly (scoring) → Procurement (supplier match) → Human decides
→ approve_and_cascade() → stock decremented → invoice issued → done
```

### Chat Flow (Business Assistant)
```
Owner asks question → Gemini reads full business context (stock, revenue,
clients, orders, invoices, alerts) → returns specific answer with data
```

**Examples:**
- "What's our stock?" → lists all products with quantities
- "How much revenue?" → EUR 17,321.89 invoiced, EUR 5,366.53 collected
- "Which clients owe us?" → Hotel Le Sirenuse EUR 1,819, Gucci EUR 2,404
- "Show me recent orders" → last 5 orders with status and amounts

## Orchestrator Decision Actions

| Decision | Trigger | System Action |
|----------|---------|---------------|
| approve | Order/Anomaly alert | Cascade: stock → invoice → compliance |
| reject | Order/Anomaly alert | Cancel order, clear alerts |
| call_first | Order/Anomaly alert | Hold order, log call |
| adjust_pricing | Compliance alert | +15% prices for tariff/FX |
| absorb_risk | Compliance alert | Accept margin hit, log |
| hedge | Compliance alert | FX forward contract, log |
| hold_shipment | Compliance alert | Order on hold |
| adjust_discount | Invoice alert | Apply extra 5% discount |
| contact_client | Payment alert | Schedule follow-up |
| escalate | Payment alert | Escalate to management |
| write_off | Payment alert | Bad debt write-off |

## Dashboard Views (8 total)

| View | Content |
|------|---------|
| Dashboard | KPIs, production intake, product catalog, recent activity |
| Live Demo | 5-step pipeline visualization + cascade |
| Alerts | Pending decisions with action buttons |
| Orders | Kanban board with delivery urgency |
| Agent Log | Filterable by agent type |
| Invoices | Payment status, days overdue, totals |
| Procurement | Supplier matching linked to orders |
| Assistant | Chat interface for business insights |

## Key

- **[AI]** = Uses Gemini 2.5 Flash
- **[DET]** = Deterministic (rules, math, scoring)
- **Pipeline** = Runs per order (Steps 1-5)
- **Background** = Runs independently
- **Interactive** = User-initiated via chat
- **B2B model** = We produce, clients order from our stock
