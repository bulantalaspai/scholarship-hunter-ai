# Decisions

This file records the main design decisions behind Scholarship Hunter AI and the
times our agents were wrong. It was written on 2026-12-03. Each entry cites the
pull request, report or log where the decision or error is recorded.

"Agent" means two different things in this project:

- the **coding agents** that wrote most of the code: Codex from 10 to 29
  November, Claude Code on 3 December;
- the **product's AI agent**: local Qwen choosing tools inside the app.

They have separate sections at the end: one for the coding agents and one for
the product's AI.

---

## D1. A deterministic rule engine decides eligibility, not the model

**Date:** 2026-11-12 ([PR #3](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/3), [PR #5](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/5))

**Context.** Eligibility answers must be correct and explainable. A small local
model can misread a requirement or invent one.

**Decision.** `backend/app/eligibility.py` compares the profile with each
documented requirement and returns `eligible`, `ineligible` or
`needs_verification` with a reason for every requirement. The model can call
`check_eligibility`, but it cannot change the verdict or its explanation. A
missing requirement stays unknown and leads to `needs_verification`, never to a
pass.

**Alternatives.** Let the model judge eligibility from the page text, or blend
the model's judgment with the rules.

**Consequences.**

- In the Phase 6C, 2026-12-03 and 2026-12-06 evaluation runs, every
  eligibility verdict the AI agent returned matched the deterministic baseline.
- The engine is conservative, and it cannot return `eligible` until a record has
  complete reviewed rules. No catalogue record has them yet.

## D2. Local Ollama and Qwen instead of a cloud model

**Date:** 2026-11-11 ([PROPOSAL.md](PROPOSAL.md)) and 2026-11-12 ([PR #5](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/5))

**Context.** The project had no budget for paid APIs, and student profiles
should not leave the machine.

**Decision.** Use `qwen3:4b-instruct` through a local Ollama server on loopback.
There is no SDK, cloud inference or model download from the app. The rest of the
app (catalogue, eligibility, matching) works when Ollama is unavailable.

**Alternatives.** A hosted LLM API, which would be stronger but cost money and
send data off the machine, or a larger local model, which our hardware could not
run quickly.

**Consequences.**

- Free and private.
- The 4B model makes many schema and planning errors (see W-P3), so the design
  has to guard against it (D3).

## D3. A bounded agent with validated tools and deterministic assistance

**Date:** 2026-11-12 to 2026-11-13 ([PR #5](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/5), [PR #7](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/7), [PR #8](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/8))

**Context.** The model must choose its own tools, which is the agentic part of
the proposal, but it can loop, pick wrong IDs or produce invalid JSON.

**Decision.**

- **Four tools:** `search_scholarships`, `fetch_official_page`,
  `check_eligibility` and `rank_scholarships`.
- **Hard limits:** 4 model steps, 8 tool calls, 90 seconds and a 4096-token
  context.
- **Validation:** the server validates every tool argument and the final
  selection. A selected programme must actually have been checked, and a named
  programme cannot be swapped for another.
- **Deterministic discovery first:** since Phase 6C, discovery finds candidates
  before the model runs.
- **Assistance shown separately:** the deterministic candidates appear in their
  own labelled section, so a failed or partial model run still gives the
  student grounded results.
- **Untrusted pages:** fetched pages are treated as untrusted data, from
  approved official domains only.

**Alternatives.** An unbounded ReAct loop, or a fixed pipeline with no model
tool choice.

**Consequences.**

- No context-budget stops in the Phase 6D, 2026-12-03 or 2026-12-06 runs.
- The named target appeared in 60 of 60 assisted responses.
- The model alone included the target in only 51 of 60 named audits in the
  2026-12-03 and 2026-12-06 runs, because of budget stops and schema errors.

## D4. A small curated catalogue with explicit unknowns, from official sources only

**Date:** 2026-11-11 to 2026-11-12 ([PR #2](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/2), [PR #6](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/6))

**Context.** Scholarship facts such as funding, deadlines and nationality rules
change, and aggregator sites are often wrong.

**Decision.** Hand-curate 22 records from official programme, university and
government pages. Each record keeps its source URL and verification date. Any
fact the source does not state stays `null`. Aggregators are never used as
evidence. A record is labelled fully funded only when tuition and living costs
are both documented.

**Alternatives.** Scrape a large list automatically, or use a third-party
scholarship API. No suitable free one exists.

**Consequences.**

- The data can be trusted, but coverage is small.
- Many requirements are unknown, which is why most verdicts are
  `needs_verification`.

## D5. New scholarships go through staged drafts and a human review gate

**Date:** 2026-11-24 to 2026-11-27 ([PR #11](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/11), [PR #12](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/12), [PR #13](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/13))

**Context.** The catalogue needs to grow, but model extraction from web pages is
unreliable. In the pilot, local Qwen filled only 10 of 91 fields at first (W-P4).

**Decision.**

- The collector stages extracted fields as drafts, each with an exact quotation
  from the source.
- A local, key-protected review dashboard lets a person accept or reject each
  field, then approve and publish the draft as separate steps.
- Nothing reaches the active catalogue automatically. Agents must never record
  decisions on a person's behalf.

**Alternatives.** Publish model extractions directly, or curate everything by
hand.

**Consequences.**

- The live catalogue stays safe.
- Growth is slow: 7 drafts are still pending, and none has been published.
- Batch review of AI proposals (Phase 8E) is unfinished. It is kept on the
  `feature/batch-review-proposals` branch and is not part of v1.0.

## D6. Replace the planned human evaluation review with AI-judge labels

**Date:** 2026-12-03 ([PR #14](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/14))

**Context.** The proposal planned to check the evaluation with human labels:
eligibility cases, relevance judgments and citation support. In Phase 6D we
built a human-review package with 568 assignments for three team members. By 3
December none had been completed, and the code freeze is 6 December.

**Decision.** Remove the human-review package and score every proposal metric
automatically against two label sources:

1. The Phase 6B `verified_gold` labels. These were also written by an AI research
   assistant from official sources.
2. New labels from an LLM judge, `claude-opus-5.5 (AI judge)`, for every item
   without gold: 30 eligibility cases, 57 relevance pairs and 10 citation pairs.
   Each has a label, confidence and rationale. Items the judge cannot decide are
   marked `not_determinable` and left out of denominators.

One command (`python -m backend.evaluation.score`) produces every metric. A
regression test checks that the recorded scores reproduce exactly.

The human review of scholarship **drafts** in the review dashboard (D5) is a
product feature and was kept.

**Alternatives.**

- Finish the human review before the freeze. Not feasible: 0 of 568 were done.
- Report only metrics with gold labels. Eligibility would then cover only
  `ineligible` cases, and Precision@3 and citation support would have no labels.
- Drop the metrics that could not be validated. The proposal's targets would go
  unreported.

**Consequences.**

- No metric has been validated by a person. The results measure agreement with
  an AI's reading of the sources. This is stated at the top of
  [the evaluation report](evaluation/EVALUATION_REPORT.md).
- There is a single judge, so inter-annotator agreement is unknown. Its errors
  may correlate with the Phase 6B annotator and with the catalogue text the
  system reads.
- Results depend on labelling conventions. Eligibility accuracy is 84.5% under
  the judge's conventions for start years (7 cases) and prior qualifications
  (2 cases). It would be 100% if those nine cases followed the system's
  convention and were labelled `needs_verification`.

## D7. Switching from Codex to Claude Code

**Date:** 2026-12-03

**What we used, and when.** The dates and models come from the session logs.

- **Codex** (the OpenAI coding agent, as a VS Code extension) from 10 to 29
  November 2026, for Phases 1 to 8E. All of it ran in one long conversation
  thread. The models were `gpt-6.1-sol` and then `gpt-6.2-sol`, with
  `gpt-6.2-astra` for a few turns on 23–24 November, mostly at high or extra-high reasoning
  effort.
- **Claude Code** (Anthropic, as a VS Code extension) with Claude Opus 5.5 from
  3 December 2026, for the evaluation change in D6 (PR #14), the v1.0
  requirements work and the last fixes (PR #15 and #16).

**Why we switched.** Codex kept hitting usage limits, on 13 and 24 November.
Each time, a long working session stopped partway and had to be resumed. The
final phase needed long, uninterrupted sessions: the evaluation rework, the
v1.0 audit and the last fixes. So we switched to Claude Code for it.

**Paid or free.** No tool was free, and the course paid for none of them.

- Codex ran on a ChatGPT Plus subscription that the team paid for together.
- Claude Code ran on a Claude Max subscription paid by Talaspay Bulan.

The product itself uses only free, local AI (Ollama and Qwen; see D2).

**What changed.**

- **Instructions became a project file.** Codex followed a global instructions
  file plus long task prompts pasted into each phase. For Claude Code we wrote
  those rules into [CLAUDE.md](CLAUDE.md) in the repository, so any agent or
  person can see them.
- **Different models wrote the evaluation labels.** The Phase 6B `verified_gold`
  labels came from the Codex sessions (commit `c211ccc`, PR #7). The AI-judge
  labels in D6 come from Claude. The two label sets therefore come from
  different model families. Some of their errors may still correlate.
- **The handover cost a session.** Claude Code had no memory of the Codex
  sessions. Its first session was a full status review of the project to
  rebuild context. That worked because the repository had detailed docs, PR
  descriptions and phase reports. It still took a whole session, and some
  stale information had to be corrected, such as the README still saying
  "Phase 6B". The lesson: keep the README and a project instructions file
  current, so a new agent or person can pick up the project quickly.

---

## Where the coding agent was wrong, and how we noticed

**W-C1. The shortlist ignored the user's destination and funding request.**
*Codex, Phase 5–6.*

- **What went wrong:** the agent-built deterministic shortlist ignored the
  destination and funding terms in a request. Ranking also put fully funded
  awards first.
- **Effect:** the app kept showing SMACCs (Belgium, Greece, Spain, Finland) for
  Germany and Japan requests.
- **How we noticed:** our own manual testing on 2026-11-23.
- **Fix:** request preferences are now applied during discovery, and each
  returned card says whether it matches the request.
- **Source:** [docs/RECOMMENDATION_RELEVANCE.md](docs/RECOMMENDATION_RELEVANCE.md).

**W-C2. A new search argument lowered general coverage.**
*Codex, Phase 6D, 2026-11-13.*

- **What went wrong:** the agent added a programme-name argument to search, and
  the model started passing subjects and degree names in it.
- **Effect:** general raw coverage fell from 95% to 80%, and two requests hit
  the context guard.
- **How we noticed:** the agent's own full benchmark rerun, before it reported.
- **Fix:** the argument was restricted to resolved programme requests, and the
  run was repeated.
- **Source:** Phase 6D session log; [docs/FINAL_EVALUATION.md](docs/FINAL_EVALUATION.md).

**W-C3. The evaluation observer mislabelled grounding.**
*Codex, Phase 6C, 2026-11-13.*

- **What went wrong:** code the agent wrote for Phase 6C had three faults:
  - test assertions still tied to the previous fallback and error contract;
  - a context-size regression in the four-tool prompt-injection scenario;
  - an incomplete grounding label in the evaluation observer.
- **How we noticed:** the initial development checks, meaning the test suite,
  before the PR.
- **Fix:** the code was corrected and regression tests were added.
- **Source:** [docs/RELIABILITY_REPORT.md, lines 251–254](docs/RELIABILITY_REPORT.md#L251-L254).
  The report does not name the individual tests.

**W-C4. The agent pointed the user to a browser window they could not see.**
*Codex, Phase 8E, 2026-11-29.*

- **What went wrong:** the agent told the user to confirm decisions in "the
  unlocked Chrome window". That was a Chrome for Testing window driven by
  Playwright, which was not visible on the user's desktop.
- **How we noticed:** the user's own Chrome showed the "Unlock local review"
  screen.
- **Fix:** it took three more requests. The agent then wrote a local launcher
  that copies a fresh access key to the clipboard and opens ordinary Chrome.
- **Source:** Phase 8E session log.

**W-C5. Nobody did the human review. The failure was shared.**
*Codex and the team, Phase 6D to 3 December.*

- **The agent's part:** it designed a review package of 568 blank assignments
  for three people, with no estimate of how long they would take.
- **The team's part:** we accepted the package without planning time for it,
  and we never assigned or started the work.
- **How we noticed:** on 2026-12-03, four days before the freeze, none of the
  568 assignments had been done.
- **Result:** we replaced the human review with AI-judge labels (D6).
- **Lesson:** an evaluation plan that depends on human effort needs that effort
  sized and scheduled when the plan is made.

**W-C6. A Precision@3 definition scored too high by construction.**
*Claude Code, 2026-12-03.*

- **What went wrong:** the agent implemented the approved definition. It scores
  a profile only if at least three relevant programmes exist, so it is biased
  upward.
- **How we noticed:** after scoring, the baseline came out at exactly 1.00. The
  per-profile breakdown showed that only profiles whose three returned items
  were all relevant were scored.
- **Fix:** also report an all-profiles variant and make it the headline
  number. In the 2026-12-06 run it is 0.73 for the baseline and 0.65 for raw
  Qwen, against 1.00 and 0.86 under the approved definition.

**W-C7. A test command that hid its own failure.**
*Claude Code, 2026-12-03.*

- **What went wrong:** the agent piped pytest into `tail`, so the command
  reported exit code 0 although all 875 tests had errored during setup.
- **Cause of the errors:** a `PermissionError` on the sandbox's temporary
  folder, not the code.
- **How we noticed:** the agent read the output, saw "875 errors" despite the
  0 exit code, and looked at the traceback before reporting anything.
- **Fix:** rerunning with `--basetemp` gave a full pass. Codex hit the same
  Windows temp-folder issue in Phase 6C.
- **Lesson:** check the real exit code, not the exit code of the last command
  in a pipe.

## Where the product's AI (Qwen) was wrong, and how we noticed

**W-P1. Search filters hid the programme the student asked about.**
*Phase 6B, 2026-11-12.*

- **What went wrong:** in named-programme audits, Qwen's search filters excluded
  the target itself. The MEXT record has an unknown field list, so a Computer
  Science filter dropped it, and Qwen assessed and selected IMLEX instead. A
  full-funding filter likewise dropped the partial DAAD award.
- **How we noticed:** the Phase 6B evaluation. The agent assessed 0 of 30 gold
  targets.
- **Fix:** deterministic discovery before the model, and a named-target scope
  check that rejects substitutes (Phase 6C).
- **Source:** [docs/EVALUATION_REPORT.md](docs/EVALUATION_REPORT.md),
  [docs/RELIABILITY_REPORT.md](docs/RELIABILITY_REPORT.md).

**W-P2. DAAD substitution.**
*Phase 6C–6D.*

- **What went wrong:** in `P01-DAAD-FUNDING`, Qwen ranked other German
  programmes (IDs 6, 9 and 11) and tried twice to select them instead of the
  named DAAD award.
- **How we noticed:** diagnostic runs saved before the fix. The new validator
  rejected both attempts with `outside_named_target`.
- **Fix:** the deterministic recovery kept the correct `ineligible` result.
- **Source:** [docs/RELIABILITY_REPORT.md](docs/RELIABILITY_REPORT.md),
  [docs/FINAL_EVALUATION.md](docs/FINAL_EVALUATION.md).

**W-P3. MEXT schema error, and schema errors in general.**
*Phase 6D.*

- **What went wrong:** Qwen's final reply for `P01-MEXT-CLOSED` listed more than
  the four allowed explanation keys, twice.
- **How we noticed:** diagnostic runs saved before the fix.
- **Fix:** schema feedback now names the structural error. The named audits
  still had 48 schema-invalid rounds in Phase 6D and 58 in the 2026-12-06 run,
  so this is reduced, not solved.
- **Source:** [docs/FINAL_EVALUATION.md](docs/FINAL_EVALUATION.md).

**W-P4. Extraction quotes in the wrong fields.**
*Phases 8B–8C, 2026-11-25.*

- **What went wrong:** local Qwen filled only 10 of 91 possible draft fields and
  put three exact quotations in the wrong fields.
- **How we noticed:** a development review of the Phase 8B pilot drafts, against
  the frozen source excerpts.
- **Fix:** field-specific extraction now yields 19 fields, all quoted verbatim,
  and the review spotted no misattributions. Drafts still require human review (D5).
- **Source:** [docs/EXTRACTION_QUALITY.md](docs/EXTRACTION_QUALITY.md).

**W-P5. A free-form question about MEXT returned IMLEX instead.**
*Found 2026-12-06; fixed in [PR #16](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/16).*

- **What went wrong:** the question "Is MEXT available for me?" was not treated
  as a request about a named programme. Qwen searched Japan, Computer Science
  and full funding, found only IMLEX, and returned it. MEXT appeared nowhere in
  the answer, neither in the model's selection nor in the deterministic
  candidates.
- **How we noticed:** our own manual testing of the running app on 6 December.
  The Dec 3 evaluation could not catch it: all 60 named audits are phrased
  "Assess {full name} for my profile.", which always resolved correctly.
- **Root cause, a chain of three steps:**
  1. Alias lookup only ran after a command word such as "Assess", "Check
     eligibility for" or "Find", so "Is MEXT…" was treated as general
     discovery (`backend/app/programme_resolution.py`).
  2. General discovery leaves out `ineligible` records, and MEXT's deadline
     (29 May 2026) has passed (`backend/app/candidate_discovery.py`).
  3. MEXT's study fields are unknown, so Qwen's Computer Science search filter
     excluded it (`backend/app/scholarships.py`). The by-name search argument
     is only offered for resolved named requests.
- **Fix:** a single-token alias with at least two capital letters, written
  exactly as documented and belonging to exactly one programme (such as MEXT,
  KAIST or SMACCs), now names that programme even without a command word. The
  request then keeps MEXT as the target and reports it as `ineligible`
  (deadline passed). Lowercase words ("gist", "mext"), shared names ("DAAD",
  "Erasmus Mundus") and unrecognised extra words keep general discovery as
  before.
- **Remaining gap:** multi-word aliases such as "Stipendium Hungaricum" still
  need a command word, for example "Assess Stipendium Hungaricum for my
  profile."
