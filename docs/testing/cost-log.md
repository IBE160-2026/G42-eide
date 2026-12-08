# Cost log

Paid and possibly paid provider requests for AI Study Buddy, one row per run that may have contacted the provider (Story 3.2 SR14, SR32). Costs are **calculated** from provider-reported usage and the published prices unless a row says "billed"; a row says "billed" only after reconciliation against Console billing. Unknown or unavailable usage is never recorded as zero. No content, path or key is recorded here.

## Story 3.2 — demo fixture recording

Prices (verified 2026-12-08, `claude-haiku-5-5`, prompts up to 100,000 tokens): USD 0.10 per million input tokens, USD 0.50 per million output tokens. Approval CG-1 (Checkpoint 422): one attempt; planning budget USD 0.02 (not an enforced limit); theoretical exposure USD 0.60 acknowledged; no credit purchase.

| Attempt | Date and time (UTC) | Approval | Outcome | Failure stage | Paid request | Counted input (source) | Reported input / output (source) | Cost (USD) | Reconciliation |
|---|---|---|---|---|---|---|---|---|---|
| 3.2-A1 | 2026-12-08T13:46:15Z | CG-1 (Checkpoint 422); G-REC [D] 2026-12-08 | exit 0; HTTP 200; stop `complete`; gates passed; C0–C7 pass | — | yes | 5,807 (printed count, developer-reported; metadata `counted_input_tokens`) | 5,807 / 2,234 (metadata `input_tokens`, `output_tokens`) | 0.0016977 calculated: 5,807 × 0.10/M + 2,234 × 0.50/M | Console reconciliation pending |

- **3.2-A1 notes:** model `claude-haiku-5-5`, effort `low`, detail `standard`, language `nb`, no course code; generation 10,582 ms (developer-reported); within the USD 0.02 planning budget; counted input below the 20,000-token escalation threshold and equal to the reported input. No retry; no credit purchase. Key lifecycle (SR23): the key line was emptied, demo mode and call cap 1 kept, the temporary key revoked and zero keys confirmed in the Console [D] on 2026-12-08.
- **Running total, Story 3.2:** USD 0.0016977 calculated, 1 attempt; Console reconciliation pending.
