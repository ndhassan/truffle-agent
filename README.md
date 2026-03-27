# TartufAI — Multi-Agent Order-to-Cash System

A multi-agent AI system that automates the B2B order-to-cash cycle for an Italian luxury truffle company. Built at the **UNCHAINED hackathon** in Torino, March 2026.

Agents handle the mechanical work (parsing orders, generating invoices, checking export compliance, detecting anomalies, tracking payments, matching suppliers). Humans handle the judgment calls (negotiations, quality grading, strategic pricing).

---

## How It Works

An order comes in as natural language. Six specialized agents process it through a pipeline, and the system pauses whenever a human decision is needed.

```
"Da Vittorio needs 500g black truffle, delivery to Bergamo by March 25"

          |
          v
  +------------------+
  |  OrderIntakeAgent |  <-- Gemini parses natural language into structured data
  +------------------+
          |
          v
  +---------------------+
  | InvoiceGeneratorAgent|  <-- Calculates pricing, tax, shipping, discounts
  +---------------------+
          |
          v
  +----------------------+
  | ComplianceCheckerAgent|  <-- Verifies export rules, tariffs, certifications
  +----------------------+
          |
          v
  +--------------------+
  | AnomalyDetectorAgent|  <-- Scores order against client history for red flags
  +--------------------+

  Standalone agents (run independently):
  +-------------------+     +------------------+
  | PaymentTrackerAgent|    | ProcurementAgent  |
  | Overdue detection  |    | Supplier matching |
  | Gemini reminders   |    | Always human-approved |
  +-------------------+     +------------------+
```

Every agent returns `requires_human: true/false`. The orchestrator pauses the pipeline when human input is needed and resumes after the decision.

---

## The 6 Agents

| Agent | What it does | Uses Gemini? |
|-------|-------------|:---:|
| **OrderIntakeAgent** | Parses natural language orders into structured data. Matches clients and products from the catalog. Flags new clients or ambiguous requests for human review. | Yes |
| **InvoiceGeneratorAgent** | Calculates invoices with tier-based pricing, EU/international tax rules, cold-chain shipping, and volume discounts. Pure math, no AI needed. | No |
| **ComplianceCheckerAgent** | Checks export regulations, tariff rates (US 12%, UK 8%, JP 5%), required certifications (phytosanitary, FDA, organic), and flags recent tariff changes. | No |
| **AnomalyDetectorAgent** | Weighted scoring (volume 35%, value 30%, frequency 15%, new client 20%) against historical patterns. Flags volume spikes, unusual values, and new client orders. | No |
| **PaymentTrackerAgent** | Scans outstanding invoices, classifies overdue status, drafts reminder emails via Gemini, escalates VIP and critical cases. | Yes |
| **ProcurementAgent** | Matches demand to supplier inventory. Scores suppliers on reliability, price, proximity, certification, and recency. Always requires human approval — humans negotiate price and grade quality. | Yes |

### Why some agents use Gemini and others don't

Gemini is used only where natural language understanding or generation is needed (parsing freeform orders, writing payment reminders, explaining supplier recommendations). Invoice calculation, compliance rules, and anomaly scoring are deterministic — they use hardcoded rules and weighted formulas for reliability and speed.

---

## Human-in-the-Loop Design

This isn't "AI replaces humans." Each agent has specific escalation rules:

- **OrderIntake**: New client? Ambiguous product? -> Human reviews before proceeding
- **InvoiceGenerator**: Discount above threshold? -> Human approves
- **ComplianceChecker**: Recent tariff change? Missing certification? -> Human decides risk
- **AnomalyDetector**: Score above threshold? -> Human investigates
- **PaymentTracker**: VIP client overdue? -> Human handles relationship
- **Procurement**: Always -> Human negotiates price and grades quality

The Procurement agent is the clearest example: it scores and ranks suppliers, but buying truffles requires sensory judgment (smell, texture, freshness) and relationship-based negotiation that AI can't do.

---

## Tech Stack

| Layer | Technology |
|-------|-----------|
| Backend | Python 3, Flask, flask-cors |
| AI | Google Gemini 2.5 Flash |
| Frontend | Vanilla HTML/CSS/JS (dark theme operations dashboard) |
| Database | SQLite (via custom db.py layer) |
| Data | Synthetic JSON seed data for demo |
| Environment | venv, python-dotenv |

---

## Quick Start

### Prerequisites

- Python 3.10+
- A Gemini API key ([get one free](https://ai.google.dev/))

### Setup

```bash
git clone https://github.com/ndhassan/truffle-agent.git
cd truffle-agent

python3 -m venv venv
source venv/bin/activate   # Windows: venv\Scripts\activate

pip install -r requirements.txt
```

Create a `.env` file:
```
GOOGLE_API_KEY=your-gemini-api-key-here
```

### Run

```bash
python server.py
# Open http://localhost:8080
```

### Test an agent standalone

```bash
python orchestrator.py "Da Vittorio needs 500g black truffle, Bergamo, March 25"
```

---

## API Endpoints

```
GET  /                          Dashboard UI
GET  /api/orders                List all orders
POST /api/orders/process        Submit a new order (natural language)
POST /api/orders/<id>/approve   Human approves an order
POST /api/orders/<id>/reject    Human rejects an order
GET  /api/invoices              List invoices
GET  /api/payments              Payment status summary
GET  /api/alerts                Pending human decisions
POST /api/alerts/<id>/resolve   Resolve an alert
GET  /api/procurement           Supplier matches
POST /api/procurement/scan      Run a procurement scan
GET  /api/agents/log            Agent activity feed
POST /api/demo/run              Full pipeline (no pauses, for live demo)
```

---

## Project Structure

```
truffle-agent/
├── agents/
│   ├── order_intake.py          # NLP order parsing (Gemini)
│   ├── invoice_generator.py     # Pricing + tax calculation
│   ├── compliance_checker.py    # Export rules + tariffs
│   ├── anomaly_detector.py      # Weighted anomaly scoring
│   ├── payment_tracker.py       # Overdue detection + reminders (Gemini)
│   ├── procurement.py           # Supplier matching + scoring (Gemini)
│   └── utils.py                 # Shared helpers
├── data/                        # Synthetic JSON data (clients, catalog, orders, etc.)
├── demo-ui/                     # Dashboard frontend
│   ├── index.html
│   ├── styles.css
│   └── app.js
├── orchestrator.py              # Pipeline orchestration + human checkpoints
├── server.py                    # Flask API server
├── db.py                        # SQLite database layer
├── requirements.txt
└── 01-REQUIREMENTS/             # Design docs (SRS, architecture, UI spec, phases)
```

---

## Design Decisions

**Why Flask, not FastAPI?** Hackathon speed. Flask serves static files, JSON APIs, and the dashboard from a single file with zero configuration.

**Why SQLite, not just JSON files?** Started with JSON, migrated to SQLite mid-hackathon for concurrent access and query flexibility. The `db.py` layer abstracts this so agents don't care about storage.

**Why vanilla JS, not React?** The frontend is an operations dashboard, not an app. No build step, no node_modules, instant reload. Every minute counts at a hackathon.

**Why synthetic data?** Real truffle pricing is confidential. We generated realistic data (15 suppliers, 5 truffle species, seasonal pricing curves, client histories) to make the demo convincing.

---

## Built At

**UNCHAINED AI Hackathon** — Toolbox Coworking, Torino, Italy — March 21, 2026

Team of 3. Built in one day. Competing against 32 teams.

---

## License

MIT
