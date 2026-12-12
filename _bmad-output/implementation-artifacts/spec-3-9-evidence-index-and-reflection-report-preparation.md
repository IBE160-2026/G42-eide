---
title: 'Story 3.9: Evidence index and reflection report preparation'
type: 'documentation'
created: '2026-12-12'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/docs/testing/test-notes.md'
  - '{project-root}/.logs/amma-kwaasi-eide/issues.md'
---

<!-- Frozen at Checkpoint 489 (G0). The frozen block runs from "## Intent" up to, not including, the line "<!-- End of the proposed frozen block. -->"; SHA-256 0124af27dfeb57b64f8ce530d074f8a28fa916be81491d4a083e81373e57b465 (LF-normalised lines joined with LF). Records go after the end marker. -->

> **Status:** revision 2 (Checkpoint 489, 2026-12-12), with the developer's Checkpoint 489 adjustments applied: a separate `docs/EVIDENCE-INDEX.md` linked from the README; ChatGPT's broader role recorded; the report-template facts recorded; no reflection outline, themes or questions. Base: branch `story/3-9-evidence-index-and-reflection-report-preparation` at `f65cf48` (Story 3.8 closeout, documentation only, not pushed) on `main` `21af9f9`.

## Intent

**Problem:** the examiner, and the developer writing the reflection report, need one navigable index from each assessment theme to its existing evidence. The developer also needs a factual evidence pack for the personal reflection (NFR-12, NFR-13, U-2).

**Approach:**
- Record what the course requirements are, and which are confirmed.
- The index links to the existing records instead of repeating them.
- Write the index as a separate `docs/EVIDENCE-INDEX.md`, linked from the README («Mer dokumentasjon») and from a short pointer section in `docs/testing/test-notes.md`.
- Add eight documented development examples and a who-did-what statement taken from the records and from the developer's statements.
- No reflection outline, draft, themes or questions.
- Claude Code writes **no** reflection text, first-person statement, learning claim or opinion for the developer.
- No application change, server start, test run, dependency change or paid call.

## Acceptance criteria (authoritative: `epics.md` Story 3.9)

- **F1:** the lecturer's report instructions (exact format, length, deadline, submission channel, additional requirements) are recorded in `issues.md`. Until confirmed, they stay unresolved (U-2), and nothing is assumed.
- **F2:** an evidence index in `docs/testing/test-notes.md` links each report theme to its evidence:
  - development process;
  - use of AI (session logs and `issues.md`; the private transcript backup **by existence and location only**, never copied or committed);
  - technical decisions;
  - testing and quality;
  - challenges and learning.
- **F3:** SM-1, SM-2 and SM-3 are each mapped to evidence.
- **F4:** the reflection report is **not** written by Claude Code. Claude Code may only organise evidence, or prepare a structure derived from **confirmed** instructions, with approval and under the course's AI-use rules. Any AI help is disclosed as those rules require.
- **EV:** the evidence index, and the recorded report requirements (or their unresolved status) in `issues.md`.

## Course requirements: what the repository shows [A]

| Item | Status | Source |
|---|---|---|
| Git and GitHub, work pushed to the assigned repository | **confirmed** course requirement | `prds/prd-G42-eide-2026-09-16/reconcile-course-context.md` (the course context supplied 2026-09-16) |
| Plan with BMAD (brief → PRD → architecture → epics and stories), implement with Claude Code | **stated by the lecturer** | `briefs/brief-G42-eide-2026-09-14/tilbakemelding-product-brief.md:55` |
| Runnable by the examiner from the README without the group's keys or paid accounts | **stated by the lecturer** | same file `:64`; the lecturer clarification of 2026-11-17 [D]: local execution is enough, no deployment, the README must explain running and API keys |
| For an "easy" project, the top grade needs a well-worked design, thorough testing, a clearly documented process and a working README; "prompts, iterasjoner og tester" visible in the repository | **stated by the lecturer** (grading calibration in feedback, not a rubric) | same file `:51` |
| Reflection report (refleksjonsrapport) written by the developer | **confirmed deliverable** | `epics.md:154` (U-2) |
| **Del 1** (application and development process) and **Del 2** (reflection report): exact content, language, format, length, deadline, submission channel and files | **not in the repository; unconfirmed** | named in Checkpoint 488 [D]; no official text found (searched the planning artifacts, the lecturer feedback, `.logs/` and `issues.md`) |
| **Reflection report template** (Del 2) [D, developer-reported, Checkpoint 489] | the developer has obtained the template. It specifies **3000–5000 words** and explicitly requests **saved prompts** and **documentation of development steps**. The developer prepares Del 2 separately with ChatGPT. Language, file format, deadline and submission channel are not reported here | developer statement; the template is not in the repository |
| Course AI-use and disclosure rules | **partly assessed**: U-1 assessed by the developer for the sample PDF on 2026-12-07 ("no course requirement for separate lecturer approval was identified"); final check in Story 3.10 | `samples/PROVENANCE.md` (U-1 subsection); `issues.md:19` |

