# 🍄 UNCHAINED Hackathon — Truffle Sourcing Agent

**Event:** UNCHAINED AI Hackathon  
**Date:** March 21, 2026  
**Location:** Toolbox Coworking, Torino, Italy  
**Team:** Hassan + 2 teammates  

---

## 🎯 What We're Building

**Multi-agent AI system for truffle market sourcing and price intelligence**

### The Problem
The European truffle market (€3B annually) has zero price transparency:
- Buyers must contact 5-10 suppliers to find availability
- Prices vary wildly by region, season, quality
- No centralized platform for comparison
- Opaque grading standards
- Time-consuming manual sourcing process

### Our Solution
Autonomous AI agent system that:
1. Understands natural language purchase requests
2. Searches multiple suppliers in parallel
3. Analyzes pricing, quality, delivery speed
4. Recommends best options with reasoning
5. (Future) Contacts suppliers on buyer's behalf

### Example Query
```
"Find 1 kg white truffle available in Europe under €2300/kg within 48 hours"
```

**Agent response:**
```
🏆 RECOMMENDATION

Supplier: Tartufi Morra (Alba, Piedmont)
Price: €2,200/kg (€100 below budget)
Quality: 5.0/5 ⭐️⭐️⭐️⭐️⭐️
Delivery: 24 hours
Certification: DOP Alba
Stock: 3.2 kg available

Why: Highest quality (5.0/5), fastest delivery (24h), 
and €100 under budget. Alba white truffles are premium.

📌 Alternative: Urbani Tartufi (€1,950/kg, 48h delivery)
   Reason: If you can wait 2 days, save €250/kg
```

---

## 🏗️ Architecture

```
┌─────────────────────────────────────────────────┐
│           ORCHESTRATOR AGENT                     │
│  (Gemini 2.0 Flash)                             │
│  Parses query → Routes → Manages workflow       │
└───────────────┬─────────────────────────────────┘
                │
    ┌───────────┴───────────┐
    │                       │
    ▼                       ▼
┌─────────────┐     ┌─────────────┐
│   SCANNER   │     │  ANALYZER   │
│   AGENT     │────▶│   AGENT     │
│             │     │             │
│ Searches 3  │     │ Compares:   │
│ sources in  │     │ • Price     │
│ parallel:   │     │ • Quality   │
│ • Supplier  │     │ • Speed     │
│   database  │     │ • Seasonal  │
│ • Google    │     │ • Stock     │
│   Search    │     └──────┬──────┘
│ • Market    │            │
│   APIs      │            ▼
└─────────────┘     ┌──────────────┐
                    │ RECOMMENDER  │
                    │   AGENT      │
                    │              │
                    │ Top 3 picks  │
                    │ + reasoning  │
                    │ + alternative│
                    └──────────────┘
```

### Agent Responsibilities

| Agent | Job | Model |
|-------|-----|-------|
| **Orchestrator** | Parse query, route tasks, manage state | Gemini 2.0 Flash |
| **Scanner** | Parallel search across 3+ sources | Gemini 2.0 Flash |
| **Analyzer** | Multi-criteria scoring (price, quality, speed) | Gemini 2.0 Flash |
| **Recommender** | Personalized suggestions + reasoning | Gemini 2.0 Flash |

---

## 🚀 Quick Start

