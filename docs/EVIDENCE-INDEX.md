# AI Study Buddy — evidence index

A map from each assessment theme to the evidence that already exists in this repository. It links to the records rather than repeating them. Read the [README](../README.md) to run the app and the [implementation notes](IMPLEMENTATION-NOTES.md) for how it is built.

Evidence tags used in the records:
- **[D]:** a developer decision or statement;
- **[S]:** a developer screenshot or observation;
- **[A]:** automated, by Claude Code or CI.

## Contents

1. [Course requirements and their status](#course-requirements-and-their-status)
2. [Requirements and planning](#requirements-and-planning)
3. [Architecture decisions](#architecture-decisions)
4. [BMAD development workflow](#bmad-development-workflow)
5. [AI prompting, saved prompts and developer steering](#ai-prompting-saved-prompts-and-developer-steering)
6. [Developer approvals and corrections](#developer-approvals-and-corrections)
7. [Git, pull requests and CI](#git-pull-requests-and-ci)
8. [Quality assurance](#quality-assurance)
9. [Accessibility verification](#accessibility-verification)
10. [Privacy, security and cost controls](#privacy-security-and-cost-controls)
11. [Known limitations and accepted deviations](#known-limitations-and-accepted-deviations)
12. [Final README and implementation notes](#final-readme-and-implementation-notes)
13. [Success measures SM-1 to SM-3](#success-measures-sm-1-to-sm-3)
14. [Representative development examples](#representative-development-examples)
15. [Who did what](#who-did-what)

## Course requirements and their status

| Requirement | Status | Source |
|---|---|---|
| Git and GitHub; work pushed to the assigned repository | confirmed | [course-context reconciliation](../_bmad-output/planning-artifacts/prds/prd-G42-eide-2026-09-16/reconcile-course-context.md) |
| Plan with BMAD (brief → PRD → architecture → epics and stories), implement with Claude Code | stated by the lecturer | [feedback on the brief](../_bmad-output/planning-artifacts/briefs/brief-G42-eide-2026-09-14/tilbakemelding-product-brief.md), line 55 |
| Runnable by the examiner from the README, without the group's keys or paid accounts; local execution is enough, no deployment | stated by the lecturer (feedback line 64; clarification of 2026-11-17 [D]) | as above; [README](../README.md) |
| For an easy project, the top level needs a well-worked design, thorough testing, a clearly documented process and a working README, with "prompts, iterasjoner og tester" visible in the repository | lecturer's grading guidance in feedback (not a rubric) | feedback on the brief, line 51 |
| Reflection report (Del 2): 3000–5000 words; saved prompts and documentation of the development steps requested; written by the developer, preparation **ongoing** | template obtained by the developer [D, 2026-12-12]; the template is not in the repository | [`issues.md`](../.logs/amma-kwaasi-eide/issues.md) (U-2) |
| Del 2 format, deadline and submission channel | **unconfirmed** in the repository | `issues.md` (U-2, open) |
| Course AI-use rules | assessed by the developer for the sample PDF on 2026-12-07; final check before submission | [`samples/PROVENANCE.md`](../samples/PROVENANCE.md) (U-1); `issues.md` (U-1, open) |

## Requirements and planning

The BMAD planning chain, each with the developer's decision log (`.memlog.md`):

- **Brief:**
  - [brief](../_bmad-output/planning-artifacts/briefs/brief-G42-eide-2026-09-14/brief.md);
  - [decision log](../_bmad-output/planning-artifacts/briefs/brief-G42-eide-2026-09-14/.memlog.md);
  - [lecturer feedback](../_bmad-output/planning-artifacts/briefs/brief-G42-eide-2026-09-14/tilbakemelding-product-brief.md).
- **PRD:**
  - [PRD](../_bmad-output/planning-artifacts/prds/prd-G42-eide-2026-09-16/prd.md) and [addendum](../_bmad-output/planning-artifacts/prds/prd-G42-eide-2026-09-16/addendum.md);
  - [decision log](../_bmad-output/planning-artifacts/prds/prd-G42-eide-2026-09-16/.memlog.md);
  - [lecturer feedback](../_bmad-output/planning-artifacts/prds/prd-G42-eide-2026-09-16/tilbakemelding-prd.md);
  - the reconciliations against the [brief](../_bmad-output/planning-artifacts/prds/prd-G42-eide-2026-09-16/reconcile-brief.md) and the [course context](../_bmad-output/planning-artifacts/prds/prd-G42-eide-2026-09-16/reconcile-course-context.md).
- **Architecture:** see [Architecture decisions](#architecture-decisions).
- **UX:**
  - [DESIGN](../_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/DESIGN.md) and [EXPERIENCE](../_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/EXPERIENCE.md);
  - [decision log](../_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/.memlog.md);
  - the [accessibility review](../_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/review-accessibility.md).
- **Epics and stories:** [`epics.md`](../_bmad-output/planning-artifacts/epics.md), with the requirement inventory, three epics, the stories and the open items U-1 and U-2.
- **Changes of course:** the sprint change proposals of [2026-11-11](../_bmad-output/planning-artifacts/sprint-change-proposal-2026-11-11.md) and [2026-11-29](../_bmad-output/planning-artifacts/sprint-change-proposal-2026-11-29.md).

## Architecture decisions

- [Architecture spine](../_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/ARCHITECTURE-SPINE.md): AD-1 to AD-22, the binding rules.
- [REVIEWER-EXPLAINER](../_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/REVIEWER-EXPLAINER.md): a plain-language tour.
- [Decision log](../_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/.memlog.md) and the [architecture reviews](../_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/reviews/) (adversarial, rubric, input reconciliation, technical verification).
- [Implementation notes](IMPLEMENTATION-NOTES.md#architecture-decision-traceability): where each AD lives in the code, and its evidence.

## BMAD development workflow

- **Story specs** in [`_bmad-output/implementation-artifacts/`](../_bmad-output/implementation-artifacts/): one per story or fix, 41 at the end of Story 3.8. Each has:
  - a frozen block (intent, acceptance criteria, requirements, allowlist, verification, gates), protected by a SHA-256 hash;
  - after the block, the dated records: the freeze and decisions, reviews, runs and closeout.
- [`sprint-status.yaml`](../_bmad-output/implementation-artifacts/sprint-status.yaml): the status of every story.
- **The workflow:** each story runs through checkpoints and gates (G0 → implementation or session → review → G-COMMIT → G-PR → G-MERGE → G-CLOSE), and nothing is committed, pushed or merged without the developer's explicit approval (AD-21).

## AI prompting, saved prompts and developer steering

The Del 2 template requests saved prompts. Four kinds of record exist; only the first two are in the repository.

| Record | What it holds | Where |
|---|---|---|
| Session logs | One per story or task, written by Claude Code at the end of the work with the `sesjonslogg` skill: Task, Plan, Result, Open items. They are **retrospective summaries, not verbatim prompts** (AR-21); many quote or summarise the developer's checkpoint instructions | [`.logs/amma-kwaasi-eide/`](../.logs/amma-kwaasi-eide/) (57 logs) |
| Spec records | The developer's decisions at each checkpoint, recorded after each frozen block with the tag [D] | the story specs (above) |
| Claude Code transcripts | The full sessions, including every prompt | a private folder `Documents/IBE160-AI-records/` on the developer's own computer, outside the repository. They contain personal data and are never committed |
| ChatGPT conversations | The developer's use of ChatGPT (see [Who did what](#who-did-what)) | the developer's own ChatGPT account; not in the repository |

How saved prompts are provided with Del 2, for example as selected excerpts, is the developer's decision. This index only records where they are.

The open-items list [`issues.md`](../.logs/amma-kwaasi-eide/issues.md) (128 items at the end of Story 3.8, 33 open) shows what was found, deferred, decided and resolved across the sessions.

## Developer approvals and corrections

- Every spec records the developer's approvals and decisions ([D]), each gate's outcome, and any deviation the developer accepted.
- The checkpoint instructions in the session logs show the developer setting scope, rejecting or limiting proposals, and asking for corrections. See [Representative development examples](#representative-development-examples).

## Git, pull requests and CI

- **Repository:** [github.com/IBE160-2026/G42-eide](https://github.com/IBE160-2026/G42-eide).
  - 257 commits on `main` (185 without merges) at the end of Story 3.8.
  - 183 commit messages carry the `Co-Authored-By: Claude` trailer.
- **Pull requests:** [72 merged](https://github.com/IBE160-2026/G42-eide/pulls?q=is%3Apr+is%3Amerged): one branch per story, plus fix, amendment and closeout branches (for example PR #24, a performance fix).
- **CI:** [GitHub Actions](https://github.com/IBE160-2026/G42-eide/actions) (`.github/workflows/ci.yml`) runs the backend tests, the frontend tests and the production build on every pull request, with no secrets. The last story PR, #72, run 48976042636: backend 2,251 passed and 2 skipped; frontend 1,441 passed; build succeeded.

## Quality assurance

All in [`docs/testing/`](testing/):

- [Test notes](testing/test-notes.md):
  - the manual demo milestone (Story 1.21);
  - the real-mode milestone (Story 2.11), with T-1 to T-3;
  - the offline and keyless demo check (Story 3.3);
  - the **automated test traceability table** (Story 3.4);
  - the final real-mode session (Story 3.5);
  - the final UI and accessibility verification (Story 3.6);
  - the final privacy, security and spending-safeguard verification (Story 3.7).
- [Citation quality](testing/citation-quality.md): the developer's own ratings of page references (NFR-6).
- [Cost log](testing/cost-log.md): every paid call, calculated cost, and the Console reconciliation.

## Accessibility verification

- [Test notes, Story 3.6](testing/test-notes.md#final-ui-and-accessibility-verification-story-36-12-december-2026):
  - automated headless-browser checks;
  - Lighthouse;
  - the developer's manual checks;
  - reused screen-reader evidence;
  - real mode against a simulated backend.
- B1 is met. B2 is **partly met**, and the English-voice finding F1 is **unresolved**.
- WCAG 2.2 AA is a design and testing target, **not a compliance claim**.
- Earlier evidence: the Story 1.21 and Story 2.11 sections of the same file, and the UX [accessibility review](../_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/review-accessibility.md).

## Privacy, security and cost controls

- [Test notes, Story 3.7](testing/test-notes.md#final-privacy-security-and-spending-safeguard-verification-story-37-12-december-2026):
  - secret hygiene across the Git history and the build;
  - a keyless run with outbound access blocked;
  - the npm audit remediation;
  - the safeguard checks.
- [Cost log](testing/cost-log.md): paid calls and the Console reconciliation, to the Console's displayed precision.
- [`samples/PROVENANCE.md`](../samples/PROVENANCE.md): authorship, AI assistance and the U-1 assessment of the sample lecture and the demo results.
- README privacy statement and cost controls: [README](../README.md#ekte-modus-valgfritt-med-egen-api-nøkkel).

## Known limitations and accepted deviations

- [Implementation notes: known limitations and unresolved findings](IMPLEMENTATION-NOTES.md#known-limitations-and-unresolved-findings).
- [README: Kjente begrensninger](../README.md#kjente-begrensninger).
- **Accepted deviations and limitations:** in each spec's records. Examples:
  - Story 3.6: F36-01, F36-02, DV1–DV4;
  - Story 3.7: D3.
- **Open findings:** in [`issues.md`](../.logs/amma-kwaasi-eide/issues.md).

## Final README and implementation notes

- [README](../README.md) (Norwegian): the examiner route through the keyless demo, real-mode setup, tests, troubleshooting and limitations. Verified by a fresh-clone walkthrough, 29 of 29 checks (Story 3.8), performed **before** the six Story 3.8 documentation corrections; the walkthrough was reused for those wording-only corrections and not repeated.
- [Implementation notes](IMPLEMENTATION-NOTES.md) (English): what was built, why, and the trade-offs. Both documents went through a ChatGPT-assisted developer review, with six corrections (Story 3.8 G-REV).

## Success measures SM-1 to SM-3

| Measure | Evidence |
|---|---|
| **SM-1** functional completion (NFR-11): a pass gives a summary and at least 5 flashcards, quiz items and key concepts, with every PDF page reference matching a real marker; bad files are refused | [traceability table](testing/test-notes.md#automated-test-traceability-story-34-from-12-december-2026) (Story 3.4); real runs in [test notes, Story 3.5](testing/test-notes.md#story-35-final-real-mode-quality-session-12-december-2026) and [citation quality](testing/citation-quality.md); the reviewed demo fixture ([PROVENANCE](../samples/PROVENANCE.md)) |
| **SM-2** explainability (NFR-12, self-assessed) | [implementation notes](IMPLEMENTATION-NOTES.md), [REVIEWER-EXPLAINER](../_bmad-output/planning-artifacts/architecture/architecture-G42-eide-2026-10-26/REVIEWER-EXPLAINER.md), the decision logs; the developer's own explanation is assessed in person, not here |
| **SM-3** documented process (NFR-13) | the Git history, pull requests and CI runs; the story specs; the session logs and `issues.md` |

## Representative development examples

Each example cites the record. Attribution follows the records: [D] is the developer, [A] is Claude Code or CI.

1. **Lecturer feedback changed the design.**
   - The feedback on the brief rated "Kjørbar for sensor" a risk, because the app would need a key the examiner does not have, and suggested a demo mode ([feedback](../_bmad-output/planning-artifacts/briefs/brief-G42-eide-2026-09-14/tilbakemelding-product-brief.md), line 64).
   - The project added a keyless demo mode with a recorded, manually reviewed fixture (AD-13, AD-22; Stories 1.13, 3.2 and 3.3; [PROVENANCE](../samples/PROVENANCE.md)).
2. **An AI explanation was challenged.**
   - Claude Code proposed that the Narrator English-voice finding was caused by a missing English OneCore voice.
   - The developer instructed that it be treated as a hypothesis. It was recorded as unverified, not as the cause, and F1 stays unresolved. See the [Story 3.6 spec](../_bmad-output/implementation-artifacts/spec-3-6-final-manual-ui-and-accessibility-verification.md), lines 231 and 262.
3. **AI-written documents were corrected in a ChatGPT-assisted developer review.**
   - The ChatGPT-assisted developer review of the final README and implementation notes required six corrections [D]. Among them:
     - an absolute claim that nobody else could spend the credits;
     - a statement implying that every "KI-tjenesten svarte ikke" error happens before a paid call.
   - See the [Story 3.8 spec](../_bmad-output/implementation-artifacts/spec-3-8-final-readme-and-implementation-explanation.md), the G-REV record.
4. **A review finding was fixed on a fix branch.**
   - A code review found quadratic regex backtracking in stage 2 (finding 1.8-R1), which could hold the backend for minutes.
   - It was fixed with tests on a separate branch: [PR #24](https://github.com/IBE160-2026/G42-eide/pull/24), `fix/1-8-r1-stage2-page-tag-regex`.
5. **A failed verification was recorded, not hidden.**
   - The first attempt of the Story 3.7 keyless run passed 20 of 30 checks, because of faults in the test harness itself.
   - The faults were recorded, corrected and the run repeated (30 of 30). See the [Story 3.7 spec](../_bmad-output/implementation-artifacts/spec-3-7-final-privacy-security-and-spending-safeguard-verification.md), the G-RUN record.
6. **Scope management and trade-offs.**
   - In Story 3.6 the developer reduced the remaining manual workload and stopped further Narrator testing [D]. Historical evidence was accepted as substitute (DV1–DV4), and B2 was kept "partly met" rather than upgraded (Story 3.6 spec, lines 260–265).
   - In Story 3.7 the developer accepted named limitations (D3) instead of buying a key for more tests.
7. **Responsible AI use.**
   - **Sample lecture:** the developer assessed the course's AI-use rules for the AI-assisted sample lecture (U-1, [PROVENANCE](../samples/PROVENANCE.md)).
   - **Documents sent to Anthropic in Story 3.5:** only the developer's own sample and two fictional, ChatGPT-generated documents (Story 3.5 spec, line 56; session log 946, line 37).
   - **Paid calls:** each was individually approved, under Console spend limits with automatic top-up off.
   - **Keys:** temporary keys were revoked or deleted after the sessions, and no active key remains in the workspace ([`issues.md`](../.logs/amma-kwaasi-eide/issues.md), the Console and key items; [cost log](testing/cost-log.md)).
8. **Quality judgements stayed with the developer.** Citation ratings and the real-mode quality judgements are the developer's own (NFR-6; [citation quality](testing/citation-quality.md); [test notes, Story 3.5](testing/test-notes.md#story-35-final-real-mode-quality-session-12-december-2026)).

## Who did what

From the records, and the developer's own statements where marked.

- **The developer:**
  - **Steering:** scope decisions, and every approval and decision at the checkpoints and gates ([D] in the specs).
  - **Manual checks:**
    - UI, accessibility, citation and real-mode checks;
    - the Console checks;
    - the creation and deletion of API keys.
  - **Course rules and material:** the U-1 assessment; the core content of the sample lecture ([PROVENANCE](../samples/PROVENANCE.md)).
  - **Reviews:** document reviews and corrections.
  - **Del 2:** writing the reflection report (ongoing).
- **Claude Code** (in BMAD sessions, each change approved by the developer):
  - the specs;
  - the application code and tests;
  - the automated checks ([A]);
  - the session logs;
  - the README and implementation notes;
  - this index;
  - commits, pushes and merges, only when approved.
- **ChatGPT:**
  - **Documented in the repository:**
    - structuring, expanding and polishing the sample lecture draft, and generating its diagram from the developer's concept ([Story 1.12 spec](../_bmad-output/implementation-artifacts/spec-1-12-add-the-original-norwegian-sample-lecture-pdf.md), lines 85–87);
    - the two fictional test documents of Story 3.5;
    - reviewing photographs in Story 3.3 (session log 948, line 65).
  - **Developer-reported** [D, 2026-12-12]: a broader role in
    - prompt preparation;
    - specification review;
    - technical guidance;
    - testing and troubleshooting;
    - project management.

    These conversations are not in the repository.
  - **Del 2:** the developer is preparing the reflection report with ChatGPT; this is ongoing, not completed.
- **The lecturer:** 6 commits: the repository setup, the `sesjonslogg` skill and its instruction, a technology reference file, and the feedback on the brief and the PRD. The feedback notes that it was prepared with AI support.
- **Verified by testing:** only what CI, the automated suites and the recorded manual checks show, each with the limits stated in its record.
