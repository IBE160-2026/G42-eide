# Provenance of the files in `samples/`

This note records where each bundled sample file comes from, who made it, how AI tools were involved, and what it may be used for. It has one section per sample. Later samples (for example the demo fixture (Story 3.2; formerly a temporary fixture of Story 1.13)) get their own sections below.

## Sample lecture: `innkjop-og-lager.pdf`

### Files

| File | Role | SHA-256 |
|---|---|---|
| `innkjop-og-lager.pdf` | the sample lecture PDF (pinned in `backend/tests/test_sample_pdf.py`) | `2e831fac413529b552fe97dae13b58f41947d2e99f41b306a3e3cd8686f45e63` |
| `innkjop-og-lager.md` | source text of the lecture | `c4d3f690e08a7050bbc603ce9485551f17af1ed98bd60493c2c0ed348c5da64f` |
| `vareflyt.jpg` | the diagram on page 4 | `65e77aa4471a18230e095ce06815385c2fb21ae6b2e21cff104ba69e4856e63b` |
| `build_sample_pdf.py` | the deterministic build script | (code; reviewed with the tests) |

The PDF is built only from `innkjop-og-lager.md` and `vareflyt.jpg` by `build_sample_pdf.py`:

```
uv run --project backend python samples/build_sample_pdf.py
```

The build is deterministic: the same two inputs always give the same PDF bytes, and the tests check that a rebuild reproduces the pinned SHA-256.

### What it is

- **Title:** *Innkjøp, lagerstyring og vareflyt i verdikjeden*.
- **Language:** Norwegian Bokmål.
- **Pages:** 6 A4 pages. Page 4 is the only image-only page (the diagram); pages 1, 2, 3, 5 and 6 carry text.
- **Nature:** original Norwegian teaching material prepared as the sample lecture for AI Study Buddy. Its examples (the shop, the suppliers "Leverandør A" and "Leverandør B", the figures on page 6) are fictional; no real companies or people are named.

### Who made it

- **The developer** supplied the core ideas, the explanations, the supplier-choice reasoning and the replenishment (reorder-point) calculation, and reviewed and approved the full lecture text on 2026-11-14. The developer also proposed and approved the diagram concept, and reviewed and approved the generated diagram.
- **ChatGPT (GPT-6)**, on 2026-11-14, helped structure, expand and polish the Norwegian lecture draft. Part of the final wording is therefore AI-assisted.
- **The diagram** was generated with ChatGPT's image-generation tool on 2026-11-14 from the developer's approved concept, then reviewed and approved by the developer. It was not hand-drawn by the developer, and it was not copied from any source. It shows a conceptual purchasing and retail process in which purchasing coordinates decisions and orders; it is not a route of physical goods or a map of locations.
- **Claude Code** assisted with the Story 1.12 implementation specification, the transcription of the approved text into `innkjop-og-lager.md`, the build script, the tests and the draft of this note. It did not change the lecture wording except for the three edits the developer approved, listed below.

### Transcription from the approved text

The developer-approved text and diagram are kept outside the repository. The approved text has SHA-256 `8d0ea851b2325945d7eb566639e7ca65f63d603e629413b7d839c00f0d4e5599`; `vareflyt.jpg` is a byte-for-byte copy of the approved diagram. Only these developer-approved changes were made to the text:

- **K1 (formatting only):** the six `---` separators were removed.
- **K2:** the page 4 section, which described the diagram and instructed that page 4 hold only the image, was replaced by the image reference, so page 4 shows only the diagram.
- **K3:** "– utkast til Story 1.12" was removed from the subtitle.

A word-level comparison showed no other difference. Details are in the Story 1.12 specification (`_bmad-output/implementation-artifacts/spec-1-12-add-the-original-norwegian-sample-lecture-pdf.md`, Implementation Notes).

### Background

