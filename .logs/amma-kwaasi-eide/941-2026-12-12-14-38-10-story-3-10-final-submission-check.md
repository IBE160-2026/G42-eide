# Story 3.10: Final submission check

## 2026-12-12 kl. 14:38 — Amma Kwaasi-Eide

### Oppgave
Checkpoint 494: plan Story 3.10 (final submission check: U-1, repository push, lecturer access). Prepare a concise spec focused on submission readiness, with the developer decisions consolidated into one checkpoint, and stop at G0.

### Plan
- Read-only discovery: the acceptance criteria in `epics.md`, the Developer Checklist, U-1 in `samples/PROVENANCE.md`, issues 9, 19, 20 and 88, the CI triggers, the tracked tool folders, the hygiene scan, and the visibility and collaborators through read-only `gh api` calls.
- The draft spec: [spec-3-10-final-submission-check-u-1-repository-push-and-lecturer-acce.md](../../_bmad-output/implementation-artifacts/spec-3-10-final-submission-check-u-1-repository-push-and-lecturer-acce.md).

### Resultat
- Draft spec written (untracked, `status: 'draft'`), with decisions D1 to D6:
  - D1: the U-1 final confirmation;
  - D2: the tool folders and saved prompts;
  - D3: a `push` trigger for `main` in CI;
  - D4: the lecturer-access check;
  - D5: issue 20 is non-blocking;
  - D6: a two-PR route to remote `main`.
- Findings:
  - the repository is public;
  - no `.env` files are tracked, only the two `.env.example` files;
  - the only tracked PDF is the approved sample;
  - no transcripts and no key pattern are tracked;
  - the only tracked file under `.claude/` is the `sesjonslogg` skill;
  - CI runs on pull requests only.
- No commits, pushes, workflow changes or permission changes; no servers started, no tests run, no paid calls.

### Åpne punkter
- G0 approved later the same day (D1 to D6); see the next section.

## 2026-12-12 kl. 15:05 — Amma Kwaasi-Eide

### Oppgave
G0 approved with decisions D1 to D6, including S4 as amended by D4. Freeze the spec, implement Story 3.10 and stop at G-REV.

### Plan
- Freeze revision 2.
- Edit only the records and the CI trigger, using fail-closed scripts.
- Verify with the targeted pytest files and a hygiene rescan.
- Stop at G-REV with nothing committed.

### Resultat
- **Spec:** frozen, SHA-256 `3afc47cd…55c7`; status `review`; freeze and implementation records written after the end marker.
- **`.github/workflows/ci.yml`:** `push: branches: [main]` added; existing behaviour unchanged.
- **`samples/PROVENANCE.md`:** the "Final check (Story 3.10, 2026-12-12)" paragraph inserted into the demo-fixture U-1 subsection. The sample section is hash-pinned by `test_demo.py::test_provenance`; a first insertion there failed the test and was moved.
- **`docs/testing/test-notes.md`:** a new section, "Final submission check (Story 3.10)", covering S1 to S6.
- **`issues.md`:** U-1 and the tool-folder issue closed; U-2 and the CI-on-`main` issue updated and still open.
- **Sprint status:** `3-10` set to `review`.
- **Tests:** the targeted pytest run gave 414 passed and 4 skipped.
- **Hygiene rescan:** clean.
- **Public access check:** HTTP 200 without signing in; `visibility: public`.
- Nothing committed or pushed. `ce4b546` and the 30 protected entries are unchanged.

### Åpne punkter
- U-2: the reflection report's format, deadline and submission channel are unknown (already in `issues.md`).
- CI on `main`: closes once a push run on `main` has been verified green (already in `issues.md`).
