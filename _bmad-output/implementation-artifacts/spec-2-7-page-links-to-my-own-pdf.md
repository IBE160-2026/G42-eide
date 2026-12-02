---
title: 'Story 2.7: Page links to my own PDF'
type: 'feature'
created: '2026-12-01'
status: 'done'
route: 'dispatch'
review_loop_iteration: 1
context:
  - '{project-root}/_bmad-output/planning-artifacts/epics.md'
  - '{project-root}/_bmad-output/planning-artifacts/ux-designs/ux-G42-eide-2026-10-27/EXPERIENCE.md'
  - '{project-root}/_bmad-output/implementation-artifacts/spec-2-6-generate-and-see-my-results.md'
---

<!-- APPROVED and frozen at Checkpoint 354 (2026-12-01) by the developer, as presented at Checkpoint 353, with Q1-Q6, CC-27 and SV-27 approved as recommended.
Freeze edits: status, the frozen markers, the approval tags, the "Decided questions" heading and answers, and two clarifications the developer asked for (D6: not an immutable copy; fact 6: the demonstrated path only). No row or value changed. Whole file as presented at Handover A: f1b9eea9244a7b7f9c73c10a321034cfb7efcfcb2abee0249ac43333f6218988 (frozen block then 0a18f85940c70c481c8b82cc40d3edcd0b8923833897727f11f08644694f8e0a).
Frozen-block SHA-256 (R235-01: CRLF to LF, the lines from "## Intent" through the last line matching ^\| OP\d+ , joined with LF, no trailing LF, UTF-8): 3dcd6c8b840e57637ee8bd2e96364eadf9790e77126379be82c16986e4b8d881; 22 rows (OP1-OP22). The marker lines are excluded. -->

> **Status:** approved and frozen at Checkpoint 354 (2026-12-01). Implemented as `1611c7a`; merged into `main` as `fcd9067` via PR #60 (2026-12-02); `status` is `done` since the closeout carried on Story 2.8's branch.

<frozen-after-approval reason="human-owned intent — do not modify unless human renegotiates">

## Intent

**Problem:** real-mode results from a PDF have page numbers but no links, so the student cannot check the material against the lecture.

**Approach:** when a valid result for a PDF arrives, the page creates one object URL for the submitted file and passes it to the existing `PageLinks` through `pdfSource`. Frontend only.

**Out of scope:** `Ny fil`, the not-saved note, the leave warning (2.10); error texts (2.8, 2.9); any viewer inside the page; a check that a cited page supports the content (3.4).

## Verified facts

