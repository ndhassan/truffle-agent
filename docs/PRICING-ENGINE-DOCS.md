# Truffle Pricing Engine — Documentation

**Project:** UNCHAINED Hackathon  
**Task:** MET-119  
**Date:** March 19, 2026  
**Agent:** Forge (MetaClaw AGI)  

---

## Overview

The **Pricing Engine** calculates dynamic truffle prices based on:
- Base market rates per truffle type
- Seasonal availability (scarcity premiums)
- Volume discounts for bulk orders
- Quality tier adjustments
- Geographic shipping costs

This replaces hardcoded prices with a realistic market model that responds to seasonality and market conditions.

---

## Architecture

```
pricing_engine.py (standalone module)
    ↓
agents/scanner.py (imports and uses)
    ↓
orchestrator.py / foundation-agent.py (consumes results)
```

The pricing engine is a **pure calculation module** — no external API calls, no state, just math.

---

## Truffle Types Supported

| Type | Species Name | Peak Season | Base Price (€/kg) |
|------|--------------|-------------|-------------------|
| White | Tuber magnatum | Oct-Dec | €2,400 |
| Black Winter | Tuber melanosporum | Nov-Mar | €1,200 |
| Black Summer | Tuber aestivum | May-Sep | €400 |
| Burgundy | Tuber uncinatum | Sep-Jan | €600 |

---

## Pricing Components

### 1. Base Price
Market average for peak season, per kilogram.

### 2. Seasonal Multiplier
Month-specific scarcity/abundance factor:
- **1.0** = Peak season (best availability + prices)
- **1.2-1.3** = Late season (slight premium)
- **2.0** = Off-season (limited fresh stock)
- **3.0** = Deep off-season (frozen only, extreme premium)

**Example:** White truffle in July = 3.0x multiplier (€2,400 → €7,200/kg)

### 3. Quality Tier
Rating-based price adjustment:
- **5.0/5** → 1.3x (premium suppliers like Tartufi Morra)
- **4.0/5** → 1.0x (standard quality)
- **3.0/5** → 0.7x (budget tier)
- **2.5/5** → 0.55x (entry-level)

### 4. Volume Discount
Bulk order discounts:
- **5+ kg** → 15% off
- **2+ kg** → 10% off
- **1+ kg** → 5% off
- **500g+** → 2% off

### 5. Shipping Cost
Zone-based flat rates:
- **Same city** → €15 (same-day delivery)
- **Regional** → €25 (within Piemonte, Lombardy, etc.)
- **National** → €40 (anywhere in Italy)
- **International** → €80 (EU cross-border)

---

## Formula

```
Adjusted Price/kg = Base Price × Seasonal Mult × Quality Mult

Subtotal = (Adjusted Price/kg × Quantity) × (1 - Volume Discount)

Total = Subtotal + Shipping
```

---

## Example Calculations

### Example 1: Peak Season White Truffle (Premium)
- **Input:** 500g white truffle, November, 5.0/5 quality, regional delivery
- **Calculation:**
  - Base: €2,400/kg
  - Seasonal: x1.0 (Nov = peak)
  - Quality: x1.3 (premium)
  - Adjusted: €3,120/kg
  - Subtotal: €3,120 × 0.5kg = €1,560
  - Volume discount: -2% = €1,528.80
  - Shipping: €25
  - **Total: €1,553.80**

### Example 2: Off-Season White Truffle (Standard)
- **Input:** 1kg white truffle, July, 4.0/5 quality, national delivery
- **Calculation:**
  - Base: €2,400/kg
  - Seasonal: x3.0 (Jul = deep off-season)
  - Quality: x1.0 (standard)
  - Adjusted: €7,200/kg
  - Subtotal: €7,200 × 1kg = €7,200
  - Volume discount: -5% = €6,840
  - Shipping: €40
  - **Total: €6,880.00**
- **Insight:** July is DEEP OFF-SEASON for White — fresh stock nearly impossible, 3.0x premium or frozen only.

### Example 3: Bulk Black Winter Truffle (Mid-Tier)
- **Input:** 2kg black winter truffle, January, 3.5/5 quality, same city
- **Calculation:**
  - Base: €1,200/kg
  - Seasonal: x1.0 (Jan = peak)
  - Quality: x0.85 (mid-tier)
  - Adjusted: €1,020/kg
  - Subtotal: €1,020 × 2kg = €2,040
  - Volume discount: -10% = €1,836
  - Shipping: €15
  - **Total: €1,851.00**

### Example 4: Budget Summer Truffle
- **Input:** 200g black summer truffle, August, 3.0/5 quality, regional
- **Calculation:**
  - Base: €400/kg
  - Seasonal: x1.0 (Aug = peak)
  - Quality: x0.7 (budget)
  - Adjusted: €280/kg
  - Subtotal: €280 × 0.2kg = €56
  - Volume discount: none (under 500g)
  - Shipping: €25
  - **Total: €81.00**

---

## Integration with Scanner Agent

The `ScannerAgent` now uses the pricing engine for all calculations:

1. **Species mapping:** `Tuber melanosporum` → `"black_winter"`
2. **Quality from supplier ratings:** 4.6/5 → quality_multiplier 1.15x
3. **Shipping zone inference:** "Milan, Italy" → `"regional"`
4. **Current month:** Automatically uses today's date for seasonal adjustments

