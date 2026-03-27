# Phase 8 — UI Overhaul

**Date:** 2026-03-21
**Status:** COMPLETE

---

## Problem

1. **Demo buttons were fake** — `onclick="alert('Action: approve')"` showed a browser popup, no real action
2. **Views didn't sync** — approving an order in Orders view didn't update Alerts view
3. **No cascade visible** — human clicks approve, nothing happens
4. **No FX exposure card** — compliance renderer didn't handle `fx_exposure` check type
5. **No invoices view** — view 2 was not implemented
6. **Demo query was domestic** — Bergamo, Italy — no tariff/FX triggers

## Solution

### 8.1 Fix Demo Action Buttons

Before:
```javascript
`<button onclick="alert('Action: ${opt}')">${formatOptionLabel(opt)}</button>`
```

After:
```javascript
`<button onclick="handleDemoAction('${orderId}', '${opt}')">${formatOptionLabel(opt)}</button>`
```

`handleDemoAction()`:
1. Shows "Human decided: Hedge — cascading to agents..." with spinner
2. Calls `POST /api/orders/{orderId}/approve` with decision
3. Removes loading indicator
4. Renders cascade results via `renderCascadeResults()`
5. Calls `refreshAllViews()`

### 8.2 Cascade Result Rendering

`renderCascadeResults(data, container)` shows:
- **Stock update card**: product_id, old_stock → new_stock (-quantity)
- **Invoice card**: reuses `renderInvoiceResult()` — invoice ID, total, due date
- **Compliance card**: reuses `renderComplianceResult()` — includes FX exposure
- **Anomaly card**: reuses `renderAnomalyResult()` — score, severity
- **New alerts**: list of alerts created during cascade
- **Summary line**: "Cascade complete. Order invoiced. 2 stock update(s). 1 new alert(s)."

### 8.3 FX Exposure Card in Compliance Renderer

Special rendering for `check === 'fx_exposure'`:
```
✗ FX Exposure (USD)
  Rate: 1.08 | Order value: USD 9,126.00
  Volatility: medium | Trend: weakening
  Risk: EUR 422.50 — CFO decision required
  USD weakening vs EUR... Recommend forward contract.
```

Risk color: red if requires_human, amber if warning.

### 8.4 Cross-View Sync

`refreshAllViews()` called after every action:
- Refreshes alert badge count
- Refreshes agent bar
- Reloads active view (orders/alerts/agent log)

### 8.5 Toast Notifications

`showToast(message)`:
- Green accent, bottom-right
- Animated fade-in/out (300ms)
- Auto-dismiss after 3 seconds
- Shown after: approve order, reject order, resolve alert

### 8.6 Invoices View

- New nav button (€ icon)
- Table: Invoice ID, Order, Client, Total, Status, Due Date
- Status badges: draft/issued/paid/overdue/overdue_critical
- Uses `GET /api/invoices` endpoint

### 8.7 Updated Demo Query

Before:
```
"Ristorante Da Vittorio needs 500g black winter truffle, delivery to Bergamo by March 25, budget EUR 600"
```

After:
```
"Four Seasons New York needs 300g white Alba truffle and 1kg black winter truffle, delivery to Manhattan by March 28, budget USD 4500"
```

This triggers:
- US tariff (12%, changed from 7%)
- FX exposure (USD, medium volatility, risk EUR 422.50)
- CITES export restriction (White Alba Truffle)
- Out-of-stock flag (if stock insufficient)

### Verification

| Test | Result |
|------|--------|
| Demo buttons call real API | PASS |
| Cascade shows stock, invoice, compliance | PASS |
| FX exposure card renders in compliance | PASS |
| Cross-view sync after approve | PASS |
| Toast notifications appear | PASS |
| Invoices view loads | PASS |
| US demo query triggers tariff + FX | PASS |

### Files Changed

| File | Change |
|------|--------|
| `demo-ui/app.js` | `handleDemoAction()`, `renderCascadeResults()`, updated `renderComplianceResult()`, `refreshAllViews()`, `showToast()`, `loadInvoices()`, updated `DEMO_QUERY` |
| `demo-ui/index.html` | Added invoices nav button, view-invoices div |
| `demo-ui/styles.css` | .toast-notification, .cascade-indicator, .invoices-table |
