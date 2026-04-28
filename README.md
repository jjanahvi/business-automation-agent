# Business Automation Agent

An AI-powered email automation agent that classifies inbound emails and drafts context-aware replies using a structured prompt chain. Every LLM output is a validated Pydantic model — no fragile string parsing.

## How It Works

Each email passes through a three-step prompt chain:

```
Email → [Step 1: Classify] → EmailClassification (JSON)
                                      ↓
                         [Step 2: Draft Reply] → DraftReply (JSON)
                                      ↓
                         [Step 3: Polish] → Final plain-text email
```

**Short-circuit logic:** Spam emails skip Steps 2 & 3 entirely. Emails flagged for human review are escalated with no auto-draft.

## Tech Stack

| Component | Library |
|---|---|
| LLM | Gemini 2.5 Flash via `langchain-google-genai` |
| Structured output | `llm.with_structured_output(PydanticSchema)` |
| Schema validation | `pydantic>=2.0` |
| Framework | `langchain==1.2.x` |

## Email Categories

| Category | Draft? | Notes |
|---|---|---|
| `sales_inquiry` | ✅ | Enthusiastic tone, CTA included |
| `support_request` | ✅ | Helpful and reassuring |
| `complaint` | ✅ (if no human review) | Empathetic and solution-focused |
| `partnership` | ✅ | Professional, suggests next step |
| `spam` | ❌ | Skipped entirely |
| `other` | ✅ | Generic professional tone |

Emails with `requires_human_review: true` are always escalated regardless of category.

## Project Structure

```
business_automation_agent/
├── src/
│   ├── __init__.py
│   ├── agent.py       # Batch processor + result aggregation
│   ├── llm.py         # init_chat_model + with_structured_output helper
│   ├── main.py        # CLI entry point
│   ├── prompts.py     # Prompt templates for each chain step
│   ├── schemas.py     # Pydantic models: EmailClassification, DraftReply, ProcessedEmail
│   ├── tools.py       # Mock inbox + output formatting helpers
│   └── workflows.py   # Three-step prompt chain logic
├── .env               # GEMINI_API_KEY goes here (not committed)
├── .gitignore
├── requirements.txt
└── README.md
```

## Setup

**1. Install dependencies**
```bash
pip install -r requirements.txt
```

**2. Add your Gemini API key**
```
GEMINI_API_KEY=your_key_here
```

**3. Run**
```bash
python -m src.main
```

## Example Output

```
[1/5] Processing: "Urgent: Production system down - losing $50k/hour"
      From: sarah.johnson@techcorp.com
  → Step 1: Classifying...
  → Flagged for human review — escalated to team inbox.

[2/5] Processing: "Interested in your Enterprise plan"
      From: michael.lee@startupxyz.io
  → Step 1: Classifying...
  → Step 2: Drafting reply...
  → Step 3: Polishing draft...

┌─ Email 2 ────────────────────────────────────────────
  Category: Sales Inquiry
  Priority: HIGH
  Sentiment: Positive

  📧 DRAFT REPLY
  Subject: Re: Interested in your Enterprise plan
  Dear Michael,
  Thank you for reaching out...
```

## Key Design Decisions

- **Structured JSON output over raw text** — `with_structured_output(PydanticSchema)` means every LLM response is validated at the schema level. No regex, no `json.loads`, no KeyError surprises.
- **Prompt chaining over a single mega-prompt** — splitting classify/draft/polish into separate focused calls produces more reliable output than asking one prompt to do everything at once.
- **Short-circuit for spam/escalation** — the workflow bails early after Step 1 for emails that shouldn't be auto-replied to, saving tokens and avoiding inappropriate responses.
- **`schemas.py` as the contract** — the Pydantic models are the single source of truth for what each step produces. Changing a field in the schema automatically propagates through the chain.
- **Mock inbox in `tools.py`** — includes realistic edge cases (urgent complaint, spam, sales inquiry, partnership, support) so the agent's behaviour across all categories is visible on first run.