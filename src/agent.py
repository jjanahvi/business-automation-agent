"""
Business automation agent — batch email processor.

Orchestrates the email workflow across multiple emails, collects results,
and provides a summary. This is the layer between main.py (CLI) and
workflows.py (chain logic), handling batch iteration, error recovery,
and result aggregation.
"""
from langchain_core.language_models.chat_models import BaseChatModel

from src.schemas import ProcessedEmail
from src.tools import Email, fetch_emails
from src.workflows import run_email_workflow


def process_inbox(
    llm: BaseChatModel,
    emails: list[Email] | None = None,
    limit: int = 5,
) -> list[ProcessedEmail]:
    """
    Process a batch of emails through the full classification + draft chain.

    Each email is processed independently. Errors on individual emails are
    caught and logged so a single failure doesn't abort the whole batch.

    Args:
        llm:    The shared language model.
        emails: Optional list of Email objects. If None, fetches from inbox.
        limit:  Max number of emails to fetch if emails is None.

    Returns:
        List of ProcessedEmail results (one per successfully processed email).
    """
    if emails is None:
        emails = fetch_emails(limit=limit)

    results: list[ProcessedEmail] = []

    for i, email in enumerate(emails, start=1):
        print(f"\n[{i}/{len(emails)}] Processing: \"{email.subject}\"")
        print(f"           From: {email.sender}")
        try:
            result = run_email_workflow(email, llm)
            results.append(result)
        except Exception as e:
            print(f"  ❌ Error processing email {email.id}: {e}")

    return results


def summarise_results(results: list[ProcessedEmail]) -> dict:
    """
    Aggregate processing results into a summary report.

    Args:
        results: List of ProcessedEmail objects from process_inbox.

    Returns:
        Dict with counts by category, priority, and action taken.
    """
    summary = {
        "total": len(results),
        "drafted": 0,
        "skipped_spam": 0,
        "skipped_human_review": 0,
        "by_category": {},
        "by_priority": {"high": 0, "medium": 0, "low": 0},
    }

    for r in results:
        clf = r.classification
        cat = clf.category
        pri = clf.priority

        summary["by_category"][cat] = summary["by_category"].get(cat, 0) + 1
        summary["by_priority"][pri] = summary["by_priority"].get(pri, 0) + 1

        if r.draft_reply:
            summary["drafted"] += 1
        elif cat == "spam":
            summary["skipped_spam"] += 1
        else:
            summary["skipped_human_review"] += 1

    return summary