**Before (hardcoded):**
```python
base_cost = (item["price_per_kg"] * quantity_g) / 1000
shipping_cost = 15
total = base_cost + shipping_cost
```

**After (dynamic):**
```python
result = self.pricing_engine.calculate_price(
    truffle_type="black_winter",
    quantity_g=500,
    quality_rating=4.6,
    month=None,  # Current month
    shipping_zone="regional"
)
total = result["total_cost"]
```

---

## CLI Testing

### Test Pricing Engine Standalone
```bash
cd /Users/meta-claw/MetaClaw/unchained
python3 pricing_engine.py
```

**Output:**
- 4 test cases with full breakdowns
- Seasonal insights (e.g., "July is DEEP OFF-SEASON for White")

### Test Scanner Integration
```bash
python3 agents/scanner.py
```

**Output:**
- Search for 500g black winter truffle in Milan
- Returns 3 suppliers with dynamic pricing
- Quality-adjusted prices (4.3/5 = cheaper, 4.9/5 = premium)

---

## Use Cases in Demo Queries

### Query 1: Budget-Constrained White Truffle
"Find 500g white truffle, Milan area, budget under €1,200 total, delivery within 3 days"

- Pricing engine ensures realistic market prices
- Seasonal multiplier applies (if demo in March = off-season for white)
- Filters for options under budget
- Volume discount applies (2% for 500g)

### Query 2: Premium Black Truffle
"Find highest quality black truffle, 200g, Turin, price not important, same day delivery"

- Quality multiplier 1.3x for 5.0/5 suppliers
- Same-city shipping (€15)
- No budget constraint
- Returns premium suppliers first

### Query 3: Bulk Order
"Need 2 kg black truffle for restaurant, Florence, delivery by Friday, certification required"

- 10% volume discount (2kg tier)
- Quality-adjusted pricing (4.9/5 = higher cost)
- National shipping (€40)
- Certification flag separate from pricing

### Query 5: Seasonal Edge Case
"Looking for white truffle in July, 1 kg, Rome, willing to pay premium for availability"

- 3.0x seasonal multiplier (July = deep off-season)
- Pricing engine returns €6,880 for 1kg standard quality
- Recommender explains scarcity and suggests alternatives:
  - Pre-order for October (€2,500-3,000 range)
  - Summer truffle instead (€400/kg base)
  - Frozen white truffle (discounted)

---

## Future Enhancements (Post-Hackathon)

### Market Data Integration
Replace static base prices with live market data:
- Scrape truffle auction sites (e.g., Alba Truffle Market)
- API from commodity trading platforms
- Update prices weekly during peak season

### Dynamic Shipping Costs
Replace flat rates with carrier APIs:
- UPS/DHL pricing API
- Distance-based calculation
- Same-day courier services (Glovo, Deliveroo)

### Currency Support
Add multi-currency pricing:
- USD, GBP, CHF
- Real-time exchange rates
- Region-specific VAT handling

### Supplier-Specific Premiums
- Brand premium for Tartufi Morra (+10%)
- Certification premium for DOP/IGP (+5%)
- Organic certification (+8%)

### AI-Driven Price Prediction
Train a model on historical truffle prices:
- Predict next month's prices
- Alert buyers to upcoming scarcity
- Suggest optimal purchase timing

---

## Technical Details

### Dependencies
- **Python 3.8+**
- **Standard library only** (no external packages)
- `datetime` for month detection
- `typing` for type hints

### Performance
- **O(1)** calculation time (pure arithmetic)
- **No I/O** — all calculations in-memory
- **Thread-safe** — no shared state

### Error Handling
- Unknown truffle types → raises `ValueError`
- Invalid quality ratings → clamped to 2.5-5.0 range
- Missing month → defaults to current month

---

## Files Modified

1. **`pricing_engine.py`** (new file, 11 KB)
   - Standalone pricing module
   - 4 test cases with full output

2. **`agents/scanner.py`** (updated)
   - Added `from pricing_engine import PricingEngine`
   - Added `SPECIES_TYPE_MAP` for species → type conversion
   - Updated `_calculate_cost()` to use pricing engine
   - Added CLI test runner

3. **`PRICING-ENGINE-DOCS.md`** (this file)
   - Full documentation of pricing model
   - Example calculations
   - Integration guide

---

## Testing Checklist

- [x] Pricing engine standalone runs (4 test cases pass)
- [x] Scanner integration works (500g black truffle, Milan)
- [x] Seasonal multipliers apply correctly (July white = 3.0x)
- [x] Quality tiers adjust prices (4.3/5 vs 4.9/5)
- [x] Volume discounts calculate (2kg → 10% off)
- [x] Shipping zones infer correctly (Milan → regional)
- [x] Price breakdowns are human-readable
- [x] Seasonal insights explain market conditions

---

**Status:** Complete ✅  
**Next Steps:**
1. Test with all 5 demo queries (test-queries.md)
2. Update foundation-agent.py to use scanner (already done)
3. Add pricing breakdown to recommender output
4. Demo seasonal edge case (Query 5) for judges

---

**Built for:** UNCHAINED Hackathon 2026  
**Created:** March 19, 2026 19:20 GMT+1  
**Agent:** Forge (MetaClaw AGI)
