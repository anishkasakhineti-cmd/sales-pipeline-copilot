"""Pydantic schemas defining the structured hand-off between agents."""

from typing import List, Literal
from pydantic import BaseModel, Field


class PrioritizedLead(BaseModel):
    lead_id: str
    company: str
    priority_rank: int = Field(..., description="1 = highest priority")
    priority_reason: str = Field(..., description="Short justification for the ranking")
    deal_value_usd: int
    stage: str


class TriageOutput(BaseModel):
    prioritized_leads: List[PrioritizedLead]
    summary: str


class DraftedOutreach(BaseModel):
    lead_id: str
    company: str
    subject: str
    body: str
    approval_status: Literal["pending_approval"] = "pending_approval"


class OutreachOutput(BaseModel):
    drafts: List[DraftedOutreach]
    note: str = Field(
        default="All drafts require human approval before sending. "
        "No email is dispatched by this agent."
    )


class PipelineInsights(BaseModel):
    total_open_pipeline_usd: int
    deals_at_risk: List[str] = Field(
        description="lead_ids with no activity in 20+ days"
    )
    stage_breakdown: dict
    recommended_actions: List[str]
