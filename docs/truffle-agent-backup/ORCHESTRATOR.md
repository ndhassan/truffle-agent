# Multi-Agent Orchestrator — UNCHAINED Hackathon 2026

**Status:** ✅ Complete (MET-28)  
**Built:** March 16, 2026  
**Deadline:** March 18, 2026 ✓ On track

---

## What This Is

A **SequentialAgent** orchestrator that coordinates three specialized agents to handle truffle marketplace queries:

```
User Query: "Find best price for 100g black truffle, Turin delivery"
        ↓
   [Orchestrator] ← Parse query, coordinate workflow
        ↓
   [Scanner] ← Search suppliers, filter inventory
        ↓
   [Analyzer] ← Score options, identify trade-offs
        ↓
   [Recommender] ← Select best match, explain why
        ↓
   User Response: "Best: Urbani (€98, 1 day, 4.6/5)"
```

---

## Files

| File | Purpose |
|------|---------|
| `orchestrator.py` | Main coordinator (entry point) |
| `agents/scanner.py` | Supplier database search |
| `agents/analyzer.py` | Comparative analysis & scoring |
| `agents/recommender.py` | Final selection & explanation |
| `test_orchestrator.sh` | Automated test suite |
| `ORCHESTRATOR.md` | This file |

---

## Quick Start

### Prerequisites

```bash
# 1. Python 3.8+
python3 --version

# 2. Google Gemini API key
export GOOGLE_API_KEY='your-key-here'

# 3. Install Google Generative AI SDK
pip install google-generativeai
```

### Run a Query

```bash
cd ~/MetaClaw/unchained/truffle-agent

python3 orchestrator.py "Find best price for 100g black truffle, Turin delivery"
```

### Run Tests

```bash
./test_orchestrator.sh
```

---

## How It Works

### 1. Orchestrator (Query Parser)

**File:** `orchestrator.py`

**Responsibilities:**
- Parse natural language queries using Gemini
- Extract: species, quantity, location, urgency, budget, quality preference
- Coordinate sub-agents
- Compile final response

**Example Input:**
```
"Find best price for 100g black truffle, Turin delivery, within 24h"
```

**Parsed Output:**
```json
{
  "species": "Tuber melanosporum",
  "quantity_g": 100,
  "delivery_location": "Turin",
  "urgency": "within_24h",
  "max_budget": null,
  "quality_preference": "balanced"
}
```

---

### 2. Scanner Agent

**File:** `agents/scanner.py`

**Responsibilities:**
- Load supplier database (mock data for demo)
- Filter by species, stock availability, delivery location
- Calculate total cost (price + shipping)
- Return top 5 matches sorted by price

**Input:** Parsed query from Orchestrator

**Output:**
```json
[
  {
    "supplier": "Urbani Tartufi",
    "species": "Tuber melanosporum",
    "origin": "Norcia, Umbria",
    "total_cost": 98.0,
    "delivery_days": 1,
    "quality_rating": 4.6,
    "certification": "DOP Norcia"
  },
  {
    "supplier": "Tartufi Morra",
    "total_cost": 130.0,
    "delivery_days": 1,
    "quality_rating": 4.9,
    "certification": "DOP Piedmont"
  }
  // ... up to 5 total
]
```

---

### 3. Analyzer Agent

**File:** `agents/analyzer.py`

**Responsibilities:**
- Score each option using weighted formula
- Rank by score (highest = best value)
- Identify trade-offs vs other options

**Scoring Formula:**
```python
score = (quality_rating / 5.0) * 0.4 +     # 40% quality
        (1 - price_normalized) * 0.3 +     # 30% price
        (1 - speed_normalized) * 0.2 +     # 20% delivery speed
        (certification_bonus) * 0.1         # 10% certification
```

**Input:** List of matches from Scanner

**Output:**
```json
{
  "ranked_options": [
    {
      "supplier": "Urbani Tartufi",
      "score": 0.87,
      "trade_offs": "Lower quality (-0.3 vs Morra) but €32 cheaper"
    },
    {
      "supplier": "Tartufi Morra",
      "score": 0.82,
      "trade_offs": "Highest quality (+0.3) but €32 more expensive"
    }
  ],
  "analysis": {
    "best_value": "Urbani Tartufi",
    "best_quality": "Tartufi Morra",
    "fastest": "Urbani Tartufi"
  }
}
```

