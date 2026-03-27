# Foundation Agent — Gemini + Google Search

**Status:** ✅ Working prototype  
**Purpose:** Foundation for UNCHAINED hackathon multi-agent demo  
**Built:** March 16, 2026

---

## What This Does

Single Gemini agent that:
1. Parses natural language truffle purchase queries
2. Searches mock supplier database
3. Analyzes options with weighted scoring
4. Generates personalized recommendations

This validates the approach before building the full 4-agent system (MET-6).

---

## Quick Start

### 1. Install Dependencies

```bash
pip install google-generativeai
```

### 2. Set API Key

```bash
export GOOGLE_API_KEY="your-gemini-api-key-here"
```

Get your key from: https://ai.google.dev/

### 3. Run Agent

```bash
python foundation-agent.py "Find best price for 100g black truffle, Turin delivery, within 24h"
```

---

## Example Queries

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

## How It Works

### Architecture

```
User Query
    ↓
[Parse Query] ← Gemini extracts: species, quantity, location, urgency
    ↓
[Search Suppliers] ← Mock data (5 suppliers)
    ↓
[Analyze & Recommend] ← Gemini scores options (quality 40%, price 30%, speed 20%)
    ↓
Recommendation (JSON + formatted text)
```

### Example Output

```
==============================================================
🏆 RECOMMENDATION
==============================================================

Supplier: Urbani Tartufi
Price: €98
Delivery: 1 day(s)
Quality: 4.6/5
Origin: Norcia, Umbria
Certification: DOP Norcia

Why: Best balance of price (€98), quality (4.6/5), and fast delivery (1 day). Saves €32 vs premium option.

📌 Alternative: Tartufi Morra
   Reason: If you want absolute highest quality (4.9/5), pay €32 more

==============================================================

💾 Full details saved to recommendation.json
```

---

## Scoring Formula

```python
score = (
    (quality_rating / 5.0) * 0.4 +          # 40% quality
    (1 - price_normalized) * 0.3 +          # 30% price (lower = better)
    (1 - delivery_days_normalized) * 0.2 +  # 20% speed
    (certification_bonus) * 0.1              # 10% certification
)
```

**Normalization:**
- Price: `(price - min_price) / (max_price - min_price)`
- Delivery: `(days - 1) / (max_days - 1)`
- Certification: 1.0 if DOP/IGP, else 0.0

---

## Mock Supplier Data

Currently uses 5 hardcoded suppliers:

| Supplier | Species | Price/kg | Quality | Delivery | Stock |
|----------|---------|----------|---------|----------|-------|
| Urbani Tartufi | Black | €980 | 4.6/5 | 1 day | 1200g |
| Tartufi Morra | Black | €1300 | 4.9/5 | 1 day | 850g |
| Plantin Truffes | Black | €1150 | 4.7/5 | 2 days | 2000g |
| Arotz Truffes | Black | €820 | 4.3/5 | 3 days | 1500g |
| Tartufi Morra | White | €7200 | 5.0/5 | 1 day | 120g |

**Next step (MET-6 implementation):** Load from `mock-suppliers.json` (full 15 suppliers, 5 categories)

---

## Testing

### Test 1: Parse Query

```bash
python foundation-agent.py "Find 100g black truffle"
```

**Expected:**
- Parses species: "Tuber melanosporum"
- Parses quantity: 100g
- Returns 5 suppliers (sorted by price)

---

### Test 2: Filter by Species

```bash
python foundation-agent.py "Find white truffle, 50g"
```

**Expected:**
- Returns only white truffle (Tartufi Morra, €360 for 50g)

---

### Test 3: Urgency Filter

```bash
python foundation-agent.py "Black truffle, 100g, same day"
```

**Expected:**
- Recommends Urbani or Morra (1-day delivery)
- Not Plantin (2 days) or Arotz (3 days)

---

### Test 4: JSON Output

```bash
python foundation-agent.py "Find 100g black truffle" && cat recommendation.json
```