1. **Requirements:** UX-DR-27, AC 1–3, EXPERIENCE.md → Page link: the selected file kept in browser memory, a local object URL with `#page=N`, created once per results session and revoked on `Fortsett`; nothing uploaded again or stored; TXT has no links; if a browser ignores the fragment, the PDF still opens. "AR-8" (zero persistence, AD-7).
2. **Page numbers** are already checked: the backend keeps only supplied pages, sorted and unique (AD-10), and `isGenerationResponse` requires safe, increasing integers above 0. `PageLinks` renders nothing without pages or source. The backend accepts a PDF only if the name's extension is `pdf`, so the frontend's `fileKind` agrees with every successful pass.
3. **Story 2.6 invariants:** `chooseFile` refuses in S3 and S4; an outcome is applied only for the current request while mounted; a success is fully validated before it is applied.
4. **Guaranteed by the specifications** (File API, HTML): an object URL lives until it is revoked or its creating document is destroyed; after that, new loads of it fail; its content type is the blob's `type`. Not guaranteed: `#page=N` (the viewer's choice), and what happens to a viewer that is already open. `new Blob([file], { type })` does not read or copy the file's contents in page code.
5. **Observed in headless Chrome 158** (prototype built for production, synthetic server, six-page dummy PDF, real mouse clicks):
   - a click opens a new tab without opener, with `application/pdf` and the fragment; a screenshot of link 2 shows page 2 of 6 in the viewer, whose title is the URL's identifier;
   - one URL for all panels and tab changes; two requests in all; no request from a click;
   - after revocation an open viewer looks exactly as before; a new click and a reload of that viewer show Chrome's file error page;
   - after a reload of the app, an open viewer still has its document;
   - back navigation restores S4 with working links;
   - a file changed or moved on disk after the choice: before the press, the request fails (S5); during the wait or after the results, the links open Chrome's error page, never the changed contents. Not seen: a change within the resolution of the file's time stamp (Story 2.6's GR33 sent such contents).
6. **Security, observed:** an object URL made directly from a `File` whose MIME type is `text/html` (the type comes from the operating system's settings, not from the contents) ran its script in the app's own origin. The same contents in a blob typed `application/pdf` ran nothing. This settles the demonstrated path only; it is no protection against every malicious PDF or browser fault.
7. **Prototype in Vitest:** Strict Mode creates one URL; unmounting revokes it; `<Activity>` hidden → visible revokes it and creates a new one, also in Strict Mode, with one live URL afterwards; late, failed and TXT passes create none; if `createObjectURL` throws, the results are shown without links. 1,119 of 1,122 existing tests pass; the other three assert Story 2.6's absence of links (CC-27).
8. **`<Activity>` keeps state while effects are cleaned up.** A cleanup cannot tell hiding from unmounting, so it must revoke, and the setup must be able to create again.

## Requirements

| Source | Covered by |
|---|---|
| AC 1, FR-4, UX-DR-27 | D1–D3; OP1–OP8, OP21 |
| AC 2, AR-8, AD-7 | D1, D4, D6; OP4–OP6, OP17, OP18 |
| AC 3 and "revocation" | D4, D5; OP9–OP14 |
| "And": fragment ignored, TXT, demo URL | D2, D7; OP3, OP7, OP19, OP21 |

## Decisions

- **D1 — creation:** exactly when an outcome is applied as `success` (after the mounted and id checks, AD-11 classification and full validation) **and** the submitted file's `fileKind` is `PDF`. The file is the one captured at the press. Nothing is created on choosing, pressing, waiting, failure, a stale or late reply, TXT, or in demo mode. No URL is created during render.
- **D2 — source:** `lib/pdf-source.ts` gets `createPdfUrl(file)`: `URL.createObjectURL(new Blob([file], { type: "application/pdf" }))`, or `null` for another kind or if the call throws. The type is forced [APPROVED, Q2]. `demoPdfSource()` is unchanged.
- **D3 — use:** the URL is part of the `success` state (`pdfUrl`, beside `file`). `RealOutcome` passes it as `pdfSource`. `ResultTabs`, the panels and `PageLinks` are unchanged: same markup, accessible names, `target="_blank"`, `rel="noopener"`, keyboard behaviour. Links are there from S4's first render; nothing is announced and focus does not move.
- **D4 — owner and revocation:** `RealProvider` owns the URL. Its one transition function `update()` revokes the URL of the state that is left, whenever the next state does not carry the same URL, exactly once. So every way out of S4, also a future one, revokes. Nothing else revokes: no tab change, re-render, click, `pagehide`, `visibilitychange` or timer (a `pagehide` revocation would break back navigation). A reload or closing ends the document, and with it the URL.
- **D5 — effect cleanup** (unmounting, `<Activity>` hidden): in S4 the cleanup moves to the same state with `pdfUrl: null`, which revokes. The setup, in S4 without a URL, creates a new one. So there is at most one live URL, none after unmounting, and no stale link when shown again. A new URL after being hidden is the one exception to "once per results session" [APPROVED, Q4]; it is not reachable in production today (one route).
- **D6 — the file is a reference** [APPROVED, Q1], not an immutable copy of the original: kept in memory as the browser's `File`; page code never reads it, and links cause no request to the backend or anyone else. If the file is changed, moved or deleted on disk, the links open the browser's error page instead of other contents (fact 5; Chrome).
- **D7 — no link when there is no URL** [APPROVED, Q3]: results are shown without links and without a message, as for TXT. A paid result is never lost because of a link. The demo URL is never a fallback.
- **D8 — already open tabs** [APPROVED, Q5]: revoking does not close them or remove their contents (fact 5). They belong to the student. Only new loads and reloads of the URL fail.
- **D9 — hand-over to 2.10:** `Ny fil` → `Fortsett` must leave S4 through `update()`, which revokes; it must also clear the provider's file (state and ref) and settings, and must not revoke on `Avbryt` or `Esc`. A new pass from S4, if one is ever added, must do the same. Story 2.10's tests must assert revocation.

### CC-27 — authorized changes to existing tests [APPROVED, Q6]

Only `frontend/__tests__/generate.test.tsx`, three tests whose subject was the absence of links: GR21 for `a.pdf` (the TXT case stays, and the demo assertions stay for both), GR27's count of `a` elements (page links are allowed, nothing else), GR28's success case (exactly one `createObjectURL`, with a `Blob` typed `application/pdf`; every other prohibition stays). `choose-file.test.tsx` is unchanged.

### SV-27 — supersession [APPROVED, Q6]

Story 2.6's D7 (`pdfSource={null}`), the `createObjectURL` part of D10 and "Never", and GR18's, GR21's and GR28's statements about links and object URLs. The frozen spec is not edited.

**Ask first:** any other file, text, dependency or rule; any backend change.
**Never:** reading the file in page code, `fetch` of the object URL, storage, logging, a download attribute, `window.open`, an inline viewer, `noreferrer` or other changes to `PageLinks`, a revocation timer, new Norwegian text.

## I/O matrix

Tests: `frontend/__tests__/own-pdf-links.test.tsx` (the real `<Home />`, faked `fetch` and URL functions) and `pdf-source.test.ts`. Synthetic replies and dummy files.

| Row | Setup | Expected |
|---|---|---|
| OP1 | PDF, success | every page of summary, concepts, current card and quiz links to `<URL>#page=N`, in order; no other fragment |
| OP2 | markup and names | exactly UX-DR-27's: `_blank`, `noopener`, arrow hidden, suffix; no other attribute; keyboard-focusable as in demo |
| OP3 | TXT; item without pages | no link, no row; no URL for TXT |
| OP4 | `createObjectURL` calls from S1 to S4 | none before the applied success, then exactly one, with a `Blob` (not the `File`) of type `application/pdf` and the file's size and bytes |
| OP5 | the file's own type empty, `text/html`, wrong; names `.PDF`, `a.b.pdf`, æøå, U+202E | the blob's type is always `application/pdf` |
| OP6 | tabs, cards, answers, re-renders, 10 minutes, `focus`, `visibilitychange`, `pagehide`, `pageshow` | the same single URL; no revocation; no further request |
| OP7 | failure, error envelope, demo reply, malformed, network error, rejected press, oversize, wrong type | no URL |
| OP8 | two files chosen before the press; `change` events in S3 and S4 | the URL is for the submitted file; it stays |
| OP9 | unmounting in S4; in S2, S3, S5 | revoked exactly once; nothing created or revoked |
| OP10 | a late reply after unmounting; after hide and show during S3 | none created |
| OP11 | `<Activity>` hidden → visible in S4, twice | revoked when hidden, one new when shown; the links use the live one; results, tab, card and answers kept; nothing announced, no focus move |
| OP12 | Strict Mode: S4, unmount, hidden → visible | one live URL, never a link to a revoked one, every created one revoked in the end |
| OP13 | every transition in this table | creations and revocations pair up; nothing revoked twice; nothing unknown revoked |
| OP14 | startup check fails after hide and show in S4 | S0x, no links; the live URL is revoked on unmount |
| OP15 | `createObjectURL` throws | S4 complete, without links, message or `/api/demo`; nothing revoked |
| OP16 | English and Norwegian results | no `lang` on links, as in Story 2.6 |
| OP17 | a file whose read methods throw; spies on storage, console, `fetch`, `sendBeacon`, `window.open`, history | none used; two requests |
| OP18 | click on a link in Vitest | the default is not prevented; no handler, no request |
| OP19 | demo mode, the whole flow | links as before; `createObjectURL` never called |
| OP20 | `createPdfUrl` on its own | `null` for TXT and unsupported names, and when it throws |
| OP21 | automated browser check on the built page, synthetic server, dummy PDF | fact 5's observations repeated on the final code: real clicks and Enter open the viewer at the right page (screenshots of three pages differ as the pages do), `application/pdf`, no opener, one URL, no request; a file with a wrong OS type; changed and moved files; reload; back; viewer after revocation; Tab order and focus ring; targets ≥ 24 px; no overflow at seven widths, 200% and with text spacing; demo identical to `main`; controls: a directly created `text/html` URL does run, a revoked URL does fail, a POST is seen |
| OP22 | existing suite | passes; only CC-27's edits |

</frozen-after-approval>

## Code Map

| File | Change |
|---|---|
| `frontend/lib/pdf-source.ts` | D2; comment |
| `frontend/components/RealProvider.tsx` | D1, D3–D5 |
| `frontend/components/RealOutcome.tsx` | D3; comment |
| `frontend/__tests__/own-pdf-links.test.tsx`, `pdf-source.test.ts` | new |
| `frontend/__tests__/generate.test.tsx` | CC-27 only |
| this spec, session log 955, `issues.md`, `sprint-status.yaml` | documentation and tracking |
| **Story 2.6 closeout:** `spec-2-6-…md` (outside its frozen block), log 956, `sprint-status.yaml` | `done`, merge record |

## Verification

- **Development:** the new tests, `generate`, `page-links`, `summary`, `back-to-start`. **Before the PR, once on the final code:** the full frontend suite, lint, type check, production build. The backend is unchanged; CI runs it. OP21 from the scratch folder.
- **Selected mutations** (about 15, the lifecycle only): created at choose, press or render; before the id check; for TXT; for failures; from the `File` directly; type dropped; not revoked on cleanup, on leaving; revoked twice; revoked on tab change; not created again; `pagehide`; a throw not caught; demo fallback; a new URL per panel.
- **Normal specification and code review.** The lifecycle has one owner and one revocation point, and the security finding is settled by one forced type with a control; an independent review is not proposed.
- **Short smoke check by the developer** (about three minutes): stub through the backend's virtual-environment Python, a dummy PDF with visible page numbers; two links open the right pages, TXT has none, demo link works. The stub serves the demo PDF with `application/pdf` and `inline`.

## Decided questions (Q1–Q6 approved as recommended by the developer at Checkpoint 354)

- **Q1 (D6):** keep the file as the browser's reference, so that links stop working if the file is changed or moved on disk? **Approved: yes.** It fails closed and reads nothing. The alternative, a copy of up to 10 MB in memory, survives such changes, but reads the file in page code, adds an asynchronous step before or after a paid pass, and changes Story 2.6's privacy rule.
- **Q2 (D2):** force `application/pdf`? **Approved: yes**; without it a wrongly registered file type can run script in the app's origin (fact 6).
- **Q3 (D7):** results without links and without a message if no URL can be made? **Approved: yes**; there is no approved text, and it is not expected to happen.
- **Q4 (D5):** accept a new URL after `<Activity>` hiding? **Approved: yes**; the alternatives are a stale link or a leak.
- **Q5 (D8):** accept that already open PDF tabs keep their contents after revocation? **Approved: yes**; a page cannot close them.
- **Q6:** CC-27 and SV-27 as listed? **Approved: yes.**

## Review log

**Checkpoint 353, normal specification review** (by the author, with the prototype):

| Finding | Severity | Disposition |
|---|---|---|
| R353-01: the MIME type of a `File` comes from the operating system; an object URL made from it can run as HTML in the app's origin | MAJOR | D2, Q2; OP5, OP21 |
| R353-02: revoking in the effect cleanup alone leaves dead links after `<Activity>` hiding; not revoking leaks | MAJOR | D5, Q4; OP11, OP12 |
| R353-03: a throwing `createObjectURL` inside the outcome handler would lose a paid result | MAJOR | D2, D7; OP15 |
| R353-04: "kept in browser memory" is a reference, not a copy; a changed file breaks the links | MINOR | D6, Q1 |
| R353-05: revoking on `pagehide` would break back navigation | MINOR | D4; OP6, OP21 |
| R353-06: the first control for R353-01 was vacuous (its pop-up was blocked); repeated with a user gesture | MINOR (check only) | fact 6 |
| R353-07: the viewer's title is the URL's identifier, not the file name; the object URL (a random identifier) can appear in the browser's own history | NOTE | accepted; nothing of the document is in it |

**Checkpoint 354, normal code review** (by the author; no independent review for this story):

| Finding | Severity | Disposition |
|---|---|---|
| R354-01: OP21's colour reader ran in a background tab and returned nothing, so six checks failed and two records ("unchanged") were vacuous | MINOR (check only) | screenshots are decoded outside the browser; repeated |
| R354-02: one over-long comment line in `RealOutcome` | NOTE | wrapped; comment only, the built page files are byte-identical to those OP21 checked |

No product defect was found.

## Verification record (Checkpoint 354, 2026-12-01)

| Check | Result |
|---|---|
| OP1–OP20 | 68 new tests pass (`own-pdf-links.test.tsx` 44, `pdf-source.test.ts` 24); every page test also checks that creations and revocations pair up (OP13) |
| OP21, headless Chrome 158, built page, synthetic server, dummy PDF | 98 checks pass, 0 fail, including six negative controls; demo identical to the approved Story 2.6 snapshot in 21 states |
| OP22, full frontend suite on the final code | 1,190 passed in 37 files (1,122 + 68); only CC-27's edits |
| Mutations (lifecycle and security) | 33 on scratch copies: 30 killed; three survive with a reason, see below |
| Lint, type check, production build | pass |
| Dependencies, backend | unchanged; CI runs the backend suite |
| Manual smoke check | developer-reported pass at Checkpoint 355, see below |

**Surviving mutations:** "revoked although kept" and "created again although live" cannot be told apart today, because the cleanup has always cleared the URL before a setup runs and no transition keeps it; the checks are kept for Story 2.10. "Announced again after show" has no effect: the status region is not yet mounted again when the provider's setup runs.

**R353-01 on the final code:** a `File` named `x.pdf` with the type `text/html`. Control, the `File` used directly as an object URL after a user gesture: the tab opened, its script ran in the app's origin and wrote to the app's `localStorage`. Product: the same file through the real file input, a generation and a click on the real page link: the tab opened as `application/pdf`, no script ran and nothing was stored. This concerns the demonstrated path only. **R353-02:** OP11, OP12 and OP14, and the mutations of the cleanup and the setup. **R353-03:** OP15, also when the URL cannot be made again.

**Recorded, not judged:** an open viewer showed the same page before and after revocation and after a reload of the app; reloading that viewer gave Chrome's error page.

**Limits:** synthetic replies and dummy files; headless Chrome 158 on Windows; no screen reader, other browser, real backend or real service. The viewer is the browser's: the app guarantees the address and the type, not the page shown.

## Developer smoke check (Checkpoint 355, 2026-12-02)

**Developer-reported**, on the synthetic stub (`link_stub.py`) and the dummy files, with `npm run dev`; not repeated or observed by Claude Code. Screenshots were confirmed by the developer.

| # | Step | Reported result |
|---|---|---|
| 1 | `min-forelesning.pdf`, `Generer`, Sammendrag `PDF-side 4` | the browser's viewer opened on page 4 of 6, showing `DUMMY PDF, SIDE 4` |
| 2 | Nøkkelbegreper `PDF-side 6` | the viewer opened on page 6 of 6, showing `DUMMY PDF, SIDE 6` |
| 3 | `min-tekst.txt`, `Generer` | results shown; no PDF page links in any of the four tabs |
| 4 | stub in demo mode, reload, `Vis eksempel`, a page reference | the sample PDF opened on page 2 of 6 |

Both servers were stopped with Ctrl+C by the developer.

**Observation, synthetic server only:** the stub's terminal showed a `ConnectionAbortedError: [WinError 10053]` traceback from `link_stub.py`, in `do_GET` while writing the `GET /api/status` reply (`self.wfile.write(data)`), followed by exactly the two generation requests (`min-forelesning.pdf`, `nb`, 2,858 bytes; `min-tekst.txt`, `nb`, 501 bytes), both of which succeeded.

*Assessment: a connection interruption in the synthetic server, not a confirmed product defect; non-blocking.*
- **Reproduced on the mechanism level:** on a scratch port, a client that sent `GET /api/status` and closed the connection before the reply produced the identical traceback on the same lines (5 of 5). A normal request produced none; a fetch aborted before sending never reached the server.
- **Plausible but unproven trigger:** `AppStatusProvider` (Story 1.5, unchanged by this story) aborts its status request in its effect cleanup. In development, React Strict Mode (on by default in the Next.js App Router) runs that effect twice and aborts the first request, and the page reloads in steps 3 and 4 also abort a request in flight. Which of these caused the reported traceback was not observed.
- **Why it does not block:** the stub's threaded server handles each request separately and went on serving (both generations succeeded), the app reached the ready state, and Story 2.7 changes neither the status request nor its cleanup.
- **Not covered:** the behaviour of the real backend (uvicorn) on the same interruption was not tested here.

**Evidence limits unchanged:** synthetic server and dummy files only; no real AI service or real backend acceptance; no manual screen-reader or cross-browser check; the object URL refers to the chosen file and is not an immutable copy; revocation does not remove the contents of an already open PDF viewer; the security verification covers the demonstrated hostile-type path (R353-01), not every malicious PDF. The Story 2.10 lifecycle duties and all other open items in `issues.md` stay open.

## Closeout (Checkpoint 356, 2026-12-02)

- **Pull request:** [#60](https://github.com/IBE160-2026/G42-eide/pull/60), head `f089d12323a9cbe1367eaaabaf0de18636c66faf`; 4 commits (`b7e61fa`, `bbc6ef9`, `1611c7a`, `f089d12`), 12 files, 911 insertions, 19 deletions. Created and merged by the developer.
- **Merge:** `fcd906755fa5cba80802a627b67c5b4088293c75` (2026-12-02 02:55:55Z), parents `daf6153` and `f089d12`; the merged tree equals the approved head's tree. CI run 46798474496: Backend (pytest) and Frontend (Vitest) success.
- **Evidence limits** are those recorded at Checkpoints 354–355: synthetic server and dummy files only; no real AI service or real backend acceptance; no manual screen-reader or cross-browser check; the object URL refers to the chosen file and is not an immutable copy; revocation does not remove the contents of an already open PDF viewer; the security verification covers the demonstrated hostile-type path, not every malicious PDF. The smoke check is developer-reported; the stub's `WinError 10053` was assessed as a synthetic-server interruption.
- **Carried forward:** Story 2.10's object-URL duties, the own-PDF link limits (2.11), browser replay, the waiting state, the failure states (2.8, 2.9), the UX documents and the double click, all in `issues.md`.
- The frozen block (22 rows) is unchanged.
