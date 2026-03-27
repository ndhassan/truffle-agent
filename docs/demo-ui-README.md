# 🍄 Truffle Sourcing Agent — Demo UI

**Standalone web interface for the UNCHAINED Hackathon pitch**

---

## 📋 What This Is

A clean, professional demo UI that showcases the truffle sourcing agent system for the hackathon presentation on **March 21, 2026**.

### Features
- ✅ **Natural language query input** — users type requests in plain English
- ✅ **Simulated multi-agent workflow** — shows Scanner → Analyzer → Recommender in action
- ✅ **Top recommendation display** — clear winner with full stats and reasoning
- ✅ **Alternative options** — 2-3 backup suppliers with trade-offs explained
- ✅ **Agent reasoning transparency** — shows how decisions were made
- ✅ **Fully offline** — no server needed, works from `file://` for reliability
- ✅ **Mobile responsive** — adapts to laptop screen or projector

---

## 🚀 How to Use

### Option 1: Open in Browser (Simplest)
```bash
open demo-ui/index.html
```

### Option 2: Local Server (if needed)
```bash
cd demo-ui
python3 -m http.server 8000
# Then open: http://localhost:8000
```

### Option 3: During Presentation
1. Open `index.html` in full-screen browser
2. Click **"Load Demo Query"** — fills the example query
3. Click **"Search Suppliers"** — triggers 5-second workflow simulation
4. Results appear with:
   - **Top recommendation** (Tartufi Morra from Alba)
   - **2 alternatives** (Urbani Tartufi, Local Milano)
   - **Agent reasoning** (how it analyzed the query)

---

## 🎯 Pitch Integration

This UI matches the **3-minute pitch script** in `PITCH-SCRIPT-3MIN.md`:

| Pitch Section | UI Component |
|---------------|--------------|
| **Demo query** | Pre-loaded: "Find 1 kg white truffle..." |
| **Agent workflow** | Loading animation shows Scanner → Analyzer → Recommender |
| **Results table** | Top recommendation card with 6 stats |
| **Recommendation** | Tartufi Morra (€2,200/kg, 5.0/5, 24h delivery) |
| **Alternative** | Urbani Tartufi (€1,950/kg if 48h wait is OK) |
| **Reasoning** | Agent reasoning box explains decision logic |

---

## 🛠️ Technical Details

### Stack
- **Pure HTML/CSS/JavaScript** — no frameworks, no build step
- **Offline-first** — hardcoded demo data in `script.js`
- **Gradient design** — purple gradient matching truffle luxury brand feel
- **Responsive grid** — adapts to screen size

### Files
```
demo-ui/
├── index.html       # Structure and content
├── styles.css       # Design and layout
├── script.js        # Demo logic and data
└── README.md        # This file
```

### Demo Data
Currently uses **hardcoded results** from `PITCH-SCRIPT-3MIN.md`:
- **Top:** Tartufi Morra (Alba) — €2,200/kg, 5.0/5, 24h
- **Alt 1:** Urbani Tartufi (Umbria) — €1,950/kg, 4.5/5, 48h
- **Alt 2:** Local Milano — €2,450/kg, 4.0/5, same day

To connect to real agent backend (future):
- Replace `DEMO_RESULTS` in `script.js` with API call
- Add endpoint: `POST /api/query` with `{query: "..."}`
- Parse response into same data structure

---

## ✅ Pre-Hackathon Checklist

### Before March 21
- [ ] Test on presentation laptop
- [ ] Test on venue projector (if possible)
- [ ] Screenshot results as backup (in case demo fails)
- [ ] Print or save this README for reference
- [ ] Rehearse narration while clicking through UI

### Day-of Setup
- [ ] Open in Chrome/Safari (avoid Firefox compatibility issues)
- [ ] Full-screen mode (F11 or Cmd+Shift+F)
- [ ] Test click flow: Load Demo → Search → Results
- [ ] Close unnecessary tabs/windows
- [ ] Disable notifications
- [ ] Charge laptop fully

---

## 🎨 Design Choices

### Color Palette
- **Primary gradient:** Purple (#667eea → #764ba2) — luxury, premium feel
- **Background:** White cards on gradient — clean, modern
- **Accents:** Gold badges (🏆), green check marks, blue info boxes

### Typography
- **Headers:** Large, bold, confident
- **Stats:** Big numbers, easy to read from back row
- **Reasoning:** Clear paragraphs, bullet points for scanning

### UX Flow
1. **Input** — familiar textarea (like Google search)
2. **Loading** — transparent status updates (builds trust)
3. **Results** — top choice first (decision-making hierarchy)
4. **Alternatives** — trade-offs explained (not a black box)

---

## 🔄 Future Enhancements (Post-Hackathon)

If this becomes a real product:

### Phase 1: Live Backend
- Connect to Google ADK orchestrator agent
- Real supplier database queries
- Live pricing updates

### Phase 2: User Features
- Save search history
- Email/SMS alerts for price drops
- Supplier comparison tool
- Export results as PDF

### Phase 3: Supplier Portal
- Suppliers can update their listings
- Automated inventory sync
- Analytics dashboard for suppliers

---

## 📊 Performance

- **Load time:** < 0.5s (no external dependencies)
- **Demo duration:** 5 seconds (simulated agent work)
- **File size:** ~18 KB total (3 files)
- **Browser support:** Chrome, Safari, Edge (not tested on Firefox/IE)

---

## 🐛 Troubleshooting

### Demo doesn't load
- Check browser console for errors
- Make sure all 3 files are in same directory
- Try opening in different browser

### Styles look broken
- Verify `styles.css` is in same folder as `index.html`
- Clear browser cache (Cmd+Shift+R)

### Button doesn't work
- Check browser console
- Verify `script.js` is loaded
- Try reloading page

---

## 🏆 Success Criteria

This UI helps win if it shows:

**La Logica (Logic):**
- Multi-agent workflow visible in loading states
- Decision criteria transparent in reasoning box

**L'Impatto (Impact):**
- Solves real problem (opaque pricing → clear recommendations)
- Saves time (5 seconds vs hours of manual calls)

**L'Interfaccia (Interface):**
- Non-technical user can understand it
- Natural language input (no forms or dropdowns)
- Clear visual hierarchy (top choice obvious)

---

**Built for UNCHAINED Hackathon 2026 | Toolbox Coworking, Torino**
