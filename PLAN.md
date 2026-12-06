# Plan

The project plan is [PROPOSAL.md](PROPOSAL.md). It has not changed since it was
committed.

| | Commit | Time (UTC+5) |
| --- | --- | --- |
| Plan committed: "Add final project proposal" | [`75f1203`](https://github.com/bulantalaspai/scholarship-hunter-ai/commit/75f1203) | 2026-11-11 22:07 |
| First code: "feat: initialize React and FastAPI project" | [`f538375`](https://github.com/bulantalaspai/scholarship-hunter-ai/commit/f538375) | 2026-11-11 22:37 |

`git log --follow PROPOSAL.md` shows the plan's history.

This file was added on 2026-12-03 to meet the course's PLAN.md requirement. It
only points to the proposal and does not rewrite it.

## How the plan changed

These changes are recorded in [DECISIONS.md](DECISIONS.md):

- **Evaluation labels.** The proposal planned manually labelled eligibility
  cases, annotated fields, human relevance judgments and manual citation checks.
  No human labelling was completed. The final evaluation uses AI-produced labels
  instead, and [the evaluation report](evaluation/EVALUATION_REPORT.md) says so.
- **Data sources.** The catalogue covers 22 source-backed records and goes beyond
  Erasmus Mundus and DAAD. It adds Stipendium Hungaricum, MEXT, KAIST and GIST.
- **Work added beyond the proposal:**
  - a one-click Windows launcher;
  - a collection pipeline for new scholarships;
  - a local review dashboard that keeps staged drafts out of the catalogue until
    a person approves them.
- **Stretch goals.** Neither was built as a separate feature. Published
  deadlines are shown and used by the eligibility check, but there is no
  deadline tracking or reminders, and there is no application roadmap.
