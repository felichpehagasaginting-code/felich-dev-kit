---
name: kit-ai
description: LLM, agent and computer vision features, pilot to production readiness. Use for any AI-powered feature.
---

## Before choosing a model
Problem, user, success metric, latency target, budget. If plain code solves it, use plain code.
For routing, ranking, extraction, or classification where code owns the workflow, prefer fast typed judgments/schemas (escalate to global `typesafe-ai` if applicable) over free-form text generation.

## Build
- Keep the model behind one interface so it can be swapped.
- Validate structured output. Timeouts, limited retries, fallback.
- Treat model output and retrieved content as untrusted; allowlist tools.
- Write down per workflow where a human must approve.
- Trace requests, latency, tokens and cost.

## Evaluate
A test set with realistic AND ambiguous cases. Re-run it on every prompt or model change.

## Scale gate (score 0-2 each, ship at 6+ with no zero)
Problem, Architecture and data, Model selection, Spend per user per month.
Also name who owns mistakes and who can run it if the builder leaves.
