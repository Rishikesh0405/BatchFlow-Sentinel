# AI quality audit

## Current implementation

There is one explicitly selected provider: Gemini. The server reads `GEMINI_API_KEY`, `GEMINI_MODEL`, `GEMINI_TIMEOUT_SECONDS`, and `GEMINI_MAX_RETRIES`; the committed example defaults to `gemini-3.5-flash-lite`. There is no active OpenAI provider in the implementation. Older evidence contains historical OpenAI work and should not be treated as a current capability.

The Gemini call uses the Google Gen AI Python SDK `3.12.0` and the Interactions API. It submits the compact incident bundle, a system instruction that treats event text as untrusted and prohibits invented evidence/root causes, a Pydantic-derived JSON schema, and `store=False`. The server parses the returned JSON and checks each factual claim has evidence references and each reference is in the supplied set.

The current prompt bundle measured in the prior diagnostic is 435 system-prompt characters and 2,136 bytes of evidence JSON with two evidence IDs. This is small; prompt size does not explain the earlier DNS failure or provider timeouts. No explicit model thinking/generation setting is configured. Current timeout default is 60s, bounded 10–120s. Retry default is two retries after the first request, with 1s/2s backoff for timeout/connection and selected HTTP transient errors. Auth, invalid model, and quota errors are not retried.

## Evidence of operation and limits

- User-provided screenshot shows `AI analysis · gemini / gemini-3.5-flash-lite` and `Evidence references validated`. This supports one successful rendered result.
- Exact request HTTP status, provider request ID, token use, cost, and latency for that successful screenshot are **Not available**.
- A later Codex-side direct probe failed at DNS lookup before receiving an HTTP status. That is an environment connectivity result, not evidence that the user's app failed.
- Automated tests cover schema/evidence validation and retry/error paths with test doubles. These are not model quality or provider connectivity tests.
- No evaluation dataset, model scorecard, hallucination benchmark, latency percentile, cost tracking, or regression comparison exists.

## Quality risks

1. Valid IDs do not prove a claim is supported. A model can cite an unrelated supplied evidence ID and pass current validation.
2. `summary` is free text and has no evidence citations; the UI displays it separately from typed claims.
3. There is no content/evidence conflict policy, confidence calibration, or independent fact-verification step. The product does not display confidence, which is appropriate absent a defensible value.
4. The model is asked to distinguish categories, but hypothesis/recommendation claim wording is not evaluated for evidence discipline.
5. Three maximum model calls can produce long user wait time at the default 60-second timeout.
6. Model outages and quota errors are expected operational modes; only deterministic output remains guaranteed by design.

## Recommended AI evaluation

Build a small, versioned synthetic evaluation set before changing prompts/models. Include: no arrival, on-time arrival, duplicate, empty file, unrelated event, conflicting timestamps, evidence with prompt injection, no evidence, invalid JSON, unsupported cause, and cited-but-irrelevant evidence. For each case, define expected facts, unknowns, and prohibited claims. Score schema success, evidence-ID validity, semantic support, unsupported root-cause rate, latency, and token/cost when API usage metadata is actually returned. Preserve exact model/config in results.

Do not add multi-agent orchestration: this single incident has no demonstrated need for it. First prove that one model call adds useful, evidence-supported explanation beyond the deterministic result.

## Acceptance criteria

- Every factual statement, including summary statements, maps to evidence IDs and passes a reviewed entailment check or stays labeled as unverified.
- Hypotheses are explicitly presented as hypotheses and never promoted to facts by schema transformations.
- Missing/contradictory evidence is represented as unknown.
- A no-key, quota, timeout, network, invalid-model, malformed-output, and unsupported-claim path leaves deterministic facts available.
- Latency and token/cost claims come from actual response metadata and repeatable measurements, not a UI screenshot alone.
