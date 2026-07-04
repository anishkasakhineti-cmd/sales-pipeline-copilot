"""
Sales Pipeline Copilot -- Entry Point
======================================

Runs the 3-agent ADK pipeline (triage -> outreach -> insights) against the
mock CRM MCP server, then walks the user through a human-in-the-loop
approval step for every drafted outreach email before "sending" (simulated)
it. Nothing is ever sent without an explicit human "y".

Usage:
    export GEMINI_API_KEY=your_key      # or put it in .env
    python main.py
"""

import asyncio
import json
import os
import sys

from dotenv import load_dotenv
from google.adk.runners import Runner
from google.adk.sessions import InMemorySessionService
from google.genai import types

sys.path.append(os.path.dirname(os.path.abspath(__file__)))

from agents.pipeline import build_pipeline
from security.pii_redaction import redact_dict

APP_NAME = "sales_pipeline_copilot"
USER_ID = "sales_ops_demo_user"


async def run_pipeline():
    load_dotenv()
    if not os.environ.get("GEMINI_API_KEY"):
        print(
            "ERROR: GEMINI_API_KEY is not set. Copy .env.example to .env "
            "and add your key, or `export GEMINI_API_KEY=...`."
        )
        sys.exit(1)

    session_service = InMemorySessionService()
    session = await session_service.create_session(
        app_name=APP_NAME, user_id=USER_ID
    )

    pipeline = build_pipeline()
    runner = Runner(
        app_name=APP_NAME,
        agent=pipeline,
        session_service=session_service,
    )

    kickoff = types.Content(
        role="user",
        parts=[types.Part(text="Run today's sales pipeline review.")],
    )

    print("=" * 70)
    print("SALES PIPELINE COPILOT -- starting run")
    print("=" * 70)

    async for event in runner.run_async(
        user_id=USER_ID, session_id=session.id, new_message=kickoff
    ):
        if event.is_final_response() and event.content and event.content.parts:
            text = event.content.parts[0].text
            if text:
                print(f"\n[{event.author}] final output (redacted preview):")
                try:
                    parsed = json.loads(text)
                    print(json.dumps(redact_dict(parsed), indent=2))
                except (json.JSONDecodeError, TypeError):
                    print(redact_dict(text))

    final_session = await session_service.get_session(
        app_name=APP_NAME, user_id=USER_ID, session_id=session.id
    )
    state = final_session.state

    await human_approval_loop(state)
    print_pipeline_insights(state)


async def human_approval_loop(state: dict):
    """HITL gate: nothing gets 'sent' without explicit human approval."""
    outreach = state.get("outreach_output")
    if not outreach:
        print("\nNo outreach drafts were produced.")
        return

    if isinstance(outreach, str):
        outreach = json.loads(outreach)

    drafts = outreach.get("drafts", [])
    print("\n" + "=" * 70)
    print(f"HUMAN APPROVAL REQUIRED -- {len(drafts)} draft(s) awaiting review")
    print("=" * 70)

    for draft in drafts:
        print(f"\n--- Draft for {draft['company']} ({draft['lead_id']}) ---")
        print(f"Subject: {draft['subject']}")
        print(f"Body:\n{draft['body']}")
        answer = input("\nApprove and send this email? [y/N]: ").strip().lower()
        if answer == "y":
            draft["approval_status"] = "approved_and_sent"
            print(f"-> Approved. (Simulated send -- no real email dispatched.)")
        else:
            draft["approval_status"] = "rejected"
            print("-> Rejected. This draft will not be sent.")


def print_pipeline_insights(state: dict):
    insights = state.get("insights_output")
    if not insights:
        return
    if isinstance(insights, str):
        insights = json.loads(insights)

    print("\n" + "=" * 70)
    print("PIPELINE INSIGHTS")
    print("=" * 70)
    print(f"Total open pipeline value: ${insights['total_open_pipeline_usd']:,}")
    print(f"Deals at risk: {insights['deals_at_risk']}")
    print(f"Stage breakdown: {insights['stage_breakdown']}")
    print("Recommended actions:")
    for action in insights["recommended_actions"]:
        print(f"  - {action}")


if __name__ == "__main__":
    asyncio.run(run_pipeline())
