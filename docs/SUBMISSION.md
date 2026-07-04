# Kaggle Capstone Submission — Sales Pipeline Copilot

**Track:** Agents for Business
**Team:** Anishka Varma (solo / update if teaming up)

## One-line summary

A multi-agent ADK pipeline that triages a sales pipeline, drafts
human-approved follow-up emails, and reports pipeline health — turning a
CRM from a passive record into a daily action list for sales ops.

## The problem

Sales reps and sales ops teams lose hours each week manually deciding which
leads to chase, writing follow-ups, and compiling pipeline status for
managers. This is exactly the kind of repetitive, structured decision-making
an agent pipeline is well suited to accelerate — without removing the human
from decisions that involve actually contacting a customer.

## What it does

1. **Triages** open leads from a CRM, ranking the top 5 by deal value,
   engagement, and activity recency, with a stated reason for each.
2. **Drafts** a specific, personalized follow-up email per prioritized lead
   — never sends automatically.
3. **Gates every send behind human approval** — a reviewer sees each draft
   and must explicitly approve it.
4. **Reports** pipeline health: total open value, at-risk deals, stage
   breakdown, recommended actions.

## Course concepts demonstrated (3 required, 3 shown)

| Concept | Implementation |
|---|---|
| Multi-agent systems (ADK) | `SequentialAgent` orchestrating `triage_agent` → `outreach_agent` → `insights_agent`, each an `LlmAgent` on `gemini-2.5-flash` |
| MCP servers | Custom `crm_mcp_server.py` (FastMCP, stdio transport) exposing CRM data as 4 tools, connected via `MCPToolset` |
| Security features | PII redaction on all logged agent I/O (`security/pii_redaction.py`) + a human-in-the-loop approval gate before any outreach is "sent" |

## Architecture

See `docs/architecture.svg` / `docs/ARCHITECTURE.md` for the full diagram
and write-up.

## Tech stack

- Google Agent Development Kit (`google-adk` 2.3.0)
- Gemini 2.5 Flash
- MCP (`mcp` Python SDK, FastMCP server)
- Built with Antigravity / Antigravity CLI as the vibe-coding environment

## How to run it

```bash
git clone <your-repo-url>
cd sales-pipeline-copilot
python -m venv .venv && source .venv/bin/activate
pip install -r requirements.txt
cp .env.example .env   # add your GEMINI_API_KEY
python main.py
```

## What's mocked vs. real

- The CRM is a mock JSON dataset (`data/crm_data.json`) served through a
  real MCP server — swapping in a live CRM connector requires no agent code
  changes.
- Email "sending" is simulated (printed + status flag) rather than wired to
  a real mail API, to keep the demo self-contained and safe to run.

## Repository contents checklist

- [x] Source code (`agents/`, `mcp_server/`, `security/`, `main.py`)
- [x] `requirements.txt`
- [x] `.env.example`
- [x] `README.md` with setup + run instructions
- [x] Architecture diagram (`docs/architecture.svg`)
- [x] Implementation plan (`docs/IMPLEMENTATION_PLAN.md`)
- [x] This submission write-up

## ⚠️ Before you submit

Kaggle's capstone rules mention a full evaluation/submission process shared
separately — double-check the actual Kaggle submission page for:
- Exact write-up format/length they want pasted into the form itself
- Whether a demo video or screenshots are required
- Whether the GitHub repo needs to be public
- The exact team-registration step (if submitting with teammates)

This document is written to be easy to paste into whatever fields Kaggle
provides, but confirm the checklist against their actual form before hitting
submit.
