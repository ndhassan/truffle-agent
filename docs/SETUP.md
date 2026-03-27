# UNCHAINED Hackathon — Team Setup Guide

**Last Updated:** March 16, 2026  
**Event Date:** March 21, 2026  
**Location:** Toolbox Coworking, Torino

---

## 🎯 Project Overview

**What we're building:** Multi-agent AI system for truffle market sourcing and price intelligence

**Why it wins:**
- 🤖 Real autonomous agents (not a chatbot wrapper)
- 🏪 Solves actual market opacity problem (€3B truffle industry)
- 📊 Scalable to other luxury markets (saffron, caviar, wagyu)
- 🇮🇹 Domain expert on team (truffle sector connections)

**Tech Stack:**
- Google ADK (Agent Development Kit) — multi-agent framework
- Gemini 2.0 Flash — LLM backbone
- Python 3.10+
- Google Cloud Platform (Vertex AI for deployment)

---

## 📋 Pre-Hackathon Checklist

### Everyone Must Complete (Before March 21)

- [ ] Clone this repo
- [ ] Install Python 3.10+
- [ ] Install dependencies (`pip install -r requirements.txt`)
- [ ] Get Gemini API key
- [ ] Test the foundation agent (run 3 queries successfully)
- [ ] Read BRIEF.md (full project context)
- [ ] Review truffle-market-research.md (domain knowledge)

### Optional (Nice to Have)

- [ ] Create GCP account (€250 free credits)
- [ ] Install Google Cloud CLI (`gcloud`)
- [ ] Test deployment to Cloud Run

---

## 🚀 Quick Start (5 Minutes)

### Step 1: Clone Repository

```bash
git clone <REPO_URL>
cd unchained-team-repo
```

### Step 2: Install Python Dependencies

**macOS/Linux:**
```bash
python3 -m venv venv
source venv/bin/activate
pip install -r requirements.txt
```

**Windows:**
```bash
python -m venv venv
venv\Scripts\activate
pip install -r requirements.txt
```

### Step 3: Get Gemini API Key

1. Go to: https://ai.google.dev/
2. Click "Get API Key"
3. Sign in with Google account
4. Create new API key (free tier: 60 requests/minute)
5. Copy the key

### Step 4: Set API Key

**macOS/Linux:**
```bash
export GOOGLE_API_KEY="your-gemini-api-key-here"
```

**Windows:**
```bash
set GOOGLE_API_KEY=your-gemini-api-key-here
```

**Make it permanent (macOS/Linux):**
```bash
echo 'export GOOGLE_API_KEY="your-key-here"' >> ~/.zshrc
source ~/.zshrc
```

**Make it permanent (Windows PowerShell):**
```powershell
[System.Environment]::SetEnvironmentVariable('GOOGLE_API_KEY', 'your-key-here', 'User')
```

### Step 5: Test the Agent

```bash
python foundation-agent.py "Find 100g black truffle, Turin delivery, under €150"
```

