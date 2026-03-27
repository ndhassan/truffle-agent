# Multi-Agent Architecture — UNCHAINED Hackathon 2026

**Project:** Truffle Marketplace Price Optimizer  
**Deadline:** March 21, 2026  
**Tech Stack:** Google ADK, Gemini 1.5 Flash, FastAPI, SQLite

---

## System Overview

```
User Query: "Find best price for 100g black truffle, Turin delivery, within 24h"
        ↓
   [Orchestrator] ← Coordinates workflow
        ↓
   [Scanner] ← Searches suppliers
        ↓
   [Analyzer] ← Compares options
        ↓
   [Recommender] ← Selects best match
        ↓
   User Response: "Best: Urbani (€98, 1 day), Quality: 4.7/5, Certified DOP"
```

---

## Agent Roles

### 1. Orchestrator Agent

**Role:** Workflow coordinator, query parser, response compiler

**Responsibilities:**
- Parse natural language queries into structured data
- Delegate to Scanner → Analyzer → Recommender
- Compile final response for user
- Handle errors/retries

**Input:**
```python
user_query = "Find best price for 100g black truffle, Turin delivery, within 24h"
```

**Output (structured):**
```python
{
  "species": "Tuber melanosporum",
  "quantity_g": 100,
  "delivery_location": "Turin, Italy",
  "urgency": "within_24h",
  "max_budget": None,
  "quality_preference": "balanced"
}
```

**Gemini Prompt Template:**
```
Extract the following from this truffle purchase query:
- Species (black winter, white, summer black, burgundy)
- Quantity (in grams)
- Delivery location
- Urgency (same day, 1-2 days, flexible)
- Budget (if mentioned)
- Quality preference (premium, balanced, budget)

Query: {user_query}

Return as JSON.
```

---

### 2. Scanner Agent

**Role:** Supplier database search, inventory check

**Responsibilities:**
- Query mock supplier database (from MET-14)
- Filter by species, stock availability
- Return matching listings with prices

**Input (from Orchestrator):**
```python
{
  "species": "Tuber melanosporum",
  "quantity_g": 100,
  "delivery_location": "Turin, Italy"
}
```

**Process:**
1. Load `mock-suppliers.json`
2. Filter suppliers by:
   - Species match
   - `in_stock == true`
   - Delivery to Turin available
3. Calculate total cost per supplier:
   - `price_per_kg * (quantity_g / 1000)`
   - Add shipping if below free threshold
4. Return top 5 matches

**Output:**
```python
[
  {
    "supplier": "Tartufi Morra",
    "product_id": "TR-M002",
    "species": "Tuber melanosporum",
    "origin": "Norcia, Umbria",
    "price_per_kg": 1300,
    "quantity_available_g": 850,
    "total_cost": 130,  # 100g @ €1300/kg
    "delivery_days": 1,
    "quality_rating": 4.9,
    "certification": "DOP Piedmont"
  },
  {
    "supplier": "Urbani Tartufi",
    "product_id": "TR-U001",
    "price_per_kg": 980,
    "total_cost": 98,
    "delivery_days": 1,
    "quality_rating": 4.6,
    "certification": "DOP Norcia"
  },
  # ... 3 more options
]
```

---

### 3. Analyzer Agent

**Role:** Comparative analysis, scoring, trade-off identification

**Responsibilities:**
- Compare Scanner results across multiple dimensions
- Calculate weighted scores
- Identify trade-offs (price vs quality vs speed)

**Input:** Scanner output (list of 5 options)

**Scoring Formula:**
```python
score = (
    (quality_rating / 5.0) * 0.4 +          # 40% quality
    (1 - price_normalized) * 0.3 +          # 30% price
    (1 - delivery_days_normalized) * 0.2 +  # 20% speed
    (certification_bonus) * 0.1              # 10% certification
)

# Normalization:
price_normalized = (price - min_price) / (max_price - min_price)
delivery_days_normalized = (days - 1) / (max_days - 1)
certification_bonus = 1.0 if certified else 0.0
```

**Output:**
```python
{
  "ranked_options": [
    {
      "rank": 1,
      "supplier": "Urbani Tartufi",
      "total_cost": 98,
      "delivery_days": 1,
      "quality_rating": 4.6,
      "score": 0.87,
      "trade_offs": "Lower quality (-0.3 vs Morra) but €32 cheaper"
    },
    {
      "rank": 2,
      "supplier": "Tartufi Morra",
      "score": 0.82,
      "trade_offs": "Highest quality (+0.3) but €32 more expensive"
    },
    # ... 3 more
  ],
  "analysis": {
    "best_value": "Urbani Tartufi",
    "best_quality": "Tartufi Morra",
    "fastest": "Urbani Tartufi" (tie)
  }
}
```

---

### 4. Recommender Agent

**Role:** Final decision, personalized recommendation, explanation

**Responsibilities:**
- Select best match based on user preferences + Analyzer scores
- Generate human-friendly explanation
- Provide alternatives

**Input:**
- Analyzer output (ranked options)
- User preferences (from Orchestrator parsing)

