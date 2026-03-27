# Phase 3: UI Build — Test Notes

## Files Modified
- `demo-ui/index.html` — Full rewrite (dashboard shell, 5 views, sidebar nav)
- `demo-ui/styles.css` — Full rewrite (dark theme design system, all components)
- `demo-ui/app.js` — New file (replaces script.js)
- `demo-ui/script.js` — Deleted

## Views Built
1. **Live Demo (View 5)** — Default view. Textarea + pipeline visualization + sequential animation + result cards
2. **Alerts & Decisions (View 3)** — Fetches /api/alerts, renders cards with action buttons, resolve flow
3. **Orders Pipeline (View 1)** — 4-column kanban (New/Processing/Review/Completed), approve/reject
4. **Agent Activity Log (View 4)** — Chronological log with color-coded agent badges
5. **Procurement (View 1B)** — Supplier match cards, alerts, scan button

## Testing Checklist
- [ ] Start server: `source venv/bin/activate && python3 server.py`
- [ ] Open http://localhost:8080 — Demo view loads by default
- [ ] Click "Load Demo Query" — textarea fills with demo order
- [ ] Click "Process Order" — pipeline boxes animate in sequence, result cards appear
- [ ] Switch to Alerts — 5 pending alerts render
- [ ] Click an alert action — card resolves and fades out
- [ ] Switch to Orders — orders grouped in kanban columns
- [ ] Approve/Reject on pending_review orders — status updates
- [ ] Switch to Agent Log — entries display with timestamps
- [ ] Agent bar footer updates every 5 seconds
- [ ] Responsive: sidebar collapses at 1024px, goes horizontal at 768px

## Design System
- Fonts: DM Sans (body) + JetBrains Mono (data/code)
- Dark theme: #0f1117 base
- Agent colors: Intake=blue, Invoice=green, Compliance=amber, Anomaly=red, Payment=purple