The topics draw on the course LOG505 Innkjøpsledelse og forhandling at Høgskolen i Molde (Forelesning 1 – Innledning, 11.01.2024) as conceptual background only. That lecture is not in this repository, and the sample was not copied from it: no slides, figures, wording or examples were copied.

### Copyright and permitted use

© the developer. Use is permitted for this course project's demonstration, subject to the course's rules. This is not an open licence.

### Course AI-use rules (U-1): assessed for Story 3.2 on 2026-12-07; final check in Story 3.10

#### Status until 2026-12-07

The course's rules on AI-assisted content have not been checked yet (open item U-1). The sample is approved for development and testing only and is **not yet approved for submission**. U-1 must be checked before Story 3.2 (the first paid fixture recording) and again before final submission. This note makes no finding on whether the AI assistance meets those rules.

#### Assessment for Story 3.2 (2026-12-07)

- **Course information (reported by the developer):** the developer and the project adviser (ChatGPT — AI project adviser; an AI tool, not a human academic adviser, an institutional authority or the lecturer) reviewed the IBE160 project description and "Sensorveiledning – Del 1, IBE160 Programmering med KI, Applikasjon og prosess (70 %), Høst 2026". As reported, they expect AI-assisted development; make students responsible for directing and quality-assuring AI-generated work; require AI use and development decisions to be documented; expect test data where appropriate; and the project description contemplates LLM-based document processing and local versus cloud processing.
- **Limitations of the evidence:** the documents reviewed do not explicitly address AI-generated illustrations in sample documents and do not prescribe separate lecturer approval for a test fixture; the developer did not locate a separate overall assessment guide in the course materials located (this does not mean that none exists). Under the approved clarification UG1, this silence is recorded as a limitation and is not treated as a prohibition. No lecturer approval is claimed.
- **Adviser assessment (reported):** U-1 can be resolved by a documented developer assessment, as no course requirement for separate lecturer approval was identified.
- **Repository evidence:** authorship, AI assistance, background and rights as recorded in this section above.
- **Developer confirmations (2026-12-07):** the authorship facts recorded in this section are accurate (UQ1); the developer has the right to use and share the sample, including its AI-assisted text and AI-generated illustration, for testing, demonstration and inclusion in the submitted GitHub repository, which is not an unrestricted public licence (UQ2); the AI-use disclosure accurately represents the AI assistance received, and the developer agrees to maintain transparent disclosure in the final submission, including any further disclosure the course requires (UQ3); the sample contains no personal, sensitive or confidential company information, and its examples are fictional (UQ4); it contains no unauthorized third-party content (UQ5); the approved sample may be sent to Anthropic through its API within the scope below, which by itself authorizes no provider contact, token-count request, paid generation, expenditure or retry (UQ6); the approved sample and the reviewed and approved recorded output may be included in the submitted repository, and unreviewed or rejected candidates may not (UQ7); to the best of the developer's knowledge, no further course instruction conflicts with this use, and the course requirements are checked again in Story 3.10 (UQ8).
- **Developer's assessment:** allowed with conditions. **Scope:** the approved sample's use within Story 3.2: sending it to Anthropic for the recording attempt authorized under CG-1 and, only if separately authorized under CG-2, a retry with the same sample, purpose, provider and conditions; and including the sample and the reviewed recorded output in the repository. **Conditions:** (1) AI assistance remains transparently documented in `PROVENANCE.md` and `README.md`; (2) only the approved sample PDF is used for the Story 3.2 recording; (3) provider contact, API calls, costs and retries require their separate applicable operational approvals; (4) only reviewed and approved AI-generated results are included in the repository; (5) course requirements are checked again in Story 3.10 before final submission. This assessment authorizes no paid operation, provider contact or retry.
- **Submission:** U-1 is checked again as the final gate in Story 3.10.

### Approval history

All approvals are by the developer, before the files were committed (AR-20):

- **2026-11-14, G1:** the approved lecture text and diagram supplied; the diagram's content and meaning confirmed.
- **2026-11-14, G2:** the transcription `innkjop-og-lager.md` approved.
- **2026-11-14, G3:** the rendered `innkjop-og-lager.pdf` approved after visual review, with no layout changes.
- **2026-11-14, G4:** this provenance note approved.

