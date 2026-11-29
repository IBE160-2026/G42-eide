# Sprint Change Proposal — streamlined development workflow for Epics 2 and 3

- **Date:** 2026-11-29
- **Project:** G42-eide (AI Study Buddy)
- **Status:** approved by the developer (workflow at Checkpoint 329, this record at Checkpoint 330)
- **Scope:** Minor (process only). No product requirement, acceptance criterion, architecture rule, story or dependency changes.

## 1. Reason

Half of the stories remain, and the developer has limited time. Story 1.21 showed that repeated handovers and manual sessions cost more than they added.

## 2. Approved decisions (Checkpoint 329)

1. **Three handovers per story:** A, plan and specification approval; B, implementation, testing, review, corrections and one delivery report; C, merge, verified in the next story's Handover A.
2. **Tests:** targeted tests during development and one full applicable regression run before the pull request; CI runs both suites on every pull request.
3. **Mutation testing:** risk-based, for Stories 2.1, 2.2, 2.3 and 2.6.
4. **Independent code review:** Stories 2.1–2.3, 2.6 and 3.1; normal code review elsewhere. Independent specification review before freezing for high-risk stories.
5. **Closeout:** status and log are carried into the next story's branch; separate closeout pull requests only at epic boundaries.
6. **Manual checks:** short smoke checks for UI stories; Narrator, Lighthouse and responsive verification consolidated at Stories 2.11 and 3.6. The T-1 to T-3 sessions of those two milestones are **not** combined; reassessed after 2.11.
7. **G-4:** the per-story wrap check is an automated browser check.
8. **Evidence:** unchanged evidence is reused. One session log per story.
9. **Stories 2.8 and 2.9:** one combined specification; separate branches and pull requests.
10. **Retrospectives:** optional ones are skipped for now and stay `optional`.

Also approved as directions, to be specified in their own scope and not implemented in Story 2.1:

- **C1 (Story 2.2):** the AI call cap may be zero, as Story 3.7 requires; every other positive-integer setting stays positive.
- **C2 (before Story 3.10):** CI also runs on pushes to `main`, as Story 3.10 needs a CI result on the final `main` commit.

## 3. Check against binding rules

| Rule | Result |
|---|---|
| AD-21 / AR-22: one branch and pull request per story, code review, CI on every pull request, approval of every commit, push and merge | Kept. A commit or push approval may name several commits. |
| AD-21 / `CLAUDE.md`: session logs with `sesjonslogg` | Kept. A story's later sessions are added to its one log, which is the skill's own rule for continued work. Commits follow the group's approval rule. Reading confirmed by the developer at Checkpoint 330 (Q4): a story's log is committed on its own branch, as AD-21 says; only its post-merge closeout lines and status travel on the next story's branch. |
| AD-20 / AR-21: testing layers | Kept |
| UX-DR-39: T-1 to T-3 at implementation milestones and before submission | Kept: Story 2.11 and Story 3.6 |
| Story 3.10: final state | **Note:** carrying closeout forward leaves the last story's status to an epic-boundary closeout, which must come before Story 3.10's final hash is recorded (accepted at Checkpoint 330). |

With that reading, no binding rule conflicts with the approved changes.
