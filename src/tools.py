"""
Helper tools for the business automation agent.

Provides a mock email inbox for demo/testing purposes, plus utility
functions used across the workflow. In a production system, the
fetch_emails function would connect to Gmail, Outlook, or any IMAP source.
"""
from dataclasses import dataclass, field
from datetime import datetime


@dataclass
class Email:
    """Represents a single inbound email."""
    id: str
    sender: str
    subject: str
    body: str
    received_at: datetime = field(default_factory=datetime.utcnow)


MOCK_INBOX: list[Email] = [
    Email(
        id="email-001",
        sender="sarah.johnson@techcorp.com",
        subject="Urgent: Production system down - losing $50k/hour",
        body=(
            "Hi,\n\n"
            "Our production environment went down 45 minutes ago and we're "
            "hemorrhaging revenue. We've been a paying customer for 3 years "
            "and this is completely unacceptable.\n\n"
            "We need an engineer on the phone in the next 15 minutes or we're "
            "cancelling our contract and filing a chargeback.\n\n"
            "Sarah Johnson\nCTO, TechCorp"
        ),
    ),
    Email(
        id="email-002",
        sender="michael.lee@startupxyz.io",
        subject="Interested in your Enterprise plan",
        body=(
            "Hello,\n\n"
            "I'm the Head of Engineering at StartupXYZ. We're currently "
            "evaluating vendors for our data pipeline infrastructure and your "
            "product came up in a few conversations.\n\n"
            "We have about 200 engineers and process roughly 10TB of data daily. "
            "Could you tell me more about your Enterprise plan pricing and whether "
            "you offer a dedicated support SLA?\n\n"
            "Happy to jump on a call this week.\n\n"
            "Best,\nMichael Lee"
        ),
    ),
    Email(
        id="email-003",
        sender="noreply@newsletters.promo99.biz",
        subject="YOU HAVE BEEN SELECTED!!! Claim your $500 gift card NOW!!!",
        body=(
            "CONGRATULATIONS!! You are our 1,000,000th visitor!! "
            "Click here to claim your FREE gift card: http://totally-legit.biz/claim"
        ),
    ),
    Email(
        id="email-004",
        sender="priya.sharma@globalfin.com",
        subject="Partnership opportunity - joint webinar proposal",
        body=(
            "Dear Team,\n\n"
            "I'm Priya from GlobalFin's marketing department. We serve over "
            "5,000 finance professionals and believe there's a strong audience "
            "overlap with your product.\n\n"
            "We'd love to co-host a webinar on data-driven finance in Q3. "
            "We'd handle promotion to our audience and split the lead gen "
            "equally. Would your team be open to a 30-minute exploratory call?\n\n"
            "Kind regards,\nPriya Sharma\nPartnership Manager, GlobalFin"
        ),
    ),
    Email(
        id="email-005",
        sender="dave.morris@acmecorp.net",
        subject="How do I export my data to CSV?",
        body=(
            "Hi support,\n\n"
            "Quick question — I've been trying to figure out how to export "
            "my dashboard data to CSV but I can't find the option anywhere. "
            "Is this a feature you have? If so, where is it?\n\n"
            "Thanks,\nDave"
        ),
    ),
]


def fetch_emails(limit: int = 5) -> list[Email]:
    """
    Fetch emails from the inbox.

    In production this would connect to a real email provider.
    For this demo, returns mock emails.

    Args:
        limit: Maximum number of emails to return.

    Returns:
        List of Email objects.
    """
    return MOCK_INBOX[:limit]


def format_processed_output(result: dict) -> str:
    """
    Format a ProcessedEmail dict into a readable console string.

    Args:
        result: A ProcessedEmail-like dict from the workflow.

    Returns:
        Formatted multi-line string for display.
    """
    lines = []
    lines.append(f"  ID:       {result.get('email_id')}")
    lines.append(f"  From:     {result.get('sender')}")
    lines.append(f"  Subject:  {result.get('original_subject')}")

    clf = result.get("classification", {})
    if clf:
        lines.append(f"  Category: {clf.get('category', '').replace('_', ' ').title()}")
        lines.append(f"  Priority: {clf.get('priority', '').upper()}")
        lines.append(f"  Sentiment:{clf.get('sentiment', '').title()}")
        lines.append(f"  Reasoning:{clf.get('reasoning', '')}")
        lines.append(f"  Human review needed: {clf.get('requires_human_review')}")

    draft = result.get("draft_reply")
    skipped = result.get("skipped_reason")

    if skipped:
        lines.append(f"  ⚠️  Draft skipped: {skipped}")
    elif draft:
        lines.append(f"\n  📧 DRAFT REPLY")
        lines.append(f"  {'─' * 46}")
        lines.append(f"  Subject: {draft.get('subject')}")
        lines.append(f"  {draft.get('greeting')}")
        lines.append(f"  {draft.get('body')}")
        lines.append(f"  {draft.get('closing')}")
        lines.append(f"  {draft.get('signature')}")
        lines.append(f"  {'─' * 46}")
        lines.append(f"  [Tone note: {draft.get('tone_notes')}]")

    return "\n".join(lines)