## Demo fixture: `demo-ai-output.json`

### Origin

The demo fixture is genuine AI output, recorded once from an approved real AI run through AI Study Buddy's own pipeline (the Story 3.1 recording script, Story 3.2), never hand-edited, and reviewed by the project developer before it was promoted.

The recording is described under "Recording", the developer's review under "Citation review", "Approved exceptions" and "Review result", and the approvals under "Approval". The temporary fixture it replaced is documented in the last subsection, "Previous temporary fixture (replaced)".

### Recording

Values from the recording's printed output, its metadata and the approved fixture (attempt 3.2-A1).

- **Recorded (UTC):** 2026-12-08T13:46:15Z
- **Sample:** `innkjop-og-lager.pdf`, SHA-256 `2e831fac413529b552fe97dae13b58f41947d2e99f41b306a3e3cd8686f45e63`
- **Candidate SHA-256 (raw):** `549e22ffe1c9cdd04a74f75146a4b99357496702c3bc0fc0106b1164db80ed55`
- **Fixture SHA-256 (LF):** `c141b691867ff49a5fc0a369e4929a0fc26704b71932a4c81800c7cba50a0747`
- **Model:** `claude-haiku-5-5`
- **Effort:** `low`
- **Detail level:** `standard`
- **Output language:** `nb`
- **Items:** flashcards 7, quiz 6, key concepts 6
- **Entries:** 20
- **Citations:** 27
- **Provider-reported tokens:** counted input 5807, input 5807, output 2234
- **Usage source:** provider-reported, not reconciled with Console billing

### Files

| File | Role | SHA-256 |
|---|---|---|
| `demo-ai-output.json` | the AI-output fixture returned by the demo connector, recorded from one approved real AI run (SHA-256 of its LF-normalised bytes) | `c141b691867ff49a5fc0a369e4929a0fc26704b71932a4c81800c7cba50a0747` |
| `innkjop-og-lager.pdf` | the approved sample lecture the fixture is based on (pinned in `backend/tests/test_sample_pdf.py`) | `2e831fac413529b552fe97dae13b58f41947d2e99f41b306a3e3cd8686f45e63` |
| `innkjop-og-lager.md` | the approved source text of the sample's text pages (LF-normalised) | `c4d3f690e08a7050bbc603ce9485551f17af1ed98bd60493c2c0ed348c5da64f` |

### What it is

- **Content:** one summary and the items counted under "Recording" (Items), in Norwegian Bokmål, in the AD-9 output format, with page citations.
- **Source text:** the approved sample's text in `innkjop-og-lager.md` (see "Origin" above for how the fixture was made).
- **Inputs it represents:** detail level `standard`, output language `nb`.
- **Citations:** only the sample's text pages 1, 2, 3, 5 and 6; page 4 is image-only and is never cited.
- **Derived file:** `demo-response.json`, the exact demo success reply, is generated from this fixture by `backend/scripts/write_fixtures.py` and must be regenerated whenever this fixture or the sample changes.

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

### Approval

- **2026-12-08, G-REV:** the project developer reviewed every entry and every entry/page citation (totals under "Recording": Entries and Citations) and approved the candidate, as recorded under "Review result"; no exceptions were approved.
- **2026-12-08, G-PROM:** the project developer promoted the approved candidate with the Story 3.1 script (exit 0); the fixture's SHA-256 is given under "Recording".
- **2026-12-08, G-SYNC:** the project developer approved the synchronization of this note, the derived envelope `demo-response.json` and the README section on the demo results (Story 3.2).

### Course AI-use rules (U-1)

The course's AI-use rules were assessed for Story 3.2 on 2026-12-07; the result, its scope and its conditions are recorded in the sample section above ("Course AI-use rules (U-1)"). U-1 is checked again as the final gate in Story 3.10 before submission.

