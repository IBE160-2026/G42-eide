# Cost log

Paid and possibly paid provider requests for AI Study Buddy, one row per run that may have contacted the provider (Story 3.2 SR14, SR32). Costs are **calculated** from provider-reported usage and the published prices unless a row says "billed"; a row says "billed" only after reconciliation against Console billing. Unknown or unavailable usage is never recorded as zero. No content, path or key is recorded here.

## Story 3.2 — demo fixture recording

Prices (verified 2026-12-08, `claude-haiku-5-5`, prompts up to 100,000 tokens): USD 0.10 per million input tokens, USD 0.50 per million output tokens. Approval CG-1 (Checkpoint 422): one attempt; planning budget USD 0.02 (not an enforced limit); theoretical exposure USD 0.60 acknowledged; no credit purchase.

| Attempt | Date and time (UTC) | Approval | Outcome | Failure stage | Paid request | Counted input (source) | Reported input / output (source) | Cost (USD) | Reconciliation |
|---|---|---|---|---|---|---|---|---|---|
| 3.2-A1 | 2026-12-08T13:46:15Z | CG-1 (Checkpoint 422); G-REC [D] 2026-12-08 | exit 0; HTTP 200; stop `complete`; gates passed; C0–C7 pass | — | yes | 5,807 (printed count, developer-reported; metadata `counted_input_tokens`) | 5,807 / 2,234 (metadata `input_tokens`, `output_tokens`) | 0.0016977 calculated: 5,807 × 0.10/M + 2,234 × 0.50/M | Console reconciliation pending; see the Story 3.5 reconciliation records (2026-12-12) |

- **3.2-A1 notes:** model `claude-haiku-5-5`, effort `low`, detail `standard`, language `nb`, no course code; generation 10,582 ms (developer-reported); within the USD 0.02 planning budget; counted input below the 20,000-token escalation threshold and equal to the reported input. No retry; no credit purchase. Key lifecycle (SR23): the key line was emptied, demo mode and call cap 1 kept, the temporary key revoked and zero keys confirmed in the Console [D] on 2026-12-08.
- **Running total, Story 3.2:** USD 0.0016977 calculated, 1 attempt; Console reconciliation pending.

## Story 3.5: final real-mode quality session (12 December 2026)

- **Prices:** re-verified 2026-12-12 from the developer's screenshot of the official pricing [S]: `claude-haiku-5-5`, prompts up to 100,000 tokens, USD 0.10 per million input and USD 0.50 per million output tokens.
- **Approvals:** G-RUN-1 (Checkpoint 460), G-RUN-2 (463), G-RUN-3 (465), one attempt each.
- **Limits:**
  - `AI_CALL_CAP=3` per backend process, effort `low`; planning budget USD 0.02 (not an enforced limit).
  - Calculated exposure USD 0.0139 per call, USD 0.0417 for three (not a cap).
  - Console workspace limit USD 2, organization limit USD 5, prepaid USD 5.00 displayed, automatic top-up off [S].
- **Process:** backend PID 35260, without `--reload`. `AI_MODE` and `AI_CALL_CAP` were set in its terminal, a deviation from the specification that the developer approved; the key was only in `backend/.env`.
- **Sources:**
  - log lines: from the developer's screenshots [S];
  - costs: calculated by Claude Code [A];
  - document permission: see `citation-quality.md` (Story 3.5).

| Run | Date and time (UTC) | Document; inputs | Outcome | Counted input | Reported input / output | Count / generation | Cost (USD) | Reconciliation |
|---|---|---|---|---|---|---|---|---|
| R1 | 2026-12-12, about 05:03 | D2 (English PDF); `nb`, Standard, no course code | HTTP 200 count and generation; stop `complete` | 3,215 | 3,215 / 2,353 | 453 ms / 12,131 ms | 0.001498 calculated | pending |
| R2 | 2026-12-12, about 05:15 (screenshot time; request time unconfirmed) | D3 (Norwegian PDF); `nb`, Standard, no course code | HTTP 200 count and generation; stop `complete` | 3,535 | 3,535 / 1,882 | 305 ms / 7,669 ms | 0.0012945 calculated | pending |
| R3 | 2026-12-12, time not reported | D1 (`samples/innkjop-og-lager.pdf`); `nb`, Detaljert, no course code | HTTP 200 count and generation; stop `complete` | 5,805 | 5,805 / 2,328 | 332 ms / 9,394 ms | 0.0017445 calculated | pending |

