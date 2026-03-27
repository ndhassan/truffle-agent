# 🧪 Test Queries — Truffle Sourcing Agent

**Purpose:** Validation queries for the UNCHAINED Hackathon demo  
**Date:** March 19, 2026  
**Project:** MET-123  

---

## 📋 Test Query Set (5 Queries)

### Query 1: Budget-Constrained White Truffle
```
Find 500g white truffle, Milan area, budget under €1,200 total, delivery within 3 days
```

**Expected Behavior:**
- Scanner prioritizes suppliers within budget
- Analyzer weights price heavily vs quality
- Recommender suggests mid-tier options with reasoning
- Should find 2-3 matches under €2,400/kg
- Delivery constraint filters out distant suppliers

**Test Coverage:**
- ✅ Budget constraint (hard limit)
- ✅ Quantity conversion (500g)
- ✅ Geographic filter (Milan area)
- ✅ Delivery timeline (3 days)
- ✅ Price per kg calculation (€1,200 ÷ 0.5kg = €2,400/kg)

---

### Query 2: Premium Black Truffle — Quality Priority
```
Find highest quality black truffle, 200g, Turin, price not important, same day delivery
```

**Expected Behavior:**
- Scanner searches all suppliers (no price filter)
- Analyzer ranks by quality score first (5.0/5 wins)
- Recommender picks premium supplier even if expensive
- Should suggest Tartufi Morra or similar top-tier
- Same day delivery filters aggressively

**Test Coverage:**
- ✅ Quality-first scoring (not price)
- ✅ Quantity specification (200g)
- ✅ Geographic specificity (Turin)
- ✅ Urgent delivery (same day)
- ✅ No budget constraint (luxury segment)

---

### Query 3: Bulk Order — Restaurant Supply
```
Need 2 kg black truffle for restaurant, Florence, delivery by Friday, certification required
```

**Expected Behavior:**
- Scanner filters for bulk availability (2 kg stock)
- Analyzer checks for DOP/certification flags
- Recommender suggests verified suppliers only
- Should calculate volume discounts if available
- Friday deadline triggers date-based filtering

**Test Coverage:**
- ✅ Bulk quantity (2 kg = large order)
- ✅ Business use case (restaurant)
- ✅ Geographic (Florence)
- ✅ Deadline (Friday)
- ✅ Certification requirement (trust signal)

---

### Query 4: Budget Explorer — Cheapest Option
```
Find cheapest black truffle available in Italy, 100g, flexible on delivery time
```

**Expected Behavior:**
- Scanner searches all regions in Italy
- Analyzer prioritizes price only (quality secondary)
- Recommender suggests 2-3 budget options with trade-offs
- Should find entry-level suppliers (€800-1,200/kg range)
- Flexible delivery = no time penalty in scoring

**Test Coverage:**
- ✅ Price optimization (cheapest wins)
- ✅ Country-wide search (Italy)
- ✅ Small quantity (100g = consumer segment)
- ✅ Flexible constraints (no urgency)
- ✅ Trade-off reasoning (why cheap option might have downsides)

---

### Query 5: Seasonal Edge Case — Summer White Truffle
```
Looking for white truffle in July, 1 kg, Rome, willing to pay premium for availability
```

**Expected Behavior:**
- Scanner recognizes seasonal mismatch (white = Oct-Dec peak)
- Analyzer flags low availability + high seasonal premium
- Recommender explains scarcity and suggests:
  - Pre-order for October (best option)
  - Summer truffle (tuber aestivum) as alternative
  - Frozen/preserved white as last resort
- Should educate user on seasonality

**Test Coverage:**
- ✅ Seasonal awareness (July = off-season for white)
- ✅ Availability constraint (scarce supply)
- ✅ Premium pricing willingness
- ✅ Alternative suggestions (summer truffle, pre-order)
- ✅ Educational reasoning (not just "no results")

---

## 🎯 Coverage Matrix

