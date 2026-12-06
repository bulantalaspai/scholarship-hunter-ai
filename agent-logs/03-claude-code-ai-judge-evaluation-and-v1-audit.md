# Session 3: Replacing human review with AI-judge evaluation, and the v1.0 audit (Claude Code)

| | |
| --- | --- |
| Tool | Claude Code (VS Code extension), model Claude Opus 5.5 |
| Date | 2026-12-03 |
| Result | [PR #14](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/14) and this documentation PR |
| Shows | The decision to drop the planned human review (DECISIONS.md, D6), how the AI-judge labels and scorer were built, and two times the agent was wrong (W-C6 and W-C7). |
| Format | Trimmed to the relevant exchanges; excerpt notes mark the cuts. Messages are verbatim. Tool calls are collapsed into counts, and their output is omitted. |
| Redactions | Email addresses, local file paths, attachment paths and the GitHub username are replaced with `<placeholders>`. |

---

> **Excerpt note:** The session began with a read-only status review of the repository. This excerpt shows only its full test run. Piping pytest into `tail` reported exit 0 although all 875 tests had errored, because the sandbox denied access to pytest's temp folder (DECISIONS.md, W-C7).

### Agent (Claude Code) — 2026-12-03 09:22 UTC

pytest reported **875 errors**: every test failed during setup. The `exit 0` came from `tail`, not pytest. Let me look at the actual error.

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:22 UTC

I only kept the last 40 lines, so I'll rerun one test with full output to see the cause.

_[2 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:22 UTC

All 875 backend tests pass with warnings treated as errors. A final check that the working tree is unchanged:

_[1 tool call omitted]_


> **Excerpt note:** The team decides to replace the human-review evaluation. The agent inventories the work and asks before deleting anything.

### User — 2026-12-03 09:28 UTC


Decision: we are removing the human-review evaluation completely and replacing it with (a) automatic metrics against existing gold labels and (b) an LLM-as-a-judge where no gold labels exist. Work on a new branch `feature/remove-human-review`. Ask me before deleting anything outside the human-review evaluation package.

1. Inventory first: list every file, script, test, doc section and metric that depends on the human-review package (the 3 CSVs / 568 assignments, human-review validation, "not evaluable" logic). For each metric in the proposal (eligibility accuracy, extraction F1, Precision@3, citation support, agent benchmarks) state: can it be computed from existing gold labels? If not, what's needed. Show me this table and wait for my OK.

2. After my OK:
   - Remove the human-review package, its scripts, tests and the "not evaluable until human labels" logic.
   - Compute every metric that has gold labels automatically.
   - For metrics without gold labels (likely Precision@3 relevance and citation support), act as an AI judge: create labels in `evaluation/ai_judge/` with columns for label, confidence, and a short rationale citing the official evidence; annotator = "claude-opus-5.5 (AI judge)". Mark ambiguous items "not determinable" instead of guessing.
   - Wire these into the scorer so all metrics are produced by one command.

3. Docs: update README, HUMAN_REVIEW_WORKFLOW.md (delete or replace), and the evaluation docs. Write `evaluation/EVALUATION_REPORT.md`: method, all metrics vs proposal targets, which metrics use gold labels vs AI judge, limitations (no human validation, LLM-judge bias), and a "Future work" note that human validation was not performed.

   Note: the "human review" of scholarship DRAFTS in the review dashboard (Phase 8D/8E, approve/publish) is a product feature, NOT the evaluation — do not remove it.

4. Run the full check suite (pytest -W error with --basetemp, ruff, vitest, eslint, tsc, vite build, playwright). All must pass.

5. Commit in logical commits, push, open a PR to main. Do not merge. Summarize the final metrics and what changed.



### Agent (Claude Code) — 2026-12-03 09:30 UTC

I've created `feature/remove-human-review`; no files are changed yet. Below is the inventory, then the metric table, then the decisions I need from you before I delete anything.

## Two things to know first

**1. The existing "gold" labels were also written by an AI.** The data README says the Phase 6B labels were "authored by an AI research assistant… Team or instructor adjudication is pending." So "automatic metrics against existing gold labels" means scoring against labels an earlier AI wrote. That's workable, but the report must say so.

**2. The agent code has changed since the frozen benchmark.** The last real-model run (`final_2026-11-13.json`) used the Phase 6D code. Since then, Phases 7–8 changed `agent.py`, `agent_tools.py` and `candidate_discovery.py`, and added `request_preferences.py` (about 600 lines in total). Re-scoring that file gives numbers for code that no longer exists.

## 1. Inventory of human-review dependencies

**Inside the evaluation review package. I'll remove these after your OK:**

| Item | What it is |
|---|---|
| `evaluation/human_review/` (6 files) | The 3 reviewer CSVs (568 blank assignments), `manifest.json` (284 items), `evidence.json`, README |
| `backend/evaluation/reviews.py` | Builds the package and validates the sheets (two-reviewer consensus) |
| `backend/tests/test_human_reviews.py` | 21 tests, all for `reviews.py` |
| `backend/evaluation/final.py`: `human_eligibility`, `human_extraction`, `human_relevance`, `human_citations`, `reviewed_items`, the `--review-package`/`--reviews` options, the human-review hash check | Scores against human labels. The non-review parts (miss analysis, named-target recall, operational summary) stay. |
| `backend/tests/test_final_evaluation.py` | 12 of its 16 tests cover the human-review functions; 4 stay |
| The "not evaluable until human labels" logic in `metrics.py` (`target_status`, `NOT_EVALUABLE` reasons) and `run.py` `summarize()` (forces every target to not evaluable) | Will be rewritten |
| Matching tests in `test_evaluation_metrics.py` and `test_evaluation_runner.py` | 8 and 3 matching lines; will be updated |

**Outside the package. Each needs your answer (see decisions A–E):**

| Item | Proposal |
|---|---|
| `evaluation/review/` (Phase 6C package, 7 items for the same 3 reviewers) | Delete; it's a second human-review package |
| `docs/HUMAN_REVIEW_WORKFLOW.md` | **Keep.** Despite its name, it documents the draft approve/publish feature from Phase 8D/8E, which you said not to touch. Optionally rename it to `DRAFT_REVIEW_WORKFLOW.md` and update links. |
| `docs/EXTRACTION_QUALITY_REVIEW.md` | **Keep.** It's a Phase 8C evidence sheet for the collector and no proposal metric uses it. |
| `docs/EVALUATION_REPORT.md`, `RELIABILITY_REPORT.md`, `FINAL_EVALUATION.md` | Keep as historical phase records. Edit only the passages that point to the deleted package, and point readers to the new `evaluation/EVALUATION_REPORT.md`. |
| Frozen `evaluation/results/*.json` (for example, `final_comparison` contains `human_metrics`) | Keep unchanged as historical artifacts |
| README: "Academic evaluation" and "Final retrieval and independent human review" sections; `evaluation/data/README.md` "NOT EVALUABLE" paragraphs | Rewrite |
| Brief mentions in `PROGRAMME_ALIASES.md`, `SCHOLARSHIP_COLLECTION.md`, `CATALOGUE_EXPANSION_PILOT.md` | These refer to draft review (the product feature). No change. |

## 2. Proposal metrics: can each be computed from existing labels?

| Metric (target) | Existing gold labels | Can it be computed now? | What's needed |
|---|---|---|---|
| **Eligibility accuracy** (≥90%) | 30 `verified_gold` cases, **all ineligible**; 20 provisional, 10 unresolved | **Partly.** Accuracy on the 30 gold cases (last run: 100%), but they cover only one class | AI judge labels the other 30 cases. Ambiguous cases become "not determinable". The report states the class mix. A real "eligible" label is unlikely, because no programme has a complete reviewed rule set. |
| **Extraction F1** (≥85%) | 12 source-checked excerpts with expected fields | **Yes.** Last run: P 77.3%, R 91.9%, **F1 83.95%, below target** | Nothing |
| **Precision@3** (≥80%) | 50 gold judgments, **all "not relevant"**, across 4 programmes. **None** of the 57 profile/programme pairs that systems actually returned in their top 3 is labelled. | **No** | AI judge labels the 57 returned pairs (19 profiles, 11 programmes) using standard pooled judging. Also, the current code requires "verified eligible", which no record can be, so the definition must change to relevance only (see D). |
| **Citation coverage** (100%) | Not needed | **Yes.** 100% of emitted claims have an official HTTPS link | Nothing |
| **Citation support** (manual check) | 12 of 22 unique claim/source pairs labelled supported | **Partly** (54%) | AI judge labels the other 10 pairs: name and funding for AMASE, CoDaS, EMINENT, EMSSE and EU-CORE. The local evidence holds only short summaries, so I need to fetch those 5 official pages (see C). |
| **Agent benchmarks** (coverage, named-target recall, budget stops, tool success, latency, keeping candidates the deterministic engine would return) | Not needed | **Yes**, from any run file | A choice of run file (see B) |

## Decisions I need before starting

- **A. Deletions outside the package:** delete `evaluation/review/`? Keep `HUMAN_REVIEW_WORKFLOW.md` (optionally renamed) and `EXTRACTION_QUALITY_REVIEW.md`, and keep the old reports and frozen results as history? *My recommendation: yes to all, no rename.*
- **B. Which run to score:** a fresh real-model run on the current code (Ollama is running locally; about 10–15 minutes, plus a check that `qwen3:4b-instruct` is installed), or re-scoring the frozen Nov 13 run? *My recommendation: a fresh run, with the old run kept as the before/after comparison.*
- **C. Network access:** may I fetch the 5 public official pages above to judge citations? Only public URLs are sent; no personal data. *My recommendation: yes. Otherwise those 10 pairs become "not determinable".*
- **D. Precision@3 definition:** "relevant" means it fits the profile's field, funding preference, nationality and goal, and the call isn't closed on 2026-11-12. Eligibility is no longer required. The judged pool is the top 3 from all three systems, and the "≥3 relevant opportunities" condition is applied within that pool. *My recommendation: yes.*
- **E. Phase 8E work:** the uncommitted batch-proposal changes are in this branch's working tree. I'll leave them unstaged and out of this PR, and run the final checks in a clean worktree so the PR is verified without them. *OK?*

One small point: the annotator string you gave is `claude-opus-5.5 (AI judge)`, while the exact model ID is `claude-opus-5-5`. I'll use your string unless you say otherwise.

Reply "OK" to accept all recommendations, or tell me which to change.



> **Excerpt note:** The user's answer, then the implementation. Tool calls are collapsed into counts. The fresh real-model run, AI-judge labelling, scoring and checks follow.

### User — 2026-12-03 09:32 UTC


OK to A, B, C, D, and the annotator string as is.

Change to E: before starting, move the uncommitted Phase 8E work to its own branch so it's safe:
1. Create `feature/batch-review-proposals` from the PR #13 commit, put all current uncommitted 8E changes there as a WIP commit (no push, no PR yet), and verify `git status` is clean.
2. Recreate `feature/remove-human-review` from clean main and do this work there.
Show me `git branch` and `git log --oneline -3` for both branches before continuing.

Also for the report:
- State clearly that ALL labels (the earlier Phase 6B "gold" set and the new judge labels) were produced by AI, not humans.
- For eligibility accuracy, report per-class results and the class mix, not only overall accuracy.
- Report metrics from the fresh run as the main result and the Nov 13 run as before/after comparison.
- If the fresh run fails or Ollama/qwen is missing, stop and tell me instead of falling back silently.



### Agent (Claude Code) — 2026-12-03 09:32 UTC

I'll move the 8E work onto its own branch first. "The PR #13 commit" is `39c884f` (the merge commit, currently main's head).

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:32 UTC

The first command failed because `rev-parse --short` takes only one revision. Nothing else ran. Retrying:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:32 UTC

All 14 files are staged (the CRLF warnings are just Git's line-ending conversion). Committing as WIP:

_[3 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:32 UTC

The run has started. While it works, I'll fetch the 5 official pages needed for the citation judgments.

_[2 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:34 UTC

The profiles are loaded. Next, the catalogue facts for all 22 records and the 30 non-gold eligibility cases.

_[5 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:35 UTC

`reliability.py` (the Phase 6C comparison tool) also has "not evaluable" target logic. Let me see that part.

_[2 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:36 UTC

Now the changes themselves. First, removing the review packages, the review module and its tests. `evaluation/review/` is included because you approved that under A.

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:36 UTC

Next, the rewritten `metrics.py`: no "not evaluable" gating, per-class eligibility results, and relevance-only Precision@3.

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:37 UTC

Now the AI-judge label loader, which validates the CSVs strictly:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:37 UTC

Now the single scorer, which `run.py` will also call:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:38 UTC

Now `final.py`: I'll strip its human-review scoring and keep the miss analysis and operational comparison. Header first:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:38 UTC

The cut worked. Next, the new header, imports and a review-free `compare_final` and CLI.

_[2 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:38 UTC

These are mostly long lines that `ruff format` will wrap. The `final.py` docstring has a stray line-continuation backslash, which I'll fix by hand.

_[3 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:38 UTC

The fresh run has finished. The `exit 0` comes from the wrapper, so I'll check the run log and the output for real failures.

_[2 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:39 UTC

I'll store the fresh run as minified JSON (the Nov 13 format) once its metrics are recomputed. Now the relevance pool: the union of top-3 pairs across all three methods in both runs.

_[5 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:40 UTC

Next, the Precision@3 entry in the scorer's target table needs to show both variants.

_[2 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:40 UTC

Now the AI-judge label files. I'll generate them with Python's `csv` module so the quoting is correct. The labels themselves are my judgments as described above.

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:41 UTC

The 30 eligibility labels are written. Next, the 57 relevance labels:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:41 UTC

The relevance labels came out as 44 relevant, 9 not relevant and 4 not determinable. Now the 10 citation labels, with verbatim quotes from the pages fetched today:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:41 UTC

All three label files pass validation. Next, wiring `run.py` to the scorer so a real-model run produces every metric in one command.

_[5 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:41 UTC

Now `reliability.py`: use the new helper, drop the citation "not evaluable" override, and remove the blanket proposal-target block.

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:42 UTC

The evaluation code is clean. Now a trial scoring of the fresh run against Nov 13, to check the pipeline end to end before writing tests.

_[2 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:43 UTC

Next, a new test file covering the judge loader, how labels combine, the scorer, and checks that the committed labels cover every pooled item:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:43 UTC

Two fixes before generating the committed artifacts: the reproduction tests should use absolute paths rather than depend on the working directory.

_[2 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:44 UTC

Both artifacts are written. Next, trimming `test_final_evaluation.py`. Let me check its CLI tests before deciding what to keep.

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:44 UTC

Both CLI tests exist only to exercise the review package, so I'll replace them with one CLI test of the new comparison on the frozen runs. Here is the trimmed file:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:44 UTC

Next, the runner and reliability tests that asserted the old "not evaluable" output:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:44 UTC

The remaining "human" mentions belong to the draft-approval product feature, which stays. Running the full backend suite:

_[4 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:45 UTC

Python warned about escape sequences in my edit script, so I'll check the rewritten reproduction block in `FINAL_EVALUATION.md`.

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:45 UTC

That came out correctly; unknown escapes pass through unchanged. Next, the data README's provenance and "not evaluable" paragraphs:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:45 UTC

Now the README's evaluation sections:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:45 UTC

I'll point the README intro at the new report, and add a one-line clarification to `HUMAN_REVIEW_WORKFLOW.md` (kept, per A) so readers don't mistake it for the removed evaluation.

_[2 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:46 UTC

Before writing the report, I'll pull every number it needs from the recorded score file so nothing is retyped from memory.

_[2 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:46 UTC

The sentence is split across two string fragments, so the `sed` didn't match. I'll edit it directly.

_[2 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:46 UTC

That text change flows into the scored output, so I'll regenerate both committed artifacts, then list the error details.

_[2 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:47 UTC

Now the main report, `evaluation/EVALUATION_REPORT.md`, written for the course instructors and the team:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:48 UTC

Before moving on, I'll verify one claim in the report: that the extraction output matched Nov 13 *exactly*, not just in its scores.

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:48 UTC

All 12 extraction outputs are identical between the runs, so the claim holds. Now the full check suite. This branch holds only my changes, since the 8E work lives on its own branch.

_[4 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:49 UTC

That passes. **Commit 1** removes the review package, its validator and tests, and strips the review scoring from `final.py`:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:50 UTC

**Commit 2** adds the scorer, the AI-judge labels, the tests, and the recorded fresh run and scores:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 09:50 UTC

**Commit 3** holds the documentation:

_[2 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:50 UTC

Both pass: 804 tests at the first commit and 826 at HEAD. The temporary worktree is removed. Now pushing and opening the PR, as you asked:

_[2 tool calls omitted]_


> **Excerpt note:** The agent's report for PR #14. It flags that the agreed Precision@3 definition is biased upward (DECISIONS.md, W-C6).

### Agent (Claude Code) — 2026-12-03 09:51 UTC

The human-review evaluation is removed and replaced by automatic scoring. Everything is in **PR #14**: https://github.com/bulantalaspai/scholarship-hunter-ai/pull/14. It's open and not merged. All checks passed, and the first commit was also tested on its own.

## Final metrics

The main result is a fresh run on today's code. Ollama and the Qwen model were present, the run completed with no model errors, and it was compared with the Nov 13 run.

| Metric | Target | Dec 3 result | Met? |
|---|---:|---|:---:|
| Eligibility accuracy | 90% | **84.5%** (49/58), same for all three methods | No |
| Extraction F1 | 85% | **83.95%** (output identical to Nov 13) | No |
| Precision@3, approved definition | 80% | rule engine alone 1.00, Qwen alone 0.89, Qwen plus engine candidates 1.00 (12 of 20 profiles scored) | Yes, but biased (see below) |
| Precision@3, all 20 profiles | 80% | **0.73 / 0.67 / 0.73** | No |
| Citation coverage | 100% | **100%** | Yes |
| Citation support | all supported | 100% of decided claims; 1 of 22 claim/source pairs can't be decided (EMINENT funding: its page doesn't mention tuition) | Almost |

**Eligibility, by class.** 58 cases were labelled: 40 ineligible, 18 needs verification and **0 eligible**, so the "eligible" class is never tested.
- Ineligible: precision 1.00, recall 0.78.
- Needs verification: precision 0.67, recall 1.00.
- Accuracy is 30/30 on the earlier Phase 6B labels and 19/28 on my new labels.
- All 9 errors are over-cautious: the system said "needs verification" where my label said "ineligible". Seven are start-year mismatches and two are high-school or associate qualifications. If I had labelled those 9 "needs verification", accuracy would be 100%, so this result depends on that labelling choice.

**Agent benchmarks, Nov 13 vs today:**
- The requested programme was in Qwen's own final pick in 53/60 cases on Nov 13 and **51/60** today.
- Qwen ran out of steps in 6 cases on Nov 13 and **9** today.
- With the engine's candidates added, the requested programme still appears in all 60 responses.
- General latency is slightly higher: P95 went from 5.93 s to 6.05 s.

## What changed

1. **Removed:** the review package (3 CSVs, 568 assignments), the Phase 6C package under `evaluation/review/`, the review validator and its tests, the human-label scoring in `final.py`, and all the "not evaluable" logic.
2. **Added:**
   - AI-judge labels in [evaluation/ai_judge/](../evaluation/ai_judge/): 30 eligibility cases, 57 relevance pairs and 10 citation pairs. Each has a label, confidence and rationale, with annotator "claude-opus-5.5 (AI judge)". I labelled eligibility before looking at any system output.
   - A single scoring command, `backend.evaluation.score`. A real-model run of `backend.evaluation.run` now produces every metric too.
   - The new run and its scores, with a test that they reproduce exactly.
3. **Docs:**
   - New [evaluation/EVALUATION_REPORT.md](../evaluation/EVALUATION_REPORT.md). It says plainly that all labels are AI-produced, and includes limitations and a future-work note that human validation was never done.
   - Rewritten README evaluation section.
   - The old Phase 6B–6D reports are marked as history.
   - [HUMAN_REVIEW_WORKFLOW.md](../docs/HUMAN_REVIEW_WORKFLOW.md) is kept: it documents the draft approve/publish feature. I added a note that it isn't the evaluation.

## Things to know

- **The Precision@3 definition we agreed is biased upward.** Most profiles have only the 3 returned programmes in the judged pool. So a profile only gets scored when all 3 are relevant, and the rule engine scores 1.00 by construction. I kept your definition and added the all-profiles version, which I think is the honest number. The report and PR explain this.
- **Before/after comparison:** the Nov 13 run used older agent code and an older Ollama build, so the differences can't be credited to code changes alone.
- **The Phase 8E work is safe on `feature/batch-review-proposals`** as a WIP commit (`2604620`). It's local only and not pushed.



> **Excerpt note:** The v1.0 requirements audit, which led to this documentation work. The session continued with writing PLAN.md, CLAUDE.md, DECISIONS.md and these logs; that part is not included.

### User — 2026-12-03 09:59 UTC


Code freeze is Sun 6 Dec; only the commit tagged v1.0 is graded. Check the repo against the course requirements below and report a checklist (present / missing / needs work), with file paths. Do not change anything yet.

Required: README.md that runs from a clean machine + product description; PLAN.md (written before code); AGENTS.md or CLAUDE.md; agent-logs/ with 3–5 key sessions; DECISIONS.md (including where the agent was wrong and how we noticed); REFLECTION.md (1–2 pages); tests and evaluation of the AI feature; no secrets in the repo or git history; libraries/datasets named in README; commits from every group member.

Also:
1. Run `git shortlog -sne --all` and tell me commits per author.
2. Scan the full git history for secrets (keys, tokens, passwords).
3. Verify README setup works from scratch in a fresh clone (temp folder), and list any step that fails.
4. Check DECISIONS.md has an entry for replacing the planned human review with AI-judge evaluation; if not, draft one (don't commit yet).
5. Tell me whether Phase 8E (feature/batch-review-proposals) is realistic to finish and include before v1.0, or should be left out.
Then give a prioritized plan for the next 3 days.



### Agent (Claude Code) — 2026-12-03 09:59 UTC

This is read-only for the repository. Fresh-clone tests go in the scratchpad, and the draft DECISIONS entry will be shown in this reply, not written to the repo. I'll start with which required files exist and the commit authorship.

_[2 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 09:59 UTC

No scanning tool is installed (gitleaks, trufflehog, detect-secrets), so I'll grep every added line across all branches and history for common key and token formats.

_[4 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 10:01 UTC

Every setup step succeeded; the PowerShell "error" was just pip's upgrade notice on stderr. Next, the README's check commands inside the fresh clone:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 10:02 UTC

The tests, linters and build all pass in the fresh clone. Next, the browser tests, then the one-click launcher.

_[2 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 10:03 UTC

That failure was my own `cmd /c` quoting of the space-containing filename, not a README problem. Retrying with the README's exact command:

_[1 tool call omitted]_

### Agent (Claude Code) — 2026-12-03 10:03 UTC

The launcher works from a fresh clone: services ready, health OK, 22 records imported. I'll make one real AI request to confirm the AI feature works end to end, then stop the services.

_[3 tool calls omitted]_

### Agent (Claude Code) — 2026-12-03 10:06 UTC

# Course-requirements audit for v1.0

**Verdict:** the code, tests and evaluation are ready for v1.0. The repo isn't: five required documents are missing, and two of the three team members have no commits. That second gap is the biggest risk, and only Sayat and Darkhan can fix it. Nothing was changed in the repo.

## 1. Checklist

| # | Requirement | Status | Where / notes |
|---|---|---|---|
| 1 | README that runs from a clean machine and describes the product | **Needs work** | [README.md](../README.md). Every step worked in a fresh clone (see §4), but a truly clean machine would get stuck: details in §4. |
| 2 | PLAN.md written before code | **Missing** (partly covered) | There is no `PLAN.md`. [PROPOSAL.md](../PROPOSAL.md) was committed in `75f1203` on 11 Nov, *before* the first code commit `f538375` the same day, so it can serve as the plan. |
| 3 | AGENTS.md or CLAUDE.md | **Missing** | Neither file exists anywhere in the repo. |
| 4 | agent-logs/ with 3–5 key sessions | **Missing** | No folder. The raw material exists locally as Claude Code transcripts in `~/.claude/projects/…/*.jsonl`. They contain your email and local paths, so they need redacting. |
| 5 | DECISIONS.md, including where the agent was wrong | **Missing** | Draft entry in §5. |
| 6 | REFLECTION.md (1–2 pages) | **Missing** | — |
| 7a | Tests | **Present** | [backend/tests/](../backend/tests/) (826 pytest), frontend Vitest (210), [frontend/e2e/](../frontend/e2e/) Playwright (26). All green in the fresh clone. |
| 7b | Evaluation of the AI feature | **Present** | [evaluation/EVALUATION_REPORT.md](../evaluation/EVALUATION_REPORT.md), [evaluation/ai_judge/](../evaluation/ai_judge/), [evaluation/results/](../evaluation/results/). One command reproduces the scores, and a regression test checks it. |
| 8 | No secrets in repo or history | **Present (clean)** | See §3. |
| 9 | Libraries and datasets named in README | **Needs work** | The main libraries are named (FastAPI, Pydantic, SQLAlchemy, React, Vite, Vitest, Playwright, Ruff, Ollama/qwen3). ESLint, httpx and Testing Library are not. There's no consolidated "Libraries" or "Data sources" section. The sources live in [backend/data/SOURCES.md](../backend/data/SOURCES.md) and [evaluation/data/README.md](../evaluation/data/README.md), and the README doesn't say the evaluation data is synthetic or AI-labelled. |
| 10 | Commits from every group member | **Missing** | See §2. |
| — | v1.0 tag | **Not yet** | The repo has no tags. Local `main` is 4 commits behind `origin/main` (PR #14 merged as `da5e305`). |

## 2. Commits per author (`git shortlog -sne --all`)

| Author | Commits |
|---|---:|
| Bulan Talaspay `<email>` | 26 |
| <github-user> `<email>` | 9 |
| Sayat Nuradil | **0** |
| Tursbekov Darkhan | **0** |

- All 35 commits are yours, under two spellings of your name with the same email. A `.mailmap` file would merge them into one entry.
- 4 commits have a `Co-Authored-By: Claude Opus 5.5` line. That's fine and honest.
- Sayat and Darkhan need to make real commits from their own accounts and machines. I shouldn't create commits under their names, and you shouldn't either: it would be misattributed work.

## 3. Secrets scan of the full history

I didn't have gitleaks or trufflehog, so I searched every line ever added on all branches for AWS, GitHub, OpenAI or Anthropic `sk-`, Slack and Google keys, private keys, JWTs, and passwords inside URLs.

- **No real secrets found.**
- The only matches are labelled test fixtures:
  - `TEST_REVIEW_KEY = "browser-test-only-local-review-key-not-a-secret"`
  - `'synthetic-key'` and `'synthetic-review-ui-test-key'`
  - placeholder `https://user:password@…` URLs in tests that check such URLs are rejected
- No `.env`, `.sqlite3` or credential file was ever committed. `.local-run/` has always been gitignored.
- If you want a second opinion from a dedicated tool, I can run gitleaks once you approve installing it.

## 4. README setup in a fresh clone (temp folder, GitHub `main` @ `da5e305`)

**Nothing failed.**

| Step | Result |
|---|---|
| venv + `pip install` + `pip check` | pass |
| `npm ci` | pass |
| DB init + import | pass (22 records) |
| pytest | 826 passed |
| ruff check + format check | pass |
| Vitest | 210 passed |
| ESLint, tsc + Vite build | pass |
| Playwright | 26 passed |
| `Start Scholarship Hunter AI.bat --no-browser` | "Ready at http://localhost:5173"; health OK; catalogue 22 |
| A real call to `/api/agent/recommend` (Ollama) | `needs_verification`, 3 recommendations, 11.1 s |
| Stop .bat | services stopped |

Pytest needed `--basetemp` here. That's a quirk of my sandbox's temp folder, not a repo problem.

These steps would trip up a **genuinely clean machine** (my run already had Python, Node, Ollama, the model and Playwright's Chromium installed):

1. There's no `git clone` step.
2. Prerequisites aren't listed with install links:
   - Python 3.14.2, Node 24 and Ollama.
   - `ollama pull qwen3:4b-instruct` appears only in the troubleshooting table. [README.md:507](../README.md#L507) says "already-installed".
3. [README.md:70](../README.md#L70) says "Use the existing root `.venv`", and line 84 says "existing compatible environment". Both assume the reader already has the setup.
4. The heading "Current scope: Phase 6B" at [README.md:6](../README.md#L6) is stale; the project is now at Phase 8D. The intro still says "planned application".
5. The instructions are Windows PowerShell only. Fine if the graders use Windows; otherwise add one line for macOS/Linux.
6. Playwright needs `npx playwright install chromium`, which downloads from the network. It is documented at line 733, which is fine.

The real test is a teammate's laptop: have Sayat or Darkhan follow the README from scratch. That also gives them a natural commit (README fixes).

## 5. DECISIONS.md: no entry exists (the file doesn't exist), so here's a draft

Written for: course graders and your teammates. Not committed. The "where the agent was wrong" items come from this session only, so add the ones you remember from earlier phases.

```markdown
## D-XX: Replace the planned human review with AI-judge evaluation (2026-12-03)

**Context.** The proposal planned to validate the evaluation with human labels. In
Phase 6D we built a human-review package: 568 assignments for three team members.
By 3 December none had been completed, and the code freeze is 6 December.

**Decision.** Removed the human-review package (PR #14). Every proposal metric is
now scored automatically against two label sources:
1. The Phase 6B "verified_gold" labels, which were themselves written by an AI
   research assistant from official sources.
2. New labels from an LLM judge (`claude-opus-5.5 (AI judge)`) for every item
   without gold: 30 eligibility cases, 57 relevance pairs, 10 citation pairs.
   Each has a label, confidence and rationale; unclear items are
   `not_determinable` and excluded from denominators.
One command (`python -m backend.evaluation.score`) produces all metrics. A test
checks that the recorded scores reproduce exactly.

**Alternatives considered.**
- Finish the human review before the freeze: not feasible (0 of 568 done).
- Report only metrics with gold labels: eligibility would cover only `ineligible`
  cases, and Precision@3 and citation support would have no labels at all.
- Drop the unvalidated metrics: the proposal targets would go unreported.

**Consequences and limits.**
- No metric has been validated by a person. Results measure agreement with an AI's
  reading of the sources. This is stated at the top of EVALUATION_REPORT.md.
- There is a single judge, so inter-annotator agreement is unknown. Its errors
  may correlate with the Phase 6B annotator and with the catalogue text the
  system reads.
- Results depend on labelling conventions. Eligibility accuracy is 84.5% under
  the judge's start-year convention and would be 100% under the system's.
- The human review of scholarship *drafts* in the review dashboard (Phase 8D) is
  a product feature and was kept.

**Where the agent was wrong, and how we noticed.**
- *Precision@3 definition.* The agent implemented the approved definition (score
  a profile only if at least three relevant programmes exist) without noticing it
  is biased upward. We noticed after scoring: the baseline scored exactly 1.00,
  and the per-profile breakdown showed only profiles whose three returned items
  were all relevant were being scored. Fix: also report an all-profiles variant
  (0.73), now the headline number.
- *False alarm on the test suite.* The agent's first full pytest run reported 875
  errors. Reading the traceback showed a PermissionError on the system temp
  folder in its sandbox, not a code failure. Rerunning with `--basetemp` gave 826
  passed. Lesson: read the first error before trusting a count.
- *Commit not standalone.* The first commit of PR #14 contained a test that read a
  results file added only in a later commit. Found by running the suite at each
  commit; the test was pointed at an existing file.
```

## 6. Phase 8E: leave it out of v1.0

8E is batch review of assistant proposals, on branch `feature/batch-review-proposals` (commit `2604620`, local only).

- **It isn't ready.** It is a WIP commit:
  - `scripts/prepare_review_proposals.py` (on the `feature/batch-review-proposals` branch) is hard-wired to `.local-run` paths and specific worksheet IDs, and imports private helpers (`_blocked`, `_verified_value`).
  - The review API reads a gitignored `.local-run/...` evidence file, so it wouldn't work in a fresh clone.
  - The real staging DB has 17 field decisions and 0 approvals, so there's no end-to-end demo.
- **It's risky.** It touches the review API and dashboard, which already work in v1.0. Fixing it properly means 1–2 days of work plus a re-review, and the missing documents and teammate commits are what actually affect the grade.
- **It still counts for something:** mention it in REFLECTION.md and the README as future work.
- **It exists only on your laptop.** Pushing the branch as a backup (no PR) would protect it. Tell me if you want that.

## 7. Plan for the next 3 days

**Thu 3 Dec (today): unblock the team and the documents**
1. **Message Sayat and Darkhan today.** Each should own real pieces of the work, committed from their own accounts in their own PRs:
   - one does the README clean-machine pass and fixes (§4) and writes their REFLECTION section;
   - the other writes the libraries and data-sources README section, reviews the draft DECISIONS.md, and writes their REFLECTION section.
2. Bring local `main` up to date with `origin/main` (`da5e305`) and branch `docs/v1.0-requirements` from it.
3. Write **CLAUDE.md** (how the agent should build, test and run the project, plus the project conventions) and **DECISIONS.md** (the §5 entry plus 4–6 earlier decisions: deterministic eligibility engine vs LLM, local Ollama vs cloud, the bounded 4-tool agent, curated catalogue, review gate before publishing).
4. **PLAN.md:** either `git mv PROPOSAL.md PLAN.md` (keeps history; update links), or add a short PLAN.md that links PROPOSAL.md and cites commit `75f1203` as proof it predates the code. I recommend the second: less churn.

**Fri 4 Dec: logs, README, reflection**
1. **agent-logs/** with 4 sessions, exported to Markdown with your email and paths removed:
   - Phase 5 agent build
   - Phase 6D evaluation
   - Phase 8D review dashboard
   - PR #14, the human-review removal (it shows the agent being wrong)
   
   You pick the exact ones. Add a short index README.
2. Apply the README fixes from §4, including the libraries and data section if a teammate hasn't done it.
3. Draft **REFLECTION.md**: 1–2 pages with a section per member. Each member writes their own part.

**Sat 5 Dec: verify**
1. Merge the docs PR and the teammates' PRs.
2. A teammate runs the README from scratch on their own machine. Fix anything they hit.
3. Re-run the full suite on `main`: pytest, ruff, Vitest, ESLint, build, Playwright and one real agent call. Re-check `git shortlog -sne` shows all three members.
4. Optional: add a `.mailmap` file so your two name spellings show as one author.

**Sun 6 Dec: freeze**
1. On final `main`: `git tag -a v1.0 -m "Course submission"` and `git push origin v1.0`.
2. Clone the tag into a temp folder and run the quick checks to confirm the graded commit is the one you expect.
3. Phase 8E stays on its branch.

Reply with what you approve (for example "go: CLAUDE.md, DECISIONS.md, PLAN.md, README fixes, agent-logs") and I'll start on a docs branch.