**Project-defined, not course requirements:**
- AR-21: session logs as retrospective summaries, not verbatim prompts;
- the evidence-index structure in F2;
- SM-1 to SM-3 (PRD success measures, self-defined).

## Evidence inventory (verified counts at `21af9f9`) [A]

- **Planning:** the brief, PRD, architecture (spine and REVIEWER-EXPLAINER), UX (DESIGN and EXPERIENCE) and `epics.md`.
  - Four `.memlog.md` decision logs: brief, PRD, architecture, UX.
  - The lecturer's feedback on the brief and the PRD.
  - Two sprint change proposals.
- **Implementation:**
  - 41 story specs in `_bmad-output/implementation-artifacts/`, with frozen blocks, decision, review and closeout records;
  - `sprint-status.yaml`.
- **Git:**
  - 257 commits on `main`, 185 of them not merges;
  - 183 commit messages carry `Co-Authored-By: Claude`;
  - 72 merged pull requests, including fix, amendment and closeout branches, for example PR #24, `fix/1-8-r1-stage2-page-tag-regex`;
  - CI runs in GitHub Actions.
- **AI use:**
  - 57 session logs and `issues.md` (128 items, 33 open) in `.logs/amma-kwaasi-eide/`;
  - the private transcript backup on the developer's computer, outside the repository;
  - `samples/PROVENANCE.md` (AI assistance for the sample; U-1).
- **Quality:**
  - `docs/testing/test-notes.md`: the demo milestone, the real-mode milestone, Story 3.3 offline, the Story 3.4 traceability, and Stories 3.5, 3.6 and 3.7;
  - `citation-quality.md`;
  - `cost-log.md`.
- **Final documentation:** `README.md` and `docs/IMPLEMENTATION-NOTES.md`.

## Representative development examples (candidates; exact references checked at G-DRAFT)

| # | Theme | Example | Reference |
|---|---|---|---|
| X1 | Developer decision changing the design | The lecturer's brief feedback flagged that the examiner would need a key; the project added a keyless demo mode with a recorded, reviewed fixture | `tilbakemelding-product-brief.md:64` → AD-13, AD-22; Stories 1.13, 3.2, 3.3; `samples/PROVENANCE.md` |
| X2 | AI proposal challenged | The AI's explanation for the Narrator English-voice finding (a missing OneCore voice) was kept as a **hypothesis** at the developer's instruction, never recorded as the cause; F1 stays unresolved | `spec-3-6-…md:231`, `:262`; `issues.md:115` |
| X3 | AI-written documents corrected by the developer | The developer's review of the final README and notes required six corrections, among them an absolute local-security claim and an over-broad "before any paid call" statement | `spec-3-8-…md` G-REV record (`:311`) |
| X4 | Error found and fixed through review | Code review found quadratic regex backtracking (1.8-R1); fixed on a separate fix branch with tests | PR #24 (`fix/1-8-r1-stage2-page-tag-regex`) |
| X5 | Verification catching the verifier | The Story 3.7 keyless run's first attempt failed on harness faults (20 of 30); recorded and rerun, not hidden | `spec-3-7-…md:246` |
| X6 | Scope management and trade-offs | Story 3.6: the developer reduced the manual workload and stopped further Narrator testing, accepting substitute evidence DV1–DV4 with B2 kept "partly met"; Story 3.7 D3 accepted limitations | `spec-3-6-…md:260–265`; `spec-3-7-…md` freeze record |
| X7 | Responsible AI use | U-1 assessment for the AI-assisted sample; temporary keys deleted after paid sessions; real course PDFs not sent (AD-19); paid calls only with approval and Console limits; the privacy policy checked | `samples/PROVENANCE.md`; `issues.md:97`, `:4`; `cost-log.md` |
| X8 | Manual quality judgement kept with the developer | Citation ratings and the real-mode quality judgements are the developer's own (NFR-6) | `citation-quality.md`; `test-notes.md` Story 3.5 |

