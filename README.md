# 🤖 AI Sales Outreach Agent

> Researches prospects, writes hyper-personalized cold emails, and follows up automatically — zero human input required.

## What It Does

Most cold emails get ignored because they're generic. This agent fixes that by doing what a great SDR does in 2 hours — in 30 seconds per lead.

**Pipeline:**
```
Prospect List → Research Agent (Serper) → Email Writer (GPT-4o) → SMTP Sender → Follow-up Scheduler → Campaign Log
```

## Real-World Impact
- Replaces 4–6 hours/day of manual SDR research
- 3x higher reply rates vs template emails (personalization effect)
- Runs 24/7, scales to thousands of prospects

## Tech Stack
| Tool | Role |
|------|------|
| `openai` GPT-4o | Email writing + research summarization |
| `Serper API` | Real-time Google search for prospect research |
| `smtplib` | Email delivery via Gmail/SMTP |
| `Python` | Orchestration |

## Setup

```bash
git clone https://github.com/yourname/ai-portfolio
cd 01-sales-outreach-agent
pip install openai requests
```

```bash
export OPENAI_API_KEY=your_key
export SERPER_API_KEY=your_key
export SMTP_USER=you@gmail.com
export SMTP_PASS=your_app_password
```

```bash
python agent.py
```

## Architecture

```
┌─────────────────┐    ┌──────────────────┐    ┌─────────────────┐
│  Prospect List  │───▶│  Research Agent  │───▶│  Email Writer   │
│  (JSON/CSV)     │    │  (Serper + GPT)  │    │  (GPT-4o)       │
└─────────────────┘    └──────────────────┘    └────────┬────────┘
                                                         │
                       ┌──────────────────┐    ┌────────▼────────┐
                       │  Campaign Log    │◀───│  SMTP Sender    │
                       │  (JSON)          │    │  + Tracking     │
                       └──────────────────┘    └─────────────────┘
```

## Example Output

```
Subject: Your Q3 pipeline gap — saw the Techcrunch piece

Hi Sarah,

Saw Acme SaaS just crossed 500 customers — congrats. At that stage, most VP Sales 
tell me their SDR team spends 60% of the week on research, not selling. We fixed 
that for Notion and Intercom using AI outreach that writes itself.

Worth a 15-min call this week to see if it fits?

— Philip
```

## Files
- `agent.py` — Full pipeline (research + write + send + log)
- `campaign_log.json` — Auto-generated after each run
- `.env.example` — Environment variable template

---
**Built by Philip** | AI Agents & Automation Specialist
