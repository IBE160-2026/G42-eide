# Citation quality

Human review of AI-generated study material against its source, per sample (Story 3.2 SR15, A4, SR35). Every rating, exception, language assessment and decision is the developer's own; this file records them and proves nothing about semantic accuracy by itself. Content excerpts appear only as AR-20 allows.

## Sample lecture: `innkjop-og-lager.pdf`

- **Candidate:** attempt 3.2-A1, SHA-256 `549e22ffe1c9cdd04a74f75146a4b99357496702c3bc0fc0106b1164db80ed55`, 4,865 bytes, recorded 2026-12-08T13:46:15Z (`claude-haiku-5-5`, effort `low`, `standard`, `nb`, no course code).
- **Items:** summary 1, flashcards 7, quiz 6, key_concepts 6; 27 citation rows; cited pages 1, 2, 3, 5, 6 (page 4 has no extractable text).
- **Automated checks:** gates passed; compatibility C0–C7 pass. These prove structure only.
- **Status:** human review completed at gate G-REV on 2026-12-08 (Checkpoint 424). Every rating, the language assessment and the decision below were given by the project developer, entry by entry, in the checkpoint conversation; no exceptions were approved. At G-REV, promotion (gate G-PROM) was pending; the file's SHA-256 at G-REV was `ece68f00004df509489e25374b8721cde018b556a86ee3e5db422cd017ead427`.
- **Promotion:** gate G-PROM completed on 2026-12-08: the project developer ran `promote` (exit 0); fixture SHA-256 (LF) `c141b691867ff49a5fc0a369e4929a0fc26704b71932a4c81800c7cba50a0747`. Recorded at Checkpoint 429; the review sections below are unchanged.

### Citation review

| Entry | Page | Support | Content | Exception | Reviewer | Date |
|---|---|---|---|---|---|---|
| summary | 1 | supports | accurate | — | project developer | 2026-12-08 |
| summary | 2 | supports | accurate | — | project developer | 2026-12-08 |
| summary | 3 | supports | accurate | — | project developer | 2026-12-08 |
| summary | 5 | supports | accurate | — | project developer | 2026-12-08 |
| summary | 6 | supports | accurate | — | project developer | 2026-12-08 |
| flashcards[1] | 1 | supports | accurate | — | project developer | 2026-12-08 |
| flashcards[2] | 3 | supports | accurate | — | project developer | 2026-12-08 |
| flashcards[3] | 3 | supports | accurate | — | project developer | 2026-12-08 |
| flashcards[3] | 6 | supports | accurate | — | project developer | 2026-12-08 |
| flashcards[4] | 2 | supports | accurate | — | project developer | 2026-12-08 |
| flashcards[5] | 2 | supports | accurate | — | project developer | 2026-12-08 |
| flashcards[6] | 5 | supports | accurate | — | project developer | 2026-12-08 |
| flashcards[7] | 6 | supports | accurate | — | project developer | 2026-12-08 |
| quiz[1] | 6 | supports | accurate | — | project developer | 2026-12-08 |
| quiz[2] | 2 | supports | accurate | — | project developer | 2026-12-08 |
| quiz[3] | 3 | supports | accurate | — | project developer | 2026-12-08 |
| quiz[4] | 3 | supports | accurate | — | project developer | 2026-12-08 |
| quiz[5] | 5 | supports | accurate | — | project developer | 2026-12-08 |
| quiz[6] | 5 | supports | accurate | — | project developer | 2026-12-08 |
| key_concepts[1] | 1 | supports | accurate | — | project developer | 2026-12-08 |
| key_concepts[2] | 2 | supports | accurate | — | project developer | 2026-12-08 |
| key_concepts[3] | 2 | supports | accurate | — | project developer | 2026-12-08 |
| key_concepts[4] | 3 | supports | accurate | — | project developer | 2026-12-08 |
| key_concepts[4] | 6 | supports | accurate | — | project developer | 2026-12-08 |
| key_concepts[5] | 3 | supports | accurate | — | project developer | 2026-12-08 |
| key_concepts[5] | 6 | supports | accurate | — | project developer | 2026-12-08 |
| key_concepts[6] | 6 | supports | accurate | — | project developer | 2026-12-08 |

### Approved exceptions

| ID | Entry | Page | Kind | Justification | Approved by | Date |
|---|---|---|---|---|---|---|

### Review result

- **Norwegian language quality:** good
- **Serious factual inaccuracies:** none
- **Unsupported citations:** none
- **Decision:** approved
- **Reviewer:** project developer
- **Date:** 2026-12-08

## Story 3.5: final real-mode quality session (12 December 2026)

The ratings, page checks, language and terminology assessments and the depth judgement are the developer's own [D], made from the app and their screenshots (kept outside the repository; not seen by Claude Code). Claude Code made no AI request and gave no rating. All runs used `claude-haiku-5-5`, effort `low`, through the app's normal interface, one attempt each. D2 and D3 are not committed, so no excerpt from them or from their results is recorded here (AR-20). The items reviewed were fixed before each run: the summary, flashcards 1 and 2, quiz 1 and key concept 1. Specification: [Story 3.5](../../_bmad-output/implementation-artifacts/spec-3-5-final-real-mode-quality-session-citations-languages-and-cost.md).

