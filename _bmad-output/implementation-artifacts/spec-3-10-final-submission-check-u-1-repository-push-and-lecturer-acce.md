---
title: 'Story 3.10: Final submission check (U-1, repository push and lecturer access)'
type: 'documentation'
created: '2026-12-12'
status: 'done'
route: 'dispatch'
review_loop_iteration: 0
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/samples/PROVENANCE.md'
  - '{project-root}/docs/testing/test-notes.md'
  - '{project-root}/.logs/amma-kwaasi-eide/issues.md'
---

<!-- Frozen at the Checkpoint 494 G0 approval. The frozen block runs from "## Intent" up to, not including, the line "<!-- End of the proposed frozen block. -->"; its SHA-256 is recorded in the freeze record after the end marker (LF-normalised lines joined with LF). Records go after the end marker. -->

> **Status:** revision 2 (Checkpoint 494 G0 approval, 2026-12-12), with the developer's decisions D1 to D6 applied, including the amended S4 (D4). Base: branch `story/3-10-final-submission-check-u-1-repository-push-and-lecturer-acce` at `ce4b546` (Story 3.9 closeout, documentation only, not pushed) on `main` `cae2492`.

## Intent

**Problem:** the repository must be ready for submission and assessment:
- the deliverables are complete and on GitHub;
- the examiner can find the README, the app and the evidence;
- U-1 has passed its final gate;
- the lecturer can open the repository;
- every closeout record, including this story's own, is on remote `main`.

**Approach:**
- Verify and record. Reuse existing evidence: the green CI run of PR #73 and the Story 3.7 to 3.9 records.
- Make no application change. Start no server and make no paid call. Change no dependency.
- Do not re-run full test suites locally. Run only the targeted pytest files that pin a document this story edits.
- Do not change permissions or visibility.
- Do not write reflection text.

## Acceptance criteria (authoritative: `epics.md` Story 3.10)

The criteria are summarised here. "Blocker" means submission cannot proceed until the criterion is met.

| # | Criterion | Blocker? |
|---|---|---|
| S1 | U-1 has been rechecked as the final gate. The result and its source are recorded in `samples/PROVENANCE.md` and `issues.md`. | **yes** |
| S2 | Hygiene: no secrets, `.env`, course PDFs, raw transcripts or AI output about non-public material in the repository; the samples have provenance; the decision on the `.claude/` and `_bmad/` folders is recorded (AR-20). | **yes** |
| S3 | Final state: every story merged through its PR, and local `main` equals `origin/main` with no uncommitted tracked changes. CI is green on the final `main` commit, and its hash is recorded. The code, README, `docs/`, `samples/`, planning artifacts and `.logs/` are on GitHub. | **yes** |
| S4 | **Amended by D4:** a simple public access check confirms that the repository opens without signing in, and the date is recorded. That check, together with the public visibility, the course-organisation location, the existing collaborator permissions and the lecturer's earlier contributions, is the evidence of access. No personal response from the lecturer is required unless the course instructions explicitly require one. No record claims that the lecturer has personally verified current access. | **yes** |
| S5 | Reflection report: it is checked on GitHub only if the confirmed instructions say it is submitted through the repository. Otherwise its status is recorded in `issues.md`. | no (Del 2 is separate) |
| S6 | The Developer Checklist, D-12 and `issues.md` have been reviewed: each item is either done, or open with a reason. The MVP exclusions (D-14 Gemini, D-15 the Phase 2 quiz, PRD §6.2) are listed as future work, and NFR-2 holds (no accounts, login or saved history). | no (documentation) |
| EV | The final `main` hash, the CI link, the access-check date and the hygiene result are in `test-notes.md` and the final session log. | yes (part of S3) |

## Findings from read-only discovery (2026-12-12)

**Repository state**
- 33 open issues in `issues.md`, none of them force-closed.
- No open PRs.
- `main` = `origin/main` = `cae2492`.
- The tree is clean apart from the 30 protected untracked entries.

