# UNCHAINED Hackathon — Pre-Event Resources Analysis

**Date:** 2026-03-16  
**Event:** March 21, Toolbox Coworking, Torino  
**Purpose:** Organizers shared 9 resources to study before the hackathon. This document analyzes each one and extracts actionable insights for our project.

---

## Resource 1: KORE.AI — How Agentic AI Works

**Type:** Technical architecture guide  
**URL:** kore.ai

**What it covers:**
- 3-tier architecture for enterprise agentic AI:
  - **Foundation Tier:** State/memory + knowledge layer (RAG, vector DBs, enterprise data)
  - **Workflow Tier:** Planner (breaks goals into steps) + orchestrator (coordinates execution)
  - **Autonomous Tier:** Execution engine + learning from outcomes
- Agents maintain continuity across interactions (not stateless)
- Enterprise grounding to reduce hallucinations

**Why it matters for us:**
Our truffle sourcing agent already follows this pattern:
- Foundation = supplier database + market knowledge
- Workflow = orchestrator breaks "find best truffle deal" into scan → analyze → recommend
- Autonomous = agents execute and return structured results

**Outside the box:**
What if our agent doesn't just SOURCE truffles but LEARNS pricing patterns over time? Each query improves the model. After 100 queries, it can PREDICT price movements — turning a sourcing tool into a market intelligence platform.

---

## Resource 2: DELOITTE — Autonomous Generative AI Agents

**Type:** Market analysis and predictions  
**URL:** deloitte.com

**What it covers:**
- Agentic AI market: $8.5B in 2026 → $35B by 2030
- 23% of orgs use at scale now → 74% within 2 years
- Key sectors: customer support, supply chain, R&D, cybersecurity
- Governance and trust are the main blockers
- Physical AI (robots, drones) adoption at 58%, going to 80%

**Why it matters for us:**
Market validation. Our supply chain agent sits in the hottest segment. Judges will know these numbers — reference them.

**Outside the box:**
Position our agent as the "Shopify of luxury supply chains." Shopify made e-commerce accessible to everyone. Our agent makes luxury sourcing accessible to any buyer — not just established importers with industry connections. Democratize access to opaque markets.

---

## Resource 3: LUCINITY — Advancing AML Investigations

**Type:** AI agent for financial compliance  
**URL:** lucinity.com

**What it covers:**
- AI agent "Luci" handles AML investigations autonomously
- Reduces investigation time from hours to minutes
- Transaction analysis, anomaly detection, case summarization
- Generates regulatory reports (SARs) automatically
- 90% productivity boost for compliance teams

**Why it matters for us:**
Same architecture pattern — an AI agent that investigates (searches data), analyzes (finds patterns), and reports (structured output). Our truffle agent does the same: investigates (scans suppliers), analyzes (compares options), reports (ranked recommendations).

**Outside the box:**
Add a "compliance layer" to our agent — verify supplier certifications, check origin documentation, flag potential fraud (fake truffle suppliers are a real problem in the luxury food market). This transforms our tool from "find cheap truffles" to "find VERIFIED, safe truffles" — a much stronger value proposition.

---

## Resource 4: IDEAS2IT — Generative AI in Banking (7 Use Cases)

**Type:** Real-world banking applications  
**URL:** ideas2it.com

**What it covers:**
- Commercial loan underwriting (AI reviews financial packages)
- Consumer credit for gig workers (pattern analysis vs simple averages)
- Real-time fraud detection
- Personalized banking
- Automated risk assessment
- Regulatory compliance automation
- AI customer service

**Why it matters for us:**
Shows judges that agentic AI is already in production at banks. Our agent follows the same pattern: take complex, data-heavy decisions and automate them with AI that REASONS, not just retrieves.

**Outside the box:**
What if our agent also handles the PAYMENT and FINANCING side? Truffle deals are often financed (letters of credit, escrow). An agent that sources AND arranges payment terms would be a complete end-to-end solution. "From discovery to delivery, one AI."

---

## Resource 5: FORBES — Agentic AI in Financial Services

**Type:** Industry scaling trends  
**URL:** forbes.com

**What it covers:**
- 57% of banking execs expect full AI agent embedding within 3 years
- BNY Mellon building 150 AI-powered offerings
- McKinsey: 20% net cost reduction from AI adoption
- New supervisory roles emerging: humans managing teams of AI agents
- Focus on risk, compliance, audit, fraud, KYC

**Why it matters for us:**
The "humans managing AI teams" angle is exactly what Paperclip does. We can reference this trend in our pitch: "The future isn't AI replacing humans — it's humans as managers of AI teams."

**Outside the box:**
Demo our Paperclip setup AS PART of the hackathon presentation. Show the judges that we don't just have ONE agent — we have a COMPANY of agents working together. MetaClaw AGI as proof that multi-agent orchestration works TODAY.

---

## Resource 6: SS&C BLUE PRISM — Calculate Your AI Agent ROI