**Expected output:**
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
...
```

If you see this → ✅ **You're ready!**

---

## 🛠️ System Requirements

### Minimum

- Python 3.10 or higher
- 2 GB free disk space
- Internet connection
- Gemini API key (free tier is enough)

### Recommended

- Python 3.11+
- 4 GB RAM
- Google Cloud account (for deployment testing)
- VS Code or PyCharm (for code editing)

### Check Your Python Version

```bash
python3 --version
```

Should show: `Python 3.10.x` or higher

**If lower than 3.10:**

**macOS (Homebrew):**
```bash
brew install python@3.11
```

**Ubuntu/Debian:**
```bash
sudo apt update
sudo apt install python3.11 python3.11-venv
```

**Windows:**
Download from: https://www.python.org/downloads/

---

## 📁 Repository Structure

```
unchained-team-repo/
├── SETUP.md                     ← You are here
├── README.md                    ← Project documentation
├── BRIEF.md                     ← Full hackathon strategy
├── requirements.txt             ← Python dependencies
├── foundation-agent.py          ← Single agent (working prototype)
├── orchestrator.py              ← Multi-agent orchestrator (WIP)
├── mock-suppliers.json          ← Supplier database (15 suppliers)
├── truffle-market-research.md   ← Domain knowledge
├── agents/                      ← Multi-agent system (for MET-6)
│   ├── __init__.py
│   ├── scanner.py               ← Parallel search agent
│   ├── analyzer.py              ← Price analysis agent
│   └── recommender.py           ← Recommendation agent
└── test_orchestrator.sh         ← Test script
```

---

## 🧪 Testing Checklist

Run these queries to validate your setup:

### Test 1: Basic Query
```bash
python foundation-agent.py "Find 100g black truffle"
```
**Expected:** Returns 5 suppliers, sorted by score

---

### Test 2: Species Filter
```bash
python foundation-agent.py "Find white truffle, 50g"
```
**Expected:** Returns only white truffle options

---

### Test 3: Urgency Filter
```bash
python foundation-agent.py "Black truffle, 100g, same day delivery"
```
**Expected:** Recommends suppliers with 1-day delivery

---

### Test 4: Budget Constraint
```bash
python foundation-agent.py "Cheapest black truffle, 200g"
```
**Expected:** Recommends lowest-price option

---

### Test 5: JSON Output
```bash
python foundation-agent.py "Find 100g black truffle" && cat recommendation.json
```
**Expected:** Creates `recommendation.json` with structured data

---

## 🐛 Troubleshooting

### "GOOGLE_API_KEY not set"

**Problem:** Environment variable not configured

**Fix:**
```bash
export GOOGLE_API_KEY="your-key-here"
```

Test:
```bash
echo $GOOGLE_API_KEY
```
Should print your key.

---

### "No module named 'google.generativeai'"

**Problem:** Dependencies not installed

**Fix:**
```bash
pip install -r requirements.txt
```

Verify:
```bash
pip list | grep google
```
Should show `google-generativeai`.

---

### "Failed to parse Gemini response as JSON"

**Problem:** Gemini output format issue (rare)

**Fix:** Already handled in code, but if persistent:
1. Use `gemini-1.5-pro` instead of `flash` (edit `foundation-agent.py`, line ~20)
2. Check internet connection
3. Verify API key is valid

---

### "Python version too old"

**Problem:** Python < 3.10

**Fix:** Install Python 3.11+ (see System Requirements section above)

---

### Windows: "python3: command not found"

**Problem:** Windows uses `python` not `python3`

**Fix:** Replace all `python3` commands with `python`:
```bash
python --version
python -m venv venv
python foundation-agent.py "..."
```

---

## 🎓 Learning Resources

### Before Hackathon

1. **Read BRIEF.md** (30 min) — Full project strategy
2. **Read truffle-market-research.md** (15 min) — Domain knowledge
3. **Run all 5 test queries** (10 min) — Validate setup
4. **Review foundation-agent.py** (20 min) — Understand code flow

**Total prep time: ~75 minutes**

### Optional Deep Dive

- [Google ADK Documentation](https://cloud.google.com/adk)
- [Gemini API Guide](https://ai.google.dev/docs)
- [Multi-Agent Patterns](https://cloud.google.com/architecture/agents)
- [Vertex AI Agent Engine](https://cloud.google.com/vertex-ai/docs/agents)

---

## 🏆 Hackathon Day Strategy

### Timeline (March 21)

| Time | Task | Who |
|------|------|-----|
| 9:00-9:30 | Check-in, opening | Everyone |
| 9:30-11:00 | Listen for challenge constraints | Everyone |
| 11:00-14:00 | Code enhancements | Hassan (lead), others support |
| 14:00-15:30 | UI polish, integration | Team split |
| 15:30-16:30 | Testing, error handling | Everyone |
| 16:30-17:00 | Pitch prep, rehearsal | Everyone |
| 17:00 | Submit | - |
| 18:00 | Present | Hassan (primary), others backup |

### What to Bring

- Laptop (fully charged)
- Power adapter
- This repo (cloned + tested locally)
- Gemini API key (saved in notes)
- Phone charger
- Water bottle
- Notebook + pen (for judging feedback)

### On the Day

1. **Clone repo fresh** (don't risk untested local changes)
2. **Verify API key works** (run 1 test query)
3. **Listen to challenge specifics** (adapt if needed)
4. **Focus on one flow** (better to have 1 bulletproof demo than 5 buggy features)
5. **Test every 30 minutes** (catch bugs early)
6. **Prepare backup demo video** (if live demo fails)

---

## 🎤 Pitch Structure (3 min talk + 2 min demo)

### 1. Problem (30 sec)
"The truffle market is a €3 billion industry with zero price transparency. Buyers must contact 5-10 suppliers just to understand availability and pricing."

### 2. Solution (30 sec)
"We built an autonomous multi-agent system that searches, analyzes, and recommends the best truffle deals in seconds."

### 3. Architecture (30 sec)
"Four specialized agents work in parallel: Scanner finds suppliers, Analyzer compares prices and quality, Recommender generates personalized suggestions, and Orchestrator manages the workflow."

### 4. Live Demo (90 sec)
```
Query: "Find 1 kg white truffle, Milan delivery, budget €2,500"
→ Agent searches 15 suppliers in parallel
→ Filters by location, budget, availability
→ Scores by quality, price, delivery speed
→ Recommends top 3 options with reasoning
```

### 5. Scale (30 sec)
"Today truffles. Tomorrow saffron, caviar, wagyu — any opaque luxury market. This is a $10B+ opportunity."

---

## 📞 Team Contacts

**Hassan:** [Your contact]  
**Teammate 1 (Lebanese):** [Contact]  
**Teammate 2 (Italian):** [Contact]

**Emergency Contact (Event Organizers):**  
unchained@jetop.com

---

## ✅ Final Checklist (Night Before)

- [ ] Repo cloned and tested on your laptop
- [ ] All 5 test queries run successfully
- [ ] API key saved (not just in terminal)
- [ ] Laptop charged
- [ ] Read BRIEF.md + truffle research
- [ ] Know your role in the pitch
- [ ] Sleep 7+ hours (seriously)

---

**Questions?** Ask in team chat or email Hassan.

**Good luck! 🍄🏆**
