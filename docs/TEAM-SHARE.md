# 🚀 Team Sharing Instructions

**Created:** March 16, 2026  
**For:** UNCHAINED Hackathon Team

---

## 📦 What's Ready

✅ Complete repository with:
- Working foundation agent (tested)
- Full setup guide (SETUP.md)
- Hackathon strategy (BRIEF.md)
- Domain research (truffle market data)
- Mock supplier database
- Requirements.txt
- .gitignore (protects secrets)

**Location:** `/Users/meta-claw/MetaClaw/unchained-team-repo`

---

## 🔗 How to Share

### Option 1: GitHub (Recommended)

1. **Create new GitHub repo:**
   ```bash
   # On GitHub.com, create new repo: "unchained-hackathon"
   # Copy the remote URL (e.g., git@github.com:username/unchained-hackathon.git)
   ```

2. **Push repository:**
   ```bash
   cd ~/MetaClaw/unchained-team-repo
   git remote add origin git@github.com:YOUR_USERNAME/unchained-hackathon.git
   git push -u origin main
   ```

3. **Share with team:**
   - Send them the GitHub URL
   - Add teammates as collaborators (Settings → Collaborators)
   - They clone: `git clone <REPO_URL>`

---

### Option 2: GitLab/Bitbucket

Same as GitHub but use GitLab/Bitbucket instead.

---

### Option 3: Zip File (If no GitHub access)

```bash
cd ~/MetaClaw
tar -czf unchained-team-repo.tar.gz unchained-team-repo/
# Share via Google Drive, Dropbox, WeTransfer, etc.
```

Teammates extract:
```bash
tar -xzf unchained-team-repo.tar.gz
cd unchained-team-repo
```

---

## 📧 Message Template for Team

Copy/paste this:

---

**Subject:** UNCHAINED Hackathon — Repo Ready 🍄

Hey team,

Repository is ready for the hackathon! 🎉

**Repo URL:** [INSERT_GITHUB_URL]

**What you need to do:**

1. Clone the repo
2. Install Python 3.10+ (if you don't have it)
3. Follow SETUP.md (5 minutes)
4. Get a free Gemini API key: https://ai.google.dev/
5. Run 5 test queries (see SETUP.md)
6. Read BRIEF.md (30 min) — our full strategy

**Test that it works:**
```bash
python foundation-agent.py "Find 100g black truffle, Turin, under €150"
```

If you see a recommendation → you're ready! ✅

**Questions?** Reply to this or message me.

**Deadline:** Test everything by March 19 (2 days before hackathon).

See you at Toolbox Coworking on March 21!

— Hassan

---

## ✅ Pre-Share Checklist

Before pushing to GitHub:

- [x] No API keys in code (checked — using environment variables)
- [x] .gitignore protects secrets (yes — .env, *.key, credentials.json)
- [x] README.md is clear (yes — comprehensive)
- [x] SETUP.md has step-by-step instructions (yes — tested)
- [x] Foundation agent tested (yes — working)
- [x] requirements.txt complete (yes)
- [ ] GitHub repo created (you need to do this)
- [ ] Remote added and pushed (you need to do this)

---

## 🎯 Next Steps (After Sharing)

1. **Wait for teammates to clone and test**
2. **Answer any setup questions**
3. **Assign roles:**
   - Hassan: Lead developer (architecture, agents)
   - Teammate 1 (Lebanese): Domain expert (data, pitch validation)
   - Teammate 2 (Italian): UI/testing/presentation support
4. **Schedule pitch rehearsal** (before March 21)
5. **Complete multi-agent orchestrator** (MET-6, deadline March 19)

---

## 🐛 Common Issues (Be Ready to Help)

### "Python too old"
→ Install Python 3.11: `brew install python@3.11` (macOS)

### "GOOGLE_API_KEY not set"
→ `export GOOGLE_API_KEY="their-key-here"`

### "No module named 'google.generativeai'"
→ `pip install -r requirements.txt`

### Windows: "python3: command not found"
→ Use `python` instead of `python3`

---

**Good luck! 🍄🏆**
