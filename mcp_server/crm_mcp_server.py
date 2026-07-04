"""
CRM MCP Server
--------------
Exposes a mock CRM (data/crm_data.json) to any MCP-compatible client -- in
this project, the ADK agents connect to it over stdio via MCPToolset.

Tools exposed:
  - list_leads(stage: str | None)   -> list of leads, optionally filtered by stage
  - get_lead(lead_id: str)          -> single lead record
  - update_lead_stage(lead_id, new_stage) -> updates and persists a lead's stage
  - log_activity(lead_id, note)     -> appends an activity note to a lead

Run standalone for debugging:
    python mcp_server/crm_mcp_server.py
It will be launched automatically as a subprocess by main.py via ADK's
StdioConnectionParams, exactly the way the course's MCP labs connect agents
to external tools/data sources.
"""

import json
import os
from datetime import date

from mcp.server.fastmcp import FastMCP

DATA_PATH = os.path.join(os.path.dirname(__file__), "..", "data", "crm_data.json")

mcp = FastMCP("crm-server")


def _load() -> dict:
    with open(DATA_PATH, "r") as f:
        return json.load(f)


def _save(data: dict) -> None:
    with open(DATA_PATH, "w") as f:
        json.dump(data, f, indent=2)


@mcp.tool()
def list_leads(stage: str = "") -> list:
    """List CRM leads. If `stage` is provided, only return leads in that stage
    (one of: new, qualified, proposal_sent, closed_won, closed_lost)."""
    data = _load()
    leads = data["leads"]
    if stage:
        leads = [l for l in leads if l["stage"] == stage]
    return leads


@mcp.tool()
def get_lead(lead_id: str) -> dict:
    """Fetch a single lead record by lead_id."""
    data = _load()
    for lead in data["leads"]:
        if lead["lead_id"] == lead_id:
            return lead
    return {"error": f"lead {lead_id} not found"}


@mcp.tool()
def update_lead_stage(lead_id: str, new_stage: str) -> dict:
    """Update a lead's pipeline stage. Returns the updated record."""
    data = _load()
    for lead in data["leads"]:
        if lead["lead_id"] == lead_id:
            lead["stage"] = new_stage
            _save(data)
            return lead
    return {"error": f"lead {lead_id} not found"}


@mcp.tool()
def log_activity(lead_id: str, note: str) -> dict:
    """Append an activity note and update last_activity_date for a lead."""
    data = _load()
    for lead in data["leads"]:
        if lead["lead_id"] == lead_id:
            lead["last_activity_note"] = note
            lead["last_activity_date"] = str(date.today())
            _save(data)
            return {"status": "logged", "lead_id": lead_id}
    return {"error": f"lead {lead_id} not found"}


if __name__ == "__main__":
    mcp.run(transport="stdio")
