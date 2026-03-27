# GCP Free Trial + Google ADK Setup Guide

**For:** UNCHAINED Hackathon 2026  
**Deadline:** March 17, 2026  
**Priority:** CRITICAL — Must complete before MET-5, MET-6  
**Created:** March 16, 2026

---

## Overview

This guide walks through:
1. Setting up Google Cloud Platform (GCP) Free Trial
2. Installing Google Agent Development Kit (ADK)
3. Configuring environment for hackathon demo
4. Testing the setup

**Estimated time:** 30-45 minutes

---

## Part 1: GCP Free Trial Setup

### Step 1.1: Create GCP Account

**Navigate to:** https://cloud.google.com/free

**Free Trial includes:**
- $300 credit (valid for 90 days)
- Access to 25+ products with Always Free tier
- No automatic charges after trial ends

**Requirements:**
- Google account (Gmail)
- Credit card (for verification only, won't be charged unless you upgrade)
- Phone number for verification

**Process:**
1. Click "Get started for free"
2. Sign in with Google account
3. Accept Terms of Service
4. Select country: **Italy**
5. Enter billing information:
   - Account type: Individual
   - Name: Hassan Noureddine
   - Address: [Italy address]
   - Credit card: [for verification only]
6. Complete phone verification
7. Click "Start my free trial"

**Result:** $300 credit activated, valid until June 15, 2026

---

### Step 1.2: Create New Project

**Navigate to:** https://console.cloud.google.com/

1. Click "Select a project" dropdown (top left)
2. Click "New Project"
3. **Project name:** `unchained-hackathon-2026`
4. **Project ID:** `unchained-hackathon-2026` (auto-generated or custom)
5. **Organization:** No organization
6. **Location:** No organization
7. Click "Create"

**Note:** Project ID must be globally unique. If taken, try:
- `unchained-hack-2026-hassan`
- `truffle-agent-demo-2026`

---

### Step 1.3: Enable Required APIs

**Navigate to:** APIs & Services → Library

**Enable these APIs (for Google ADK + demo):**

1. **Vertex AI API**
   - Search: "Vertex AI API"
   - Click "Enable"
   - Used for: Gemini models

2. **Generative Language API**
   - Search: "Generative Language API"
   - Click "Enable"
   - Used for: Gemini API access

3. **Cloud Build API**
   - Search: "Cloud Build API"
   - Click "Enable"
   - Used for: Building agent containers

4. **Cloud Run API**
   - Search: "Cloud Run API"
   - Click "Enable"
   - Used for: Deploying agents

5. **Secret Manager API**
   - Search: "Secret Manager API"
   - Click "Enable"
   - Used for: Storing API keys securely

6. **Cloud Functions API**
   - Search: "Cloud Functions API"
   - Click "Enable"
   - Used for: Serverless functions

7. **Google Search Console API** (if needed for search integration)
   - Search: "Custom Search API"
   - Click "Enable"

**Verification:**
```bash
# Check enabled APIs
gcloud services list --enabled --project=unchained-hackathon-2026
```

---

### Step 1.4: Set Up gcloud CLI

**Install gcloud CLI:**

**For macOS:**
```bash
# Download installer
curl https://sdk.cloud.google.com | bash

# Restart terminal
exec -l $SHELL

# Initialize
gcloud init
```

**Configuration:**
```bash
# Select account
gcloud auth login

# Set project
gcloud config set project unchained-hackathon-2026

# Set default region (Europe)
gcloud config set compute/region europe-west1

# Set default zone
gcloud config set compute/zone europe-west1-b

# Verify configuration
gcloud config list
```

**Expected output:**
```
[compute]
region = europe-west1
zone = europe-west1-b
[core]
account = hassan@example.com
project = unchained-hackathon-2026
```

---

### Step 1.5: Set Up Application Default Credentials

**For local development:**
```bash
gcloud auth application-default login
```

This creates credentials at:
`~/.config/gcloud/application_default_credentials.json`

**These credentials are used by:**
- Google ADK
- Vertex AI SDK
- Other Google Cloud libraries

---

### Step 1.6: Create Service Account (for production deployment)

**Create service account:**
```bash
gcloud iam service-accounts create unchained-agent \
  --display-name="UNCHAINED Hackathon Agent" \
  --project=unchained-hackathon-2026
```

**Grant necessary roles:**
```bash
# Vertex AI User (for Gemini API)
gcloud projects add-iam-policy-binding unchained-hackathon-2026 \
  --member="serviceAccount:unchained-agent@unchained-hackathon-2026.iam.gserviceaccount.com" \
  --role="roles/aiplatform.user"

# Secret Manager Accessor (for API keys)
gcloud projects add-iam-policy-binding unchained-hackathon-2026 \
  --member="serviceAccount:unchained-agent@unchained-hackathon-2026.iam.gserviceaccount.com" \
  --role="roles/secretmanager.secretAccessor"

# Cloud Run Invoker (if deploying to Cloud Run)
gcloud projects add-iam-policy-binding unchained-hackathon-2026 \
  --member="serviceAccount:unchained-agent@unchained-hackathon-2026.iam.gserviceaccount.com" \
  --role="roles/run.invoker"
```

**Create key file:**
```bash
gcloud iam service-accounts keys create ~/unchained-sa-key.json \
  --iam-account=unchained-agent@unchained-hackathon-2026.iam.gserviceaccount.com

# Set environment variable
export GOOGLE_APPLICATION_CREDENTIALS=~/unchained-sa-key.json
```

**Add to shell profile:**
```bash
echo 'export GOOGLE_APPLICATION_CREDENTIALS=~/unchained-sa-key.json' >> ~/.zshrc
source ~/.zshrc
```

---

## Part 2: Google ADK Installation

### Step 2.1: Install Python 3.11+ (if not already installed)

**Check Python version:**
```bash
python3 --version
```

**If < 3.11, install via Homebrew:**
```bash
brew install python@3.11

# Add to PATH
export PATH="/opt/homebrew/opt/python@3.11/bin:$PATH"
echo 'export PATH="/opt/homebrew/opt/python@3.11/bin:$PATH"' >> ~/.zshrc
```

---

### Step 2.2: Create Virtual Environment

**For UNCHAINED project:**
```bash
cd ~/MetaClaw/unchained

# Create venv
python3 -m venv venv-adk

# Activate
source venv-adk/bin/activate

# Upgrade pip
pip install --upgrade pip setuptools wheel
```

---

### Step 2.3: Install Google ADK

**Install from PyPI:**
```bash
pip install google-generativeai
pip install google-cloud-aiplatform
pip install google-adk
```

**Verify installation:**
```bash
python3 -c "import google.generativeai as genai; print(genai.__version__)"
python3 -c "from google import adk; print('Google ADK installed')"
```

**Expected output:**
```
0.3.2  # or latest version
Google ADK installed
```

---

### Step 2.4: Install Additional Dependencies

**For hackathon demo:**
```bash
# FastAPI (for agent API)
pip install fastapi uvicorn

# Database
pip install sqlalchemy psycopg2-binary

# Utilities
pip install python-dotenv pydantic requests

# Testing
pip install pytest httpx

# Save requirements
pip freeze > requirements.txt
```

---

### Step 2.5: Configure Gemini API

**Get API Key:**

**Option 1: Vertex AI (recommended for production)**
- Uses Application Default Credentials
- Already configured in Step 1.5
- No additional setup needed

**Option 2: Generative AI API Key (for development)**
1. Navigate to: https://makersuite.google.com/app/apikey
2. Click "Create API Key"
3. Select project: `unchained-hackathon-2026`
4. Copy API key
5. Store in environment:
   ```bash
   export GOOGLE_API_KEY="YOUR_API_KEY_HERE"
   echo 'export GOOGLE_API_KEY="YOUR_API_KEY_HERE"' >> ~/.zshrc
   ```

**For this hackathon, use Vertex AI (Option 1) — more stable, higher quotas.**

---

### Step 2.6: Test Gemini Connection

**Create test script:**
```bash
cat > test-gemini.py << 'EOF'
import google.generativeai as genai
import os

# Configure API
genai.configure(api_key=os.environ.get('GOOGLE_API_KEY'))

# Or use Vertex AI
# from google.cloud import aiplatform
# aiplatform.init(project='unchained-hackathon-2026', location='europe-west1')

# List available models
print("Available models:")
for model in genai.list_models():
    if 'generateContent' in model.supported_generation_methods:
        print(f"  - {model.name}")

# Test generation
model = genai.GenerativeModel('gemini-1.5-flash')
response = model.generate_content("Hello, Gemini! Are you ready for a hackathon?")
print(f"\nTest response:\n{response.text}")
EOF

python3 test-gemini.py
```

**Expected output:**
```
Available models:
  - models/gemini-1.5-pro
  - models/gemini-1.5-flash
  - models/gemini-1.0-pro

Test response:
Absolutely! I'm ready to help you build something amazing...
```

---

## Part 3: Hackathon Project Setup

### Step 3.1: Create Project Structure

```bash
cd ~/MetaClaw/unchained

mkdir -p truffle-agent/{agents,api,database,utils,tests}

cat > truffle-agent/README.md << 'EOF'
# Truffle Agent — UNCHAINED Hackathon 2026

Multi-agent system for truffle marketplace price optimization.

## Architecture
- **Orchestrator:** Coordinates agent workflows
- **Scanner:** Searches supplier APIs for truffle listings
- **Analyzer:** Compares prices, quality, delivery options
- **Recommender:** Provides best-match recommendations

## Tech Stack
- Google ADK (Gemini 1.5 Flash)
- FastAPI (REST API)
- SQLite (demo data)
- Vertex AI (production deployment)
EOF
```

---

### Step 3.2: Initialize Git Repository

```bash
cd ~/MetaClaw/unchained/truffle-agent

git init
cat > .gitignore << 'EOF'
# Python
venv-adk/
__pycache__/
*.pyc
*.pyo
*.egg-info/
dist/
build/

# Environment
.env
*.key.json

# IDE
.vscode/
.idea/

# Database
*.db
*.sqlite

# Logs
*.log
EOF

git add .
git commit -m "Initial setup: GCP + Google ADK configured"
```

---

### Step 3.3: Create Environment Configuration

```bash
cat > .env.example << 'EOF'
# GCP Configuration
GOOGLE_CLOUD_PROJECT=unchained-hackathon-2026
GOOGLE_APPLICATION_CREDENTIALS=~/unchained-sa-key.json
GCP_REGION=europe-west1

# Gemini API
GOOGLE_API_KEY=your_api_key_here

# Database
DATABASE_URL=sqlite:///./truffle_demo.db

# API
API_HOST=0.0.0.0
API_PORT=8000
EOF

# Copy to actual .env (don't commit this)
cp .env.example .env
# Edit .env with actual values
```

---

### Step 3.4: Create Basic Agent Skeleton

```python
# truffle-agent/agents/orchestrator.py
"""
Orchestrator Agent — Coordinates the multi-agent workflow.
"""
import google.generativeai as genai
from typing import Dict, List

class OrchestratorAgent:
    def __init__(self, model_name: str = "gemini-1.5-flash"):
        self.model = genai.GenerativeModel(model_name)
        
    def process_query(self, user_query: str) -> Dict:
        """
        Process user query and coordinate agent workflow.
        
        Example: "Find best price for 100g black truffle, Turin delivery"
        """
        # Step 1: Parse query
        query_analysis = self._analyze_query(user_query)
        
        # Step 2: Delegate to Scanner (placeholder)
        # Step 3: Delegate to Analyzer (placeholder)
        # Step 4: Delegate to Recommender (placeholder)
        
        return query_analysis
    
    def _analyze_query(self, query: str) -> Dict:
        """Extract structured data from natural language query."""
        prompt = f"""
        Extract the following information from this truffle purchase query:
        - Species (black winter, white, summer black, burgundy)
        - Quantity (in grams)
        - Delivery location
        - Urgency (same day, 1-2 days, flexible)
        - Budget constraints (if any)
        
        Query: {query}
        
        Return as JSON.
        """
        
        response = self.model.generate_content(prompt)
        return {"analysis": response.text}

# Test
if __name__ == "__main__":
    agent = OrchestratorAgent()
    result = agent.process_query("Find best price for 100g black truffle, Turin delivery, within 24h")
    print(result)
```

---

## Part 4: Verification Checklist

### GCP Setup ✓
- [ ] GCP Free Trial activated ($300 credit)
- [ ] Project created: `unchained-hackathon-2026`
- [ ] Required APIs enabled (Vertex AI, Generative Language, etc.)
- [ ] gcloud CLI installed and configured
- [ ] Application Default Credentials set up
- [ ] Service account created with proper roles

### Google ADK ✓
- [ ] Python 3.11+ installed
- [ ] Virtual environment created and activated
- [ ] `google-generativeai` installed
- [ ] `google-cloud-aiplatform` installed
- [ ] Gemini connection tested successfully

### Project Setup ✓
- [ ] Project structure created
- [ ] Git repository initialized
- [ ] Environment variables configured
- [ ] Basic agent skeleton created
- [ ] README.md documented

---

## Part 5: Next Steps (After This Task)

**MET-5: Build single agent with Gemini + Google Search**
- Implement Scanner agent (searches supplier API/data)
- Add Google Search integration for live truffle prices
- Test with mock supplier data (MET-14)

**MET-6: Design full agent architecture**
- Implement Analyzer agent (price comparison logic)
- Implement Recommender agent (decision making)
- Connect all agents via Orchestrator

**MET-demo: Integration & Testing**
- Load mock supplier data into database
- Build FastAPI endpoints
- Test end-to-end workflow
- Prepare demo presentation

---

## Cost Estimation

**GCP Free Trial:**
- $300 credit (90 days)
- Hackathon usage estimate: $5-10 (well within free tier)

**Gemini API (free tier):**
- Gemini 1.5 Flash: 15 requests/minute (free)
- Gemini 1.5 Pro: 2 requests/minute (free)
- More than enough for hackathon demo

**Total cost:** $0 (free tier sufficient)

---

## Troubleshooting

### Issue: gcloud command not found
**Fix:**
```bash
# Reinstall
curl https://sdk.cloud.google.com | bash
exec -l $SHELL
```

### Issue: API not enabled error
**Fix:**
```bash
# Enable missing API
gcloud services enable <api-name>.googleapis.com --project=unchained-hackathon-2026
```

### Issue: Authentication error
**Fix:**
```bash
# Re-authenticate
gcloud auth application-default login
```

### Issue: Gemini quota exceeded
**Fix:**
- Switch from API key to Vertex AI (higher quotas)
- Add retry logic with exponential backoff
- Cache responses for repeated queries

---

## References

- **GCP Free Trial:** https://cloud.google.com/free
- **Google ADK Docs:** https://ai.google.dev/docs
- **Gemini API:** https://ai.google.dev/tutorials/python_quickstart
- **Vertex AI:** https://cloud.google.com/vertex-ai/docs
- **gcloud CLI:** https://cloud.google.com/sdk/gcloud

---

**Status:** Ready for implementation  
**Estimated completion:** 30-45 minutes  
**Blocker for:** MET-5, MET-6  
**Deadline:** March 17, 2026 (tomorrow)

**Next action:** Execute steps in order, verify each checkpoint, commit progress.
