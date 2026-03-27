# TartufAI — Multi-Agent Order-to-Cash System

**For Claude Code / VS Code Assistant**
**Last Updated:** March 21, 2026
**Hackathon:** UNCHAINED, Torino — March 21, 2026

---

## PROJECT OVERVIEW

Multi-agent AI system that runs the B2B order-to-cash cycle for an Italian luxury truffle SME. Built for the UNCHAINED hackathon. Team of 3. Competing against 32 teams.

**The idea:** Agents and humans work as peers. Agents handle mechanical tasks (parsing orders, generating invoices, checking compliance, tracking payments). Humans handle judgment tasks (negotiations, relationships, quality decisions, strategic pricing).

**Use case:** Italian truffle producer (like Urbani Tartufi), 20-80 employees, B2B sales to Michelin restaurants, hotels, and distributors. The commercial team currently spends 60% of their time on robotic tasks.

**Demo process:** Order-to-Cash (CFO active cycle)
- Order arrives -> OrderIntakeAgent parses it -> InvoiceGeneratorAgent drafts invoice -> ComplianceCheckerAgent verifies export rules -> AnomalyDetectorAgent flags unusual patterns -> Human decides on flagged items

---

## CURRENT STATUS

**Phase:** Pre-build. All requirements and design documents complete. Old sourcing prototype exists (partially reusable). Implementation has not started.

**What exists (old prototype — to be adapted):**
- `orchestrator.py` — Sequential agent pipeline (reuse structure, rewrite domain logic)
- `agents/scanner.py` — Data loading + filtering pattern (reuse pattern)
- `agents/analyzer.py` — Weighted scoring pattern (reuse for AnomalyDetector)
- `agents/recommender.py` — Gemini explanation generation (reuse pattern)
- `server.py` — Flask + CORS + static serving (reuse skeleton)
- `demo-ui/` — HTML/CSS/JS (full rewrite needed — new dashboard UI)

**What must be built:**
- 6 new agents (OrderIntake, InvoiceGenerator, PaymentTracker, ComplianceChecker, AnomalyDetector, Procurement)
- Synthetic data files (clients, catalog, orders, invoices, payments)
- New orchestrator with human checkpoint logic
- New server with multiple API endpoints
- New dashboard UI (multi-view operations dashboard)

**Files to delete when build starts:**
- `pricing_engine.py`, `mock-suppliers.json`, `truffle-suppliers-demo.json`
- `foundation-agent.py`, `foundation_agent_lib.py`, `recommendation.json`, `test_orchestrator.sh`

---

## TECHNOLOGY STACK

- **Backend:** Python 3, Flask, flask-cors
- **AI:** Google Gemini 2.5-flash (`google-generativeai`)
- **Frontend:** Vanilla HTML/CSS/JS (no frameworks)
- **Data:** JSON files (synthetic, in `data/` directory)
- **Environment:** venv, python-dotenv
- **API Key:** `GOOGLE_API_KEY` environment variable (never hardcode)

---

## FILE STRUCTURE

```
unchained_test2/
├── 00-CHALLENGE/                    # Hackathon challenge docs
│   ├── challenge-brief.md           # Official rules + judging criteria
│   ├── speaker-transcript.md        # Speaker's exact words
│   ├── team-brief.md               # Team strategy + research
│   └── use_case_brief.md           # Lorenzo's use case definition
│
├── 01-REQUIREMENTS/                 # Full requirements + design
│   ├── 01-srs.md                   # SRS: agents, data model, API, UI spec
│   ├── 02-design.md                # System design: architecture, pseudocode, schemas
│   ├── 03-ui.md                    # UI spec: all views, components, CSS
│   ├── 04-phases.md                # Build phases: who does what, when
│   └── 05-tracker.md              # Progress tracker with checkboxes
│
├── agents/                          # Agent implementations
│   ├── __init__.py
│   ├── scanner.py                  # OLD — pattern reusable for new agents
│   ├── analyzer.py                 # OLD — scoring pattern reusable
│   └── recommender.py             # OLD — Gemini explanation pattern reusable
│
├── demo-ui/                         # Frontend (to be rewritten)
│   ├── index.html
│   ├── script.js
│   ├── styles.css
│   └── Dockerfile
│
├── docs/                            # Archived reference docs (not active)
│
├── orchestrator.py                  # OLD — structure reusable, domain logic changes
├── server.py                        # OLD — skeleton reusable, endpoints change
├── requirements.txt
├── CLAUDE.md                        # This file
└── README.md
```

---

