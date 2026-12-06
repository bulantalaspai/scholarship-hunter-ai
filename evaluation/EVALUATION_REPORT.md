# Scholarship Hunter AI: evaluation report

**All labels used in this evaluation were produced by AI, not by humans.** There
are two sources:

- The Phase 6B "gold" set (`verified_gold` in [`data/`](data/README.md)) was
  written by an AI research assistant from official sources.
- The remaining labels (in [`ai_judge/`](ai_judge/README.md)) were written by
  `claude-opus-5.5 (AI judge)`.

No metric here has been validated by a person.

## Summary

The main result is a fresh run on 2026-12-06 of the current code, compared with
the Phase 6D run of 2026-11-13. It replaces the 2026-12-03 run, which predates a
fix to programme-name resolution (see [Runs](#runs)).

| Proposal metric | Target | Result (2026-12-06) | Met? | Labels |
| --- | ---: | --- | :---: | --- |
| Eligibility accuracy | ≥ 90% | **84.5%** (49/58) for all three methods | No | 30 Phase 6B AI gold + 28 AI judge |
| Extraction F1 | ≥ 85% | **83.95%** (P 77.3%, R 91.9%) | No | Phase 6B AI annotations |
| Precision@3, approved definition | ≥ 80% | Baseline **1.00**, raw Qwen **0.86**, assisted **1.00** (12 of 20 profiles scored) | Yes, but biased (see below) | AI judge |
| Precision@3, all 20 profiles | ≥ 80% | Baseline **0.73**, raw Qwen **0.65**, assisted **0.73** | No | AI judge |
| Citation coverage | 100% | **100%** for all methods | Yes | None needed |
| Citation support | All claims supported | **100%** of decided claims; 113/114 supported, 1 not determinable, 0 unsupported | 1 claim undecided | 12 Phase 6B AI + 10 AI judge pairs |

The headline conclusions:

- The system never claims a student is eligible when they are not, and it never
  rejects a student who should be kept. The first half holds trivially: the
  system made no `eligible` predictions, and no test case is labelled
  `eligible`, so that class is untested.
- Its eligibility errors are all over-cautious: it reports "needs verification"
  where the labels say "ineligible".
- Extraction is just under target.
- Precision@3 depends heavily on the definition (see the Precision@3 section).

## Method

### Data and systems

- 20 synthetic student profiles, 60 named-programme eligibility cases across three
  programme families, and 12 short official-source extraction excerpts
  ([evaluation data](data/README.md)).
- The 22-record curated catalogue, with a fixed assessment date of **2026-11-12**.
- Local `qwen3:4b-instruct` through Ollama at temperature 0. Model digest
  `0edcdef34593…`, the same in all three runs.

Three methods are scored:

| Method | What it is |
| --- | --- |
| Deterministic baseline | The rule engine and ranking service, with no model |
| Raw Qwen | Only what the model selected or assessed through its own tool calls |
| Qwen with deterministic assistance | The model's selection plus the deterministic candidates the product shows alongside it |

### Runs

| | Main run | Earlier run | Comparison run |
| --- | --- | --- | --- |
| File | [final_2026-12-06.json](results/final_2026-12-06.json) | [final_2026-12-03.json](results/final_2026-12-03.json) | [final_2026-11-13.json](results/final_2026-11-13.json) |
| Code | `main` at `3b14627` plus the PR #16 name-resolution fix; agent code matches the current code | `main` at `39c884f`, before PR #16 | Phase 6D code; the agent has changed since |
| Ollama | 0.40.21 | 0.40.19 | 0.40.16 |
| Requests | 20 general, 60 named, 12 extraction; 0 model errors | Same populations | Same populations |

All three runs use identical input data hashes and the same model digest. Each is
a single trial.

- **Nov 13 → Dec 6.** The differences combine the Phase 7–8 agent changes with
  run-to-run variation.
- **Dec 3 → Dec 6.** PR #16 lets a free-form question name a programme by a
  distinctive alias ("Is MEXT available for me?"). No evaluated request uses
  that phrasing: name resolution and discovery candidates were identical in all
  80 agent requests in both runs. The differences between these two runs are
  therefore run-to-run model variation on a newer Ollama build. The only
  proposal metrics that moved are raw Qwen's: on P01 it returned two
  programmes instead of three, so Precision@3 fell from 0.889 to 0.861,
  all-profiles Precision@3 from 0.667 to 0.650, and its citation claims from
  106 to 104.

### Labels

| Metric | Phase 6B AI labels | AI-judge labels | Excluded as not determinable |
| --- | --- | --- | --- |
| Eligibility | 30 cases, all `ineligible` | 28 cases | 2 (P14 and P16 DAAD) |
| Extraction | 12 excerpts, 37 gold slot values | none | none |
| Relevance (Precision@3) | 50 negative judgments, none of them on a returned pair | 57 pooled pairs: 44 relevant, 9 not relevant | 4 |
| Citation support | 12 claim/source pairs | 10 pairs: 9 supported | 1 (EMINENT funding) |

The judge wrote its eligibility labels before viewing any system prediction.
Relevance was judged over the pool of every profile/programme pair in the top three
of any method in either run. The ten citation pairs were judged against the
official pages, fetched on 2026-12-03 and quoted in each rationale. The full
protocol is in [ai_judge/README.md](ai_judge/README.md).

The commands that produce every number below are in
[How to reproduce](#how-to-reproduce).

## Results

### Eligibility accuracy, with per-class results

**Class mix of the 58 labelled cases:** 40 `ineligible` (30 Phase 6B + 10 judge),
18 `needs_verification` (all judge), **0 `eligible`**. Two cases were not
determinable. No case could be labelled eligible, because no catalogue record has
a complete reviewed rule set. The `eligible` class is therefore untested.

The results below are identical for all three methods in both runs. Raw Qwen
assessed all 60 named targets through its own tool calls, and those calls run the
same engine.

| Class | Labelled | Predicted | Correct | Precision | Recall | F1 |
| --- | ---: | ---: | ---: | ---: | ---: | ---: |
| ineligible | 40 | 31 | 31 | 1.000 | 0.775 | 0.873 |
| needs_verification | 18 | 27 | 18 | 0.667 | 1.000 | 0.800 |
| eligible | 0 | 0 | 0 | n/a | n/a | n/a |
| **Overall** | **58** | | **49** | | | **Accuracy 0.845, balanced 0.888** |

**Accuracy** is correct predictions ÷ labelled cases (49/58). A case with no
prediction for the target would count as wrong; there were none. **Balanced
accuracy** is the mean recall of the classes that have labels:
(0.775 + 1.000) / 2. It stops the larger `ineligible` class from dominating.

By label source, accuracy is 30/30 (100%) on the Phase 6B AI gold and **19/28
(67.9%)** on the AI-judge labels.

All nine errors are `ineligible` cases that the system called `needs_verification`:

- **Seven are start-year mismatches** (P05, P10, P11, P19 against the 2027 SMACCs
  edition or the DAAD funding year). The engine only applies intake years from
  reviewed rules, and the catalogue has none.
- **Two are prior-qualification failures** (P15 high school, P16 associate
  against a bachelor's entry requirement). These also rely on unreviewed rules.

The accuracy result therefore turns on a labelling convention. If the judge had
called these nine cases `needs_verification`, accuracy would be 100%. The
system's errors are all conservative: it produced no false `eligible` and no
wrong `ineligible`.

### Extraction F1

The model extracted fields from 12 short official excerpts, scored as exact
(slot, value) pairs against the Phase 6B AI annotations:

- 34 true positives, 10 false positives, 3 false negatives
- **precision 77.27%, recall 91.89%, F1 83.95%**, below the 85% target

Counts are summed over all 12 excerpts (micro-averaged). A pair counts as
correct only if both the slot and the value match exactly. A wrong value counts
as one false positive and one false negative, and any extra slot counts as a
false positive. Precision = TP / (TP + FP), recall = TP / (TP + FN), and F1 is
their harmonic mean.

The run output matched Nov 13 exactly, as expected at temperature 0 with the same
model digest.

### Precision@3

For each profile, Precision@3 is the number of relevant distinct programmes in
the top three results, divided by three. The denominator is always three, so a
shorter list is penalised. The method's score is the mean over the profiles
scored.

Relevance is judged on study field, funding preference, nationality, goal, and a
call that is not closed on the assessment date (see the
[protocol](ai_judge/README.md#protocol)). Eligibility and start year are excluded.

| Method | Approved definition (12 profiles scored) | All 20 profiles (lower bound) |
| --- | ---: | ---: |
| Deterministic baseline | 1.000 | 0.733 |
| Raw Qwen | 0.861 (Dec 3: 0.889; Nov 13: 0.944) | 0.650 (Dec 3: 0.667; Nov 13: 0.700) |
| Qwen with deterministic assistance | 1.000 | 0.733 |

**The approved definition is biased upward.** It scores a profile only when
the judged pool holds at least three relevant programmes. The pool for most
profiles is exactly the three programmes returned, so a profile is scored only
when all three are relevant, and the baseline scores 3/3 for every scored profile
by construction. Raw Qwen falls below 1.0 only because it returned one or two
programmes for P01, P04, P07 and P08.

The **all-profiles** variant scores every profile with a fixed denominator of
three, counting empty or undetermined slots as misses. It is the more informative
number, and it is **below the 80% target**. The eight excluded profiles break down
as follows:

- P13 (Business) and P14 (Arts) had no relevant results.
- P10 and P11 had one relevant result each.
- P09, P16 and P19 had two each.
- P20 (2025 start) received no candidates.

### Citation coverage and support

The claim scope is the programme names and the `fully_funded` labels that each
method emits. All of them have an official HTTPS link, so **coverage is 100%**.
Coverage only checks that each claim carries a well-formed HTTPS URL. Whether
the page actually supports the claim is measured by support. Support is
supported ÷ (supported + unsupported); not-determinable claims are left out of
the denominator and reported separately.

Across the 22 unique claim/source pairs:

- 21 are supported: 12 by Phase 6B AI annotations and 9 by the AI judge.
- 0 are unsupported.
- 1 is not determinable: the EMINENT `fully_funded` label. Its cited page shows a
  €1,400 monthly allowance but does not mention tuition.

By claim occurrence, the baseline has 113/114 supported, raw Qwen 103/104 and
assisted 113/114. Requirement explanations and student-specific conclusions are
outside this scope.

### Agent benchmarks: main run vs earlier runs

These operational measures have no proposal target and need no labels:

- **Candidate coverage:** requests where the model returned at least one
  programme. The one miss in every run is P20 (2025 start), which received no
  candidates.
- **Budget stop:** the model hit a hard limit (4 model steps, 8 tool calls or 90
  seconds) before it finished.
- **Schema-invalid model round:** a model reply, meant as the final answer, that
  did not match the required JSON format.
- **Retention:** how many of the deterministic baseline's top-three and viable
  candidates the agent's discovery step kept.
- **Needing deterministic assistance:** responses where the product showed
  deterministic candidates that the model had not selected.
- **P95 latency:** the nearest-rank 95th percentile of request time.

General recommendation requests (n=20):

| Measure | Nov 13 | Dec 3 | Dec 6 (main) |
| --- | ---: | ---: | ---: |
| Raw Qwen candidate coverage | 19/20 | 19/20 | 19/20 |
| Budget stops / failures | 0 / 0 | 0 / 0 | 0 / 0 |
| Successful tool calls | 30/30 | 29/29 | 31/31 |
| Schema-invalid model rounds | 2 | 0 | 0 |
| Mean / median / P95 latency (s) | 3.76 / 3.14 / 5.93 | 4.50 / 3.67 / 6.05 | 3.38 / 3.11 / 4.50 |
| Deterministic top-3 / full-pool retention | 57/57, 335/335 | 57/57, 335/335 | 57/57, 335/335 |
| Responses needing deterministic assistance | 2 | 3 | 4 |

Named-programme audits (n=60):

| Measure | Nov 13 | Dec 3 | Dec 6 (main) |
| --- | ---: | ---: | ---: |
| Target assessed through model tool calls | 60/60 | 60/60 | 60/60 |
| Target in the model's final selection | 53/60 (88.3%) | 51/60 (85.0%) | **51/60 (85.0%)** |
| Target in the assisted response | 60/60 | 60/60 | 60/60 |
| Model budget stops | 6 | 9 | **8** |
| Successful tool calls | 128/128 | 108/108 | 113/113 |
| Schema-invalid model rounds | 48 | 63 | 58 |
| Mean / P95 latency (s) | 3.68 / 4.21 | 3.98 / 4.65 | 3.41 / 3.86 |

Compared with Nov 13, the current code stops on the step budget more often in
named audits and keeps the target in fewer of the model's own final selections.
Every stop is caught by the deterministic assistance: the target appears in 60/60
assisted responses. The Dec 6 run was faster than both earlier runs on a newer
Ollama build. With one trial per run, these differences are descriptive, not
statistically tested.

All 60 named audits are phrased "Assess {full programme name} for my profile."
Free-form questions about a programme are not part of the benchmark. Manual
testing on 2026-12-06 found that "Is MEXT available for me?" was not treated as
a named request, which PR #16 fixed; see DECISIONS.md, W-P5.

## How to reproduce

Run every command from the repository root.

**1. Set up.** Install the backend as described in the
[README](../README.md). A fresh run (step 3) also needs Ollama on
`127.0.0.1:11434` with the model pulled: `ollama pull qwen3:4b-instruct`.
Re-scoring (step 2) needs no model.

**2. Re-score the recorded runs (exact).** This rebuilds every metric in this
report from the frozen run files and the label files:

```powershell
.\.venv\Scripts\python.exe -m backend.evaluation.score --run evaluation/results/final_2026-12-06.json --before evaluation/results/final_2026-11-13.json --output "$env:TEMP\scholarship-scores.json"
```

The output should match [scores_2026-12-06.json](results/scores_2026-12-06.json).
Use `--run evaluation/results/final_2026-12-03.json` to get the Dec 3 column,
recorded in [scores_2026-12-03.json](results/scores_2026-12-03.json). The scorer
refuses to run if the catalogue or `evaluation/data/` differ from the files the
run used. A regression test checks that both recorded score files reproduce:

```powershell
.\.venv\Scripts\python.exe -m pytest backend/tests/test_evaluation_scoring.py -W error
```

The `run.path` field in `scores_2026-12-06.json` names the temporary folder the
run was first scored from, not `results/final_2026-12-06.json`. The two have the
same start time and base commit. The regression test re-scores the copy in
`results/` and compares its metrics, comparison and hashes with the recorded
file.

**3. Make a fresh run (not exact).** This calls the local model for 20
recommendation requests, 60 named audits and 12 extraction excerpts, then scores
the result. Each recorded run took about 5–6 minutes.

```powershell
.\.venv\Scripts\python.exe -m backend.evaluation.run --real-model --output "$env:TEMP\scholarship-evaluation.json"
```

- Add `--resume` with the same output path to continue an interrupted run.
- Without `--real-model`, only the deterministic baseline runs, and the agent
  metrics are marked `NOT_RUN`.
- Expect the agent numbers to differ slightly from this report. Each recorded
  run is a single trial, and the Dec 3 and Dec 6 runs differed with the same
  model digest (see [Runs](#runs)). Extraction output has been identical in
  every run so far.
- Do not overwrite the files in `evaluation/results/`. Save a new run under a
  new dated file name.

## Limitations

- **No human validation.** Every label is AI-produced. Accuracy against AI labels
  measures agreement with another AI's reading of the sources, not correctness.
- **LLM-judge bias.**
  - The judge is a single model with no second annotator, so inter-annotator
    agreement is unknown.
  - Its errors may correlate with the Phase 6B AI annotator, which may be a
    related model.
  - Relevance and eligibility were judged from the same catalogue records the
    system reads, which can inflate agreement.
  - Confidence levels are qualitative and uncalibrated.
- **Conventions drive results.** Eligibility accuracy swings from 84.5% to 100%
  on the start-year and prior-qualification convention. Precision@3 swings from
  0.73 to 1.00 on how profiles are selected for scoring.
- **Small, repetitive samples.**
  - Eligibility uses three programme families and no `eligible` cases.
  - Extraction uses 12 short excerpts.
  - There are 20 synthetic profiles.
  - Each configuration ran once.
- **Narrow citation scope.** Support covers only programme names and funding
  labels, not explanations or student-specific claims.
- **Pooled relevance.** Programmes that no method returned were not judged, so
  recall-style measures are not possible.
- **Comparison confound.** The Nov 13 run used older agent code and an older
  Ollama build, and each run used a different Ollama build. Before/after changes
  cannot be attributed to the code alone.
- **Fixed request phrasing.** Named audits always use "Assess {name} for my
  profile.", so free-form questions about a programme are untested.

## Future work

**Human validation was not performed.** A planned human-review package, with
568 assignments for three team members, was prepared in Phase 6D. No review was
ever completed, and it was removed on 2026-12-03 in favour of this automatic
method. Future work should:

- Have at least two people independently label a stratified sample of the
  AI-judge items, especially the nine eligibility disagreements and the borderline
  relevance pairs. Measure human–judge agreement before relying on these numbers.
- Add cases where `eligible` is the correct answer by completing reviewed rule
  sets for a few programmes, and add negative and positive relevance judgments
  beyond the returned pool.
- Extend citation auditing to requirement explanations and repeat runs to
  estimate variance.
