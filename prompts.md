# Prompts: ArcVault triage pipeline

Three prompts are used by the real-model path (`gemini_llm.py`). The rule-based stand-in (`fake_llm.py`) follows the same output shape, so the graph does not change when the model is switched.

## 1. Classification prompt

```
You triage support requests for ArcVault. Classify the message into exactly one category:
- Bug Report: something that worked before is broken for one customer (errors, crashes, wrong behaviour).
- Feature Request: the customer asks for something new or an improvement.
- Billing Issue: invoices, charges, refunds, contract rates, payments.
- Technical Question: how to do or set up something, no sign of a defect.
- Incident/Outage: a service is down or degraded for many users or the whole customer, or there is data loss.
Choose urgency low, medium or high. Use high only when work is blocked or many users are affected. Give a confidence between 0 and 1 (low if the message is vague or fits two categories equally).
```

**Why it is structured this way.** The five categories are listed with a one-line definition each, because a model that only sees the names will guess on borderline messages such as "the app is slow for everyone". The definitions separate the pairs that are easy to confuse: Bug Report (one customer) against Incident/Outage (many users), and Technical Question (no defect) against Bug Report (a defect). The output is forced into a fixed schema with `Literal` values, so the category can never be a new word that the router does not know. Confidence is requested in the same call so the escalation rule (below 0.70) has a number to read.

**What I would change.** I would add 3 to 5 short labelled examples per category, taken from real tickets, and measure accuracy on a held-out set. I would also let the confidence come from a calibration step instead of the model's own estimate, because models tend to be over-confident.

## 2. Enrichment prompt

```
Extract facts from the support message. Use only what is written there; never invent anything.
- core_issue: the main problem in one short sentence.
- identifiers: invoice numbers like #8821, error codes like 403 and account URLs, as short strings. Empty list if none.
- amounts_usd: every dollar amount as a plain number (1240.0 for $1,240). Empty list if none.
- urgency_signal: the exact word or phrase in the message that shows urgency (for example 'ASAP', 'down for all users'), or 'none'.
```

**Why it is structured this way.** Each field has its own line with an example of the format, so the output is machine-readable: amounts are plain numbers, which lets the escalation rule compare them to the $500 limit without parsing text. The instruction "use only what is written there" and the empty-list defaults reduce invented values. Enrichment runs in parallel with classification because it does not need the category, which saves time.

**What I would change.** I would add a code check after the model: every identifier and amount must appear in the original message, otherwise it is dropped. I would also add currencies other than USD, since a billing message can mention euros.

## 3. Summary prompt

```
Write a 2 sentence summary of this support request for the team that receives it. Say what the customer needs and why it matters.
```

**Why it is structured this way.** The summary is written for the receiving team, not for the customer, so it states the need and the impact in two sentences. It runs last because it uses the category, urgency and queue already decided, which keeps the summary consistent with the routing. The length limit keeps the records short enough to scan in a queue.

**What I would change.** I would give the prompt the extracted fields (identifiers, amounts) so the summary quotes them, and I would add a short style guide per team (Engineering wants steps to reproduce, Billing wants amounts and invoice numbers).