**Decision Logic:**
```python
if urgency == "within_24h":
    # Filter to delivery_days <= 1
    candidates = [opt for opt in ranked if opt["delivery_days"] <= 1]
elif quality_preference == "premium":
    # Prioritize quality rating
    candidates = sorted(ranked, key=lambda x: x["quality_rating"], reverse=True)
elif quality_preference == "budget":
    # Prioritize lowest price
    candidates = sorted(ranked, key=lambda x: x["total_cost"])
else:  # balanced
    # Use Analyzer scores
    candidates = ranked

# Pick top candidate
recommendation = candidates[0]
```

**Output (final user response):**
```python
{
  "recommendation": {
    "supplier": "Urbani Tartufi",
    "product": "Black Winter Truffle (Norcia, Italy)",
    "quantity": "100g",
    "total_cost": "€98",
    "delivery": "1 day to Turin",
    "quality": "4.6/5 (834 reviews)",
    "certification": "DOP Norcia"
  },
  "why": "Best balance of price (€98), quality (4.6/5), and fast delivery (1 day). Saves €32 vs premium option while maintaining high quality.",
  "alternatives": [
    {
      "option": "Tartufi Morra",
      "reason": "If you want absolute highest quality (4.9/5), pay €32 more"
    },
    {
      "option": "Arotz Truffes",
      "reason": "If budget is tight, save €16 more (3 day delivery)"
    }
  ],
  "next_steps": "Ready to order? Contact: info@urbani.com or call +39 0743 613171"
}
```

---

## Data Flow Diagram

```
┌─────────────────────────────────────────────────────────────┐
│  USER                                                        │
│  "Find best price for 100g black truffle, Turin, 24h"       │
└──────────────────────┬──────────────────────────────────────┘
                       │
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  ORCHESTRATOR AGENT                                          │
│  - Parse query → extract: species, quantity, location       │
│  - Validate inputs                                           │
│  - Route to Scanner                                          │
└──────────────────────┬──────────────────────────────────────┘
                       │ {species: "Tuber melanosporum",
                       │  quantity_g: 100,
                       │  location: "Turin"}
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  SCANNER AGENT                                               │
│  - Load suppliers.json                                       │
│  - Filter: species match + in_stock + delivery available    │
│  - Calculate costs (price + shipping)                        │
│  - Return top 5 matches                                      │
└──────────────────────┬──────────────────────────────────────┘
                       │ [{supplier: "Morra", cost: 130, ...},
                       │  {supplier: "Urbani", cost: 98, ...},
                       │  ... 3 more]
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  ANALYZER AGENT                                              │
│  - Score each option (quality 40%, price 30%, speed 20%)    │
│  - Rank by score                                             │
│  - Identify trade-offs (quality vs price)                   │
└──────────────────────┬──────────────────────────────────────┘
                       │ {ranked: [{rank: 1, supplier: "Urbani",
                       │           score: 0.87, ...}, ...],
                       │  analysis: {best_value: "Urbani", ...}}
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  RECOMMENDER AGENT                                           │
│  - Apply user preferences (urgency filter)                   │
│  - Select top match                                          │
│  - Generate explanation + alternatives                       │
└──────────────────────┬──────────────────────────────────────┘
                       │ {recommendation: {supplier: "Urbani",
                       │                   cost: "€98", ...},
                       │  why: "Best balance...",
                       │  alternatives: [...]}
                       ▼
┌─────────────────────────────────────────────────────────────┐
│  USER                                                        │
│  "Recommendation: Urbani (€98, 1 day, 4.6/5 quality)"       │
│  "Why: Best balance of price, quality, fast delivery"       │
│  "Alternatives: [Morra (premium), Arotz (budget)]"          │
└─────────────────────────────────────────────────────────────┘
```

---

## Implementation Plan

### Phase 1: Basic Orchestrator (Day 1)

File: `truffle-agent/agents/orchestrator.py`

```python
import google.generativeai as genai
import json

class OrchestratorAgent:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-1.5-flash')
        self.scanner = ScannerAgent()
        self.analyzer = AnalyzerAgent()
        self.recommender = RecommenderAgent()
    
    def process_query(self, user_query: str) -> dict:
        # Step 1: Parse query
        parsed = self._parse_query(user_query)
        
        # Step 2: Scan suppliers
        matches = self.scanner.search(parsed)
        
        # Step 3: Analyze options
        analysis = self.analyzer.compare(matches)
        
        # Step 4: Recommend
        result = self.recommender.select(analysis, parsed)
        
        return result
    
    def _parse_query(self, query: str) -> dict:
        prompt = f"""
        Extract from query: {query}
        Return JSON with: species, quantity_g, delivery_location, urgency
        """
        response = self.model.generate_content(prompt)
        return json.loads(response.text)
```

### Phase 2: Scanner + Database (Day 1-2)

File: `truffle-agent/agents/scanner.py`

