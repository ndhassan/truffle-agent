# Phase 1 Build Notes
**Date:** 2026-03-21
**Status:** Complete

## What Was Built

### Data Files (7 files in data/)
| File | Records | Key Design Decisions |
|------|---------|---------------------|
| clients.json | 8 | CLI-008 (Noma) is new client with 0 history — triggers anomaly/escalation flags |
| catalog.json | 6 | CAT-001 White Alba stock at 800g — enables out-of-stock demo scenario |
| suppliers.json | 10 | SUP-005 has expired PDO cert, SUP-007 cert expiring in 20 days |
| orders.json | 15 | ORD-0148 volume spike (3.2x), ORD-0149 new client flag |
| invoices.json | 10 | INV-0084 overdue 12d Le Sirenuse, INV-0086 critical 35d Gucci Osteria |
| payments.json | 8 | PAY-0036 unmatched (EUR 750 unknown ref), PAY-0035 partial payment |
| agent_log.json | 10 | Pre-seeded morning activity from 09:00-10:03 |

### Agents (6 files in agents/)
| Agent | Gemini? | Lines | Escalation Triggers |
|-------|---------|-------|-------------------|
| OrderIntakeAgent | Yes | ~230 | New client, >5K EUR, >3x avg value, <24h delivery, out of stock |
| InvoiceGeneratorAgent | No | ~155 | Discount >10% |
| ComplianceCheckerAgent | No | ~165 | Tariff impact >50 EUR, expired cert, export restrictions |
| AnomalyDetectorAgent | No | ~200 | Score >0.4 medium, >0.7 high |
| PaymentTrackerAgent | Yes | ~210 | VIP overdue, critical >30d, unmatched payment |
| ProcurementAgent | Yes | ~300 | Always (human negotiates) |

### Shared Module
- `agents/utils.py` — load_data, strip_json_fences, generate_id, fuzzy_match_client, get_destination_region

## Issues Found & Fixed During QA

| Issue | Severity | Resolution |
|-------|----------|------------|
| `__init__.py` import crash (scanner.py -> pricing_engine.py) | HIGH | Wrapped old imports in try/except |
| INV-0078 tax off by EUR 0.20 | HIGH | Corrected: (1750-87.50)*0.22 = 365.75 |
| 3 invoices sharing order_ids | HIGH | Gave overdue invoices unique prior-window order IDs |
| INV-0085 due_date wrong for net_60 terms | HIGH | Fixed issue_date to 2026-01-13 |
| PAY-0034 "matched" but partial amount | HIGH | Fixed to full matched amount |
| OrderIntakeAgent fallback didn't return parse_error | HIGH | _extract_fallback now returns None |
| ComplianceChecker cert expiry was a no-op | HIGH | Implemented full expiry date checking |
| Unused imports (timedelta, strip_json_fences) | LOW | Removed |

## Testing Results

All agents tested standalone in fallback mode (no Gemini API key):
- OrderIntakeAgent: Returns parse_error with requires_human=true
- InvoiceGeneratorAgent: Correct tier pricing, 22% IVA, free shipping >500
- ComplianceCheckerAgent: Detects US tariff change (+5%), UK tariff (+8%), CITES restrictions
- AnomalyDetectorAgent: Detects 2.8x value spike for CLI-005
- PaymentTrackerAgent: Finds Le Sirenuse 12d overdue, Gucci Osteria 35d critical
- ProcurementAgent: Matches 4 species to suppliers, top match Giovanni Ferraro (0.945)

## Known Limitations

1. `google.generativeai` package is deprecated — consider switching to `google.genai`
2. Python 3.9 deprecation warnings from Google libraries
3. AnomalyDetector "qty > 3x avg" actually compares value (EUR), not quantity (grams) — intentional simplification
4. ComplianceChecker tariff impact threshold only checked for changed-rate regions
5. Catalog stock field uses `current_stock_g` for truffle oil (which is measured in ml)

## Files Created/Modified

```
agents/
  __init__.py          (modified — try/except old imports)
  utils.py             (NEW)
  order_intake.py      (filled stub)
  invoice_generator.py (filled stub)
  compliance_checker.py(filled stub)
  anomaly_detector.py  (filled stub)
  payment_tracker.py   (filled stub)
  procurement.py       (filled stub)

data/
  clients.json         (NEW — 8 clients)
  catalog.json         (NEW — 6 products)
  suppliers.json       (NEW — 10 suppliers)
  orders.json          (NEW — 15 orders)
  invoices.json        (NEW — 10 invoices)
  payments.json        (NEW — 8 payments)
  agent_log.json       (NEW — 10 log entries)
```

## Ready for Phase 2

Phase 2 dependencies satisfied:
- All 6 agents importable: `from agents import OrderIntakeAgent, ...`
- All data files loaded by agents on init
- Each agent returns dict with `requires_human` and `agent_reasoning`
- Gemini fallbacks work — demo can run without API key