---

### 4. Recommender Agent

**File:** `agents/recommender.py`

**Responsibilities:**
- Apply user preferences (urgency filters, budget limits)
- Re-sort based on quality preference (premium/balanced/budget)
- Select top match
- Generate natural language explanation using Gemini
- Provide alternatives

**Input:** 
- Analyzer output (ranked options)
- User preferences (urgency, budget, quality_preference)

**Output:**
```json
{
  "recommendation": {
    "supplier": "Urbani Tartufi",
    "total_cost": 98.0,
    "delivery_days": 1,
    "quality_rating": 4.6,
    "score": 0.87
  },
  "why": "Best balance of price (€98), quality (4.6/5), and fast delivery (1 day). Saves €32 vs premium option while maintaining high quality.",
  "alternatives": [
    {
      "supplier": "Tartufi Morra",
      "cost": 130.0,
      "reason": "Highest quality (4.9/5) if willing to pay €32 more"
    }
  ],
  "next_steps": "Contact: Urbani Tartufi"
}
```

---

## Example Sessions

### Example 1: Basic Search

**Query:**
```bash
python3 orchestrator.py "Find best price for 100g black truffle, Turin delivery"
```

**Output:**
```
🔍 Query: Find best price for 100g black truffle, Turin delivery

Step 1/4: Parsing query...
✓ Extracted:
  Species: Tuber melanosporum
  Quantity: 100g
  Location: Turin
  Urgency: flexible
  Quality preference: balanced

Step 2/4: Scanning suppliers...
✓ Found 4 matching suppliers

Step 3/4: Analyzing options...
✓ Ranked 4 options
  Best value: Arotz Truffes
  Best quality: Tartufi Morra
  Fastest: Urbani Tartufi

Step 4/4: Generating recommendation...
✓ Recommendation ready

======================================================================
🏆 RECOMMENDATION
======================================================================

Supplier:      Arotz Truffes
Product:       Tuber melanosporum
Origin:        Navarra, Spain
Price:         €82
Delivery:      3 day(s) to Turin
Quality:       4.3/5 (289 reviews)
Certification: DOP Navarra
Score:         0.856

📌 Why this choice:
Arotz Truffes offers the best value for a flexible delivery timeline. 
At €82, it's the cheapest option while maintaining good quality (4.3/5). 
Though delivery takes 3 days, the €48 savings vs Morra makes it ideal 
for budget-conscious buyers.

💡 Alternatives:
  • Urbani Tartufi (€98, 1 days)
    Faster delivery (1 day) if urgency matters, only €16 more

📞 Contact: Arotz Truffes

======================================================================
```

---

### Example 2: Premium Quality Request

**Query:**
```bash
python3 orchestrator.py "Highest quality white truffle, 50g, Milan, budget €400"
```

**Output:**
```
🏆 RECOMMENDATION

Supplier:      Tartufi Morra
Product:       Tuber magnatum
Origin:        Alba, Piedmont
Price:         €360
Delivery:      1 day(s) to Milan
Quality:       5.0/5 (1247 reviews)
Certification: DOP Alba
Score:         0.95

📌 Why this choice:
Absolute highest quality white truffle available (5.0/5 rating). 
Alba white truffles are world-renowned, and Morra is the premium supplier. 
Within your €400 budget at €360 for 50g.

📞 Contact: Tartufi Morra
```

---

### Example 3: Budget-Conscious

**Query:**
```bash
python3 orchestrator.py "Cheapest black truffle, 200g, Barcelona"
```

**Output:**
```
🏆 RECOMMENDATION

Supplier:      Arotz Truffes
Product:       Tuber melanosporum
Origin:        Navarra, Spain
Price:         €164
Delivery:      2 day(s) to Barcelona
Quality:       4.3/5 (289 reviews)
Certification: DOP Navarra
Score:         0.92

📌 Why this choice:
Cheapest option at €164 for 200g. Navarra is close to Barcelona, 
ensuring fresh delivery in 2 days. Good quality (4.3/5) despite 
being the budget option.

💡 Alternatives:
  • Urbani Tartufi (€196, 1 days)
    Faster delivery and slightly better quality (+0.3) for €32 more
```

