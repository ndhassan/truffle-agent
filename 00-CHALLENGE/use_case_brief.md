# USE CASE BRIEF — Multi-Agent System for Italian Luxury Truffle SME
## Challenge: Human-Centred AI | Archetype: Italian Luxury Food (Agri-Food SME)

---

## WHAT WE ARE BUILDING

A multi-agent AI system deployed across the full value chain of an Italian truffle company
(champion: Urbani Tartufi or equivalent mid-size producer, 20-80 people).

The system is NOT a full automation play. It is a peer model: agents handle high-volume,
rule-based tasks autonomously. Humans handle judgment, relationships and exceptions.

---

## THE COMPANY

- Italian SME, luxury food sector (B2B focus: Michelin restaurants, hotels, distributors)
- Departments: production, quality, logistics, sales/admin, client relations, HR
- Current state: Excel-heavy, email-driven, low digital maturity — high human effort on routine tasks
- Pain points: perishable product, seasonal yield, complex export compliance, relationship-driven sales

---

## AGENT MAP (what runs autonomously vs what stays human)

PRODUCTION AGENT
  - Inputs: soil sensors, weather API, historical yield data
  - Does: generates harvest plan, flags anomalies, logs batch data
  - Human: truffle hunter validates plan, makes final call on harvest timing

QUALITY & TRACEABILITY AGENT
  - Does: auto-generates lot certificates, organic compliance docs, PDO labels
  - Human: grader approves quality tier, signs off on export batches

INVENTORY & COLD CHAIN AGENT
  - Does: monitors stock levels, tracks temperature sensors, triggers reorder
  - Human: decides priority allocation when stock is scarce (strategic accounts)

ORDER-TO-CASH AGENT (core demo process)
  - Does: processes incoming orders, drafts invoices, sends payment reminders
  - Does: matches payments, generates CFO dashboard in real time
  - Human: approves credit exceptions, sets strategic discounts, interprets reports

TRADE COMPLIANCE AGENT  <-- new angle
  - Does: monitors tariff changes (US, UK, EU, Asia), flags currency exposure
  - Does: auto-prepares customs docs, phytosanitary certificates, EUR1 forms
  - Does: alerts on organic certification expiry dates per destination country
  - Human: signs export declarations, decides whether to hedge currency risk
  - Why it matters: tariff volatility (2024-2026) makes this urgent and real

CRM & CLIENT AGENT
  - Does: tracks order patterns, flags at-risk accounts, drafts routine comms
  - Human: calls the chef, handles complaints, builds the seasonal relationship

HR & UPSKILLING AGENT
  - Does: tracks skill gaps, assigns training modules, manages onboarding admin
  - Human: coaches people, manages resistance, drives culture change

GOVERNANCE / META-AGENT
  - Does: monitors all agents, logs decisions, flags anomalies for human review
  - Human: AI owner role (new position) reviews weekly governance report

---

## HUMAN ROLES — BEFORE AND AFTER

COMMERCIAL MANAGER
  Before: writes order confirmations, chases payments, enters data into CRM
  After:  manages strategic client relationships, interprets AI insights, negotiates

CFO / ADMIN
  Before: manually produces reports, reconciles payments, handles export paperwork
  After:  focuses on forecasting, currency strategy, trade compliance decisions

PRODUCTION SUPERVISOR
  Before: logs harvest data by hand, coordinates procurement via phone
  After:  validates agent harvest plans, focuses on quality and innovation

HR MANAGER
  Before: onboarding admin, training coordination, manual skill tracking
  After:  people development, change management, AI adoption coaching

NEW ROLE — AI WORKFLOW SUPERVISOR
  Monitors agent performance, manages exceptions, evolves agent autonomy levels

---

## THE TRADE / EXPORT ANGLE (why it strengthens the case)

- Truffle is exported to 50+ countries — high compliance complexity
- Tariff changes (US Section 232, UK post-Brexit rules) create daily operational risk
- Organic certification requirements differ by market (EU, US-NOP, JAS Japan)
- Currency exposure (EUR/USD/GBP/JPY) affects margin on every export order
- All of this is rule-based, data-driven, time-sensitive = perfect agent territory
- The human retains: hedging decisions, relationship with customs broker, brand positioning

---

## WHY THIS IS HUMAN-CENTRED (the challenge criterion)

The system does not eliminate jobs. It eliminates the mechanical layer of each job.
Every agent has a defined human counterpart. Every autonomous action has a human
escalation path. The visual map shows agent and human as peers at every process step.
Upskilling is built into the design, not added as an afterthought.

---

## SCALABILITY ARGUMENT (for the jury)

Every pattern in this model applies directly to:
  wine / olive oil / cheese / fashion ateliers / any Italian export SME
The truffle is the hook. The architecture is universal.

---
PROCUREMENT AGENT (addendum — critical in this sector)

  Context: truffle procurement is NOT standard purchasing. Suppliers are fragmented:
  individual hunters, small family cooperatives, seasonal intermediaries.
  There is no catalogue, no fixed pricing, no guaranteed availability.
  Quality and quantity vary daily depending on weather, terrain, season.

  Agent does:
  - Aggregates supplier micro-data (past yield, reliability score, zone, season)
  - Monitors weather + soil forecasts to anticipate supply availability
  - Sends automated availability requests to supplier network each morning
  - Flags price anomalies vs historical benchmarks
  - Tracks organic / PDO certification status per supplier
  - Matches incoming supply offers against open client orders in real time

  Human does:
  - Negotiates price with key trusted hunters (relationship-based, non-negotiable)
  - Makes final call on quality acceptance (sensory judgment — smell, texture, grade)
  - Decides whether to buy speculative stock ahead of demand peaks
  - Manages the human trust layer with the supplier network

  Why this is complex:
  - No two batches are alike — grading requires human sensory expertise
  - Supplier relationships are personal and decades-old — agents cannot replace them
  - Speculative buying requires market intuition + cash flow judgment
  - Certification compliance per supplier must be checked before every shipment

  This is one of the strongest human-in-the-loop moments in the entire system.