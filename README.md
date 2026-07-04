# Sales Pipeline Copilot

A multi-agent sales-ops copilot built with Google's Agent Development Kit
(ADK), submitted to Kaggle's **5-Day AI Agents Intensive Vibe Coding
Capstone Project** — Agents for Business track.

Three agents run in sequence to triage a sales pipeline, draft
human-approved follow-up emails, and report pipeline health:

```
triage_agent  →  outreach_agent  →  [human approval]  →  insights_agent
```

See `docs/ARCHITECTURE.md` for the full design write-up and diagram, and
`docs/SUBMISSION.md` for the Kaggle capstone write-up.

## Quickstart

```bash
python -m venv .venv
source .venv/bin/activate        # Windows: .venv\Scripts\activate
pip install -r requirements.txt
cp .env.example .env             # then add your GEMINI_API_KEY
python main.py
```

You'll need a Gemini API key: https://aistudio.google.com/apikey

## What happens when you run it

1. The pipeline connects to a local mock CRM over MCP and pulls open leads.
2. `triage_agent` ranks the top 5 leads worth acting on today.
3. `outreach_agent` drafts a follow-up email per lead (never sends).
4. You'll be shown each draft in the terminal and asked to approve (`y`) or
   reject (anything else) — nothing is sent without your explicit yes.
5. `insights_agent` prints a pipeline health summary: total value, at-risk
   deals, and recommended actions.

All agent inputs/outputs are logged to the console with PII (emails, phone
numbers) automatically redacted.

## Project structure

```
sales-pipeline-copilot/
├── main.py                    Entry point, runner, HITL approval loop
├── agents/
│   ├── pipeline.py            SequentialAgent + 3 LlmAgents
│   └── schemas.py             Pydantic output schemas
├── mcp_server/
│   └── crm_mcp_server.py      MCP server exposing the mock CRM
├── security/
│   └── pii_redaction.py       PII redaction utility
├── data/
│   └── crm_data.json          Mock CRM dataset
├── docs/
│   ├── IMPLEMENTATION_PLAN.md
│   ├── ARCHITECTURE.md
│   ├── architecture.svg
│   └── SUBMISSION.md
├── requirements.txt
├── .env.example
└── .gitignore
```

## Built with

Google ADK, Gemini 2.5 Flash, MCP — vibe-coded with Antigravity / Antigravity
CLI as part of Kaggle's 5-Day AI Agents Intensive course with Google.
