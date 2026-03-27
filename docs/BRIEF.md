# UNCHAINED — AI Hackathon

## Event

- **What:** AI Hackathon — "Beyond generative. Unchain the agentic era."
- **Where:** Toolbox Coworking, Torino, Italy
- **When:** March 21, 2026 — 9:00 to 19:30
- **Build time:** 6 hours (11:00-17:00)
- **Organizer:** JEToP (Torino student org) — unchained@jetop.com
- **Site:** unchained.jetop.com
- **Language:** Italian
- **Format:** Teams of 3, hybrid challenge (Business + Tech)
- **Prizes:** €5,000 total — 🥇 MacBook Air, 🥈 iPad, 🥉 AirPods 4

## Scoring Tracks

1. **La Logica (Logic):** Agent architecture — how smart is the system design
2. **L'Impatto (Impact):** Does it solve a real, concrete problem
3. **L'Interfaccia (Interface):** Can a non-technical person use it

## Sponsors & Judges

### BIP Group
- Italian consulting company, 1,100+ professionals, 300+ clients
- Specializes in Agentic AI — builds autonomous systems for enterprises
- Works "in synergy with Datwave" for agentic intelligence
- They know the real stuff — no chatbot wrappers will impress them

### Datwave
- Google Cloud Partner of the Year for Italy (twice)
- Builds AI agents on GCP (Vertex AI, Conversational AI)
- 4 Google Cloud Specializations: App Dev, Data Analytics, ML, Marketing Analytics
- Products: RecruitAI, CopywrAIter, BI Journal, RelAI
- Will likely provide GCP credits and Gemini API keys

### JEToP
- Torino student org, cares about presentation + impact
- Top 100 Junior Enterprise worldwide

## Team

- **Hassan** — Architecture + agent logic (uses Claude Code for Python)
- **Teammate 1 (Lebanese)** — Has truffle sector connections = domain access + real data
- **Teammate 2 (Italian)** — TBD role

## Our Project: Truffle Market & Sourcing Agent

### The Problem
The truffle market is extremely opaque: prices vary by location, quality, season, and supply. Buyers (restaurants, chefs, distributors) must contact multiple suppliers just to understand availability and pricing. No price transparency, no centralized sourcing.

### The Solution
An autonomous multi-agent AI system that:
1. Understands buyer's natural language query
2. Searches multiple sources in parallel
3. Analyzes pricing, seasonality, quality
4. Recommends top options with reasoning
5. Contacts suppliers on buyer's behalf (Level 2 autonomy)

### Demo Query
"Find 1 kg of white truffle available in Europe under €2300/kg within the next 48 hours."

### Scalable Pitch
"Today truffles, tomorrow any opaque luxury market — saffron, caviar, wagyu. A €3B market with zero price transparency."

## Architecture — Hybrid Hierarchical + Parallel

```
ORCHESTRATOR (Gemini 2.0 Flash)
│  Parses query → decides flow dynamically → manages state
│  Skips steps if no data (not rigid pipeline)
│
├── SCANNER (ParallelAgent)
│   ├── Web Search sub-agent (Google Search tool)
│   ├── Supplier DB sub-agent (mock supplier database)
│   └── Market API sub-agent (mock market data API)
│
├── IF results found → ANALYZER
│   • Compares prices across suppliers
│   • Checks seasonality (white truffle: Oct-Jan, black: Jun-Sep)
│   • Scores options (price + quality + delivery speed + rating)
│   • Trend calculation
│
├── RECOMMENDER
│   • Picks top 3 options
│   • Formats with reasoning (why this supplier)
│   • Includes: supplier name, price/kg, delivery time, rating, location
│
└── IF user confirms → OUTREACH
    • Drafts professional inquiry email
    • Shows draft to user
    • "Sends" on confirmation (mock for demo, Gmail API for real)
    • Logs contact in history
```

### Why This Architecture
- **Hierarchical delegation** is best for supply chain sourcing (Google Cloud architecture docs)
- **ParallelAgent** in Scanner searches 3 sources simultaneously (faster, more impressive)
- **Conditional routing** — Orchestrator skips steps if no data (not rigid sequential)
- **Human-in-the-loop** — Outreach only fires on user confirmation
- Research-backed: beats pure sequential, swarm, and ReAct for this use case

### ADK Patterns Used
- `ParallelAgent` — Scanner's internal parallel search
- `AgentTool` — Orchestrator delegates to sub-agents
- Conditional routing — Orchestrator LLM decides what to call based on results
- `SequentialAgent` — can be used for Analyzer → Recommender flow

## UI — 2 Screens

### Screen 1: Agent Chat (primary)
- Text input for natural language queries
- Shows agent reasoning live ("Searching suppliers... Found 4... Analyzing prices...")
- Ranked results with supplier details
- Action confirmation ("Want me to contact them?" → Yes → "✅ Inquiry sent")