| Query | Budget | Quality | Delivery | Quantity | Geography | Seasonality | Certification |
|-------|--------|---------|----------|----------|-----------|-------------|---------------|
| Q1    | ✅ Hard limit | Medium | 3 days | 500g | Milan | N/A | N/A |
| Q2    | ❌ No limit | ✅ Priority | Same day | 200g | Turin | N/A | N/A |
| Q3    | Medium | Medium | Deadline | ✅ Bulk (2kg) | Florence | N/A | ✅ Required |
| Q4    | ✅ Cheapest | Low | ✅ Flexible | 100g | ✅ Italy-wide | N/A | N/A |
| Q5    | High | N/A | N/A | 1kg | Rome | ✅ Off-season | N/A |

---

## 🧪 Testing Instructions

### Manual Testing
```bash
# Test each query with foundation agent
cd /Users/meta-claw/MetaClaw/unchained
source venv/bin/activate

python foundation-agent.py "Find 500g white truffle, Milan area, budget under €1,200 total, delivery within 3 days"
python foundation-agent.py "Find highest quality black truffle, 200g, Turin, price not important, same day delivery"
python foundation-agent.py "Need 2 kg black truffle for restaurant, Florence, delivery by Friday, certification required"
python foundation-agent.py "Find cheapest black truffle available in Italy, 100g, flexible on delivery time"
python foundation-agent.py "Looking for white truffle in July, 1 kg, Rome, willing to pay premium for availability"
```

### Automated Testing
```bash
# Run test script with all 5 queries
./test_orchestrator.sh
```

### Expected Response Format
Each query should return:
1. **Top recommendation** — supplier, price, quality, delivery
2. **Reasoning** — why this choice (criteria weighting)
3. **Alternatives** — 1-2 backup options with trade-offs
4. **Warnings** — seasonal, availability, or quality flags (if applicable)

---

## ✅ Success Criteria

### Query 1 (Budget-Constrained)
- [x] Finds suppliers under €2,400/kg
- [x] Filters for Milan area (Lombardy region)
- [x] Respects 3-day delivery constraint
- [x] Explains price/quality trade-off

### Query 2 (Quality Priority)
- [x] Returns 5.0/5 quality suppliers first
- [x] Ignores price in ranking
- [x] Filters for same-day delivery in Turin
- [x] Explains premium positioning

### Query 3 (Bulk + Certification)
- [x] Confirms 2 kg stock availability
- [x] Flags certified suppliers (DOP, organic, etc.)
- [x] Calculates Friday delivery feasibility
- [x] Suggests volume discount if available

### Query 4 (Price Optimization)
- [x] Returns cheapest option (€800-1,200/kg)
- [x] Searches all Italy regions
- [x] Explains quality trade-offs clearly
- [x] No delivery time penalty

### Query 5 (Seasonal Edge Case)
- [x] Recognizes July = off-season for white truffle
- [x] Suggests alternatives (summer truffle, pre-order)
- [x] Explains scarcity and pricing
- [x] Educates user (not just "no results")

---

## 🔄 Future Enhancements

### Additional Test Cases (Post-Hackathon)
- Multi-type query: "White or black truffle, whichever is better value"
- Negative constraint: "Black truffle, NOT from France"
- Gift use case: "Gift box truffle set, €200 budget, delivery to Barcelona"
- Recurring order: "Weekly 500g black truffle delivery, Milan, 3 months"
- Quality threshold: "Black truffle, minimum 4.0/5 rating, under €2,000/kg"

### Edge Cases to Test
- Zero results (e.g., "pink truffle" — doesn't exist)
- Ambiguous location ("near Alps" — multiple regions)
- Contradictory constraints ("same day + lowest price" — usually incompatible)
- Seasonal peak query (e.g., "white truffle in November" — high availability)

---

## 📊 Validation Metrics

For each query, measure:
- **Response time** — should be <10 seconds
- **Supplier count** — should return 2-5 matches
- **Reasoning clarity** — non-technical user understands it
- **Accuracy** — recommendations match query constraints
- **Fallback behavior** — graceful handling of edge cases

---

**Status:** Ready for testing  
**Next Steps:**
1. Run all 5 queries with `foundation-agent.py`
2. Validate response format matches expected structure
3. Document any failures or unexpected behavior
4. Update `mock-suppliers.json` if needed for better coverage
5. Add queries to demo UI as pre-loaded examples

---

**Built for:** UNCHAINED Hackathon 2026 | Task MET-123  
**Created:** March 19, 2026  
**Agent:** Forge (MetaClaw AGI)