## Who did what (from the records and the developer's statements; no inference)

- **The developer** (records tagged [D] or [S]):
  - approvals at every checkpoint and gate;
  - decisions D-n in each spec;
  - manual UI, accessibility, citation and real-mode checks;
  - the Console checks and the key lifecycle;
  - the U-1 assessment;
  - the sample lecture's core content (`PROVENANCE.md`);
  - document reviews and corrections.
- **Claude Code:**
  - the specs and implementation, the tests and the automated checks ([A]);
  - the session logs (marked as retrospective summaries);
  - the README and implementation notes;
  - commits, only on approval (Co-Authored-By trailer).
- **ChatGPT:**
  - Documented in the repository:
    - structuring and polishing the sample lecture draft, and its diagram (`spec-1-12-…md:85–87`, `PROVENANCE.md`);
    - the Story 3.5 test documents D2 and D3 (fictional);
    - reviewing photographs in Story 3.3 (session log 948, line 65).
  - Developer-reported [D, Checkpoint 489], a broader role across the project:
    - prompt preparation;
    - specification review;
    - technical guidance;
    - testing and troubleshooting;
    - project management.

    Recorded as the developer's statement; the ChatGPT conversations are not in the repository.
  - Del 2 is prepared by the developer separately with ChatGPT.
- **Lecturer:** 6 commits: the repository setup, the `sesjonslogg` skill and its instruction, `technology.md`, and the feedback on the brief and the PRD (the feedback notes it was prepared with AI support).
- **Verified by testing:** what CI, the automated suites and the recorded manual checks show (links in the index), each with its stated limits.

## Issue review

| Issue | Belongs to | Story 3.9 action |
|---|---|---|
| `:20` U-2 report instructions | **3.9** | Record the template facts (3000–5000 words; saved prompts and development-step documentation requested; Del 2 prepared separately). **Stays open**: format, deadline and submission channel are not confirmed in the repository |
| `:19` U-1 AI-use rules | 3.10 (final gate) | unchanged; referenced in the index |
| `:9` committing `.claude/`, `_bmad/` | 3.10 decision | Record as decision input: the template requests saved prompts, and the lecturer asked for "prompts, iterasjoner" in the repository (`tilbakemelding-product-brief.md:51`). The raw transcripts hold personal data and are never committed. **Stays open**; no decision taken here |
| `:88` CI on pushes to `main` | 3.10 | unchanged |

## Submission readiness

- **Del 1:** no known blocker in the repository. The app, README, implementation notes, process evidence and CI are in place.
- **Saved prompts (template requirement):**
  - The repository has the session logs (retrospective summaries, AR-21) and the spec records of each checkpoint decision.
  - The raw transcripts are private (D3) and may not be copied into the repository (AC F2).
  - **How saved prompts are supplied for assessment is a developer decision**, for example selected excerpts with Del 2. The index states where each kind of record is; it does not decide this.
- **Open (U-2):** format, deadline and submission channel are not confirmed in the repository.
- **Story 3.10:**
  - the U-1 final check;
  - the tool-folder decision (`:9`);
  - CI on `main` (`:88`);
  - the final push and lecturer access.
- **Optional:** the Epic 3 retrospective (skipped by instruction).

## Decisions (Checkpoint 489, approved with adjustments)

- **D1, instructions:** the developer reports the template facts (above). They are recorded against `issues.md:20` and `:9` without closing any unresolved requirement.
- **D2, location:** a separate `docs/EVIDENCE-INDEX.md` (English, like the other technical documentation). A link is added under «Mer dokumentasjon» in `README.md`, and a short pointer section in `docs/testing/test-notes.md` keeps AC F2's location satisfied by reference.
- **D3:** the transcript backup is described as "a private folder `Documents/IBE160-AI-records/` on the developer's own computer, outside the repository", with no user name or full path.
- **D4:** examples X1–X8 approved, with accurate references and attribution re-checked at G-DRAFT.
- **D5:** no report structure, outline, draft, themes or questions.
- **D6:** one developer read-through, with at most one correction round.

