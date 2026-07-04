# Implementation Plan — Sales Pipeline Copilot

This implementation plan outlines the steps to build a multi-agent sales-ops
copilot using Google's Agent Development Kit (ADK), submitted for the
**Agents for Business** track of the Kaggle 5-Day AI Agents Capstone Project.

The goal is to demonstrate a real business workflow — sales pipeline
triage, outreach drafting, and reporting — while cleanly exercising three
required course concepts: **multi-agent orchestration**, **MCP server
integration**, and **security features (PII redaction + human-in-the-loop)**.

## Proposed Architecture

1. **Orchestrator**: An `ADK SequentialAgent` that runs three sub-agents in
   order:
   - `triage_agent`
   - `outreach_agent`
   - `insights_agent`
2. **triage_agent**: An `LlmAgent` (`gemini-2.5-flash`) that calls the CRM
   MCP server's `list_leads` tool, then ranks the top 5 open leads by deal
   value, engagement score, and activity recency.
3. **outreach_agent**: An `LlmAgent` that reads `triage_output` from session
   state, calls `get_lead` for full contact details, and drafts a
   personalized follow-up email per lead. Every draft is emitted with
   `approval_status = "pending_approval"` — the agent is instructed never to
   send anything itself.
4. **insights_agent**: An `LlmAgent` that calls `list_leads` again (full
   pipeline this time) and computes total open pipeline value, at-risk
   deals (20+ days without activity), a stage breakdown, and recommended
   next actions.
5. **CRM MCP server**: A standalone `FastMCP` stdio server
   (`mcp_server/crm_mcp_server.py`) backed by a mock CRM dataset
   (`data/crm_data.json`), exposing `list_leads`, `get_lead`,
   `update_lead_stage`, and `log_activity` as tools. Agents connect to it via
   `MCPToolset` + `StdioConnectionParams`, spawning it as a subprocess.
6. **Security — PII redaction**: `security/pii_redaction.py` masks emails
   and phone numbers via regex. It wraps every `before_agent_callback` /
   `after_agent_callback` log line, so raw contact details never appear in
   console output or trace logs — only inside an approved outreach draft.
7. **Security — human-in-the-loop**: `main.py` implements an approval loop
   that prints every drafted email and requires an explicit `y` before it is
   marked `approved_and_sent` (simulated). Anything not explicitly approved
   is marked `rejected` and never goes out.
8. **Data flow logging**: Same pattern as a typical ADK skeleton —
   `before_agent_callback` / `after_agent_callback` print exactly what each
   agent RECEIVED and PRODUCED, but every payload is redacted first (see
   point 6).
9. **Configuration**:
   - Model used: `gemini-2.5-flash`
   - Environment variables loaded via `python-dotenv`
   - Gemini API key read from `GEMINI_API_KEY`

## Proposed Files

```
sales-pipeline-copilot/
├── requirements.txt          Dependencies (google-adk, mcp, pydantic, python-dotenv)
├── .env.example               Template for GEMINI_API_KEY
├── .gitignore                 Ignores .env, __pycache__, venvs
├── main.py                    Entry point: runner, session, HITL approval loop
├── data/
│   └── crm_data.json          Mock CRM dataset (6 leads across 3 stages)
├── mcp_server/
│   └── crm_mcp_server.py      FastMCP stdio server exposing CRM tools
├── agents/
│   ├── schemas.py             Pydantic output schemas for all 3 agents
│   └── pipeline.py            SequentialAgent + 3 LlmAgents + logging callbacks
├── security/
│   └── pii_redaction.py       Regex-based PII redaction utility
└── docs/
    ├── IMPLEMENTATION_PLAN.md  This file
    ├── ARCHITECTURE.md         Architecture write-up + diagram
    └── architecture.svg        Architecture diagram
```

## Concepts Demonstrated (course requirement: 3+)

| # | Concept | Where |
|---|---|---|
| 1 | Multi-agent system (ADK) | `agents/pipeline.py` — `SequentialAgent` with 3 `LlmAgent` sub-agents |
| 2 | MCP servers | `mcp_server/crm_mcp_server.py` — stdio MCP server, connected via `MCPToolset` |
| 3 | Security features | `security/pii_redaction.py` (data redaction) + `main.py` approval loop (human-in-the-loop gate before any send action) |

## Verification Plan

### Manual Verification

1. Create a virtual environment and activate it.
2. Install dependencies: `pip install -r requirements.txt`.
3. Copy `.env.example` to `.env` and set `GEMINI_API_KEY`.
4. Run: `python main.py`.
5. Observe console output:
   - Each agent prints its RECEIVED and PRODUCED data (PII-redacted).
   - After the pipeline completes, the terminal presents each drafted
     outreach email and asks for `y/N` approval.
   - Final pipeline insights (total value, at-risk deals, recommended
     actions) print at the end.
6. Confirm no raw email address or phone number ever appears in the
   RECEIVED/PRODUCED log lines — only inside the final approval prompt for
   the specific draft being reviewed.

### Automated sanity checks (already run during development)

- `python -m py_compile` on all modules — passes.
- Direct import + `build_pipeline()` call — constructs a real
  `SequentialAgent` with 3 named sub-agents, confirming ADK API compatibility
  (`google-adk==2.3.0`).
- Direct call of `crm_mcp_server` tool functions (`list_leads`, `get_lead`,
  `log_activity`) against the mock dataset — confirmed correct filtering,
  lookup, and persistence behavior.