## REQUIREMENTS DOCUMENTS

All implementation details are in `01-REQUIREMENTS/`. Read these before coding:

| File | Contents |
|------|----------|
| `01-srs.md` | Agent specs (inputs, outputs, JSON schemas, escalation rules), data model, API endpoints, UI architecture, demo script |
| `02-design.md` | System architecture diagram, orchestrator pseudocode, agent design patterns, data schemas with examples, server route design, error handling, caching strategy, file map |
| `03-ui.md` | Dark theme color system, CSS for every component, 5 view layouts with HTML, agent bar footer |
| `04-phases.md` | 4-phase build plan, parallel task assignments for 3 devs, dependency graph, critical path, timeline |
| `05-tracker.md` | 47 checkboxes across all phases, issue log, cut list |

---

## HOW TO RUN

```bash
cd ~/vs-code-projects/unchained_test2
source venv/bin/activate
export GOOGLE_API_KEY="your-key-here"
python3 server.py
# Open http://localhost:8080
```

---

## AGENTS (6 total, to be built)

| Agent | Type | Gemini? | Adapts from |
|-------|------|---------|-------------|
| **OrderIntakeAgent** | Parse natural language orders | Yes | `orchestrator._parse_query()` |
| **InvoiceGeneratorAgent** | Calculate invoice from order | No | `agents/scanner.py` pattern |
| **ComplianceCheckerAgent** | Check export rules + tariffs | No | `agents/analyzer.py` pattern |
| **AnomalyDetectorAgent** | Score orders for anomalies | No | `agents/analyzer.py` pattern |
| **PaymentTrackerAgent** | Monitor payments, draft reminders | Yes | New (simple rules + Gemini) |
| **ProcurementAgent** | Match suppliers to demand, score, flag | Yes | `scanner.py` + `analyzer.py` + `recommender.py` (most direct reuse) |

Each agent returns `requires_human: true/false`. The orchestrator pauses when human input is needed.

**ProcurementAgent is the strongest human-in-the-loop example:** agent scores and matches suppliers, but humans negotiate price (trust relationships), grade quality (sensory judgment), and decide on speculative buying (market intuition). This is the agent to highlight for C3 scoring.

---

## API ENDPOINTS (to be built)

```
GET  /                          -> Dashboard
GET  /api/orders                -> List orders
POST /api/orders/process        -> Process new order (runs OrderIntakeAgent)
POST /api/orders/<id>/approve   -> Human approves order
POST /api/orders/<id>/reject    -> Human rejects order
GET  /api/invoices              -> List invoices
GET  /api/payments              -> Payment summary
GET  /api/alerts                -> Pending human decisions
POST /api/alerts/<id>/resolve   -> Resolve alert
GET  /api/procurement           -> Supplier matches + alerts
POST /api/procurement/scan      -> Run procurement scan
GET  /api/agents/log            -> Agent activity feed
POST /api/demo/run              -> Full pipeline (no pauses, for live demo)
```

---

## JUDGING CRITERIA

| Criterion | Weight | Target |
|-----------|--------|--------|
| **C2 — Live Demo Quality** | **50%** | End-to-end pipeline, real Gemini calls, human decision points |
| **C3 — Human-Centric Innovation** | **30%** | Every agent has human peer, 4 role transformations, 1 new role |
| **C1 — Process Complexity** | **20%** | Real CFO process, trade compliance angle, specific company |

**Deliverables:** 3 slides + 1 live demo. 10 minutes total.

---

## CRITICAL RULES

1. **Never hardcode the API key** — always use `os.getenv("GOOGLE_API_KEY")`
2. **Every Gemini call needs a fallback** — if API fails, return template + `requires_human=true`
3. **JSON parsing from Gemini** — always strip markdown fences (`\`\`\`json ... \`\`\``)
4. **Test agents standalone first** — each agent must work independently before integration
5. **Build Demo View (View 5) first** — this is what judges see live
6. **Cache demo responses** — save to `data/demo_cache.json` for offline fallback
7. **Activate venv before running** — `source venv/bin/activate`
8. **Do not break working code** — test after every change

---

## BUILD ORDER (critical path)

```
Phase 0: Setup (delete old files, create data/ dir, stubs)
Phase 1: Data files + 6 agents (parallel, 2h)
Phase 2: Orchestrator + server (sequential, 1.5h)
Phase 3: UI — Demo View first, then dashboard (parallel, 1.5h)
Phase 4: Cache + rehearsal (30min)
```

See `01-REQUIREMENTS/04-phases.md` for full details.
