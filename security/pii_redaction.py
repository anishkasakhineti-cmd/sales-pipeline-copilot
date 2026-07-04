"""
PII Redaction Utility
----------------------
Security feature for the Sales Pipeline Copilot.

Every payload that crosses an agent boundary (logged to console, written to
session state history, or shown in a human-approval prompt) is passed through
`redact_pii()` first. This ensures raw customer emails and phone numbers never
appear in logs, traces, or terminal output -- only inside the final,
authorized outreach action itself.

This mirrors the PII-redaction pattern used in the course's ambient expense
agent lab, applied here to CRM contact data instead of expense line items.
"""

import re

_EMAIL_RE = re.compile(r"[a-zA-Z0-9_.+-]+@[a-zA-Z0-9-]+\.[a-zA-Z0-9-.]+")
_PHONE_RE = re.compile(r"\+?\d[\d\-\s()]{7,}\d")


def redact_pii(text: str) -> str:
    """Return a copy of `text` with emails and phone numbers masked."""
    if not isinstance(text, str):
        return text
    redacted = _EMAIL_RE.sub("[REDACTED_EMAIL]", text)
    redacted = _PHONE_RE.sub("[REDACTED_PHONE]", redacted)
    return redacted


def redact_dict(payload: dict) -> dict:
    """Recursively redact PII from string values in a dict/list structure."""
    if isinstance(payload, dict):
        return {k: redact_dict(v) for k, v in payload.items()}
    if isinstance(payload, list):
        return [redact_dict(v) for v in payload]
    if isinstance(payload, str):
        return redact_pii(payload)
    return payload
