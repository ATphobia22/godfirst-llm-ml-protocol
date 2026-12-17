# Architecture

## Layers

1. **Any model**
   - A Python callable, an OpenAI-compatible endpoint, the Anthropic Messages API, or `http_json`.
   - The guardrail does not ship or prefer a brand.

2. **Guardrail**
   - `Guardrail.wrap`, `Guardrail.generate`, `Guardrail.check`, and `Guardrail.screen_fields`.
   - `G1PModelWrapper` is the same pipeline for callers that already hold one backend.

3. **Filters**
   - `FilterPipeline` classifies risk and sanitises output.

4. **Safety**
   - `SafetyEngine` applies Youth Shield and Truth Guard.
   - Severe harm is blocked before the model is called.
   - A brand may add categories with `category_terms` or `extra_blocked`.

5. **Governance**
   - `GovernanceEngine` enforces rules from the manifest.
   - Unknown age defaults to strict youth safety.

6. **Audit**
   - `AuditLogger` writes JSON lines to `logs/audit.jsonl`.
   - Each line has a prompt hash, and `user_id` / `model` when the caller sends them.
   - Errors are captured as **redemptive error records**.

## Data flow

1. Caller passes a string, chat messages, or an ML record.
2. Session governance may enforce strict safety.
3. Input shield. If blocked, the backend is not called.
4. Backend model returns raw output.
5. Filters, safety, and governance run on that output.
6. Allowed text receives the Truth Guard uncertainty label.
7. Audit record is appended.
8. Safe text is returned to the caller.