### Documents

| ID | File | Source language | Pages | Permission basis |
|---|---|---|---|---|
| D1 | `samples/innkjop-og-lager.pdf` | Norwegian | 6 (page 4 image-only) | the developer's own (`samples/PROVENANCE.md`) |
| D2 | `D2-warehouse-receiving.pdf` (not committed; SHA-256 `08655ba5a9981054f20ec9fd6eaaa1b042b62ff1f57cd9f7122e4f2976721f49`) | English | 4 | original ChatGPT-generated educational test material, fictional examples and figures, reviewed and approved by the developer; processing by Anthropic approved by the developer |
| D3 | `D3-leverandorvurdering.pdf` (not committed; SHA-256 `0fca64c8de1cf5e0e0e8431631a5574f2749fd39ea077ac983c81b0af58410f4`) | Norwegian | 4 | as D2 |

### R1: D2 (English source), Norsk bokmål, Standard, no course code

| Item | Cited pages | Rating |
|---|---|---|
| Summary | 1–4 | supports |
| Flashcard 1 | 1 | supports |
| Flashcard 2 | 1 | supports |
| Quiz 1 | 1 | supports |
| Key concept 1 | 1 | supports |

- **Page links:** the reviewed items' links were confirmed. Limit: the R1 plan called for every page link to be checked; only the reviewed items' links are recorded as checked.
- **Output:** 9 flashcards, 8 quiz questions. The Norwegian is clear and understandable, and quiz 1's numerical answer is correct.
- **Cross-language terminology (A3, NFR-7):**
  - English terms are kept well in the key concepts shown, but not consistently across sections.
  - The rule to give the original term in brackets on first use is **not fully met**.
  - This is a non-blocking limitation; no prompt change in this story.

### R2: D3 (Norwegian source), Norsk bokmål, Standard, no course code

| Item | Cited pages | Rating |
|---|---|---|
| Summary | 1–4 | supports |
| Flashcard 1 | 1 | supports |
| Flashcard 2 | 1 | supports |
| Quiz 1 | 1 | supports |
| Key concept 1 | 1 | supports |

- **Page links:** all the reviewed PDF links were confirmed correct.
- **Output:** 6 flashcards, 6 quiz questions.
- **Norwegian quality:** clear, coherent and academically appropriate. One minor adjective agreement error in flashcard 2; meaning and educational usefulness unaffected. This is one run, not evidence of error-free Norwegian in general.

### R3: D1, Norsk bokmål, Detaljert, no course code (depth comparison, G-C7)

- **Checks:** the developer confirmed the PDF page links, and the page-4 notice for the image-only page was shown. Output: 6 flashcards, 6 quiz questions. No item ratings, by design.
- **Comparison:** the R3 screenshots against the committed Standard fixture (`samples/demo-response.json`, attempt 3.2-A1: same document, language, model, effort and course-code setting), as summarised by the counts Claude Code measured offline [A]; whether the developer also viewed the fixture's content itself is not recorded. The fixture measured offline: summary 124 words in 6 sentences; 7 flashcards; 6 quiz questions; 6 key concepts; 526 words in all.
- **Developer's judgement: PARTLY.**
  - Detaljert appears to give greater explanatory depth, particularly in the summary.
  - Both summaries cite pages 1, 2, 3, 5 and 6. Detaljert has 6 flashcards against Standard's 7, and both have 6 quiz questions.
  - The R3 word counts and a systematic comparison of individual explanations were not made, so no consistent increase in depth across sections is claimed.
  - This is a limited observation of one run per level, not proof of consistent model behaviour.

### Historical evidence for D1 (not performed in this session)

| Criterion | Historical run | Record |
|---|---|---|
| A1 for D1 | Story 2.11 S1 (5 December 2026; `nb`, Standard, course code `LOG100`) and S2 (`en`, Standard, no course code), 5 items each, all "supports"; Story 3.2 attempt 3.2-A1 (8 December 2026; `nb`, Standard), 27 citation rows, all "supports" (above) | `test-notes.md` (Story 2.11 category C); this file |
| A2 (`nb` and `en` output of a Norwegian document) | S1: every page link in every tab checked [D]. S2: page references recorded as valid; terminology recorded as three bracketed pairs and one further term. Limits: the S2 evidence was recovered afterwards from the developer's notes and screenshots ([S]); "on first use" is not recorded; the every-link check is recorded for S1 only | `test-notes.md` (RA18, RA19) |
| A4 (TXT) | S3: a TXT byte copy of `samples/innkjop-og-lager.md`, `nb`, Detaljert; no page references | `test-notes.md` (RA20, S3) |

### Summary

- **PDFs with citation ratings:** three (D1 historical, D2, D3). 20 of 20 reviewed items are rated "supports" across R1, R2 and historical S1/S2, plus 27 of 27 rows for 3.2-A1. This is a small fixed sample, not a measure of overall accuracy (NFR-6).
- **Limitations:**
  - terminology on first use with an English source not fully met (R1);
  - one minor Norwegian agreement error (R2);
  - depth only partly shown (R3);
  - one run per setting.
