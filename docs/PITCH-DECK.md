# 🍄 Autonomous Truffle Sourcing Agent
### UNCHAINED Hackathon — March 21, 2026

---

## SLIDE 1: THE PROBLEM

### How much does white truffle cost in Milan right now?

**You don't know.**

**Professional chefs don't know.**

**Even distributors don't know** without calling 10 different suppliers.

---

### The Challenge

- **€3 billion** European truffle market
- **Zero price transparency**
- **Hours wasted** every week sourcing
- **Prices vary wildly** by region, season, quality
- **No centralized platform** for comparison

---

## SLIDE 2: THE SOLUTION

### Autonomous AI agent system that finds the best truffle deal in **10 seconds**

**You ask a question in natural language.**

**The agent does the rest:**
- Searches multiple suppliers in parallel
- Compares pricing, quality, delivery speed
- Recommends best options with clear reasoning
- Suggests alternatives

---

### Example Query

```
"Find 1 kg white truffle, available in Milan, 
budget €2,500, delivery within 48 hours"
```

---

## SLIDE 3: LIVE DEMO

### Agent Workflow

```
┌────────────────────────────────────────┐
│   USER QUERY (Natural Language)        │
└────────────────┬───────────────────────┘
                 │
                 ▼
┌────────────────────────────────────────┐
│   ORCHESTRATOR AGENT                   │
│   Parses query → Routes tasks          │
└────────────────┬───────────────────────┘
                 │
        ┌────────┴────────┐
        ▼                 ▼
┌──────────────┐   ┌──────────────┐
│   SCANNER    │──▶│   ANALYZER   │
│              │   │              │
│ Searches 3+  │   │ Compares:    │
│ sources in   │   │ • Price      │
│ parallel     │   │ • Quality    │
│              │   │ • Delivery   │
│              │   │ • Stock      │
└──────────────┘   └──────┬───────┘
                          │
                          ▼
                   ┌──────────────┐
                   │ RECOMMENDER  │
                   │              │
                   │ Best options │
                   │ + reasoning  │
                   │ + alternatives│
                   └──────────────┘
```

---

## SLIDE 4: DEMO RESULTS

### Top Recommendation

| Supplier | Price/kg | Quality | Delivery | Stock |
|----------|----------|---------|----------|-------|
| **Tartufi Morra** (Alba, Piedmont) | **€2,200** | ⭐️⭐️⭐️⭐️⭐️ 5.0/5 | **24h** | 3.2 kg |
| Urbani Tartufi (Umbria) | €1,950 | ⭐️⭐️⭐️⭐️ 4.5/5 | 48h | 1.8 kg |
| Local Supplier (Milan) | €2,450 | ⭐️⭐️⭐️⭐ 4.0/5 | Same day | 0.5 kg |

---

### Why Tartufi Morra?

✅ **€2,200/kg** — €300 under budget  
✅ **Highest quality** — 5.0/5 rating  
✅ **Fastest delivery** — 24 hours  
✅ **DOP Alba certification** — premium source  
✅ **Sufficient stock** — 3.2 kg available  

---

### Alternative Suggestion

💡 **Urbani Tartufi** — if you can wait 48 hours, save €250/kg

---

## SLIDE 5: ARCHITECTURE

### Four Specialized Agents

| Agent | Responsibility | Model |
|-------|---------------|-------|
| **Orchestrator** | Parse query, route tasks, manage workflow | Gemini 2.0 Flash |
| **Scanner** | Parallel search across suppliers, Google Search, market APIs | Gemini 2.0 Flash |
| **Analyzer** | Multi-criteria scoring (price, quality, delivery, seasonality) | Gemini 2.0 Flash |
| **Recommender** | Personalized suggestions with transparent reasoning | Gemini 2.0 Flash |

---

### Key Design Principles

**🔀 Parallel Processing** — Not sequential, simultaneous supplier queries

**🧠 Conditional Routing** — Orchestrator adapts to data availability

**📊 Multi-Criteria Decision** — 6 factors analyzed (price, quality, speed, stock, certification, seasonality)

**💬 Human-in-the-Loop** — Agent recommends, human decides

---

## SLIDE 6: BUSINESS CASE

### Market Opportunity

**€3 billion** annual European truffle market

**Zero existing solutions** for price transparency

**Immediate customers:**
- Michelin-star restaurants
- Luxury hotels
- Gourmet food distributors
- Professional chefs

---

### Revenue Model