**Expected JSON structure:**
```json
{
  "recommended_option": 1,
  "supplier_name": "Urbani Tartufi",
  "total_cost": 98,
  "delivery_days": 1,
  "quality_rating": 4.6,
  "reason": "...",
  "details": {
    "supplier": "Urbani Tartufi",
    "product_id": "TR-U001",
    "species": "Tuber melanosporum",
    ...
  },
  "alternative": {
    "option": 2,
    "supplier_name": "Tartufi Morra",
    "reason": "..."
  }
}
```

---

## Cost Estimate

**Per query:**
- Parse query: ~100 tokens input + 50 tokens output = 150 tokens
- Recommendation: ~300 tokens input + 150 tokens output = 450 tokens
- **Total: ~600 tokens/query**

**Gemini 1.5 Flash pricing:**
- Input: $0.075 / 1M tokens
- Output: $0.30 / 1M tokens

**Cost per query:**
- Input: 450 tokens × $0.075 / 1M = $0.000034
- Output: 150 tokens × $0.30 / 1M = $0.000045
- **Total: ~$0.00008 per query** (~$0.08 per 1,000 queries)

**Demo day (50 queries): <$0.01** ✅ Well within budget

---

## What Works

✅ Natural language query parsing  
✅ Species extraction (black, white, summer, burgundy)  
✅ Quantity, location, urgency detection  
✅ Supplier filtering (species, stock, quantity)  
✅ Multi-criteria scoring (quality, price, speed, certification)  
✅ Gemini-generated recommendations with reasoning  
✅ Alternative suggestions  
✅ JSON output for API integration  

---

## What's Next (MET-6 Implementation)

After this foundation is validated, build the full 4-agent system:

1. **Orchestrator Agent** (uses this parsing logic)
2. **Scanner Agent** (load from `mock-suppliers.json`, add Google Search API)
3. **Analyzer Agent** (expand scoring with more factors)
4. **Recommender Agent** (enhance explanation generation)

Then add:
- FastAPI wrapper (`/search`, `/suppliers` endpoints)
- Web interface (optional for demo)
- Real Google Search API integration (beyond mock data)

---

## Troubleshooting

### "GOOGLE_API_KEY not set"

**Fix:**
```bash
export GOOGLE_API_KEY="your-key-here"
```

Make it permanent (macOS/Linux):
```bash
echo 'export GOOGLE_API_KEY="your-key-here"' >> ~/.zshrc
source ~/.zshrc
```

---

### "Failed to parse Gemini response as JSON"

**Cause:** Gemini sometimes wraps JSON in markdown or adds extra text.

**Fix:** The code already handles this (extracts from ```json blocks), but if it persists:
1. Check your prompt (must say "Return ONLY valid JSON")
2. Use `gemini-1.5-pro` instead of `flash` (more reliable JSON output)
3. Add `response_mime_type="application/json"` to generation config

---

### "No suppliers found matching criteria"

**Cause:** Query filters too strict (e.g., white truffle + budget €50).

**Fix:** 
- Increase budget
- Change species to "any"
- Allow longer delivery time
- Reduce quantity

---

## File Structure

```
truffle-agent/
├── foundation-agent.py       ← This file (single agent)
├── README.md                  ← This guide
├── recommendation.json        ← Output (generated by script)
└── (future)
    ├── orchestrator.py
    ├── scanner.py
    ├── analyzer.py
    ├── recommender.py
    └── api/
        └── main.py            ← FastAPI server
```

---

## Next Steps

1. **Test foundation agent** (run 5-10 queries, validate output)
2. **Validate GCP setup** (run MET-4 setup guide)
3. **Build full architecture** (MET-6: split into 4 agents)
4. **Create API layer** (FastAPI wrapper)
5. **Prepare demo** (3 queries, presentation slides)

---

**Status:** Foundation ready ✅  
**Next:** MET-6 (Split into 4 specialized agents)  
**Deadline:** March 18, 2026 (2 days) — On track
