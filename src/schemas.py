"""
Pydantic schemas for structured JSON output.

Every LLM call in this project returns a validated Pydantic model rather
than raw text. This makes the output predictable, type-safe, and easy to
pass between prompt chain steps without additional parsing.
"""
from typing import Literal
from pydantic import BaseModel, Field


class EmailClassification(BaseModel):
    """
    Structured classification of an incoming email.

    Produced by the Classifier step and consumed by the Drafter step.
    """
    category: Literal[
        "sales_inquiry",
        "support_request",
        "complaint",
        "partnership",
        "spam",
        "other",
    ] = Field(
        description="The primary category this email falls into."
    )
    priority: Literal["high", "medium", "low"] = Field(
        description=(
            "Urgency level. High = requires same-day response or has "
            "revenue/legal impact. Medium = respond within 2 days. "
            "Low = informational or no action needed."
        )
    )
    sentiment: Literal["positive", "neutral", "negative"] = Field(
        description="Overall emotional tone of the email."
    )
    key_points: list[str] = Field(
        description="2–4 bullet points summarising what the sender wants or needs.",
        min_length=1,
        max_length=4,
    )
    requires_human_review: bool = Field(
        description=(
            "True if the email involves legal matters, executive escalation, "
            "financial disputes, or anything an AI should not handle alone."
        )
    )
    reasoning: str = Field(
        description="1–2 sentence explanation of why this classification was chosen."
    )


class DraftReply(BaseModel):
    """
    A structured draft reply to an email.

    Produced by the Drafter step and consumed by the Formatter step.
    """
    subject: str = Field(
        description="Reply subject line, starting with 'Re: '."
    )
    greeting: str = Field(
        description="Opening greeting, e.g. 'Dear Sarah,' or 'Hi John,'."
    )
    body: str = Field(
        description=(
            "The full body of the reply. Should be professional, concise, "
            "and directly address the sender's key points."
        )
    )
    closing: str = Field(
        description="Closing sign-off, e.g. 'Best regards,' or 'Kind regards,'."
    )
    signature: str = Field(
        description="Sender name and title, e.g. 'Alex Chen\\nCustomer Success Team'."
    )
    tone_notes: str = Field(
        description=(
            "Internal note on the tone used and why, e.g. "
            "'Empathetic and apologetic due to negative sentiment complaint.'"
        )
    )


class ProcessedEmail(BaseModel):
    """
    Final output combining the original email, its classification,
    and the drafted reply. This is what gets returned for each email.
    """
    email_id: str = Field(description="Unique identifier for the email.")
    sender: str = Field(description="Sender's email address.")
    original_subject: str = Field(description="Original email subject.")
    classification: EmailClassification
    draft_reply: DraftReply | None = Field(
        default=None,
        description="None if requires_human_review is True or category is spam.",
    )
    skipped_reason: str | None = Field(
        default=None,
        description="Populated when draft_reply is None, explaining why.",
    )