## Requirements

| ID | Requirement |
|---|---|
| SR1 | No application, test, CI, dependency or planning-document change; no server or paid call. The only test run is the 7 README tests, because `README.md` gains one link |
| SR2 | Every count, line reference, PR number and quotation is checked against the repository at G-DRAFT |
| SR3 | No first-person reflection, opinion, feeling or learning claim written for the developer. Actions are attributed only as the records attribute them ([D], [S], [A]) |
| SR4 | No transcript content copied; the transcript backup is described per D3 |
| SR5 | No unconfirmed course requirement is presented as confirmed; unknowns are marked "unconfirmed" |
| SR6 | No credential, email or personal path; existing records are not altered, only linked |

## Allowlist

| Path | Change |
|---|---|
| `docs/EVIDENCE-INDEX.md` | new (D2) |
| `README.md` | one link line under «Mer dokumentasjon» |
| `docs/testing/test-notes.md` | one short Story 3.9 pointer section |
| `.logs/amma-kwaasi-eide/issues.md` | updates to `:20` and `:9` (not closed) |
| this specification | records after the frozen block; status |
| `_bmad-output/implementation-artifacts/sprint-status.yaml` | the Story 3.9 line only |
| `.logs/amma-kwaasi-eide/942-…-story-3-9-evidence-index-and-reflection-report-preparation.md` | the session log |

## Verification

| ID | Pass |
|---|---|
| V1 | F1: `issues.md:20` records the template facts and the items still unresolved; `:9` records the decision input; neither is closed |
| V2 | F2 and F3: every theme and SM-1 to SM-3 have working links (link-check script) |
| V3 | SR2: the references in X1–X8 and the counts re-checked |
| V4 | F4 and SR3: a scan for first-person or opinion text written for the developer, and a manual read |
| V5 | only allowlisted paths changed; SR6; prior records unchanged; the README tests pass and Demoresultater is unchanged |
| V6 | D6: the developer's review recorded |
| V7 | pull-request CI green |

## Gates

1. **G0:** approved at Checkpoint 489 with adjustments; freeze; sprint line `in-progress`.
2. **G-DRAFT:** Claude Code writes the section and the issue update; V1–V5.
3. **G-REV:** the developer's review (D6).
4. **Records → G-COMMIT → G-PR (CI) → G-MERGE → G-CLOSE.**

## Out of scope

- Writing the reflection report, its outline, themes, questions or any of its prose.
- The Epic 3 retrospective.
- The Story 3.10 checks (U-1, `:9`, `:88`, the final push, lecturer access).
- Changes to existing records.

<!-- End of the proposed frozen block. -->

## Freeze record and decisions (Checkpoint 489) [D]

- **Approval:** the spec was approved with adjustments, applied in revision 2 before freezing:
  - a separate `docs/EVIDENCE-INDEX.md`, with a README link under «Mer dokumentasjon»;
  - all eight examples approved, with accurate references and attribution;
  - ChatGPT's broader involvement documented, as developer-reported: prompt preparation, specification review, technical guidance, testing, troubleshooting and project management;
  - the developer has obtained the reflection report template and prepares Del 2 separately with ChatGPT;
  - the template specifies 3000–5000 words and explicitly requests saved prompts and documentation of development steps;
  - this information is recorded against `issues.md:9` and `:20` without closing unresolved requirements;
  - D3 and D6 approved as proposed;
  - no reflection report outline, draft or questions.
- **Frozen block:** SHA-256 `0124af27dfeb57b64f8ce530d074f8a28fa916be81491d4a083e81373e57b465`; `review_loop_iteration` 0.
- **Sprint status:** `3-9-evidence-index-and-reflection-report-preparation: backlog` → `in-progress`.

## G-DRAFT record (Checkpoint 489) [A]