**Visibility and access** (GitHub API, read-only)
- The repository `IBE160-2026/G42-eide` is **public**, in the course organisation.
- It has three collaborators: two admin accounts and one write account.
- The authenticated account has push but not admin rights.
- The lecturer's git author made six commits to `main` (initial setup, the `sesjonslogg` skill and instruction, and feedback on the product brief and PRD). These commits show that the lecturer worked in this repository; they do not show the lecturer's current access.

**Hygiene** (preliminary scan, rerun at execution)
- The only tracked env files are `backend/.env.example` and `frontend/.env.example`.
- The only tracked PDF is `samples/innkjop-og-lager.pdf`, the approved sample with provenance.
- No `.jsonl` or other transcript files are tracked.
- No `sk-ant-…` key pattern is found in tracked files.
- `.gitignore` excludes `_bmad/config.user.toml`, `_bmad/custom/*.user.toml`, `_bmad/render/` and `.claude/settings.local.json`.

**Tool folders** (issue 9)
- The only tracked file under `.claude/` is `.claude/skills/sesjonslogg/SKILL.md`, which the lecturer added.
- `_bmad/` and the 29 `.claude/skills/bmad-*` folders are untracked: they are the 30 protected entries.

**CI** (issue 88)
- `.github/workflows/ci.yml` runs on `pull_request` only.
- A merge commit on `main` therefore has no CI run of its own. S3 requires a green run on the final `main` commit.
- Issue 88 records that adding a `push` trigger was approved as the direction at Checkpoint 329.

**Secret scanning**
- The API does not show the `security_and_analysis` settings to a non-admin account.
- The Developer Checklist item "secret scanning turned on where available" can only be confirmed by the developer or an admin. Public repositories get secret scanning for partner patterns automatically.

**U-1** (issue 19)
- The developer assessed U-1 on 2026-12-07 as "allowed with conditions", with confirmations UQ1 to UQ8. Condition (5) and UQ8 require a recheck in Story 3.10.
- Since then, the developer has reported one new piece of course information: the Del 2 template (Checkpoint 489), covering length, saved prompts and development steps. It says nothing reported about sample documents.
- **The only open item is the developer's final confirmation.** The assessment itself does not need to be repeated.

**Reflection report** (issue 20)
- Confirmed facts (developer-reported): 3000–5000 words; saved prompts and the development steps are requested.
- Unknown: the language, the file format, the deadline and the submission channel.
- Del 2 is being prepared separately with ChatGPT. There is no evidence that it is submitted through the repository.

## Proposed scope

1. **Workflow (D3):** add `push: branches: [main]` to the `on:` block of `.github/workflows/ci.yml`. This is two lines; the jobs stay unchanged.
2. **U-1 record (D1):** append a "Final check (Story 3.10, 2026-12-12)" paragraph to the U-1 subsection of `samples/PROVENANCE.md`. The paragraph states the developer's confirmation, its source and the date. It edits no existing line.
3. **`docs/testing/test-notes.md`:** append the section "Final submission check (Story 3.10)". It holds:
   - the hygiene result;
   - the tool-folder decision;
   - the access-check date;
   - the Developer Checklist, D-12 and `issues.md` reconciliation table (done, or open with a reason);
   - the MVP exclusions as future work, and the NFR-2 statement;
   - the S5 status;
   - the hash and CI link of the final substantive `main` commit, filled in by the closeout PR (see D6).
4. **`issues.md`:** append updates only. Close 19 (U-1), 9 (tool folders) and 88 (CI on `main`) once each is met. Issue 20 stays open with its reason (S5). The other open items stay open, each with its existing reason.
5. **Sprint status and the spec:** set `3-10` to `in-progress`, then `review`, then `done`. Spec records go after the end marker.
6. **Session log 941.**
7. **Verification:**
   - rerun the hygiene scan;
   - run the targeted pytest files that pin `PROVENANCE.md` (`test_demo.py`, `test_demo_sample_pdf.py`, `test_sample_pdf.py` and `test_record_fixture.py`); these are local and free;
   - CI on the PR and on the `main` push.

   The full suites and the walkthrough are not rerun.

