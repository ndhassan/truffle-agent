# Data Cross-Reference Map
**Phase 1 — Synthetic Data Relationships**

## Entity Relationship Overview

```
clients.json (8)
  │
  ├── orders.json (15) ──── items ──── catalog.json (6)
  │     │
  │     └── invoices.json (10)
  │           │
  │           └── payments.json (8)
  │
  └── suppliers.json (10)

agent_log.json (10) ── references ── orders + invoices
```

## Client-to-Order Mapping

| Client | Tier | Orders | Statuses |
|--------|------|--------|----------|
| CLI-001 Da Vittorio | B | ORD-0141, 0147 | delivered, approved |
| CLI-002 Le Sirenuse | A | ORD-0143, 0152 | invoiced, new |
| CLI-003 Gucci Osteria | A | ORD-0144, 0151 | invoiced, new |
| CLI-004 Four Seasons | A | ORD-0140, 0146, 0153 | delivered, approved, new |
| CLI-005 Cipriani | B | ORD-0148 | pending_review (volume_spike) |
| CLI-006 Eataly | B | ORD-0142, 0150 | invoiced, processing |
| CLI-007 Rinaldi UK | C | ORD-0145, 0154 | invoiced, rejected |
| CLI-008 Noma | C | ORD-0149 | pending_review (new_client) |

## Invoice-to-Payment Mapping

| Invoice | Client | Status | Amount | Payment |
|---------|--------|--------|--------|---------|
| INV-0078 | Four Seasons | paid | 2028.25 | PAY-0030 matched |
| INV-0079 | Da Vittorio | paid | 463.96 | PAY-0031 matched |
| INV-0080 | Eataly | issued | 3281.80 | PAY-0034 matched |
| INV-0081 | Le Sirenuse | paid | 1286.49 | PAY-0032 matched |
| INV-0082 | Gucci Osteria | paid | 1587.83 | PAY-0033 matched |
| INV-0083 | Rinaldi UK | issued | 2985.00 | — |
| INV-0084 | Le Sirenuse | overdue 12d | 1819.63 | PAY-0035 partial (900) |
| INV-0085 | Eataly | overdue 7d | 1464.00 | PAY-0037 pending |
| INV-0086 | Gucci Osteria | critical 35d | 2404.93 | — |
| INV-0087 | Four Seasons | draft | 591.09 | — |

Unmatched: PAY-0036 (EUR 750, unknown ref)

## Demo Scenarios Enabled by Data

1. **New order processing**: 3 "new" orders ready for OrderIntakeAgent
2. **Volume spike alert**: ORD-0148 (Cipriani 3.2x avg) shows AnomalyDetector
3. **New client review**: ORD-0149 (Noma, first order) shows human checkpoint
4. **UK export compliance**: ORD-0145 triggers post-Brexit tariff warning
5. **Overdue escalation**: INV-0086 Gucci Osteria 35 days critical
6. **VIP overdue**: INV-0084 Le Sirenuse 12 days (human call needed)
7. **Unmatched payment**: PAY-0036 needs manual investigation
8. **Supplier cert expired**: SUP-005 PDO Alba expired, SUP-010 EU Organic expired
9. **Cert expiring soon**: SUP-007 EU Organic expires in 20 days