- **Session total:**
  - 12,555 input and 6,563 output tokens (19,118 in all); **USD 0.004537 calculated**, within the planning budget.
  - Counted and reported input were equal in every run, and every run was below the 20,000-token threshold.
  - No retry.
- **Separate `not_found` entry:**
  - Before R1 the developer saw a `not_found` backend entry. Its cause, and whether it involved a provider request, are unconfirmed.
  - Three paid generations then completed under the cap of 3, which is consistent with, but does not prove, it not having been a paid generation.
  - It is not recorded as zero usage. Pending with the session reconciliation.

### Reconciliation records (G-CONSOLE and G-KEY-END, 12 December 2026)

From the developer's Console screenshots [S] (workspace AI Study Buddy; all keys and models; last 30 days; account filter: the developer's account at G-CONSOLE, all accounts at G-KEY-END, with equal totals); arithmetic [A].

| Day | Calculated tokens (in / out / total) | Console daily total | Calculated cost | Console displayed cost | Status |
|---|---|---|---|---|---|
| 2026-12-05 (Story 2.11 S1–S3) | 17,331 / 6,243 / 23,574 | 23,574 | USD 0.0048546 | USD 0.0049 | token total matches exactly; cost agrees at the displayed precision |
| 2026-12-08 (Story 3.2, 3.2-A1) | 5,807 / 2,234 / 8,041 | 8,041 | USD 0.0016977 | USD 0.0017 | as above |
| 2026-12-12 (Story 3.5, R1–R3) | 12,555 / 6,563 / 19,118 | not yet shown | USD 0.004537 | not yet shown | **pending** (Story 3.7) |

- **Not confirmed:**
  - The per-day input/output split was not shown separately by the Console table.
  - The actual billing deductions were not observed: the prepaid balance displayed USD 5.00 while spending displayed USD 0.01.
  - These rows are therefore not "billed".
- **30-day baseline before the session:**
  - 26,309 input + 10,275 output = 36,584 tokens. This equals 30 November (3,171 / 1,798, reconciled in Story 2.11) plus 5 December plus 8 December, exactly.
  - Calculated cost USD 0.0077684, displayed as USD 0.01.
- **After the session** (screenshot about 06:59 CET; Console data last updated 04:55 UTC, before R1): the totals were unchanged at 36,584. The expected total after the session is 55,702 (38,864 / 16,838). The session day stays pending and is **not evidence of zero usage or zero billing**.
- **Key lifecycle [D]:**
  - The temporary workspace key `story-3-5-temp` was deleted.
  - `backend/.env` was set back to `AI_MODE=demo` and `AI_CALL_CAP=1` with an empty key line, and the backend stopped.
  - No active key remains in the workspace; to be re-confirmed at G-CLOSE.

## Story 3.7: session-day reconciliation (D4, 12 December 2026)

From the developer's Console screenshots [S] (workspace AI Study Buddy; all API keys, accounts and models; data last updated 2026-12-12 07:46 UTC); arithmetic [A]. Requirements: [Story 3.7 spec](../../_bmad-output/implementation-artifacts/spec-3-7-final-privacy-security-and-spending-safeguard-verification.md).

| Item | Expected | Console | Status |
|---|---|---|---|
| 30-day tokens (in / out / total) | 38,864 / 16,838 / 55,702 | 38,864 / 16,838 / 55,702 | match exactly |
| 2026-12-12 UTC tokens (Story 3.5, R1–R3) | 19,118 | 19,118 | match exactly |
| 2026-12-12 UTC cost (Claude Haiku 5.5) | USD 0.004537 (calculated) | USD 0.0045 | match at the displayed precision |
| Web searches | 0 | 0 | match |

- **Billing:**
  - The displayed prepaid balance went from USD 5.00 to USD 4.99, a displayed reduction of USD 0.01. This is consistent with the recorded spending (USD 0.0123054 calculated for 30 November to 12 December).
  - Automatic top-up is still off, and the Console states that API requests stop when the balance is exhausted.
- **Not reconciled:**
  - Exact unrounded credit deductions and per-request billing are not reconciled; the Console shows two decimals only.
  - This record is token and displayed-cost agreement, not an exact billing audit.
- **The Story 3.5 `not_found` entry:**
  - The backend produces `not_found` only from the framework's handling of an unknown address (`backend/app/api/errors.py`), never from the generation pipeline; this was reproduced in the Story 3.7 keyless run.
  - It therefore involved no provider request. Its trigger stays unknown.
  - The token agreement above is a separate Console observation, not derived from this code finding.
- **Story 3.7 itself:** no paid call, no free count, no key.