**Out of scope:**
- application code and dependencies;
- the README and the implementation notes (unchanged; S1 to S4 need no README change);
- the reflection report;
- repository permissions and visibility;
- the retrospective;
- force-closing issues.

## Developer decisions (approved at G0, 2026-12-12)

- **D1 (U-1, final gate): confirmed.**
  - The developer confirms that no new course instructions have been received since 2026-12-07, apart from the reflection report template.
  - The existing permissions and the U-1 confirmations (UQ1 to UQ8) remain unchanged.
  - A dated "Final check" paragraph is added to the U-1 subsection of `samples/PROVENANCE.md`; all existing content is preserved.
  - Issue 19 is closed.
- **D2 (issue 9): approved as recommended.**
  - The tracked `sesjonslogg` skill stays.
  - `_bmad/` and the `bmad-*` skills are excluded.
  - The existing prompt evidence is preserved.
  - Private transcripts are never committed.
  - Selected, redacted prompt excerpts are handled separately with Del 2.
  - Issue 9 is closed, without claiming that the prompt submission requirements are fully resolved.
- **D3 (issue 88): approved.**
  - The `push: branches: [main]` trigger is added, and all existing CI behaviour is preserved.
  - Issue 88 is resolved only after the push run on `main` has been verified green, so it closes in PR B.
- **D4 (lecturer access): S4 amended as above.**
  - Secret-scanning settings are not a submission blocker.
  - No permission or visibility change is made.
- **D5 (issue 20): approved.**
  - Issue 20 stays open, with the confirmed requirements and the remaining unknowns recorded.
  - Del 2 is being prepared separately with ChatGPT.
- **D6 (route to remote `main`): the two-PR approach is approved.**
  - **PR A** carries the substance:
    - `ce4b546`;
    - the CI trigger;
    - the S1 to S6 records;
    - status `review`.
  - **PR B** carries only the records:
    - the hash of `M_A` and its push-run CI link;
    - closing issue 88;
    - G-CLOSE and status `done`;
    - the sprint line `done`;
    - the closing section of the session log.
  - Every commit, push and merge keeps its own approval boundary.
  - All closeout records reach remote `main`.
  - No issue is closed unnecessarily.

## Verification plan

- **Hygiene:** `git ls-files` for env files, PDFs, transcripts and key patterns. The result is recorded.
- **Tests:** the targeted pytest files after the `PROVENANCE.md` edit.
- **CI:**
  - PR A: CI green on the PR, then the `main` push run on `M_A` is green;
  - PR B: CI green on the PR, then the developer confirms the `main` push run on `M_B` is green.
- **Final state:** local `main` equals `origin/main`; no tracked changes; the 30 protected entries are untouched; the closeout records are on remote `main`.

<!-- End of the proposed frozen block. -->

## Freeze record (G0, 2026-12-12)

- **Approval:** the developer approved revision 2 with decisions D1 to D6, including S4 as amended by D4.
- **Frozen block:** SHA-256 `3afc47cd10b4bc72bcdc9a1489e225261d32221c7502da1707e3e2b3c40855c7`, computed over the LF-normalised lines from "## Intent" up to the end marker, joined with LF.

## Implementation record (G-REV, 2026-12-12)

