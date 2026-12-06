# Session 2: Phases 6B–6C, evaluating the agent and fixing what failed (Codex)

| | |
| --- | --- |
| Tool | Codex (VS Code extension), model `gpt-6.1-sol` |
| Dates | 2026-11-12 to 2026-11-13 |
| Result | [PR #7](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/7) and [PR #8](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/8) |
| Shows | The first real evaluation found that the Qwen agent assessed 0 of 30 gold targets. Search filters hid the named programme, and other programmes were substituted for MEXT and DAAD. The fix moved deterministic discovery before the model. See DECISIONS.md, W-P1, W-P2 and W-C3. |
| Format | User and agent messages are verbatim. Tool calls are shown as one-line summaries, and their output is omitted. The model's hidden reasoning is not included. |
| Redactions | Email addresses, local file paths, attachment paths and the GitHub username are replaced with `<placeholders>`. |

---

### User — 2026-11-12 17:51 UTC

TASK 06B — SCHOLARSHIP HUNTER AI EVALUATION AND RELIABILITY

You are a senior AI Evaluation Engineer and Python developer.

PROJECT:
Scholarship Hunter AI, a university Final Project.

Existing stack:
- React + TypeScript + Vite
- FastAPI + Python 3.14
- SQLite + SQLAlchemy
- Deterministic Eligibility Engine
- Ollama + qwen3:4b-instruct
- 22 source-backed scholarship records
- Four agent tools: search, fetch, eligibility, rank

STEP 1 — VERIFY REPOSITORY
1. Inspect the entire repository, PROPOSAL.md, README.md, agent code, test suite, and catalogue quality report.
2. Confirm PR #6 is merged into main.
3. Confirm the active branch is feature/agent-evaluation.
4. If the prerequisite merge is missing, stop and report the issue.
5. Preserve all existing features and source-backed records.

STEP 2 — CREATE EVALUATION DATA
1. Create 20 diverse synthetic student profiles.
2. Prepare at least 50 eligibility evaluation cases.
3. Clearly identify verified gold labels, provisional labels, and unresolved cases.
4. Never fabricate official scholarship eligibility facts.
5. Use manually reviewable annotations and document the exact source for each evidence-backed label.
6. Do not include unknown eligibility cases as positive matches without verified evidence.
7. Build independent annotated requirement-extraction examples from official source text.

STEP 3 — MEASURE CORE METRICS
Evaluate:
- Eligibility classification accuracy, including needs_verification
- Requirement extraction precision, recall, and F1
- Recommendation Precision@3 using independently judged relevance labels
- Citation coverage and whether each cited source actually supports the claim

Proposal targets:
- Eligibility Accuracy >= 90%
- Extraction F1 >= 85%
- Precision@3 >= 80%
- Citation Coverage = 100%

Only report measured values. These targets must not be presented as achieved results.

If a metric lacks sufficient gold-standard data, mark it NOT EVALUABLE and document the missing evidence. Do not generate artificial perfect scores.

STEP 4 — COMPARE BASELINE AND AGENT
Compare:
A. Deterministic rule-based matching
B. Local Qwen3 agent with real tool calling

Measure:
- Matching accuracy
- Recommendation coverage
- Latency
- Number of tool calls
- Tool-call success rate
- Agent failure and abstention rates
- Unsupported factual claims

Use the same profiles and data for both methods.

STEP 5 — AGENT RELIABILITY
Investigate why previous real Qwen runs retrieved candidates but returned no grounded recommendations.

Check:
- Missing eligibility evidence
- Tool selection and execution
- Ranking behavior
- Context-window limitations
- Response validation
- Failure handling

Do not weaken the safety rules or fabricate recommendations.

If appropriate, implement a deterministic fallback that presents candidates labeled NEEDS VERIFICATION with explanations and official links.

STEP 6 — TESTING
Run all backend, frontend, and browser tests.

Run Ruff, ESLint, TypeScript checks, dependency checks, and production build.

Test using the installed local qwen3:4b-instruct model where practical.

Clearly distinguish mocked model tests from real Ollama experiments.

STEP 7 — DOCUMENTATION
Create:
- docs/EVALUATION_REPORT.md
- Reproducible evaluation scripts
- Evaluation dataset with documented provenance
- Baseline versus AI comparison
- Error analysis and limitations

Include sample sizes, test methodology, actual metrics, failures, and next steps.

STEP 8 — GITHUB AUTOMATION
After implementation:
1. Review files and check for secrets.
2. Commit relevant changes.
3. Push feature/agent-evaluation.
4. Create a Pull Request targeting main.
5. Include evaluation results in the PR description.
6. Return the PR URL, commit hash, test results, and Git status.

Do not merge the PR.
Do not modify PROPOSAL.md.
Do not deploy or use paid services.
Do not claim results that were not actually measured.

EXPECTED RESULT:
A reproducible academic evaluation of Scholarship Hunter AI, identifying the actual accuracy and reliability of the deterministic engine and local Qwen agent.


### Agent (Codex) — 2026-11-12 17:51 UTC

I’ll verify PR #6 and the evaluation branch, inspect the current agent failures, and build an evaluation set with explicit evidence and label status. I’ll use the same profiles for the baseline and real Ollama runs, then report measured results and any metrics that remain unevaluable.

- `tool:exec` const rs=await Promise.allSettled([ ⏎ tools.exec_command({cmd:"git status --short --branch; git branch --show-current; git log -3 --oneline; rg --files -g '!package-lock.json' -g '!QUALITY_REPORT.json…
- `tool:exec` const rs=await Promise.allSettled([ ⏎ tools.exec_command({cmd:"Get-Content backend/app/agent.py; Get-Content backend/app/agent_tools.py | Select-Object -Skip 95 -First 220; Get-Content backend/app/oll…

### Agent (Codex) — 2026-11-12 17:53 UTC

PR #6 is merged and `main` matches GitHub. The checkout is currently on `main`, so I’ll create `feature/agent-evaluation` from that commit.

The catalogue has no complete eligibility policies. I’ll score evidence-backed cases where a verdict is defensible and document the gaps that prevent a full three-class accuracy or Precision@3 result.

- `tool:exec` text(await tools.exec_command({cmd:"git switch -c feature/agent-evaluation\nif ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }\ngit status --short --branch\nInvoke-RestMethod http://127.0.0.1:11434/api/v…
- `tool:exec` text(await tools.exec_command({cmd:"git rev-parse feature/agent-evaluation main; git status --porcelain; Get-Content backend/app/eligibility.py | Select-Object -Skip 270 -First 135; Get-Content backen…
- `tool:spawn_agent` {"task_name":"eval_dataset","message":"<encrypted sub-agent message>
- `tool:spawn_agent` {"task_name":"extraction_evidence","message":"<encrypted sub-agent message>
- `tool:spawn_agent` {"task_name":"eval_metrics","message":"<encrypted sub-agent message>
- `tool:send_message` {"target":"eval_dataset","message":"<encrypted sub-agent message>
- `tool:exec` text(await tools.exec_command({cmd:"git switch feature/agent-evaluation\nif ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }\ngit status --short --branch\nInvoke-RestMethod http://127.0.0.1:11434/api/vers…
- `tool:exec` text(await tools.write_stdin({session_id:92649,chars:"",yield_time_ms:1000,max_output_tokens:1800})); ⏎ text(await tools.exec_command({cmd:"Get-Content backend/app/eligibility.py | Select-Object -Last…
- `tool:exec` text(await tools.exec_command({cmd:"rg -n 'ranked|fallback|source\\]|source\"|Selection|already checked' backend/tests/test_agent*.py frontend/src/components/AgentRecommendations.test.tsx; Get-Content…

### Agent (Codex) — 2026-11-12 17:58 UTC

The live diagnostic reproduced the failure. Qwen searched successfully, then twice selected IDs it had never checked or ranked. The validator rejected those selections before Qwen returned an empty list. The final prompt used 1,172 reported tokens.

I’m adding specific feedback for unassessed IDs and a separate deterministic fallback list for retrieved candidates that still need verification. The fallback will have its own label in the API and interface.

- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/backend/app/agent_tools.py\n@@\n-    def _rank(self, ids: list[int]) -> list[Ranked…
- `tool:followup_task` {"target":"eval_metrics","message":"<encrypted sub-agent message>
- `tool:followup_task` {"target":"eval_dataset","message":"<encrypted sub-agent message>
- `tool:followup_task` {"target":"extraction_evidence","message":"<encrypted sub-agent message>
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content evaluation/data/profiles.json -TotalCount 80; Get-Content evaluation/data/eligibility_cases.json -TotalCount 65; Get-Content backend/evaluation/metrics.…
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content evaluation/data/source_annotations.json -TotalCount 37; Get-Content backend/evaluation/metrics.py | Select-Object -Skip 255 -First 38; Get-Content backe…
- `tool:send_message` {"target":"eval_metrics","message":"<encrypted sub-agent message>
- `tool:followup_task` {"target":"eval_dataset","message":"<encrypted sub-agent message>
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Add File: <repo>/backend/evaluation/run.py\n+\"\"\"Reproduce the fixed-date evaluation with synthetic i…
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/backend/evaluation/run.py\n@@\n-def baseline_run(item: dict, session: Session, reco…
- `tool:exec` text(await tools.exec_command({cmd:".\\.venv\\Scripts\\python.exe -m pytest -q -W error --tb=short",max_output_tokens:2200}));
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/backend/app/agent.py\n@@\n     trace: list[ToolTrace] = []\n     steps = 0\n+    bu…
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/backend/evaluation/run.py\n@@\n         \"unknown_requirements\": assessment.unknow…
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/backend/evaluation/run.py\n@@\n-        path.relative_to(ROOT).as_posix(): hashlib.…

### Agent (Codex) — 2026-11-12 18:09 UTC

The dataset now has 20 synthetic profiles, 60 eligibility cases, 12 source-extraction examples and 80 relevance judgments. Thirty eligibility labels are source-backed negatives. The remaining cases have provisional or unresolved labels, and verified positive matches are still missing.

I’m preparing real Ollama runs for all 20 recommendation requests, all 60 case-specific audits and all 12 extraction examples. The results will track latency, tool outcomes, abstentions and fallback use separately.

- `tool:followup_task` {"target":"extraction_evidence","message":"<encrypted sub-agent message>
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content backend/app/eligibility_api.py | Select-Object -Last 95; Get-Content backend/evaluation/run.py | Select-Object -Skip 360 -First 120",max_output_tokens:2…
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/backend/evaluation/run.py\n@@\n-from backend.app.eligibility import rank_programmes…
- `tool:followup_task` {"target":"eval_metrics","message":"<encrypted sub-agent message>
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/backend/evaluation/run.py\n@@\n-IMPLEMENTATION_FILES = [\n-    ROOT / \"backend\" /…
- `tool:exec` text(await tools.exec_command({cmd:".\\.venv\\Scripts\\python.exe -m pytest -q -W error --tb=short\nif ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }\n.\\.venv\\Scripts\\python.exe -m ruff check backend…
- `tool:exec` text(await tools.write_stdin({session_id:85685,chars:"",yield_time_ms:1000,max_output_tokens:400})); ⏎ text(await tools.exec_command({cmd:".\\.venv\\Scripts\\python.exe -m backend.evaluation.run --rea…
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content evaluation/data/README.md -TotalCount 150; @'\nimport json\nfrom pathlib import Path\np=Path('evaluation/results/local_2026-11-12.json')\nif p.exists():…
- `tool:exec` const r=await tools.exec_command({cmd:"@'\nimport json,hashlib\nfrom pathlib import Path\nmeta=json.loads(Path('evaluation/results/local_2026-11-12.json').read_text(encoding='utf-8'))\nrecord={\n 'rec…
- `tool:exec` const r=await tools.view_image({path:"<repo>\\frontend\\test-results\\agent-shows-a-separately-l-b31bb-ck-after-the-model-abstains-chromium\\determin…

### Agent (Codex) — 2026-11-12 18:14 UTC

All 20 real recommendation requests have finished, and the 60 eligibility audits are progressing. The regression suite has passed 457 backend tests, 118 frontend tests and 17 browser tests.

The browser checks also confirmed that fallback candidates appear in a separate section with `needs_verification` assessments and official links. I’ll compute the final comparison after the live batch completes.

- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/README.md\n@@\n-## Current scope: Phase 6A\n+## Current scope: Phase 6B\n@@\n An op…
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content README.md | Select-Object -Skip 488 -First 29; Get-Content README.md | Select-Object -Skip 537 -First 28; @'\nimport json\nfrom pathlib import Path\nr=j…
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/README.md\n@@\n-## Current scope: Phase 6A\n+## Current scope: Phase 6B\n@@\n work …
- `tool:exec` text(await tools.exec_command({cmd:"@'\nimport json\nfrom pathlib import Path\nr=json.loads(Path('evaluation/results/local_2026-11-12.json').read_text(encoding='utf-8'))\nprint('Progress',len(r['agent…
- `tool:exec` text(await tools.write_stdin({session_id:55348,chars:"",yield_time_ms:1000,max_output_tokens:3000})); ⏎ text(await tools.exec_command({cmd:"@'\nimport json\nfrom pathlib import Path\nr=json.loads(Path…
- `tool:exec` text(await tools.write_stdin({session_id:55348,chars:"",yield_time_ms:1000,max_output_tokens:1800})); ⏎ text(await tools.exec_command({cmd:"Get-Content $env:TEMP\\scholarship-evaluation-live.log -Tail…

### Agent (Codex) — 2026-11-12 18:18 UTC

The live batch completed with exit code 0. On the 20 recommendation requests, the baseline returned candidates for 19 profiles, Qwen returned validated selections for three, and the combined model/fallback response covered 12.

The extraction probe measured 77.27% precision, 91.89% recall and 83.95% F1. The case audits exposed a larger retrieval gap: the agent assessed none of the 30 gold-negative targets. I’m documenting those misses and the remaining annotation limits in the report.

- `tool:exec` text(await tools.exec_command({cmd:"@'\nimport json,collections\nfrom pathlib import Path\nr=json.loads(Path('evaluation/results/local_2026-11-12.json').read_text(encoding='utf-8'))\nfor case_id in ['…
- `tool:exec` text(await tools.exec_command({cmd:"@'\nfrom backend.app.official_pages import fetch_official_page,PublicPageError\nurl='https://www.smaccs.eu/practical/scholarships/'\ntry:\n page=fetch_official_page…

### Agent (Codex) — 2026-11-12 18:19 UTC

The traces show why the named targets were missed. For example, Qwen added field and full-funding filters to the MEXT audit, excluded the target record, then assessed another programme.

External page fetches also failed in the restricted process. I’m running a second complete trial with native process permissions to check that environmental effect. Both trial results will remain in the report.

- `tool:exec` text(await tools.exec_command({cmd:".\\.venv\\Scripts\\python.exe -m backend.evaluation.run --real-model --output evaluation/results/native_2026-11-12.json > $env:TEMP\\scholarship-evaluation-native.l…
- `tool:exec` text(await tools.exec_command({cmd:"@'\nimport json,collections\nfrom pathlib import Path\np=Path('evaluation/results/native_2026-11-12.json')\nr=json.loads(p.read_text(encoding='utf-8'))\nprint('Nati…
- `tool:exec` text(await tools.exec_command({cmd:"@'\nimport json\nfrom pathlib import Path\nr=json.loads(Path('evaluation/results/native_2026-11-12.json').read_text(encoding='utf-8'))\nprint('Native progress',len(…
- `tool:exec` text(await tools.exec_command({cmd:"@'\nimport json,collections\nfrom pathlib import Path\nr=json.loads(Path('evaluation/results/native_2026-11-12.json').read_text(encoding='utf-8'))\nprint('Native ge…
- `tool:exec` const rs=await Promise.allSettled([ ⏎ tools.exec_command({cmd:"npm.cmd --prefix frontend ls --depth=0",max_output_tokens:1000}), ⏎ tools.exec_command({cmd:"npm.cmd --prefix frontend audit --audit-leve…
- `tool:exec` text(await tools.exec_command({cmd:"@'\nimport json\nfrom pathlib import Path\nr=json.loads(Path('evaluation/results/native_2026-11-12.json').read_text(encoding='utf-8'))\nprint('Native progress',len(…
- `tool:exec` text(await tools.wait?.({}) ?? "");
- `tool:exec` text(await tools.write_stdin({session_id:65986,chars:"",yield_time_ms:1000,max_output_tokens:2200})); ⏎ text(await tools.exec_command({cmd:"@'\nimport json\nfrom pathlib import Path\np=Path('evaluatio…
- `tool:exec` text(await tools.exec_command({cmd:"@'\nimport json,collections,statistics\nfrom pathlib import Path\nfor filename in ['local_2026-11-12.json','native_2026-11-12.json']:\n r=json.loads((Path('evaluati…
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Add File: <repo>/docs/EVALUATION_REPORT.md\n+# Scholarship Hunter AI evaluation and reliability\n+\n+As…
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/docs/EVALUATION_REPORT.md\n@@\n-Across all 80 agent requests per trial, the restric…
- `tool:followup_task` {"target":"extraction_evidence","message":"<encrypted sub-agent message>
- `tool:exec` text(await tools.exec_command({cmd:"git diff --check\n$evaluationReviewFiles = @(git diff --name-only) + @(git ls-files --others --exclude-standard)\nrg -n -i -- '(BEGIN (RSA |EC |OPENSSH )?PRIVATE KE…
- `tool:list_agents` {}

### Agent (Codex) — 2026-11-12 18:35 UTC

The native-process trial completed with the same 95% / 15% / 60% candidate coverage and 83.95% extraction F1. External-page reads improved, while the named-target assessment gap remained.

The report now includes both trials, traces, metric denominators, citation-audit limits and next steps. I’m reviewing the final claims and files before committing.

- `tool:exec` text(await tools.exec_command({cmd:"git fetch origin main\ngit rev-parse HEAD origin/main\ngit merge-base HEAD origin/main\ngit diff --check\ngit add README.md backend/app/agent.py backend/app/agent_s…
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/docs/EVALUATION_REPORT.md\n@@\n All results, model-round diagnostics, actual tool a…

### Agent (Codex) — 2026-11-12 18:37 UTC

The final review confirmed the report’s numbers and evidence limits. Commit `c211ccc` is pushed to `feature/agent-evaluation`. I’m opening the PR with the measured results, unresolved targets and named-target retrieval failures called out in its description.

- `tool:exec` text(await tools.exec_command({cmd:"$agentEvaluationPrBody = Join-Path $env:TEMP 'scholarship-agent-evaluation-pr.md'\n@'\nReal Qwen runs could retrieve candidates and finish without grounded recommen…
- `tool:exec` text(await tools.exec_command({cmd:"$agentEvaluationPrBody = Join-Path $env:TEMP 'scholarship-agent-evaluation-pr.md'\n@'\nReal Qwen runs could retrieve candidates and finish without grounded recommen…

### Agent (Codex) — 2026-11-12 18:39 UTC

Implemented and pushed commit `c211ccc`. The PR targets `main` and is open. [PR #7](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/7)

- Candidate coverage across 20 profiles measured **95% baseline**, **15% raw Qwen**, and **60% with deterministic fallback**.
- The extraction probe measured **77.27% precision, 91.89% recall and 83.95% F1**.
- The agent assessed **0/30 gold-negative targets**, exposing retrieval failures. Proposal-level targets remain **NOT EVALUABLE** because annotation classes, positive relevance labels and complete citation audits are insufficient.
- **457 backend, 118 frontend and 17 browser tests passed**. Ruff, ESLint, TypeScript, build and dependency checks passed. npm audit found zero vulnerabilities.

Annotations are AI-authored and await team review. Both real Ollama trials, tool traces, failures and methodology are documented. [Evaluation report](https://github.com/bulantalaspai/scholarship-hunter-ai/blob/feature/agent-evaluation/docs/EVALUATION_REPORT.md)

Git status is clean on `feature/agent-evaluation`, synchronized with GitHub.


### User — 2026-11-13 05:17 UTC

TASK 06C — IMPROVE AI AGENT RETRIEVAL AND RELIABILITY

You are a senior AI agent engineer working on Scholarship Hunter AI.

CONTEXT
- React + TypeScript, FastAPI, SQLite
- Local Ollama with qwen3:4b-instruct
- 22 source-backed scholarship records
- Deterministic eligibility and ranking services
- Previous evaluation: 95% baseline candidate coverage,
&#x20; 15% raw Qwen coverage, 60% fallback coverage
- 0/30 gold-negative targets assessed by the agent
- Extraction F1: 83.95%, with AI-authored annotations

STEP 1 — VERIFY
1. Inspect the repository and EVALUATION_REPORT.md.
2. Confirm PR #7 is merged into main.
3. Confirm the current branch is feature/agent-reliability.
4. Preserve all verified records and PROPOSAL.md.

STEP 2 — INVESTIGATE RETRIEVAL FAILURES
Reproduce failures across the existing 20 evaluation profiles.

Investigate:
- Incorrect tool selection or search arguments
- Overly restrictive search filters
- Missing or skipped candidate records
- Context-window limitations
- Response validation failures
- Premature agent termination
- Incomplete ranking and fallback behavior

Document the actual root causes. Do not guess.

STEP 3 — IMPROVE RELIABILITY
1. Reuse deterministic catalogue retrieval as a reliable
&#x20;  candidate discovery layer.
2. Let Qwen perform meaningful tool-directed operations
&#x20;  and produce grounded explanations.
3. Prevent the model from silently discarding valid
&#x20;  candidates returned by deterministic retrieval.
4. Validate final scholarship IDs against retrieved data.
5. Preserve eligible, ineligible, and needs_verification
&#x20;  classifications from the deterministic engine.
6. Do not convert unknown eligibility into positive claims.
7. Preserve official source URLs and verification dates.
8. Ensure safe fallbacks when the model fails, times out,
&#x20;  or produces an invalid response.
9. Keep the existing bounded tool-calling architecture.
10. Do not increase resource limits without justification.

STEP 4 — EVALUATION
Re-run the same 20-profile benchmark for direct comparison.

Measure:
- Candidate coverage and recall
- End-to-end recommendation coverage
- Tool-call success rates
- Agent latency
- Unsupported factual claims
- Fallback frequency
- Accuracy of eligibility classifications

Add tests that explicitly exercise known negative
candidates and verify that disqualifying requirements
are not silently ignored.

Preserve prior results for comparison.
Never manipulate datasets to improve the scores.

STEP 5 — HUMAN REVIEW
Prepare a small, clearly documented annotation-review
package for our three team members.

Separate:
- AI-generated provisional labels
- Human-reviewed labels
- Unresolved cases

Do not present provisional labels as gold-standard data.
Mark unsupported proposal-level metrics NOT EVALUABLE.

STEP 6 — TESTING
Run all backend, frontend, browser, lint, type-check,
dependency, and build checks.

Run real local Ollama experiments where feasible.
Distinguish real model runs from mocked tests.

STEP 7 — REPORT
Create docs/RELIABILITY_REPORT.md documenting:
- Root causes
- Changes implemented
- Before/after metrics on identical test cases
- Tool traces
- Remaining failures
- Human-review requirements

STEP 8 — GITHUB
Review changes for secrets and generated files.
Commit, push feature/agent-reliability, and create a PR
targeting main.

Do not merge the PR.
Do not use paid APIs or cloud inference.
Do not modify PROPOSAL.md.

Return the PR URL, actual results, and remaining limitations.


### Agent (Codex) — 2026-11-13 05:17 UTC

I’ll verify PR #7 and the branch, inspect the recorded failures, and reproduce the current behavior on the existing benchmark. Then I’ll improve retrieval, rerun the same cases, and prepare the team’s annotation-review package.

- `tool:exec` const rs = await Promise.allSettled([ ⏎ tools.exec_command({cmd:"git status --short --branch; git branch --show-current; git log -3 --oneline; git branch --list feature/agent-reliability; rg --files -…

### Agent (Codex) — 2026-11-13 05:18 UTC

PR #7 remains **OPEN**. Both `main` and `feature/agent-reliability` point to `1706a16`, and the branch lacks `docs/EVALUATION_REPORT.md` and the Phase 6B evaluation code. [PR #7](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/7)

Phase 6C is blocked at its prerequisite. Please merge PR #7 into `main` first so the reliability work can use the required benchmark and implementation.

The working tree is clean.


### User — 2026-11-13 05:20 UTC

PR #7 has now been merged into main. The feature/agent-reliability branch has been updated from main. Verify that docs/EVALUATION_REPORT.md and the Phase 6B evaluation implementation are present. Continue Task 06C — AI Agent Retrieval and Reliability Improvements according to the previous instructions. Run the evaluation and tests, document the results, and create a new Pull Request. Do not merge automatically.


### Agent (Codex) — 2026-11-13 05:20 UTC

I’ll verify the updated branch and Phase 6B files, then reproduce the benchmark failures before changing retrieval. I’ll use the existing profiles and cases for the comparison, run the tests and local Ollama experiments, and open a PR with the results.

- `tool:exec` const rs=await Promise.allSettled([ ⏎ tools.exec_command({cmd:"git status --short --branch; git branch --show-current; git log -3 --oneline; Test-Path docs/EVALUATION_REPORT.md; rg --files backend/eva…

### Agent (Codex) — 2026-11-13 05:26 UTC

PR #7 is merged, and `feature/agent-reliability` matches the latest `main`. The evaluation report, runner, datasets and prior results are present.

I’m using the systematic-debugging skill to reproduce the failures. The design will give deterministic retrieval a persistent candidate list, while recording Qwen’s tool calls and selections separately so the comparison preserves attribution.

- `tool:exec` text(await tools.exec_command({cmd:"@'\nimport json,time\nfrom datetime import date,datetime,UTC\nfrom pathlib import Path\nfrom tempfile import TemporaryDirectory\nfrom sqlalchemy.orm import Session\…
- `tool:exec` const results = await Promise.allSettled([ ⏎   tools.exec_command({cmd:"git status --short --branch; Get-Content -LiteralPath \"$env:TEMP\\reliability-before.log\" -Tail 12",max_output_tokens:1500}), …
- `tool:exec` const r = await Promise.allSettled([ ⏎  tools.exec_command({cmd:"Get-Content backend/app/agent.py; Get-Content backend/app/agent_tools.py",max_output_tokens:14000}), ⏎  tools.exec_command({cmd:"Get-Co…
- `tool:spawn_agent` {"task_name":"discovery","message":"<encrypted sub-agent message>
- `tool:spawn_agent` {"task_name":"human_review","message":"<encrypted sub-agent message>
- `tool:exec` const r = await Promise.allSettled([ ⏎  tools.exec_command({cmd:"Get-Content backend/app/agent_tools.py | Select-Object -Skip 235; Get-Content backend/app/eligibility_schemas.py | Select-Object -Skip …
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content backend/app/eligibility_schemas.py | Select-Object -Last 125; Get-Content frontend/src/agent.ts; Get-Content frontend/src/components/AgentRecommendation…

### Agent (Codex) — 2026-11-13 05:30 UTC

The fresh benchmark reproduced the earlier pattern. Qwen returned candidates for 3 of 20 profiles, while its fallback raised coverage to 12 of 20. Named-target traces show that field and funding filters excluded the requested programmes.

I’m adding deterministic candidate discovery before inference and retaining those candidates in the response. Qwen will still choose its tools and selections, with separate reporting for model output and deterministic recovery.

- `tool:spawn_agent` {"task_name":"frontend_reliability","message":"<encrypted sub-agent message>
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content backend/app/agent_tools.py | Select-Object -Skip 178 -First 65; Get-Content backend/tests/test_agent.py | Select-Object -Skip 250 -First 90; Get-Content…
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/backend/app/agent_schemas.py\n@@\n-from backend.app.eligibility_schemas import Rank…
- `tool:send_message` {"target":"frontend_reliability","message":"<encrypted sub-agent message>
- `tool:followup_task` {"target":"human_review","message":"<encrypted sub-agent message>
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/backend/app/agent.py\n@@\n-from backend.app.ollama_client import OllamaClient, Olla…
- `tool:exec` text(await tools.write_stdin({session_id:65373,chars:"",yield_time_ms:1000,max_output_tokens:4000})); ⏎ text(await tools.exec_command({cmd:".\\.venv\\Scripts\\ruff.exe check backend/app/agent.py backe…
- `tool:exec` text(await tools.write_stdin({session_id:65373,chars:"",yield_time_ms:1000,max_output_tokens:4200})); ⏎ text(await tools.exec_command({cmd:"@'\nfrom pathlib import Path\np=Path('backend/app/agent.py')…
- `tool:exec` text(await tools.write_stdin({session_id:65373,chars:"\u0003",yield_time_ms:1000,max_output_tokens:3800})); ⏎ text(await tools.exec_command({cmd:".\\.venv\\Scripts\\python.exe -m pytest backend/tests/…
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content .gitignore; .\\.venv\\Scripts\\python.exe -m pytest backend/tests/test_agent.py backend/tests/test_agent_boundaries.py backend/tests/test_agent_reliabil…
- `tool:exec` text(await tools.exec_command({cmd:".\\.venv\\Scripts\\python.exe -m pytest backend/tests/test_agent.py backend/tests/test_agent_boundaries.py backend/tests/test_agent_reliability.py -q -p no:cachepro…
- `tool:exec` text(await tools.exec_command({cmd:"$testTemp = Join-Path $env:TEMP ('scholarship-06c-' + [guid]::NewGuid().ToString('N')); .\\.venv\\Scripts\\python.exe -m pytest backend/tests/test_agent.py backend/…
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/backend/app/agent_tools.py\n@@\n-        \"Search the local catalogue; returns up t…
- `tool:followup_task` {"target":"discovery","message":"<encrypted sub-agent message>
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/backend/app/agent.py\n@@\n         if status in {\"no_matches\", \"limit_reached\",…
- `tool:send_message` {"target":"discovery","message":"<encrypted sub-agent message>
- `tool:exec` text(await tools.exec_command({cmd:"@'\nfrom datetime import date\nfrom pathlib import Path\nfrom tempfile import TemporaryDirectory\nfrom sqlalchemy.orm import Session\nfrom backend.app.database impo…
- `tool:exec` const r=await Promise.allSettled([ ⏎  tools.exec_command({cmd:"@'\nfrom backend.evaluation.run import read_json,DATA\nfor p in read_json(DATA/'profiles.json')['profiles']: print(p['id'],p['goal'])\n'@…
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/backend/app/agent.py\n@@\n profiles to URLs. Tools determine facts. Candidate IDs a…
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content reliability-after.log -Tail 6; Get-Content backend/evaluation/reliability.py -TotalCount 260; Get-Content backend/scripts/smoke_agent.py -TotalCount 120…
- `tool:exec` text(await tools.exec_command({cmd:"@'\nfrom backend.evaluation.run import read_json\nfrom pathlib import Path\nr=read_json(Path('evaluation/results/reliability_after_2026-11-13.json'))\nfor a in r['a…
- `tool:exec` text(await tools.write_stdin({session_id:23787,chars:"\u0003",yield_time_ms:1000,max_output_tokens:1200})); ⏎ text(await tools.apply_patch("*** Begin Patch\n*** Update File: <home>/Documents/C…

### Agent (Codex) — 2026-11-13 05:38 UTC

Deterministic discovery now retains candidates even when Qwen returns an empty or partial selection. Full-name programme requests also retain confirmed failures, including closed deadlines and funding mismatches.

The focused tests pass. The full local-model benchmark is running. The review package contains seven annotation items for the three team members, with all human-review fields still pending.

- `tool:exec` const r = await Promise.allSettled([ ⏎  tools.exec_command({cmd:"rg -n 'Optional local|agent/recommend|503|502|504|fallback|four|4B' README.md; Get-Content README.md | Select-Object -Skip 190 -First 1…
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content README.md | Select-Object -Skip 498 -First 78; Get-Content reliability-after.log -Tail 4; git status --short",max_output_tokens:2000})); ⏎ text(await to…
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Update File: <repo>/README.md\n@@\n-`disclaimer`, plus `fallback_recommendations` and `fallback_reason`…
- `tool:exec` const r=await Promise.allSettled([ ⏎ tools.exec_command({cmd:"@'\nfrom pathlib import Path\nfrom backend.evaluation.run import read_json\nr=read_json(Path('evaluation/results/reliability_after_2026-11…
- `tool:exec` text(await tools.exec_command({cmd:".\\.venv\\Scripts\\ruff.exe format backend/scripts/smoke_agent.py; rg -n 'smoke_agent|model_error|FinalSelection' backend/tests/test_evaluation_runner.py backend/te…
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content reliability-after.log -Tail 3; Get-Content backend/evaluation/reliability.py | Select-Object -Skip 250 -First 170; Get-Content evaluation/review/review_…
- `tool:exec` text(await tools.write_stdin({session_id:22015,chars:"\u0003",yield_time_ms:1000,max_output_tokens:1000})); ⏎ text(await tools.apply_patch("*** Begin Patch\n*** Update File: <home>/Documents/C…
- `tool:exec` text(await tools.exec_command({cmd:".\\.venv\\Scripts\\python.exe -m backend.evaluation.run --real-model --output evaluation/results/reliability_after_2026-11-13.json > reliability-after.log 2>&1",san…
- `tool:exec` text(await tools.exec_command({cmd:"@'\nfrom pathlib import Path\nimport json\nr=json.loads(Path('evaluation/results/reliability_before_2026-11-13.json').read_text())\nfor k in ('baseline','raw_agent'…
- `tool:exec` text(await tools.apply_patch("*** Begin Patch\n*** Add File: <repo>/docs/RELIABILITY_REPORT.md\n+# AI agent retrieval and reliability\n+\n+## Scope and re…
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content reliability-after.log -Tail 5; git diff -- backend/app/agent_api.py backend/tests/test_agent.py backend/tests/test_agent_boundaries.py; git diff -- fron…
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content reliability-after.log -Tail 4; @'\nfrom pathlib import Path\nfrom backend.evaluation.run import read_json\nr=read_json(Path('evaluation/results/reliabil…
- `tool:followup_task` {"target":"discovery","message":"<encrypted sub-agent message>
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content reliability-after.log -Tail 4; git diff --name-only -- PROPOSAL.md backend/data evaluation/data docs/EVALUATION_REPORT.md; @'\nimport json\nfrom pathlib…

### Agent (Codex) — 2026-11-13 05:45 UTC

The final run has completed all 20 general recommendation requests. Qwen returned grounded selections for 19 profiles. The profile requesting a past intake year returned no selection.

The 60 named-target audits are still running to check whether Qwen assesses disqualifying conditions. All 159 frontend tests and 19 browser tests passed. I’m also checking the final changes for regressions and secrets.

- `tool:send_message` {"target":"discovery","message":"<encrypted sub-agent message>
- `tool:exec` text(await tools.write_stdin({session_id:35465,chars:"\u0003",yield_time_ms:1000,max_output_tokens:800})); ⏎ text(await tools.exec_command({cmd:"Get-Content reliability-after.log -Tail 3; git status -…
- `tool:followup_task` {"target":"discovery","message":"<encrypted sub-agent message>

### Agent (Codex) — 2026-11-13 05:47 UTC

The review found a diagnostic issue. The evaluation observer called a selection “grounded” when its IDs had been assessed, even if the agent then rejected a programme substitution. The API withheld those selections correctly.

I’m correcting the diagnostic labels and rerunning the recorded benchmark so the report distinguishes assessed IDs from selections that pass every validation check.

- `tool:exec` const r=await Promise.allSettled([ ⏎  tools.exec_command({cmd:"npm.cmd --prefix frontend test; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }; npm.cmd --prefix frontend run lint; if ($LASTEXITCODE -n…
- `tool:exec` const r=await Promise.allSettled([ ⏎ tools.write_stdin({session_id:86812,chars:"",yield_time_ms:1000,max_output_tokens:1700}), ⏎ tools.write_stdin({session_id:59304,chars:"",yield_time_ms:1000,max_out…
- `tool:exec` text(await tools.write_stdin({session_id:98476,chars:"",yield_time_ms:1000,max_output_tokens:1600})); ⏎ text(await tools.exec_command({cmd:".\\.venv\\Scripts\\python.exe -m backend.evaluation.run --re…
- `tool:exec` const r=await Promise.allSettled([ ⏎ tools.exec_command({cmd:"git fetch origin; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }; git branch --show-current; git rev-parse origin/main; git merge-base --…
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content backend/evaluation/metrics.py | Select-Object -Skip 230 -First 120; Get-Content reliability-after.log -Tail 3; Get-Content docs/RELIABILITY_REPORT.md | …
- `tool:sleep` {"duration_ms":60000}
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content reliability-after.log -Tail 3; @'\nfrom pathlib import Path\nfrom backend.evaluation.run import read_json\nr=read_json(Path('evaluation/results/reliabil…
- `tool:exec` text(await tools.exec_command({cmd:"rg --files .github; Get-Content reliability-after.log -Tail 3; Get-ChildItem .github/workflows -File -ErrorAction SilentlyContinue | ForEach-Object { Get-Content -L…
- `tool:sleep` {"duration_ms":60000}
- `tool:exec` text(await tools.exec_command({cmd:"Get-Content reliability-after.log -Tail 3; @'\nfrom pathlib import Path\nfrom backend.evaluation.run import read_json\nr=read_json(Path('evaluation/results/reliabil…
- `tool:exec` text(await tools.exec_command({cmd:"@'\nfrom pathlib import Path\np=Path('docs/RELIABILITY_REPORT.md')\ns=p.read_text().replace('CHECKS_PENDING','''| Check | Executed result |\n| --- | --- |\n| Backen…
- `tool:exec` text(await tools.write_stdin({session_id:9621,chars:"",yield_time_ms:1000,max_output_tokens:400})); ⏎ text(await tools.exec_command({cmd:"Get-Content reliability-after.log -Tail 4",max_output_tokens:5…
- `tool:exec` const r=await Promise.allSettled([ ⏎ tools.exec_command({cmd:".\\.venv\\Scripts\\python.exe -m backend.evaluation.reliability --before evaluation/results/native_2026-11-12.json --after evaluation/resu…

### Agent (Codex) — 2026-11-13 05:58 UTC

The full benchmark completed. Across the same 20 profiles, raw Qwen coverage rose from 15% to 95%, and assisted coverage rose from 60% to 95%. Deterministic discovery retained all 335 baseline candidate occurrences.

Qwen assessed 26 of 60 named targets, including 11 of 30 source-checked negatives. Deterministic responses retained all 60 target assessments. This remains a model limitation, and the proposal-level accuracy targets still require human review. All 505 backend tests passed, along with the frontend checks.

- `tool:exec` text(await tools.exec_command({cmd:"@'\nfrom pathlib import Path\nfrom collections import Counter\nimport json\nfrom backend.evaluation.run import read_json\nr=read_json(Path('evaluation/results/relia…
- `tool:exec` text(await tools.exec_command({cmd:"@'\nfrom pathlib import Path\np=Path('docs/RELIABILITY_REPORT.md')\ns=p.read_text()\ns=s.replace('RESULTS_PENDING','''### General recommendation requests\n\nEach co…
- `tool:exec` text(await tools.exec_command({cmd:"@'\nfrom pathlib import Path\np=Path('docs/RELIABILITY_REPORT.md')\ns=p.read_text(encoding='utf-8')\nlines=s.splitlines()\nfor i,line in enumerate(lines):\n if line…
- `tool:exec` text(await tools.exec_command({cmd:"@'\nimport json,re,subprocess\nfrom pathlib import Path\nfrom backend.evaluation.run import IMPLEMENTATION_FILES,INPUT_FILES,file_hashes,read_json\nresult=read_json…

### Agent (Codex) — 2026-11-13 06:01 UTC

Verification is complete. Backend, frontend and browser tests passed, along with lint, type, dependency and build checks. The final source files match the hashes recorded in the evaluation. The report includes the remaining model failures and measured latency costs.

The changed-file review found no secret patterns or unintended generated files. I’m committing the reviewed changes and creating the pull request.

- `tool:exec` text(await tools.exec_command({cmd:"$projectFiles = @('README.md','backend/app/agent.py','backend/app/agent_api.py','backend/app/agent_schemas.py','backend/app/agent_tools.py','backend/app/candidate_d…
- `tool:exec` text(await tools.exec_command({cmd:"git commit -m \"Improve agent retrieval reliability and add reproducible evaluation\"; if ($LASTEXITCODE -ne 0) { exit $LASTEXITCODE }; git rev-parse HEAD; git stat…
- `tool:exec` text(await tools.exec_command({cmd:"$prBodyPath = Join-Path $env:TEMP 'scholarship-reliability-pr.md'; @'\n## Implementation\n\n- Add deterministic catalogue discovery before inference, retain the ful…
- `tool:exec` const r=await Promise.allSettled([ ⏎ tools.exec_command({cmd:"gh pr view 8 --json url,state,isDraft,baseRefName,headRefName,headRefOid,mergedAt,statusCheckRollup; git status --short --branch; git rev-…

### Agent (Codex) — 2026-11-13 06:04 UTC

Created [PR #8](https://github.com/bulantalaspai/scholarship-hunter-ai/pull/8), open against `main`.

- Raw Qwen coverage improved from **15% to 95%**. Assisted coverage improved from **60% to 95%**.
- Deterministic discovery retained all 60 named-target assessments.
- Passed **505 backend, 159 frontend and 19 browser tests**, plus lint, formatting, type, dependency and build checks.

Qwen still misses 34/60 named targets. Human review remains pending, so proposal-level metrics remain **NOT EVALUABLE**. Deterministic name lookup requires full programme names. Handled AI failures now return typed HTTP 200 fallback responses.

Details appear in the [reliability report](../docs/RELIABILITY_REPORT.md).

Commit `ffaf8ea`. Git status is clean and synchronized on `feature/agent-reliability`.


