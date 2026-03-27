# Phase 7 — FX Exposure

**Date:** 2026-03-21
**Status:** COMPLETE

---

## Problem

Export orders in non-EUR currencies (USD, GBP, JPY, CHF) create FX risk. A US order for EUR 3,500 billed in USD has medium volatility — the EUR/USD rate could move 5% in 30 days, exposing EUR 175 of margin risk.

The ComplianceCheckerAgent had tariff and certification checks but no currency exposure analysis.

## Solution

Added `check_fx_exposure()` method to `ComplianceCheckerAgent`. This is NOT a new agent — it belongs in compliance because:
- It triggers only on export orders (same condition as tariffs)
- It uses the same input (destination + order total)
- It produces the same output type (flag + human decision required)

### FX Constants

```python
FX_RATES = {
    "USD": {"rate": 1.08, "30d_volatility": "medium", "trend": "weakening"},
    "GBP": {"rate": 0.86, "30d_volatility": "low",    "trend": "stable"},
    "JPY": {"rate": 162.5, "30d_volatility": "high",  "trend": "volatile"},
    "CHF": {"rate": 0.97, "30d_volatility": "low",    "trend": "stable"},
}

VOLATILITY_BUFFER = {"low": 0.02, "medium": 0.05, "high": 0.10}
```

### Escalation Rules

| Condition | Action | requires_human |
|-----------|--------|----------------|
| EUR/domestic destination | Skip (no FX exposure) | — |
| JPY (any amount) | Always escalate (volatile) | True |
| fx_risk >= EUR 50 AND order >= EUR 2,000 | CFO hedge decision | True |
| fx_risk >= EUR 50 AND order < EUR 2,000 | Warning, monitor | False |
| fx_risk < EUR 50 | Log only | False |

### Human Peer: CFO

**Agent does:**
- Calculates FX exposure on every non-EUR export order
- Flags significant exposure automatically
- Provides trend context (strengthening / weakening / volatile)
- Recommends hedging instrument type

**Human (CFO) does:**
- Decides whether to hedge or accept the risk
- Selects the specific hedging instrument and counterparty
- Sets company-level FX policy

### Updated ALERT_OPTIONS

```python
"ComplianceChecker": ["absorb_risk", "hedge", "adjust_pricing", "hold_shipment"]
```

### Demo Moment

US order (EUR 3,500) shows:
```
Tariff: 12% applied. Impact: EUR 420.
FX Exposure: USD weakening vs EUR (medium volatility).
Estimated risk: EUR 175.
Decision required: CFO
    [Absorb Risk]  [Hedge]  [Adjust Pricing]  [Hold Shipment]
```

### US City Detection

Added to `get_destination_region()` in `agents/utils.py`:
- Manhattan, New York, Los Angeles, Chicago, Miami, San Francisco, Boston, Washington, Houston, Seattle → "US" region

### Verification

```
FX US (EUR 3500): currency=USD risk=175.0 human=True ✓
FX domestic:      skipped ✓
FX JPY (EUR 500): always human=True ✓
FX GBP (EUR 800): risk=16.0 human=False ✓
```

### Distribution Type & Incoterms

Also added to ComplianceCheckerAgent output:

| Region | Distribution Type | Incoterms |
|--------|------------------|-----------|
| Domestic (Italy) | domestic_courier | DDP (Delivered Duty Paid) |
| EU | EU_freight | DAP (Delivered At Place) |
| US | international_air | DAP |
| UK | international_air | DAP |
| Japan | international_air | EXW (Ex Works — buyer handles complex JP regs) |
| Switzerland | EU_freight | DAP |
| Other international | international_air | EXW |

These appear in the compliance result as:
- `distribution_type`: routing method for the shipment
- `incoterms_suggestion`: recommended trade terms for the invoice
- A `distribution_routing` check entry in the checks list

### Files Changed

| File | Change |
|------|--------|
| `agents/compliance_checker.py` | Added FX_RATES, REGION_CURRENCY, VOLATILITY_BUFFER, DISTRIBUTION_TYPE, INCOTERMS, `check_fx_exposure()`, integrated into `check()` |
| `orchestrator.py` | Updated ALERT_OPTIONS for ComplianceChecker |
| `agents/utils.py` | Added US city detection in `get_destination_region()` |