### Prerequisites
- Python 3.10 or higher
- Gemini API key (get free at https://ai.google.dev/)
- 2 GB free disk space

### Installation (5 minutes)

1. **Clone repository:**
```bash
git clone <REPO_URL>
cd unchained-team-repo
```

2. **Install dependencies:**
```bash
python3 -m venv venv
source venv/bin/activate  # On Windows: venv\Scripts\activate
pip install -r requirements.txt
```

3. **Set API key:**
```bash
export GOOGLE_API_KEY="your-gemini-api-key-here"
```

4. **Test the agent:**
```bash
python foundation-agent.py "Find 100g black truffle, Turin, under €150"
```

**See SETUP.md for detailed instructions.**

---

## 📚 Documentation

- **SETUP.md** — Complete setup guide for team members
- **BRIEF.md** — Full hackathon strategy, architecture, and timeline
- **truffle-market-research.md** — Domain knowledge (species, pricing, seasonality)
- **foundation-agent.py** — Single-agent prototype (working)
- **orchestrator.py** — Multi-agent system (work in progress)

---

## 🧪 Example Queries

```bash
# Basic query
python foundation-agent.py "Find black truffle, 100g, Turin"

# Premium request
python foundation-agent.py "Find highest quality white truffle, 50g, Milan, budget €400"

# Budget constraint
python foundation-agent.py "Cheapest black truffle, 200g, Barcelona"

# Urgent delivery
python foundation-agent.py "Black truffle, 150g, Rome, same day delivery"
```

---

## 📊 Current Status

| Component | Status | Notes |
|-----------|--------|-------|
| Foundation Agent | ✅ Working | Single agent with mock data |
| Supplier Database | ✅ Complete | 15 suppliers, 5 truffle types |
| Market Research | ✅ Complete | Pricing, seasonality, quality grading |
| Multi-Agent System | 🚧 In Progress | Scanner, Analyzer, Recommender |
| FastAPI Wrapper | 📋 Planned | REST API for frontend |
| Web UI | 📋 Planned | Streamlit or React |
| GCP Deployment | 📋 Planned | Cloud Run container |

---

## 🎯 Hackathon Scoring Strategy

### La Logica (Logic) — Agent Architecture
**How we win:**
- Hierarchical + parallel architecture (not just sequential)
- Conditional routing (Orchestrator adapts to data availability)
- Multi-criteria decision making (price, quality, speed, seasonality)
- Human-in-the-loop for outreach (safety + trust)

### L'Impatto (Impact) — Real Problem Solving
**How we win:**
- €3B market with zero existing solutions
- Domain expert on team (truffle sector connections)
- Scalable to other luxury markets (saffron, caviar, wagyu)
- Immediate business case (restaurants, distributors, chefs)

### L'Interfaccia (Interface) — Usability
**How we win:**
- Natural language queries (no forms, dropdowns, or technical jargon)
- Clear reasoning ("Why this supplier?" explained)
- Alternative suggestions (not just one answer)
- JSON output for API integration

---

## 💰 Cost Estimate

**Gemini 1.5 Flash pricing:**
- Input: $0.075 / 1M tokens
- Output: $0.30 / 1M tokens

**Per query cost:** ~$0.00008 (~600 tokens total)

**Demo day (50 queries):** <$0.01 ✅

**Monthly operation (10K queries):** ~$0.80 ✅

---

## 🏆 Competitive Edges

1. **Domain expertise** — Teammate with truffle sector connections
2. **Unique niche** — No one else does truffles at hackathons
3. **Luxury angle** — Memorable, premium positioning
4. **Scalable story** — Pattern applies to any opaque market
5. **Pre-built foundation** — Arrive with working prototype
6. **Real agent experience** — Team runs MetaClaw (OpenClaw multi-agent system)
7. **Google-native stack** — ADK + Gemini = speaks sponsor's language

---

## 📅 Timeline

### Pre-Hackathon (March 11-20)
- [x] Domain research (truffle market, pricing, seasonality)
- [x] Foundation agent (single agent with mock data)
- [x] Team repository setup
- [ ] Multi-agent system (Scanner, Analyzer, Recommender)
- [ ] FastAPI wrapper (optional)
- [ ] GCP deployment test (optional)

### Hackathon Day (March 21)
- 9:00-11:00: Check-in, listen for challenge constraints
- 11:00-14:00: Code enhancements (add features, polish)
- 14:00-15:30: UI integration, testing
- 15:30-16:30: Error handling, demo prep
- 16:30-17:00: Pitch rehearsal
- 17:00: Submit
- 18:00: Present

---

## 🛠️ Tech Stack

| Layer | Technology | Purpose |
|-------|-----------|---------|
| **AI Framework** | Google ADK | Multi-agent orchestration |
| **LLM** | Gemini 2.0 Flash | Fast, cheap, Google-native |
| **Language** | Python 3.11 | Google ADK is Python-first |
| **API** | FastAPI (optional) | REST endpoints for frontend |
| **UI** | Streamlit (optional) | Quick prototyping |
| **Deployment** | Cloud Run | Serverless, auto-scaling |
| **Database** | Firestore (optional) | State persistence |
| **Search** | Google Search API | Real-time supplier discovery |

---

## 🎤 Pitch (5 Minutes)

### 1. Hook (30 sec)
"How much does a kilogram of white truffle cost in Milan right now? You don't know. Chefs don't know. Even distributors don't know without calling 10 suppliers. That's a €3 billion market with zero transparency."

### 2. Solution (30 sec)
"We built an autonomous AI agent that solves this in 10 seconds. Natural language query in, best deal out."

### 3. Demo (90 sec)
```
Query: "Find 1 kg white truffle, Milan, budget €2,500"

[Live demo showing:]
→ Agent parsing query
→ Parallel supplier search
→ Price comparison table
→ Recommendation with reasoning
→ Alternative suggestions
```

### 4. Architecture (30 sec)
"Four specialized agents work together: Scanner searches in parallel, Analyzer compares 6 criteria, Recommender explains the best choice, and Orchestrator manages the workflow."

### 5. Business Case (30 sec)
"Restaurants waste hours sourcing. Our system does it in seconds. Subscription model: €199/month for buyers, commission model for suppliers. Today truffles, tomorrow saffron, caviar, wagyu — any opaque luxury market."

### 6. Close (30 sec)
"We have a domain expert on our team, a working prototype, and a $10B+ market opportunity. Thank you."

---

## 👥 Team Roles

| Name | Role | Responsibilities |
|------|------|-----------------|
| Hassan | Lead Developer | Architecture, agent logic, deployment |
| Teammate 1 | Domain Expert | Truffle market data, supplier contacts, pitch validation |
| Teammate 2 | TBD | UI, testing, presentation support |

---

## 📞 Contact

**Team Leader:** Hassan  
**Repository:** [REPO_URL]  
**Event Organizers:** unchained@jetop.com  
**Event Site:** unchained.jetop.com  

---

## ✅ Pre-Hackathon Checklist

- [ ] Everyone has cloned repo
- [ ] Everyone has tested foundation agent (5 queries each)
- [ ] Everyone has read BRIEF.md
- [ ] Everyone has Gemini API key
- [ ] Pitch drafted and rehearsed
- [ ] Backup demo video recorded (in case live demo fails)
- [ ] Roles assigned (who codes, who presents, who tests)
- [ ] Laptop charged, power adapter packed
- [ ] Sleep 7+ hours night before

---

**Let's win this. 🍄🏆**
