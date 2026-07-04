# Architecture — Sales Pipeline Copilot

![Architecture diagram](architecture.svg)

## Problem

Sales ops teams spend a disproportionate amount of time on repetitive
pipeline busywork: figuring out which leads to chase today, writing
follow-up emails, and compiling a health summary for the manager — all
manually, from a CRM that just sits there as a system of record rather than
a system of action.

## Solution

A 3-agent ADK pipeline that turns raw CRM data into prioritized,
human-approved action:

1. **Triage agent** reads the open pipeline (via the CRM MCP server) and
   ranks the top leads worth acting on today, with a stated reason for each
   ranking.
2. **Outreach agent** drafts a specific, non-generic follow-up email for
   each prioritized lead, referencing their actual last activity. It never
   sends anything — every draft comes out `pending_approval`.
3. **Insights agent** separately summarizes the whole pipeline: total open
   value, deals going cold, stage breakdown, and recommended actions for the
   sales manager.

Between steps 2 and 3, a **human-in-the-loop gate** in `main.py` shows every
drafted email to a human reviewer and requires an explicit approval before
it is (simulated) sent. Nothing leaves the system unreviewed.

## Why a `SequentialAgent`

The three sub-agents form a strict pipeline where each stage consumes the
previous stage's structured output (`triage_output` → `outreach_output` →
independently, `insights_output`). ADK's `SequentialAgent` runs sub-agents
in order and threads session state between them automatically, which is a
direct fit — no custom orchestration loop needed.

## Why MCP for the CRM

Rather than hardcoding CRM access into each agent, the CRM is exposed as a
standalone MCP server (`crm_mcp_server.py`) with four tools:
`list_leads`, `get_lead`, `update_lead_stage`, `log_activity`. Both the
triage and outreach agents connect to the *same* server via `MCPToolset`,
which mirrors how a real deployment would swap the mock JSON store for a
live Salesforce/HubSpot MCP connector without touching agent code.

## Security model

Two layers, addressing two different risks:

- **Data exposure risk** — every payload printed to console/logs (via the
  `before_agent_callback` / `after_agent_callback` data-flow logging) is
  passed through `redact_pii()` first. Emails and phone numbers are masked
  before they ever hit a log line, trace, or terminal.
- **Autonomous-action risk** — the outreach agent is explicitly instructed
  and structurally limited (via the `pending_approval` schema field) to
  never send an email itself. `main.py`'s approval loop is the only code
  path that can mark a draft `approved_and_sent`, and it requires an
  explicit human `y`.

## What a production version would add

- Swap the mock MCP server for a real CRM connector (Salesforce, HubSpot).
- Replace the CLI approval loop with the same pattern used in the course's
  ambient expense agent lab: a `RequestInput` long-running tool + a paused
  ADK session resumed via a real approval UI, deployed on Cloud Run with
  Pub/Sub triggers.
- Add `agents-cli`-based evaluation (LLM-as-judge grading of triage
  rankings and draft quality) as covered in the course's evaluation labs.
