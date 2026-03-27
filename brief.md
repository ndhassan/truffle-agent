# TartufAI — Project Brief

## What It Is
A multi-agent AI system that runs the **Order-to-Cash cycle** for an Italian luxury truffle SME (B2B: Michelin restaurants, hotels, distributors). Agents and humans work as **peers** — agents handle mechanical tasks, humans handle judgment.

## The Company
Italian truffle producer (like Urbani Tartufi), 20-80 employees. Excel-heavy, email-driven, high manual effort on routine commercial tasks. Exports to 50+ countries with complex compliance requirements.

## Architecture (6 Agents + Orchestrator)

| Agent | Role | AI/Rules |
|-------|------|----------|
| **OrderIntakeAgent** | Parses natural-language orders, validates stock + client | Gemini |
| **InvoiceGenerator** | Calculates pricing, IVA, export fees, discounts | Rules |
| **ComplianceChecker** | Verifies tariffs, certifications, export docs | Rules |
| **AnomalyDetector** | Scores orders for volume/value/frequency anomalies | Rules |
| **PaymentTracker** | Monitors overdue payments, drafts reminders | Gemini |
| **ProcurementAgent** | Matches suppliers to demand, scores reliability | Gemini |

**Pipeline flow:** Order in -> Parse -> Invoice -> Compliance -> Anomaly check -> Human decides (if flagged)

## Human-Centric Design (C3 — 30%)
- Every agent has a **human peer** — no full automation
- `requires_human: true/false` flag on every agent output — orchestrator pauses when human judgment is needed
- **4 roles transformed:** Commercial Manager, CFO, Production Supervisor, HR Manager
- **1 new role created:** AI Workflow Supervisor
- Strongest example: **ProcurementAgent** — agent scores suppliers, but humans negotiate price (trust), grade quality (sensory), and decide speculative buying (intuition)

## Live Demo (C2 — 50%)
- End-to-end pipeline with real Gemini 2.5 Flash calls
- Human decision checkpoints visible in UI
- Operations dashboard with 5 views: Orders, Invoices, Payments, Procurement, Demo
- Cached responses as offline fallback

## Process Depth (C1 — 20%)
- Real CFO active cycle (Order-to-Cash)
- Trade compliance angle: tariff volatility, organic certifications per market, currency exposure
- Specific to Italian agri-food SME — but architecture scales to wine, olive oil, cheese, fashion

## Tech Stack
Python 3 + Flask | Gemini 2.5 Flash | Vanilla HTML/CSS/JS | SQLite | Synthetic data

## Deliverables
3 slides + 1 live demo. 10 minutes total.
