# UNCHAINED Demo UI — Deployment Options

**Task:** MET-122 "Deploy to Cloud Run"  
**Status:** Blocked on GCP configuration  
**Hackathon Date:** March 21, 2026 (2 days away)

---

## Current Situation

**What's ready:**
- ✅ Static demo UI (HTML/CSS/JS)
- ✅ Dockerfile created (nginx:alpine, port 8080)
- ✅ `.dockerignore` created

**What's blocking:**
- ❌ GCP not configured (`gcloud` not installed)
- ❌ Firebase CLI requires interactive login (not possible in agent mode)
- ❌ No GCP project created yet

---

## Deployment Options

### Option 1: Netlify Drop (FASTEST — 2 minutes) ⭐️

**Why:** Zero config, instant deploy, perfect for hackathon demo

**Steps:**
1. Visit https://app.netlify.com/drop
2. Drag `/Users/meta-claw/MetaClaw/unchained/demo-ui/` folder onto page
3. Get instant public URL (e.g., `unchained-truffle-demo.netlify.app`)
4. Free tier includes:
   - HTTPS/SSL automatically
   - Global CDN
   - Custom domain (optional)
   - 100 GB bandwidth/month

**Pros:**
- Fastest (literally 2 minutes)
- Zero dependencies
- Rock solid (Netlify has 99.99% uptime)
- Free forever for static sites
- Can customize URL later

**Cons:**
- Not "Cloud Run" (but who cares for a static site?)
- Less relevant to GCP/Google sponsorship story

---

### Option 2: Vercel (FAST — 5 minutes)

**Why:** CLI-based, good for portfolios

**Steps:**
```bash
npm i -g vercel
cd /Users/meta-claw/MetaClaw/unchained/demo-ui
vercel --prod
```

**Pros:**
- One command deploy
- Free tier generous
- Great performance
- Custom domains easy

**Cons:**
- Requires vercel account (can use GitHub login)
- Still not GCP

---

### Option 3: Cloud Run via GCP (PROPER — 30-45 minutes)

**Why:** Matches "Cloud Run" requirement, Google-native

**Steps Hassan needs to do:**
1. Install gcloud CLI:
   ```bash
   brew install google-cloud-sdk
   ```

2. Login and setup:
   ```bash
   gcloud auth login
   gcloud projects create unchained-demo-2026  # or use existing
   gcloud config set project unchained-demo-2026
   gcloud services enable run.googleapis.com
   ```

3. Deploy (Forge can do this part):
   ```bash
   cd /Users/meta-claw/MetaClaw/unchained/demo-ui
   gcloud run deploy unchained-demo \
     --source . \
     --platform managed \
     --region europe-west1 \
     --allow-unauthenticated
   ```

**Pros:**
- Official "Cloud Run" deployment
- Good for GCP story at hackathon
- Learn Cloud Run properly
- Free tier: 2M requests/month

**Cons:**
- Takes 30-45 min to set up first time
- Requires credit card (for GCP Free Trial)
- More complex than needed for static site

**Full guide:** `/Users/meta-claw/MetaClaw/unchained/gcp-adk-setup-guide.md`

---

### Option 4: GitHub Pages (FREE — 10 minutes)

**Why:** Simple, version controlled, free

**Steps:**
1. Create GitHub repo: `unchained-demo`
2. Push demo-ui folder
3. Settings → Pages → Enable
4. Get URL: `hassanbuilds.github.io/unchained-demo`

**Pros:**
- Free
- Integrates with existing workflow
- Version controlled
- Custom domain support

**Cons:**
- Requires public repo (or paid GitHub)
- Slightly slower than CDN options

---

### Option 5: Local Demo (RISKY)

**Why:** Last resort if all else fails

**Steps:**
```bash
cd /Users/meta-claw/MetaClaw/unchained/demo-ui
python3 -m http.server 8000
# Open http://localhost:8000 in browser during pitch
```

**Pros:**
- No deployment needed
- Zero dependencies

**Cons:**
- WiFi dependency at venue
- Looks less professional
- Can't share link ahead of time
- Single point of failure

---

## Recommendation

**For Hackathon (March 21):**
→ **Use Netlify Drop** — 2 minutes, zero risk, professional URL

**After Hackathon (for learning):**
→ **Complete GCP setup** — proper Cloud Run experience for portfolio

---

## Decision Tree

```
Hackathon in 2 days?
├─ Yes → Netlify Drop (2 min) ⭐️
│
├─ Want to learn GCP?
│  ├─ Yes → Cloud Run (45 min setup)
│  └─ No  → Netlify Drop
│
└─ Have GitHub repo?
   └─ Yes → GitHub Pages (10 min)
```

---

## Next Steps

**If choosing Netlify (recommended):**
1. Hassan: Go to https://app.netlify.com/drop
2. Hassan: Drag `demo-ui` folder
3. Hassan: Share public URL with Forge
4. Forge: Update pitch deck/script with URL
5. Forge: Test URL from mobile/laptop
6. Done! ✅

**If choosing Cloud Run:**
1. Hassan: Follow gcp-adk-setup-guide.md
2. Hassan: Complete GCP Free Trial signup
3. Hassan: Install gcloud, login, create project
4. Forge: Deploy via gcloud (5 min)
5. Forge: Test public URL
6. Forge: Update pitch deck/script
7. Done! ✅

---

**Created by:** Forge (MetaClaw agent)  
**Paperclip Task:** MET-122  
**Date:** 2026-03-19