### Screen 2: Market Intelligence Dashboard
- Price trends (white truffle avg this week vs last month)
- Top rated suppliers (from past agent interactions)
- Availability map (where truffles are available now)
- Saved searches / past results

## Tech Stack

### Must Know (core)
| Tool | What | Why |
|------|------|-----|
| Google ADK | Python multi-agent framework | Agent architecture (Agent, Runner, Session, Tool) |
| Gemini 2.0 Flash | LLM backbone | Fast, cheap, Google native |

### Know Basics (deployment)
| Tool | What | Why |
|------|------|-----|
| Vertex AI | Model hosting + Agent Engine | Production deployment |
| Cloud Run | Serverless containers | Deploy agent as live URL |

### Nice to Have (bonus points)
| Tool | What | Why |
|------|------|-----|
| Firebase Studio | Quick scaffolding | Zero-setup dev environment |
| BigQuery | Data warehouse | Price trend analysis at scale |
| Firestore | NoSQL database | State persistence between calls |

### Key Facts
- ADK supports MCP tools natively (our OpenClaw/MetaClaw experience transfers)
- ADK supports Anthropic models via Vertex AI Model Garden
- Claude Code writes the Python — we learn architecture and concepts, not syntax
- `pip install google-adk && adk create my-agent && adk web` to start

## ADK Concepts to Learn

1. **Agent** — the autonomous unit with instructions, model, and tools
2. **Runner** — executes agents, manages lifecycle
3. **Session** — conversation state, memory within interaction
4. **Tool** — functions the agent can call (search, DB query, API call, etc.)

### ADK Agent Types
- `Agent` — single LLM-powered agent with tools
- `SequentialAgent` — runs agents in order, output feeds next
- `ParallelAgent` — runs agents simultaneously
- `LoopAgent` — repeats until condition met
- `AgentTool` — wraps an agent as a tool for another agent

## 10-Day Pre-Build Plan

### Phase 1 — Learn by Doing (Days 1-2: Mar 11-12)
- Day 1: GCP trial, install ADK, core concepts, build first single agent with tool
- Day 2: Multi-agent patterns (Sequential, Parallel, AgentTool), Cloud Run deploy

### Phase 2 — Build Truffle Agent (Days 3-7: Mar 13-17)
- Day 3: Design architecture, build Orchestrator
- Day 4: Build Scanner (parallel search, mock supplier data)
- Day 5: Build Analyzer (price comparison, seasonality)
- Day 6: Build Recommender + Outreach, wire full pipeline
- Day 7: Build UI (Streamlit), deploy to Cloud Run

### Phase 3 — Polish + Pitch (Days 8-9: Mar 18-19)
- Day 8: Stress test, error handling, clean repo
- Day 9: Draft pitch, share with team, rehearse

### Phase 4 — Rest (Day 10: Mar 20)
- Final deploy check, pack, sleep early

## Hackathon Day Strategy (March 21)

### Timeline
- 9:00 — Check-in
- 9:30 — Opening ceremony (listen for challenge specifics)
- 11:00 — Start: clone repo, adapt to any challenge constraints
- 11:00-14:00 — Enhance agent (add real APIs if available, improve tools)
- 14:00-15:30 — Polish UI, connect everything
- 15:30-16:30 — Test, fix, harden demo
- 16:30-17:00 — Prepare pitch
- 17:00 — Submit
- 18:00 — Present

### Pitch Structure (3 min + 2 min demo)
1. **Problem** (30 sec) — The truffle market is opaque. €3B market, zero price transparency.
2. **Solution** (30 sec) — Autonomous sourcing agent. One question in, best deal out.
3. **Architecture** (30 sec) — 5 agents, parallel search, conditional flow, human-in-the-loop
4. **Live Demo** (90 sec) — Run the query, show reasoning, show results, confirm outreach
5. **Scale** (30 sec) — Truffles today → saffron, caviar, wagyu tomorrow

### What NOT to do
- Don't build a ChatGPT wrapper with nice UI
- Don't try 10 features — one flow, bulletproof
- Don't ignore presentation (50% of the win)
- Don't use tools you haven't practiced
- Don't crash mid-demo (graceful error handling)

## Competitive Edges
1. **Domain access** — teammate knows truffle sector (real data + credibility)
2. **Niche** — unique (no one else does truffles at a hackathon)
3. **Luxury angle** — memorable for judges
4. **Scalable story** — opaque luxury markets are a pattern
5. **Pre-built project** — arrive with working agent, spend 6h improving
6. **Agent experience** — MetaClaw is a multi-agent system we use daily
7. **MCP knowledge** — ADK supports MCP natively, we know MCP
8. **Google-native stack** — speaks Datwave's language

## Data Needed (from teammate)
- Real truffle prices (white vs black, by region, by season)
- Supplier names and typical pricing
- Seasonality calendar (when which truffle is available)
- Common buyer pain points (what frustrates chefs/distributors)
- Market size data for the pitch