**Changed files** (uncommitted):
- `.github/workflows/ci.yml`: `push: branches: [main]` added under `on:`; the `pull_request` trigger and all jobs are unchanged.
- `samples/PROVENANCE.md`: a "Final check (Story 3.10, 2026-12-12)" paragraph, inserted only.
- `docs/testing/test-notes.md`: the section "Final submission check (Story 3.10), 12 December 2026" (S1 to S6), appended.
- `.logs/amma-kwaasi-eide/issues.md`: updates appended.
  - Issue 19 (U-1) and issue 9 (tool folders) are closed. Issue 9 is closed without claiming that the prompt-submission requirements are resolved.
  - Issue 20 stays open with the confirmed facts and the unknowns.
  - Issue 88 stays open until the push run on `main` is verified green (PR B).
  - No other issue was changed.
- `_bmad-output/implementation-artifacts/sprint-status.yaml`: `3-10` set to `review`.
- Untracked: this spec and session log 941.

**Placement of the U-1 paragraph:**
- The sample section's U-1 subsection is hash-pinned by `test_demo.py::test_provenance` (`STORY_112_SECTION_SHA256`). A first insertion there failed that test and was moved before anything was committed.
- The paragraph now sits in the demo-fixture section's subsection "### Course AI-use rules (U-1)", which is not hash-pinned and already refers to the Story 3.10 final gate.
- This placement meets the frozen wording ("the U-1 subsection of `samples/PROVENANCE.md`") and D1 ("add the dated final-check paragraph to samples/PROVENANCE.md"), and every existing line is preserved.

**Verification:**
- **Tests:** a targeted pytest run of `test_demo.py`, `test_demo_sample_pdf.py`, `test_sample_pdf.py`, `test_record_fixture.py` and `test_readme_real_mode.py` gave 414 passed and 4 skipped. The full suites were not rerun; CI runs them on the PR.
- **Hygiene rescan:** no change from the first scan.
  - Env files: only the two `.env.example` files.
  - The only tracked PDF is the approved sample.
  - No `.jsonl` files and no key pattern.
  - No browser storage outside `frontend/__tests__/`.
- **Public access check:** the repository web page returned HTTP 200 without signing in, and the unauthenticated API reports `visibility: public`.
- **State:** `HEAD` is `ce4b546`, which is preserved. The 30 protected entries are untouched. The frozen block's hash is unchanged.
- No application change, no server start, no paid call and no permission change.

## G-CLOSE record (Checkpoint 498)

- **Pull request:** PR #74, head `2857287fa95366c7c6513c3c09b1d6b9a5e52950`. It carries `ce4b546` (the Story 3.9 closeout) and `2857287`.
- **PR CI:** run 48989132242 passed.
  - Backend: 2,251 passed, 2 skipped.
  - Frontend: 1,441 tests passed; the build succeeded.
- **Merge:**
  - normal merge commit `cf6eb6d4c4616e1b125692fe08d4f5aead77b751`, pinned to the head; parents `cae2492` and `2857287`;
  - the merged tree `1b9e6795…` equals the head tree;
  - local `main` = `origin/main`.
- **S3 (CI on the final substantive `main` commit): met.** Push run 48989536099 on `cf6eb6d` passed.
  - Backend job 150680643983: 2,251 passed, 2 skipped.
  - Frontend job 150680644282: `npm ci` found 0 vulnerabilities, 1,441 tests passed, and the build succeeded.
  - Issue 88 is closed.
- **Correction to the record:** PR A appended the closing notes to issues 9 and 19 but left their boxes as `- [ ]`. The closeout ticks both as `[x]`; their recorded outcome is unchanged.
- **Final status:**
  - S1, S2, S3, S4 (amended) and S6 are met.
  - S5 is recorded: Del 2 is separate, and U-2 stays open.
  - Story 3.10 and Epic 3 are done. The optional retrospective was skipped.
  - 30 items remain open in `issues.md`, each with its reason. None was force-closed.
- **Route to remote `main`:** the closeout reaches remote `main` through PR B (records only, D6).
  - Its merge commit is the last `main` commit, with its own push CI run.
  - The developer confirms that run on GitHub; it cannot be recorded inside the commit itself.