**Type:** ROI methodology for AI agents  
**URL:** blueprism.com

**What it covers:**
- ROI calculator for intelligent automation
- Baseline metrics: current costs, cycle times, error rates
- Key measures: hours saved, cost reduction, response time improvement
- Example: 35 hours/week → 12 hours/week = £68,000/year saved
- Response time: 4 hours → 12 minutes

**Why it matters for us:**
CRITICAL for our pitch. Judges want to see business value, not just cool tech. We need numbers.

**Our ROI calculation:**
- Current truffle sourcing: 3-5 days of phone calls, emails, middlemen
- With our agent: 30 seconds
- Cost per sourcing event: ~€200 (broker fees, time)
- With our agent: ~€0.05 (API cost)
- Time saved per deal: 99%
- Cost saved per deal: 99.97%

**Outside the box:**
Build a LIVE ROI calculator into our demo. User enters their current sourcing volume → agent calculates potential savings. Interactive > static slides.

---

## Resource 7: SUNFLOWER LAB — Agentic AI Use Cases 2026

**Type:** Business applications overview  
**URL:** sunflowerlab.com

**What it covers:**
- Custom AI agents for autonomous workflow execution
- 2x efficiency in order processing, claims, customer service
- Enterprise-grade (SOC 2 certified)
- Cloud, on-premises, or hybrid deployment
- Agents match company tone and learn from feedback

**Why it matters for us:**
Deployment flexibility matters for enterprise buyers. Our agent should work as SaaS or self-hosted — mention this in the pitch.

**Outside the box:**
Position our agent as "White-label ready." Any luxury marketplace (truffles, wine, caviar, saffron) can deploy our agent under their brand. It's not one product — it's a platform.

---

## Resource 8: DATAIKU — Manufacturing's 2026 Mandate

**Type:** Manufacturing AI transformation  
**URL:** dataiku.com

**What it covers:**
- Agentic AI in manufacturing: 6% → 24% adoption by 2026
- Focus: maintenance scheduling, supply chain renegotiation
- "Silver tsunami" — AI captures tribal knowledge from retiring experts
- Only 5% of AI projects scale successfully
- Michelin uses Dataiku across 70 factories

**Why it matters for us:**
SUPPLY CHAIN is the key overlap. Our truffle agent IS supply chain AI. The tribal knowledge angle is powerful — experienced truffle buyers have decades of relationships and market intuition. Our agent captures that knowledge.

**Outside the box:**
"Digital truffle buyer" — an agent that embodies the knowledge of expert truffle buyers. Feed it historical pricing data, seasonal patterns, quality indicators, supplier reliability scores. It becomes the expert that never retires.

---

## Resource 9: LANDBASE — 39 Agentic AI Statistics

**Type:** Market statistics for GTM leaders  
**URL:** landbase.com

**What it covers:**
- 80% more cost-efficient GTM operations
- 4-7x higher conversion rates with signal-qualified leads
- Trained on 40M sales interactions, 220M contacts
- 90% of GenAI solutions will use domain-specific models by 2030
- Natural language campaign building ("VibeGTM")

**Why it matters for us:**
Domain-specific is the future. "Generic AI" loses to "truffle-market AI" every time. Our agent is domain-specific by design.

**Outside the box:**
Apply the Landbase GTM model to truffle markets. Instead of finding software leads, find truffle BUYERS. Flip the agent: don't just help buyers find suppliers — help SUPPLIERS find qualified buyers. Two-sided marketplace powered by AI agents on both sides.

---

## Summary: Top Insights for Our Hackathon Pitch

1. **Market is $8.5B and growing** (Deloitte) — we're in the right space
2. **3-tier architecture is the standard** (Kore.AI) — we already follow it
3. **ROI metrics are essential** (Blue Prism) — add numbers to our pitch
4. **Supply chain is a top use case** (Dataiku, Deloitte) — validates our choice
5. **Domain-specific wins** (Landbase) — generic AI can't compete with truffle-specific AI
6. **Compliance/verification adds value** (Lucinity) — verify suppliers, not just find them
7. **Multi-agent orchestration is the future** (Forbes) — we have Paperclip proof
8. **Enterprise deployment flexibility** (Sunflower) — SaaS or self-hosted
9. **Scale matters** (Ideas2IT) — build for volume, not one-off queries

---

## 5 Outside-the-Box Ideas (Pick 1-2 for Demo)

1. **Market intelligence platform** — agent learns pricing patterns, predicts price movements
2. **Supplier verification layer** — certifications, origin docs, fraud detection
3. **Live ROI calculator** — interactive demo that calculates savings for each user
4. **Two-sided marketplace** — agents for BOTH buyers and suppliers
5. **Digital expert** — captures tribal knowledge of experienced truffle buyers, never retires

---

**Saved to:** `~/MetaClaw/unchained/HACKATHON-RESOURCES-ANALYSIS.md`