- **`docs/EVIDENCE-INDEX.md`** (new, English, 231 lines), 15 sections:
  - the course requirements with their status, confirmed versus unconfirmed;
  - requirements and planning; architecture; the BMAD workflow;
  - AI prompting, saved prompts and steering: four record types, with where each is kept, and the transcript location per D3;
  - approvals and corrections; Git, pull requests and CI;
  - quality assurance; accessibility; privacy, security and cost;
  - limitations and deviations; the final README and notes;
  - SM-1 to SM-3;
  - the eight examples;
  - who did what, including ChatGPT's developer-reported broader role.

  No reflection outline, themes, questions or first-person text.
- **Reference checks (SR2):**
  - the example lines (`tilbakemelding-product-brief.md` 51, 55 and 64; Story 3.6 spec 231, 260–265 and 262; Story 3.7 spec G-RUN; Story 3.8 spec G-REV; Story 1.12 spec 85–87; Story 3.5 spec 56; session logs 946:37 and 948:65) were re-read against the files;
  - PR #24 is merged;
  - 3 epics;
  - the counts as recorded at `21af9f9`.
- **Softened to what the records show:**
  - "every key deleted" became "revoked or deleted; no active key remains";
  - "the product idea" was removed from the developer's list;
  - a claim about every PR description was removed.
- **Other changes:**
  - `README.md`: one link line under «Mer dokumentasjon». The 7 README tests pass, and Demoresultater is byte-identical.
  - `docs/testing/test-notes.md`: a short Story 3.9 pointer section to the index, which satisfies AC F2's location by reference.
  - `issues.md:20` (U-2): updated with the developer-reported template facts. **Stays open**: format, deadline and channel are unconfirmed.
  - `issues.md:9`: decision input recorded (saved prompts requested; transcripts never committed). **Stays open** for Story 3.10. Still 33 open items.
- **Checks:**
  - 138 relative links and anchors resolve across the README, the notes, the index and the test notes;
  - no first-person words in the index;
  - no email, personal path or key pattern;
  - the frozen hash is unchanged;
  - no other file changed.
- **Status:** V1–V5 met; V6 waits for G-REV; V7 for CI.

## G-REV record (Checkpoint 490) [D]

- **Review:** `docs/EVIDENCE-INDEX.md` was reviewed in full by ChatGPT, as reported by the developer. G-REV was accepted with three minor corrections; no other content changes are required.
- **Corrections applied [A]:**
  1. The 29 of 29 fresh-clone walkthrough is qualified as performed **before** the six Story 3.8 documentation corrections, and reused for them.
  2. The Story 3.8 document review and its six corrections are described as a **ChatGPT-assisted developer review**: in the final-documentation entry, example 3's heading and example 3's text.
  3. The Del 2 reflection report preparation is described as **ongoing**, not completed: in the requirements table and in two places under «Who did what».
- **Checks:** the links in the index resolve, the frozen hash is unchanged, and only allowlisted paths changed.
- **Approval:** G-COMMIT approved after these corrections (Checkpoint 490).
- **Status:** V1–V6 met; V7 (pull-request CI) pending. Status `review`; sprint line `in-progress` → `review`.

## G-CLOSE record (Checkpoint 493)

- **Pull request:** PR #73, head `69642518766207aff1c4a067a4e6665eb2dd53a6` (commits `f65cf48`, the Story 3.8 closeout, and `6964251`).
- **CI (V7): met.** Run 48979666680 passed [A].
  - Backend job 150649290336: 2,251 passed, 2 skipped (the known Linux skips).
  - Frontend job 150649290666: `npm ci` found 0 vulnerabilities; 1,441 tests passed; the production build succeeded.
- **Merge:** normal merge commit `cae2492fbb2525b9a7c0bd14a73adc40e2db3c46` at 2026-12-12T13:32:09Z, pinned to the head; parents `21af9f9` and `6964251`.
  - The merged tree `95e8d054…` equals the head tree.
  - Local `main` = `origin/main`; the Story 3.9 branch is kept.
- **Final status, unchanged from G-REV:**
  - F1–F4 met. F1 is met by recording the developer-reported template facts; format, deadline and channel stay unconfirmed in `issues.md:20`.
  - The evidence index was approved after the ChatGPT-assisted review, with three corrections.
  - `issues.md:9` and `:20` stay open for Story 3.10, with 33 open items in total.
  - No reflection text was written by Claude Code; Del 2 is ongoing with the developer.
- **Status:** `done` (spec and sprint line).
