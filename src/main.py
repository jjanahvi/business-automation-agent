"""
Business Automation Agent — Command Line Interface

Processes a mock email inbox using a three-step prompt chain:
  1. Classify  — structured JSON category, priority, sentiment
  2. Draft     — structured JSON reply draft
  3. Polish    — final plain-text email

Usage:
    python -m src.main

Environment:
    GEMINI_API_KEY must be set in .env or exported before running.
"""
from dotenv import load_dotenv

from src.llm import load_api_key, build_llm
from src.agent import process_inbox, summarise_results
from src.tools import format_processed_output


def run() -> None:
    """
    Load environment, run the batch email processor, and print results.

    Returns:
        None
    """
    load_dotenv()

    print("╔══════════════════════════════════════════╗")
    print("║      Business Automation Agent           ║")
    print("║   Classify → Draft → Polish Pipeline     ║")
    print("╚══════════════════════════════════════════╝")
    print()

    api_key = load_api_key()
    llm = build_llm(api_key)

    print("📥 Fetching emails from inbox...\n")
    results = process_inbox(llm, limit=5)

    # ── Print individual results ──────────────────────────────────────
    print(f"\n\n{'═' * 60}")
    print("  RESULTS")
    print(f"{'═' * 60}")

    for i, result in enumerate(results, start=1):
        print(f"\n┌─ Email {i} {'─' * 50}")
        print(format_processed_output(result.model_dump()))
        print(f"└{'─' * 54}")

    # ── Print summary ─────────────────────────────────────────────────
    summary = summarise_results(results)

    print(f"\n\n{'═' * 60}")
    print("  SUMMARY")
    print(f"{'═' * 60}")
    print(f"  Total processed:      {summary['total']}")
    print(f"  Replies drafted:      {summary['drafted']}")
    print(f"  Spam skipped:         {summary['skipped_spam']}")
    print(f"  Escalated to human:   {summary['skipped_human_review']}")
    print(f"\n  By priority:")
    for pri, count in summary["by_priority"].items():
        bar = "█" * count
        print(f"    {pri.upper():<8} {bar} ({count})")
    print(f"\n  By category:")
    for cat, count in summary["by_category"].items():
        print(f"    {cat.replace('_', ' ').title():<22} {count}")
    print(f"\n{'═' * 60}\n")


if __name__ == "__main__":
    run()