#### Final check (Story 3.10, 2026-12-12)

- **Developer confirmation (2026-12-12):** the developer confirms that no new course instructions have been received since 2026-12-07, apart from the reflection report (Del 2) template, and that the existing permissions and the confirmations UQ1 to UQ8 remain unchanged.
- **Source:** the developer's statement at the Story 3.10 G0 approval. The template, as reported by the developer, covers the report's length, saved prompts and the documentation of development steps; it was not reported to address sample documents.
- **Result:** condition (5) of the 2026-12-07 assessment is met. The sample and the reviewed recorded output are approved for inclusion in the submitted repository, under the same scope and conditions (1) to (4). This check makes no new finding beyond the developer's confirmation, claims no lecturer approval, and authorizes no paid operation or provider contact.

### Previous temporary fixture (replaced)

On 2026-12-08 the fixture above replaced a temporary fixture of Story 1.13. The text below is kept as it was written for the temporary fixture; it does not describe the current fixture.

- **Identity:** `demo-ai-output.json`, LF-normalised SHA-256 `cc18e9f290a3f2ef6d6df74cda0ca921c551e81b397af524f28c8779a4a5ce60`, Git blob `d96a20dab3e98e5095917358f90e426aa723fc01`, 5,680 bytes.
- **History:** introduced by commit `65f5e34` ("feat: approve temporary Story 1.13 demo fixture", 2026-11-15) and merged with PR #34 as `9118e2e`; drafted with assistance from Claude Code, not recorded from a real AI run; approved at G1 and G4 on 2026-11-15.
- **Totals:** one summary, five flashcards, five quiz items and five key concepts: 16 entries and 22 entry/page citations, every citation reviewed by the project developer.
- **Citation table:** not copied here; it remains in Git history, in `samples/PROVENANCE.md` from `65f5e34` to `32b14f5`.
- **Replacement:** the replacement duty below was fulfilled by Story 3.2.

#### Origin and temporary status

**TEMPORARY:** The demo fixture was drafted with assistance from Claude Code (Anthropic), using the approved sample document as its source.

The content was subsequently manually reviewed, corrected and approved by the project developer, including verification of the cited pages.

Although an AI assistant helped prepare this fixture, it was **not recorded from a real AI run through AI Study Buddy's AI-provider connector**.

This fixture is intended solely for development, testing and temporary demonstration.

Before final submission, it must be replaced with output recorded from an approved real AI run, accompanied by its own provenance documentation and manual citation review.

#### Files

| File | Role | SHA-256 |
|---|---|---|
| `demo-ai-output.json` | the TEMPORARY AI-output fixture returned by the demo connector (SHA-256 of its LF-normalised bytes) | `cc18e9f290a3f2ef6d6df74cda0ca921c551e81b397af524f28c8779a4a5ce60` |

#### Replacement duty (superseded)

This TEMPORARY fixture must be replaced by a fixture recorded from one approved real AI run, manually reviewed and committed with its own provenance note (date, model ID, inputs, reviewed), before final demo acceptance and submission (C-2, AD-13; Stories 3.1–3.3, recorded in Story 3.2). Until then, nothing may claim that the demo results come from a real AI run.

This duty was fulfilled by Story 3.2 on 2026-12-08; the fixture above replaces the temporary one.

#### Approval

- **2026-11-15, G1:** the developer (project developer) reviewed and approved the content of all 16 entries and all 22 entry/page citations, after one wording correction (quiz[5] now refers to "innkjøpsavdelingen", as the source does). The approval covers this temporary fixture only; it does not approve a real AI-generated result and does not remove the replacement duty above.
- **2026-11-15, G4:** the project developer approved the wording of this section and of the README note on the temporary demo results.

#### U-1 status of the temporary fixture until 2026-12-07

The course's rules on AI-assisted content have not been checked yet (open item U-1). This fixture is AI-drafted, so it is for development and testing only and is not yet approved for submission.
