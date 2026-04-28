"""
Prompt templates for each step in the email processing chain.

Keeping prompts here — separate from chain logic — makes them easy to
iterate on without touching any orchestration code. Each function
returns a fully formatted string ready to pass to the LLM.
"""


def build_classifier_prompt(sender: str, subject: str, body: str) -> str:
    """
    Build the prompt for Step 1: Email Classification.

    Instructs the LLM to analyse the email and return a structured
    EmailClassification. The model is bound with with_structured_output
    so no explicit JSON instruction is needed here.

    Args:
        sender:  Sender's email address or name.
        subject: Email subject line.
        body:    Full email body text.

    Returns:
        Formatted prompt string.
    """
    return f"""You are an expert email triage specialist for a B2B SaaS company.

Analyse the following email and classify it accurately.

--- EMAIL ---
From:    {sender}
Subject: {subject}
Body:
{body}
--- END EMAIL ---

Classify this email. Be precise about priority — only mark as 'high' if 
there is clear urgency, revenue impact, or a legal/compliance concern."""


def build_drafter_prompt(
    sender: str,
    subject: str,
    body: str,
    category: str,
    priority: str,
    sentiment: str,
    key_points: list[str],
) -> str:
    """
    Build the prompt for Step 2: Reply Drafting.

    Uses the classification output from Step 1 as context so the
    draft is tailored to the email's category, priority, and sentiment.

    Args:
        sender:     Sender's email address.
        subject:    Original email subject.
        body:       Full email body.
        category:   Classification category from Step 1.
        priority:   Priority level from Step 1.
        sentiment:  Sentiment from Step 1.
        key_points: Key points list from Step 1.

    Returns:
        Formatted prompt string.
    """
    key_points_formatted = "\n".join(f"  - {p}" for p in key_points)

    tone_guidance = {
        "complaint":      "Be apologetic, empathetic, and solution-focused.",
        "support_request":"Be helpful, clear, and reassuring.",
        "sales_inquiry":  "Be enthusiastic, informative, and include a clear call to action.",
        "partnership":    "Be professional, open, and suggest a next step like a call.",
        "other":          "Be professional and helpful.",
    }.get(category, "Be professional and concise.")

    priority_note = (
        "This is HIGH PRIORITY — acknowledge urgency and commit to a fast follow-up."
        if priority == "high"
        else ""
    )

    return f"""You are a professional business email writer for a B2B SaaS company.

Draft a reply to the following email. Your draft will be reviewed before sending.

--- ORIGINAL EMAIL ---
From:    {sender}
Subject: {subject}
Body:
{body}
--- END EMAIL ---

--- CLASSIFICATION CONTEXT ---
Category:   {category.replace("_", " ").title()}
Priority:   {priority.upper()}
Sentiment:  {sentiment}
Key points the sender raised:
{key_points_formatted}
--- END CONTEXT ---

Tone guidance: {tone_guidance}
{priority_note}

Write a professional, concise reply that directly addresses each key point.
Do not make up specific details (pricing, timelines, names) — use placeholders 
like [SPECIFIC DETAIL] if needed. Sign off as the appropriate team."""


def build_formatter_prompt(draft_subject: str, draft_body_combined: str) -> str:
    """
    Build the prompt for Step 3: Polish & Format.

    Takes the raw draft from Step 2 and produces a final, polished version.
    This step catches awkward phrasing, redundancies, or off-tone sentences.

    Args:
        draft_subject:      The subject line from the draft.
        draft_body_combined: The full draft body (greeting + body + closing).

    Returns:
        Formatted prompt string.
    """
    return f"""You are a senior editor. Polish the following email draft for 
professional business communication. Fix any awkward phrasing, improve 
clarity, and ensure the tone is consistent throughout.

Do NOT change the core message, add new information, or alter the structure.
Return only the polished text — no commentary.

--- DRAFT ---
Subject: {draft_subject}

{draft_body_combined}
--- END DRAFT ---"""