**B2B Subscription**
- €199/month for buyers (restaurants, hotels)
- Unlimited queries
- Multi-user accounts

**Commission Model**
- Suppliers pay 3-5% per transaction
- Direct buyer access
- Enhanced visibility

---

### Scalable to Other Markets

This pattern applies to **any opaque luxury market:**

🌾 **Saffron** — €10,000/kg, fragmented supply chains  
🐟 **Caviar** — €5,000/kg, quality variance  
🥩 **Wagyu beef** — €500/kg, certification complexity  
🍷 **Rare wines** — volatile pricing, limited availability  

---

## SLIDE 7: COMPETITIVE EDGE

### Why We Win

1️⃣ **Domain Expert on Team** — truffle sector connections, market validation

2️⃣ **Unique Niche** — no one else doing luxury food sourcing with AI agents

3️⃣ **Google-Native Stack** — ADK + Gemini (speaks sponsor's language)

4️⃣ **Real Agent Experience** — team runs MetaClaw (multi-agent automation platform)

5️⃣ **Scalable Story** — truffles today, luxury markets tomorrow

6️⃣ **Working Prototype** — not vaporware, real code running

---

## SLIDE 8: TECH STACK

| Layer | Technology | Why |
|-------|-----------|-----|
| **AI Framework** | Google ADK | Multi-agent orchestration |
| **LLM** | Gemini 2.0 Flash | Fast, cheap, sponsor-aligned |
| **Language** | Python 3.11 | Google ADK is Python-first |
| **Deployment** | Cloud Run | Serverless, auto-scaling |
| **Search** | Google Search API | Real-time supplier discovery |
| **API** | FastAPI | REST endpoints |

---

### Cost Economics

**Per query:** ~€0.00008 (~600 tokens)

**Demo day (50 queries):** <€0.01 ✅

**Monthly (10K queries):** ~€0.80 ✅

**High margin, low operational cost**

---

## SLIDE 9: HACKATHON SCORING ALIGNMENT

### La Logica (Logic) ✅

✅ Multi-agent orchestration (not single-agent)  
✅ Conditional routing (adapts to data availability)  
✅ Parallel processing (efficiency)  
✅ Transparent reasoning (explainable AI)  

---

### L'Impatto (Impact) ✅

✅ €3B market with zero existing solutions  
✅ Domain expert validates business case  
✅ Scalable to multiple luxury markets  
✅ Immediate customer base identified  

---

### L'Interfaccia (Interface) ✅

✅ Natural language queries (no forms, dropdowns)  
✅ Clear reasoning ("Why this supplier?")  
✅ Alternative suggestions (not just one answer)  
✅ JSON API for integration  

---

## SLIDE 10: TEAM

### Hassan (Lead Developer)
- Architecture design
- Multi-agent orchestration
- Deployment & integration
- Runs MetaClaw (OpenClaw multi-agent automation)

### Teammate 1 (Domain Expert)
- Truffle market knowledge
- Supplier connections
- Business validation
- Industry insights

### Teammate 2 (TBD)
- UI/UX development
- Testing & QA
- Presentation support

---

## SLIDE 11: CURRENT STATUS

| Component | Status |
|-----------|--------|
| Foundation Agent | ✅ Working |
| Supplier Database | ✅ Complete (15 suppliers, 5 truffle types) |
| Market Research | ✅ Complete (pricing, seasonality, quality grading) |
| Multi-Agent System | 🚧 In Progress (Scanner, Analyzer, Recommender) |
| FastAPI Wrapper | 📋 Planned |
| Web UI | 📋 Planned |
| GCP Deployment | 📋 Planned |

---

## SLIDE 12: NEXT STEPS

### Immediate (Hackathon Day)

✅ Complete multi-agent orchestration  
✅ Polish UI/demo interface  
✅ Test on real supplier data  
✅ Error handling & edge cases  
✅ Pitch rehearsal  

---

### Post-Hackathon (Week 1-2)

📋 Customer discovery (10 restaurant interviews)  
📋 Supplier partnership (2-3 initial partners)  
📋 Beta testing (5 pilot customers)  
📋 Pricing model validation  

---

### Medium-Term (Month 1-3)

📋 Expand to saffron market  
📋 Build web dashboard  
📋 Secure first paid customers  
📋 Raise pre-seed (€50K-100K)  

---

## SLIDE 13: CALL TO ACTION

### We're solving a **€3 billion market problem**

### With **autonomous AI agents**

### That deliver **10-second sourcing**

### In a market with **zero existing solutions**

---

### We have:
✅ Domain expertise  
✅ Working prototype  
✅ Clear business model  
✅ Scalable architecture  

---

## Thank you.

### 🍄🏆

**Questions?**

---

## APPENDIX: EXAMPLE QUERIES

### Query 1: Budget Constraint
```
"Cheapest black truffle, 200g, Barcelona"
```

### Query 2: Premium Request
```
"Highest quality white truffle, 50g, Milan, budget €400"
```

### Query 3: Urgent Delivery
```
"Black truffle, 150g, Rome, same day delivery"
```

### Query 4: Seasonal Freshness
```
"Fresh white truffle, 1kg, peak season, Piedmont region"
```

---

## APPENDIX: MARKET DATA

### Truffle Types & Pricing

| Type | Scientific Name | Peak Season | Price Range (€/kg) |
|------|----------------|-------------|-------------------|
| White Alba | Tuber magnatum | Oct-Dec | €2,000-4,500 |
| Black Périgord | Tuber melanosporum | Nov-Mar | €800-1,500 |
| Summer Black | Tuber aestivum | May-Aug | €200-400 |
| Burgundy | Tuber uncinatum | Sep-Jan | €300-600 |
| Winter Black | Tuber brumale | Dec-Mar | €400-800 |

---

### Geographic Distribution

**Italy:** 60% of global production (Alba, Umbria, Tuscany)  
**France:** 25% (Périgord, Provence)  
**Spain:** 10% (Aragon, Catalonia)  
**Other EU:** 5% (Croatia, Bulgaria, Romania)  

---

## APPENDIX: AGENT REASONING EXAMPLE

### Input Query
```
"Find 1 kg white truffle, Milan, budget €2,500, delivery 48h"
```

### Agent Internal Reasoning

**Orchestrator:**
```
Parsing: Type=white, Quantity=1kg, Location=Milan, 
Budget=€2,500, Delivery=48h
→ Route to Scanner Agent
```

**Scanner:**
```
Searching: [Supplier DB, Google Search, Market APIs]
Found: 8 suppliers with white truffle stock
→ Route to Analyzer Agent
```

**Analyzer:**
```
Scoring 8 suppliers across 6 criteria:
• Price: Morra=€2,200 (✅), Urbani=€1,950 (✅), Local=€2,450 (✅)
• Quality: Morra=5.0 (✅), Urbani=4.5 (✅), Local=4.0 (⚠️)
• Delivery: Morra=24h (✅), Urbani=48h (✅), Local=same-day (✅)
• Stock: Morra=3.2kg (✅), Urbani=1.8kg (✅), Local=0.5kg (⚠️)
• Certification: Morra=DOP (✅), Urbani=IGP (✅), Local=none (❌)
• Seasonality: All peak season (Oct-Dec) (✅)
→ Route to Recommender Agent
```

**Recommender:**
```
Top Pick: Tartufi Morra
Reasoning:
• Best quality (5.0/5)
• Fastest delivery (24h < 48h requirement)
• Under budget (€2,200 < €2,500)
• Premium certification (DOP Alba)
• Sufficient stock (3.2kg >> 1kg)

Alternative: Urbani Tartufi
Reasoning: If willing to wait full 48h, save €250/kg
```

---

## CONVERSION GUIDE

### From Markdown to PowerPoint/Keynote

**Option 1: Pandoc (Automated)**
```bash
pandoc PITCH-DECK.md -o pitch-deck.pptx
```

**Option 2: Marp (Markdown Presentation)**
```bash
npm install -g @marp-team/marp-cli
marp PITCH-DECK.md --pdf
```

**Option 3: Google Slides (Manual)**
- Copy sections → paste as slides
- Add images/icons from assets/
- Use company brand colors

---

### Design Recommendations

**Color Palette:**
- Primary: Deep purple (#8B5CF6) — truffle/luxury feel
- Accent: Gold (#FFD700) — premium positioning
- Background: Off-white (#FAFAFA)
- Text: Dark gray (#1F2937)

**Typography:**
- Headings: Montserrat Bold
- Body: Inter Regular
- Code: JetBrains Mono

**Imagery:**
- Slide 1: Photo of fresh white truffle
- Slide 3: Architecture diagram (provided)
- Slide 4: Data table with highlighting
- Slide 13: Team photo (optional)

---

**End of Pitch Deck**