```python
import json

class ScannerAgent:
    def __init__(self, data_path="mock-suppliers.json"):
        with open(data_path) as f:
            self.suppliers = json.load(f)["suppliers"]
    
    def search(self, criteria: dict) -> list:
        results = []
        for supplier in self.suppliers:
            for item in supplier["inventory"]:
                if self._matches(item, criteria):
                    results.append({
                        "supplier": supplier["name"],
                        "product": item,
                        "total_cost": self._calc_cost(item, criteria),
                        "delivery_days": supplier["delivery"]["typical_days"].get("Italy", 2),
                        "rating": supplier["rating"]["overall"]
                    })
        return sorted(results, key=lambda x: x["total_cost"])[:5]
    
    def _matches(self, item, criteria):
        return (item["species"] == criteria["species"] and
                item["in_stock"] and
                item["available_weight_g"] >= criteria["quantity_g"])
    
    def _calc_cost(self, item, criteria):
        return (item["price_per_kg"] * criteria["quantity_g"] / 1000)
```

### Phase 3: Analyzer (Day 2)

File: `truffle-agent/agents/analyzer.py`

```python
class AnalyzerAgent:
    def compare(self, options: list) -> dict:
        # Normalize and score
        for opt in options:
            opt["score"] = self._calculate_score(opt, options)
        
        ranked = sorted(options, key=lambda x: x["score"], reverse=True)
        
        return {
            "ranked_options": ranked,
            "analysis": {
                "best_value": ranked[0]["supplier"],
                "best_quality": max(options, key=lambda x: x["rating"])["supplier"]
            }
        }
    
    def _calculate_score(self, option, all_options):
        prices = [o["total_cost"] for o in all_options]
        price_norm = (option["total_cost"] - min(prices)) / (max(prices) - min(prices))
        
        return (
            (option["rating"] / 5.0) * 0.4 +
            (1 - price_norm) * 0.3 +
            (1 - option["delivery_days"] / 7) * 0.3
        )
```

### Phase 4: Recommender (Day 2)

File: `truffle-agent/agents/recommender.py`

```python
class RecommenderAgent:
    def __init__(self):
        self.model = genai.GenerativeModel('gemini-1.5-flash')
    
    def select(self, analysis: dict, user_prefs: dict) -> dict:
        best = analysis["ranked_options"][0]
        
        # Generate explanation
        prompt = f"""
        User asked for: {user_prefs}
        Best option: {best}
        Explain why this is the best choice in 1-2 sentences.
        """
        explanation = self.model.generate_content(prompt).text
        
        return {
            "recommendation": best,
            "why": explanation,
            "alternatives": analysis["ranked_options"][1:3]
        }
```

---

## API Endpoints (FastAPI)

File: `truffle-agent/api/main.py`

```python
from fastapi import FastAPI
from truffle-agent.agents.orchestrator import OrchestratorAgent

app = FastAPI()
orchestrator = OrchestratorAgent()

@app.post("/search")
async def search_truffles(query: str):
    result = orchestrator.process_query(query)
    return result

@app.get("/suppliers")
async def list_suppliers():
    return orchestrator.scanner.suppliers

@app.get("/health")
async def health():
    return {"status": "ok"}
```

---

## Testing Strategy

### Unit Tests

```python
def test_orchestrator_parse():
    orch = OrchestratorAgent()
    result = orch._parse_query("Find 100g black truffle, Turin")
    assert result["quantity_g"] == 100
    assert result["delivery_location"] == "Turin"

def test_scanner_search():
    scanner = ScannerAgent()
    results = scanner.search({
        "species": "Tuber melanosporum",
        "quantity_g": 100,
        "delivery_location": "Turin"
    })
    assert len(results) <= 5
    assert all(r["total_cost"] > 0 for r in results)
```

### Integration Test

```python
def test_end_to_end():
    orch = OrchestratorAgent()
    result = orch.process_query("Find best price for 100g black truffle, Turin, within 24h")
    
    assert "recommendation" in result
    assert result["recommendation"]["total_cost"]
    assert result["recommendation"]["delivery"] == "1 day"
```

---

## Demo Script (March 21)

**Setup (5 min before):**
1. Start FastAPI: `uvicorn main:app --reload`
2. Open browser: `http://localhost:8000/docs`
3. Load demo queries

**Live Demo (10 min):**

**Query 1:** Simple search
```
"Find black truffle, 100g, Turin"
→ Shows: Urbani (€98, 1 day)
```

**Query 2:** Premium request
```
"Find highest quality white truffle, 50g, Milan, budget €400"
→ Shows: Tartufi Morra (€360, Premium Alba)
```

**Query 3:** Budget constraint
```
"Cheapest black truffle, 200g, Barcelona"
→ Shows: Arotz (€164, Spain, 2 days)
```

**Explain:** Architecture diagram → show how 4 agents work together

---

## Cost Estimate

**Development:** ~$5 (Gemini API calls during testing)  
**Demo day:** ~$0.50 (10-15 queries)  
**Total:** <$10 (well within GCP free tier)

---

## Success Criteria

- [ ] All 4 agents working independently
- [ ] End-to-end query → recommendation flow
- [ ] Response time < 3 seconds
- [ ] 3 demo queries prepared and tested
- [ ] Architecture diagram for presentation
- [ ] Code pushed to GitHub

---

**Status:** Architecture designed, ready for implementation  
**Next:** MET-5 (Build single agent foundation)  
**Deadline:** March 18 (2 days) ✓ On track
