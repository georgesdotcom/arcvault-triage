# Prompts Write-up: ArcVault Intake and Triage

The pipeline uses 3 model prompts, one per LLM step. All 3 are in `gemini_llm.py`. Routing and escalation are plain code, not prompts, so their rules are fixed and testable.

## 1. Classification prompt (classify node)

```
You triage support requests for ArcVault. Classify the message into exactly one category: Bug Report, Feature Request, Billing Issue, Technical Question, Incident/Outage. Choose urgency low, medium or high. Give a confidence between 0 and 1 (low if the message is vague).
```

**Why it is built this way.** The prompt has one job: pick a category, an urgency and a confidence. The 5 categories are the exact names from the task, and the answer is forced into a Pydantic model with fixed allowed values, so the model cannot invent a category and a bad answer fails at once instead of reaching a queue. The prompt gives the model a way to express doubt (low confidence when the message is vague), because the escalation rule in code reads that number (below 0.70 escalates). Thresholds, keywords and the queue map stay in code, not in the prompt.

**What I would change.** The prompt only lists category names. I would add a one-line rule for each category and for each priority level, add 2 or 3 short examples per category, and pass the source (email, web form, support portal) with the message. A confidence number reported by the model is not calibrated, so I would run the classifier 3 times and use the agreement rate, or use log-probabilities when available. The output field is called `urgency` with lowercase values; I would rename it to `priority` with Low, Medium, High to match the task.

## 2. Enrichment prompt (enrich node)

```
Extract identifiers from the support message as a list of short strings: invoice numbers like #8821, dollar amounts written with a leading $ like $1,240, account URLs, and error codes like 403. Return an empty list if there are none. Do not invent anything.
```

**Why it is built this way.** This step only extracts, it does not judge. The model copies identifiers as written, returns an empty list when there are none, and is told not to invent anything, which lowers made-up values. The output is a structured list, so the billing rule in code can read the amounts that start with `$` (above $500 escalates). Running it in parallel with classification is safe because neither step needs the other's result.

**What I would change.** The task asks for more than one list: the core issue in one sentence, identifiers, amounts, an urgency signal. I would split the output into separate fields (core issue, identifiers, amounts as numbers, urgency signal, affected scope). I would also check the amounts in code with a regular expression, as a second opinion on what the model returned.

## 3. Summary prompt (summarize node)

```
Write a 2 sentence summary of this support request for the team that receives it. Say what the customer needs and why it matters.
```

**Why it is built this way.** The summary runs last, after the category and queue are known, so it can be written for the team that receives the message. It asks for 2 sentences, so it is quick to read, and for plain text because a person reads it. The input is the category, urgency, queue and the original message, so the model works from facts already in the record.

**What I would change.** I would also ask for a suggested next action and the key identifiers, forbid greetings, and for escalated records state the escalation reason in the summary. I would add a check that the summary does not contain facts that are not in the message.

## Design choices

- Classification and enrichment run in parallel, because neither needs the other's result.
- Structured output instead of free text, so a bad answer fails early and does not reach the queues.
- Temperature is not set for Gemini (the model ignores it); Ollama uses temperature 0.
- The LLM is switchable (`LLM_PROVIDER`: Gemini by default, Ollama optional), and a rule-based stand-in (`fake_llm.py`) allows testing the graph without the model.

## Status

- Pipeline verified with the stand-in on the 5 sample messages: 5 of 5 categories and queues correct, 2 escalated (MSG-003 billing above $500, MSG-005 outage phrase).
- Run with the real model: pending. Gemini returned 503 UNAVAILABLE (high demand on Google's side) on every attempt on 7 December 2026.
