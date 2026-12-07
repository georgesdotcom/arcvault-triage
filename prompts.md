# Prompts Write-up: ArcVault Intake and Triage

The pipeline uses 3 model prompts, one per LLM step. All 3 are in `gemini_llm.py`. Routing and escalation are plain code, not prompts, so their rules are fixed and testable.

## 1. Classification prompt (classify node)

```
You triage support requests for ArcVault. Classify the message into exactly one category: Bug Report, Feature Request, Billing Issue, Technical Question, Incident/Outage. Choose urgency low, medium or high. Give a confidence between 0 and 1 (low if the message is vague).
```

- Output: structured (category, urgency, confidence), checked by a Pydantic model. The category and urgency can only be one of the allowed values.
- Why: the 5 categories are the exact names from the task, so routing can use them without cleaning.
- The confidence value feeds the escalation rule (below 0.70 escalates).

## 2. Enrichment prompt (enrich node)

```
Extract identifiers from the support message as a list of short strings: invoice numbers like #8821, dollar amounts written with a leading $ like $1,240, account URLs, and error codes like 403. Return an empty list if there are none. Do not invent anything.
```

- Output: structured list of strings (entities).
- Why: amounts starting with `$` are read by the billing rule (above $500 escalates).
- "Do not invent anything" and "empty list" reduce made-up values.

## 3. Summary prompt (summarize node)

```
Write a 2 sentence summary of this support request for the team that receives it. Say what the customer needs and why it matters.
```

- Input: category, urgency, queue and the original message.
- Output: plain text, 2 sentences.
- Why: the receiving team reads the summary first, so it states the need and the impact.

## Design choices

- Classification and enrichment run in parallel, because neither needs the other's result.
- Structured output instead of free text, so a bad answer fails early and does not reach the queues.
- Temperature is not set for Gemini (the model ignores it); Ollama uses temperature 0.
- The LLM is switchable (`LLM_PROVIDER`: Gemini by default, Ollama optional), and a rule-based stand-in (`fake_llm.py`) allows testing the graph without the model.

## Status

- Pipeline verified with the stand-in on the 5 sample messages: 5 of 5 categories and queues correct, 2 escalated (MSG-003 billing above $500, MSG-005 outage phrase).
- Run with the real model: pending.