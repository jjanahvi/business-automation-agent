"""
Prompt chaining workflow for email classification and reply drafting.

This module implements a three-step chain:

  Step 1 — Classify:  Raw email  → EmailClassification (structured JSON)
  Step 2 — Draft:     Email + Classification → DraftReply (structured JSON)
  Step 3 — Polish:    DraftReply → polished plain-text reply

Each step's output is a validated Pydantic object that feeds directly
into the next step's prompt, making the data flow explicit and type-safe.
Spam and emails flagged for human review are short-circuited after Step 1.
"""
from langchain_core.language_models.chat_models import BaseChatModel
from langchain_core.messages import HumanMessage

from src.schemas import EmailClassification, DraftReply, ProcessedEmail
from src.prompts import (
    build_classifier_prompt,
    build_drafter_prompt,
    build_formatter_prompt,
)
from src.llm import build_structured_llm
from src.tools import Email


def _extract_text(content) -> str:
    """Extract plain text from a message content that may be a list of blocks."""
    if isinstance(content, str):
        return content
    if isinstance(content, list):
        parts = [
            block.get("text", "")
            for block in content
            if isinstance(block, dict) and block.get("type") == "text"
        ]
        return " ".join(parts).strip()
    return str(content)


def step1_classify(email: Email, llm: BaseChatModel) -> EmailClassification:
    """
    Step 1 — Classify the email into a structured EmailClassification.

    Binds the LLM to the EmailClassification schema so the response is
    automatically parsed into a validated Pydantic model.

    Args:
        email: The inbound Email object.
        llm:   The base language model.

    Returns:
        A validated EmailClassification instance.
    """
    structured_llm = build_structured_llm(llm, EmailClassification)
    prompt = build_classifier_prompt(email.sender, email.subject, email.body)
    return structured_llm.invoke([HumanMessage(content=prompt)])


def step2_draft(
    email: Email,
    classification: EmailClassification,
    llm: BaseChatModel,
) -> DraftReply:
    """
    Step 2 — Draft a reply using the classification from Step 1 as context.

    The classification's category, priority, sentiment, and key_points are
    injected into the prompt, so the tone and content of the draft are
    informed by the structured analysis rather than raw email text alone.

    Args:
        email:          The original inbound Email.
        classification: The EmailClassification produced by Step 1.
        llm:            The base language model.

    Returns:
        A validated DraftReply instance.
    """
    structured_llm = build_structured_llm(llm, DraftReply)
    prompt = build_drafter_prompt(
        sender=email.sender,
        subject=email.subject,
        body=email.body,
        category=classification.category,
        priority=classification.priority,
        sentiment=classification.sentiment,
        key_points=classification.key_points,
    )
    return structured_llm.invoke([HumanMessage(content=prompt)])


def step3_polish(draft: DraftReply, llm: BaseChatModel) -> str:
    """
    Step 3 — Polish the draft into final ready-to-send plain text.

    This step does not use structured output — it returns plain text
    since the goal is a polished email body, not a JSON object.

    Args:
        draft: The DraftReply produced by Step 2.
        llm:   The base language model.

    Returns:
        A polished plain-text email string.
    """
    body_combined = (
        f"{draft.greeting}\n\n"
        f"{draft.body}\n\n"
        f"{draft.closing}\n"
        f"{draft.signature}"
    )
    prompt = build_formatter_prompt(draft.subject, body_combined)
    response = llm.invoke([HumanMessage(content=prompt)])
    return _extract_text(response.content)


def run_email_workflow(email: Email, llm: BaseChatModel) -> ProcessedEmail:
    """
    Run the full three-step prompt chain for a single email.

    Flow:
        Step 1: Classify → EmailClassification
        Step 2: Draft (skipped for spam / human-review emails)
        Step 3: Polish (skipped if Step 2 was skipped)

    Short-circuit conditions (skip Steps 2 & 3):
        - category == "spam"
        - requires_human_review == True

    Args:
        email: The inbound Email to process.
        llm:   The shared language model.

    Returns:
        A ProcessedEmail containing the classification and (optionally) draft.
    """
    print(f"  → Step 1: Classifying...")
    classification = step1_classify(email, llm)

    # Short-circuit: don't draft replies for spam or escalation cases
    if classification.category == "spam":
        return ProcessedEmail(
            email_id=email.id,
            sender=email.sender,
            original_subject=email.subject,
            classification=classification,
            draft_reply=None,
            skipped_reason="Email classified as spam — no reply drafted.",
        )

    if classification.requires_human_review:
        return ProcessedEmail(
            email_id=email.id,
            sender=email.sender,
            original_subject=email.subject,
            classification=classification,
            draft_reply=None,
            skipped_reason=(
                "Flagged for human review — escalated to team inbox. "
                "Do not auto-reply."
            ),
        )

    print(f"  → Step 2: Drafting reply...")
    draft = step2_draft(email, classification, llm)

    print(f"  → Step 3: Polishing draft...")
    polished_body = step3_polish(draft, llm)

    # Merge the polished body back into the draft for the final output
    polished_draft = DraftReply(
        subject=draft.subject,
        greeting=draft.greeting,
        body=polished_body,
        closing=draft.closing,
        signature=draft.signature,
        tone_notes=draft.tone_notes,
    )

    return ProcessedEmail(
        email_id=email.id,
        sender=email.sender,
        original_subject=email.subject,
        classification=classification,
        draft_reply=polished_draft,
    )