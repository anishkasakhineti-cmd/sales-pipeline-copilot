"""
Sales Pipeline Copilot -- Agent Pipeline
=========================================

Orchestrator: an ADK `SequentialAgent` that runs three sub-agents in order:

  1. triage_agent      -- pulls open leads via the CRM MCP server, scores and
                           ranks them by priority.
  2. outreach_agent     -- drafts a personalized follow-up email per prioritized
                           lead. Every draft is marked `pending_approval` --
                           this agent never sends anything itself (human-in-
                           the-loop gate, enforced in main.py).
  3. insights_agent     -- summarizes overall pipeline health: total open
                           value, deals going cold, and recommended actions.

Security: `before_agent_callback` / `after_agent_callback` print exactly what
each agent RECEIVED and PRODUCED (same data-flow-logging pattern as the
original code-review skeleton), but every payload is passed through
`redact_pii()` first, so customer emails/phone numbers never hit the console
or trace logs -- only the final, human-approved outreach draft carries them.
"""

import os
import sys

sys.path.append(os.path.dirname(os.path.dirname(os.path.abspath(__file__))))

from google.adk.agents import LlmAgent, SequentialAgent
from google.adk.tools.mcp_tool.mcp_toolset import MCPToolset
from google.adk.tools.mcp_tool.mcp_session_manager import (
    StdioConnectionParams,
)
from mcp import StdioServerParameters

from agents.schemas import TriageOutput, OutreachOutput, PipelineInsights
from security.pii_redaction import redact_dict

MODEL = "gemini-2.5-flash"

_MCP_SERVER_PATH = os.path.join(
    os.path.dirname(os.path.dirname(os.path.abspath(__file__))),
    "mcp_server",
    "crm_mcp_server.py",
)


def build_crm_toolset() -> MCPToolset:
    """Connects to the CRM MCP server as a subprocess over stdio."""
    return MCPToolset(
        connection_params=StdioConnectionParams(
            server_params=StdioServerParameters(
                command=sys.executable,
                args=[_MCP_SERVER_PATH],
            ),
            timeout=30,
        )
    )


def _log_received(agent_name):
    def _callback(callback_context):
        state = callback_context.state.to_dict()
        print(f"\n[{agent_name}] RECEIVED (PII-redacted):")
        print(redact_dict(state))
        return None

    return _callback


def _log_produced(agent_name):
    def _callback(callback_context):
        state = callback_context.state.to_dict()
        print(f"\n[{agent_name}] PRODUCED (PII-redacted):")
        print(redact_dict(state))
        return None

    return _callback


def build_pipeline() -> SequentialAgent:
    crm_toolset = build_crm_toolset()

    triage_agent = LlmAgent(
        name="triage_agent",
        model=MODEL,
        description="Prioritizes open CRM leads by deal value, engagement and recency.",
        instruction=(
            "Call the `list_leads` tool to fetch all open leads (stages: new, "
            "qualified, proposal_sent). Rank the top 5 by a combination of "
            "deal_value_usd, engagement_score, and recency of last_activity_date "
            "(more recent = higher priority, stale deals should rank lower "
            "unless deal value is very high). For each, give a one-sentence "
            "priority_reason. Return structured output matching the schema."
        ),
        tools=[crm_toolset],
        output_schema=TriageOutput,
        output_key="triage_output",
        before_agent_callback=_log_received("triage_agent"),
        after_agent_callback=_log_produced("triage_agent"),
    )

    outreach_agent = LlmAgent(
        name="outreach_agent",
        model=MODEL,
        description="Drafts personalized follow-up emails for prioritized leads.",
        instruction=(
            "You receive `triage_output` in session state, containing "
            "prioritized_leads. For each lead, call `get_lead` to fetch full "
            "contact details, then draft a short, specific, non-generic "
            "follow-up email referencing their last_activity_note. "
            "Every draft's approval_status must be 'pending_approval' -- "
            "you are NOT permitted to send anything. A human will review and "
            "approve each draft before it goes out. Return structured output "
            "matching the schema."
        ),
        tools=[crm_toolset],
        output_schema=OutreachOutput,
        output_key="outreach_output",
        before_agent_callback=_log_received("outreach_agent"),
        after_agent_callback=_log_produced("outreach_agent"),
    )

    insights_agent = LlmAgent(
        name="insights_agent",
        model=MODEL,
        description="Summarizes pipeline health and flags at-risk deals.",
        instruction=(
            "Call `list_leads` (no stage filter) to get the full pipeline. "
            "Compute total_open_pipeline_usd (sum of deal_value_usd for "
            "non-closed stages), identify deals_at_risk (lead_ids with no "
            "activity in 20+ days as of today), a stage_breakdown (counts "
            "per stage), and 3-5 recommended_actions for the sales team. "
            "Return structured output matching the schema."
        ),
        tools=[crm_toolset],
        output_schema=PipelineInsights,
        output_key="insights_output",
        before_agent_callback=_log_received("insights_agent"),
        after_agent_callback=_log_produced("insights_agent"),
    )

    return SequentialAgent(
        name="sales_pipeline_copilot",
        description=(
            "Multi-agent sales-ops copilot: triages leads, drafts approval-gated "
            "outreach, and reports pipeline health."
        ),
        sub_agents=[triage_agent, outreach_agent, insights_agent],
    )