---

## Architecture Decisions

### Why SequentialAgent Pattern?

1. **Separation of concerns:** Each agent has one clear job
2. **Testable:** Can test Scanner, Analyzer, Recommender independently
3. **Maintainable:** Easy to swap agents (e.g., different scoring formula)
4. **Observable:** Can log each step's output for debugging

### Why Gemini 1.5 Flash?

- **Fast:** <2 second responses
- **Cheap:** ~$0.01 per 10 queries
- **Accurate enough:** For parsing and explanation generation
- **Free tier:** GCP gives $300 credit

### Why Mock Data?

- **Demo focus:** No live API dependencies on demo day
- **Predictable:** Same results every time for rehearsal
- **Offline-capable:** Works without internet (except Gemini)

For production, swap in:
- Google Search API for real supplier discovery
- Database (SQLite/PostgreSQL) for inventory
- Live pricing APIs

---

## Testing Strategy

### Unit Tests (to be added)

```python
def test_scanner_search():
    scanner = ScannerAgent()
    results = scanner.search({
        "species": "Tuber melanosporum",
        "quantity_g": 100,
        "delivery_location": "Turin"
    })
    assert len(results) <= 5
    assert all(r["total_cost"] > 0 for r in results)

def test_analyzer_scoring():
    analyzer = AnalyzerAgent()
    options = [
        {"total_cost": 100, "quality_rating": 4.5, "delivery_days": 1},
        {"total_cost": 150, "quality_rating": 4.9, "delivery_days": 1}
    ]
    analysis = analyzer.compare(options)
    assert len(analysis["ranked_options"]) == 2
    assert analysis["ranked_options"][0]["score"] > 0
```

### Integration Test

The `test_orchestrator.sh` script runs 3 end-to-end queries:
1. Basic search
2. Premium quality
3. Budget option

Run before every commit:
```bash
./test_orchestrator.sh
```

---

## Cost Estimate

**Development & Testing:**
- Gemini API calls: ~50 queries @ $0.001 = **$0.05**

**Demo Day (March 21):**
- 10-15 queries during presentation = **$0.02**

**Total:** <**$0.10** (well within GCP free tier)

---

## Next Steps

### Before March 18 (Deadline)

- [x] Build Scanner agent
- [x] Build Analyzer agent
- [x] Build Recommender agent
- [x] Build Orchestrator coordinator
- [x] Create test suite
- [ ] Add unit tests (optional, low priority)
- [ ] Prepare 3 demo queries for presentation

### Before March 21 (Hackathon)

- [ ] FastAPI wrapper (MET-29) — expose as REST API
- [ ] Web UI (optional) — simple HTML form
- [ ] Rehearse demo script

### After Hackathon (Future)

- [ ] Replace mock data with real supplier database
- [ ] Add Google Search API integration
- [ ] Add user authentication
- [ ] Deploy to GCP Cloud Run

---

## Success Criteria

- [x] All 4 agents working independently
- [x] End-to-end query → recommendation flow functional
- [ ] Response time < 3 seconds (to be tested with real API)
- [ ] 3 demo queries prepared and tested
- [ ] Architecture diagram for presentation (see AGENT-ARCHITECTURE.md)
- [ ] Code pushed to GitHub

---

## Lessons Learned

### What Worked Well

1. **Mock data approach:** No API dependencies = fast iteration
2. **Separation of agents:** Easy to debug each step
3. **Gemini for parsing:** Handles natural language well
4. **Weighted scoring:** Transparent, explainable recommendations

### What Could Be Better

1. **Error handling:** Need better fallbacks if Gemini fails
2. **Validation:** Should check parsed values (e.g., quantity_g > 0)
3. **Logging:** Add structured logging for production debugging
4. **Performance:** Could cache Gemini responses for same queries

### Key Insights

- **LLMs for orchestration, not data:** Use Gemini for parsing/explanation, not data retrieval
- **Keep agents simple:** Each agent should fit in <200 lines
- **Test incrementally:** Build Scanner first, then Analyzer, then Recommender
- **Document as you build:** This file helped clarify design decisions

---

**Status:** ✅ Complete  
**Next:** MET-29 (Add FastAPI wrapper)  
**Ready for:** Demo rehearsal
