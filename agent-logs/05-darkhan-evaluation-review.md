# Session 5: Reviewing the evaluation and fixing the report (Claude Code)

| | |
| --- | --- |
| Tool | Claude Code (VS Code extension), model Claude Opus 5.5 |
| Date | 2026-12-06 |
| Person | Tursbekov Darkhan |
| Result | Commits `1812133` (evaluation report: metric definitions and a "How to reproduce" section) and `8304bc0` (DECISIONS.md, D6 wording) on `darkhan/v1-contribution` |
| Shows | How the evaluation works (DECISIONS.md, D6), a check of every reported number against the recorded scores, small doc-only fixes, and what to be ready for at the defense. |
| Format | The full session as exported from the terminal, verbatim. `❯` marks the user and `●` the agent. Tool calls are collapsed into one-line counts, and their output is omitted. |
| Redactions | Email addresses are replaced with `<email>`. The session contains no local file paths, usernames, keys or tokens. |

---

~~~~text
❯ I'm Darkhan, a member of this project team. My area for the defense is
  evaluation and data. Do NOT change any code.
  1. Explain to me in simple words how the AI feature is evaluated: read
  evaluation/EVALUATION_REPORT.md, DECISIONS.md (D6 and the "where the agent
  was wrong" sections) and backend/evaluation/. What does each metric mean, how
  is it computed, and what are the main limitations?
  2. Find anything unclear, inconsistent or missing in EVALUATION_REPORT.md
  (e.g. a short "How to reproduce" section if there isn't one) and propose
  small doc-only fixes. Explain each one.
     Show me the diff before committing. Then commit with a clear message.

● I'll start by reading the evaluation docs and code.

  Read 2 files, ran 3 shell commands (ctrl+o to expand)

● Now the rest of the evaluation code and the regression test.

  Ran 2 shell commands (ctrl+o to expand)

● Let me check the recorded numbers against what the report says.

  Ran 2 shell commands · 1 failed (ctrl+o to expand)

● This checkout has no .venv, so I'll read the JSON with the system Python
  (standard library only, nothing installed).

  Ran 1 shell command (ctrl+o to expand)

● Headline numbers match the recorded scores, but scores_2026-12-06.json lists a
  temporary scratchpad folder as its run path instead of evaluation/results/.
  Next I'm checking the per-case errors and agent benchmark figures. · summary

  Ran 2 shell commands (ctrl+o to expand)

● The nine eligibility errors match the report, with seven start-year and two
  prior-qualification cases. Next I'll check whether there's an environment I
  can use to run the regression test. · summary

  Ran 1 shell command (ctrl+o to expand)

● No environment is set up here and FastAPI isn't installed, so I can't run the
  pytest regression test; since the changes are doc-only, I'm verifying the
  added facts by hand, starting with the run timing, the source of the scores,
  and the README setup steps. · summary

  Read 1 file, ran 1 shell command (ctrl+o to expand)

● I have what I need to check the remaining facts. One more: the report says the
  model digest is "the same in both runs", but there are three runs.

  Ran 1 shell command (ctrl+o to expand)

● The digest matches across all three runs, so the earlier "both runs" note is
  outdated. Each run took roughly 5–6 minutes, and I'm reading how the
  agent-benchmark measures are computed before writing their definitions.
  · summary

  Ran 1 shell command (ctrl+o to expand)

● I've checked everything I need. Now I'll make the doc edits, all in
  evaluation/EVALUATION_REPORT.md.

● Update(evaluation\EVALUATION_REPORT.md)
  ⎿  Added 3 lines, removed 1 line
      28  The headline conclusions:
      29 
      30  - The system never claims a student is eligible when they are n
          ot, and it never
      31 -  rejects a student who should be kept.                        
      31 +  rejects a student who should be kept. The first half holds tr
         +ivially: the                                                   
      32 +  system made no `eligible` predictions, and no test case is la
         +belled                                                         
      33 +  `eligible`, so that class is untested.                       
      34  - Its eligibility errors are all over-cautious: it reports "nee
          ds verification"
      35    where the labels say "ineligible".
      36  - Extraction is just under target.

● Update(evaluation\EVALUATION_REPORT.md)
  ⎿  Added 1 line, removed 1 line
      45    ([evaluation data](data/README.md)).
      46  - The 22-record curated catalogue, with a fixed assessment date
           of **2026-11-12**.
      47  - Local `qwen3:4b-instruct` through Ollama at temperature 0. Mo
          del digest
      48 -  `0edcdef34593…`, the same in both runs.                      
      48 +  `0edcdef34593…`, the same in all three runs.                 
      49 
      50  Three methods are scored:
      51 

● Update(evaluation\EVALUATION_REPORT.md)
  ⎿  Added 2 lines, removed 18 lines
       94  official pages, fetched on 2026-12-03 and quoted in each ratio
           nale. The full
       95  protocol is in [ai_judge/README.md](ai_judge/README.md).
       96 
       97 -### One command                                               
       97 +The commands that produce every number below are in           
       98 +[How to reproduce](#how-to-reproduce).                        
       99 
       99 -A real-model run produces every metric:                       
      100 -                                                              
      101 -```powershell                                                 
      102 -.\.venv\Scripts\python.exe -m backend.evaluation.run --real-mo
          -del --output "$env:TEMP\scholarship-evaluation.json"          
      103 -```                                                           
      104 -                                                              
      105 -A saved run can be re-scored and compared:                    
      106 -                                                              
      107 -```powershell                                                 
      108 -.\.venv\Scripts\python.exe -m backend.evaluation.score --run e
          -valuation/results/final_2026-12-06.json --before evaluation/re
          -sults/final_2026-11-13.json --output "$env:TEMP\scholarship-sc
          -ores.json"                                                    
      109 -```                                                           
      110 -                                                              
      111 -The recorded output is [scores_2026-12-06.json](results/scores
          -_2026-12-06.json).                                            
      112 -The earlier run's output is [scores_2026-12-03.json](results/s
          -cores_2026-12-03.json).                                       
      113 -A regression test checks that both reproduce exactly from the 
          -frozen runs and                                               
      114 -label files.                                                  
      115 -                                                              
      100  ## Results
      101 
      102  ### Eligibility accuracy, with per-class results

● Update(evaluation\EVALUATION_REPORT.md)
  ⎿  Added 5 lines
      117  | eligible | 0 | 0 | 0 | n/a | n/a | n/a |
      118  | **Overall** | **58** | | **49** | | | **Accuracy 0.845, bala
           nced 0.888** |
      119 
      120 +**Accuracy** is correct predictions ÷ labelled cases (49/58). 
          +A case with no                                                
      121 +prediction for the target would count as wrong; there were non
          +e. **Balanced                                                 
      122 +accuracy** is the mean recall of the classes that have labels:
      123 +(0.775 + 1.000) / 2. It stops the larger `ineligible` class fr
          +om dominating.                                                
      124 +                                                              
      125  By label source, accuracy is 30/30 (100%) on the Phase 6B AI g
           old and **19/28
      126  (67.9%)** on the AI-judge labels.
      127 

● Update(evaluation\EVALUATION_REPORT.md)
  ⎿  Added 6 lines
      146  - 34 true positives, 10 false positives, 3 false negatives
      147  - **precision 77.27%, recall 91.89%, F1 83.95%**, below the 85
           % target
      148 
      149 +Counts are summed over all 12 excerpts (micro-averaged). A pai
          +r counts as                                                   
      150 +correct only if both the slot and the value match exactly. A w
          +rong value counts                                             
      151 +as one false positive and one false negative, and any extra sl
          +ot counts as a                                                
      152 +false positive. Precision = TP / (TP + FP), recall = TP / (TP 
          ++ FN), and F1 is                                              
      153 +their harmonic mean.                                          
      154 +                                                              
      155  The run output matched Nov 13 exactly, as expected at temperat
           ure 0 with the same
      156  model digest.
      157 

● Update(evaluation\EVALUATION_REPORT.md)
  ⎿  Added 5 lines
      157 
      158  ### Precision@3
      159 
      160 +For each profile, Precision@3 is the number of relevant distin
          +ct programmes in                                              
      161 +the top three results, divided by three. The denominator is al
          +ways three, so a                                              
      162 +shorter list is penalised. The method's score is the mean over
          + the profiles                                                 
      163 +scored.                                                       
      164 +                                                              
      165  Relevance is judged on study field, funding preference, nation
           ality, goal, and a
      166  call that is not closed on the assessment date (see the
      167  [protocol](ai_judge/README.md#protocol)). Eligibility and star
           t year are excluded.

● Update(evaluation\EVALUATION_REPORT.md)
  ⎿  Added 4 lines
      193 
      194  The claim scope is the programme names and the `fully_funded`
           labels that each
      195  method emits. All of them have an official HTTPS link, so **co
           verage is 100%**.
      196 +Coverage only checks that each claim carries a well-formed HTT
          +PS URL. Whether                                               
      197 +the page actually supports the claim is measured by support. S
          +upport is                                                     
      198 +supported ÷ (supported + unsupported); not-determinable claims
          + are left out of                                              
      199 +the denominator and reported separately.                      
      200 
      201  Across the 22 unique claim/source pairs:
      202 

● Update(evaluation\EVALUATION_REPORT.md)
  ⎿  Added 15 lines
      211 
      212  ### Agent benchmarks: main run vs earlier runs
      213 
      214 +These operational measures have no proposal target and need no
          + labels:                                                      
      215 +                                                              
      216 +- **Candidate coverage:** requests where the model returned at
          + least one                                                    
      217 +  programme. The one miss in every run is P20 (2025 start), wh
          +ich received no                                               
      218 +  candidates.                                                 
      219 +- **Budget stop:** the model hit a hard limit (4 model steps, 
          +8 tool calls or 90                                            
      220 +  seconds) before it finished.                                
      221 +- **Schema-invalid model round:** a model reply whose final se
          +lection failed                                                
      222 +  validation and had to be retried.                           
      223 +- **Retention:** how many of the deterministic baseline's top-
          +three and viable                                              
      224 +  candidates the agent's discovery step kept.                 
      225 +- **Needing deterministic assistance:** responses where the pr
          +oduct showed                                                  
      226 +  deterministic candidates that the model had not selected.   
      227 +- **P95 latency:** the nearest-rank 95th percentile of request
          + time.                                                        
      228 +                                                              
      229  General recommendation requests (n=20):
      230 
      231  | Measure | Nov 13 | Dec 3 | Dec 6 (main) |

● Update(evaluation\EVALUATION_REPORT.md)
  ⎿  Added 49 lines
      262  testing on 2026-12-06 found that "Is MEXT available for me?" w
           as not treated as
      263  a named request, which PR #16 fixed; see DECISIONS.md, W-P5.
      264 
      265 +## How to reproduce                                           
      266 +                                                              
      267 +Run every command from the repository root.                   
      268 +                                                              
      269 +**1. Set up.** Install the backend as described in the        
      270 +[README](../README.md). A fresh run (step 3) also needs Ollama
          + on                                                           
      271 +`127.0.0.1:11434` with the model pulled: `ollama pull qwen3:4b
          +-instruct`.                                                   
      272 +Re-scoring (step 2) needs no model.                           
      273 +                                                              
      274 +**2. Re-score the recorded runs (exact).** This rebuilds every
          + metric in this                                               
      275 +report from the frozen run files and the label files:         
      276 +                                                              
      277 +```powershell                                                 
      278 +.\.venv\Scripts\python.exe -m backend.evaluation.score --run e
          +valuation/results/final_2026-12-06.json --before evaluation/re
          +sults/final_2026-11-13.json --output "$env:TEMP\scholarship-sc
          +ores.json"                                                    
      279 +```                                                           
      280 +                                                              
      281 +The output should match [scores_2026-12-06.json](results/score
          +s_2026-12-06.json).                                           
      282 +Use `--run evaluation/results/final_2026-12-03.json` to get th
          +e Dec 3 column,                                               
      283 +recorded in [scores_2026-12-03.json](results/scores_2026-12-03
          +.json). The scorer                                            
      284 +refuses to run if the catalogue or `evaluation/data/` differ f
          +rom the files the                                             
      285 +run used. A regression test checks that both recorded score fi
          +les reproduce:                                                
      286 +                                                              
      287 +```powershell                                                 
      288 +.\.venv\Scripts\python.exe -m pytest backend/tests/test_evalua
          +tion_scoring.py -W error                                      
      289 +```                                                           
      290 +                                                              
      291 +The `run.path` field in `scores_2026-12-06.json` names a tempo
          +rary folder: the                                              
      292 +run was scored there before the file was copied into `results/
          +`. The regression                                             
      293 +test re-scores the copy in `results/` and compares the metrics
          +, comparison and                                              
      294 +hashes with the recorded file.                                
      295 +                                                              
      296 +**3. Make a fresh run (not exact).** This calls the local mode
          +l for 20                                                      
      297 +recommendation requests, 60 named audits and 12 extraction exc
          +erpts, then scores                                            
      298 +the result. Each recorded run took about 5–6 minutes.         
      299 +                                                              
      300 +```powershell                                                 
      301 +.\.venv\Scripts\python.exe -m backend.evaluation.run --real-mo
          +del --output "$env:TEMP\scholarship-evaluation.json"          
      302 +```                                                           
      303 +                                                              
      304 +- Add `--resume` with the same output path to continue an inte
          +rrupted run.                                                  
      305 +- Without `--real-model`, only the deterministic baseline runs
          +, and the agent                                               
      306 +  metrics are marked `NOT_RUN`.                               
      307 +- Expect the agent numbers to differ slightly from this report
          +. Each recorded                                               
      308 +  run is a single trial, and the Dec 3 and Dec 6 runs differed
          + with the same                                                
      309 +  model digest (see [Runs](#runs)). Extraction output has been
          + identical in                                                 
      310 +  every run so far.                                           
      311 +- Do not overwrite the files in `evaluation/results/`. Save a 
          +new run under a                                               
      312 +  new dated file name.                                        
      313 +                                                              
      314  ## Limitations
      315 
      316  - **No human validation.** Every label is AI-produced. Accurac
           y against AI labels
● Before I finalise the wording on retries, I'll check what the agent does after
  a schema-invalid reply.

  Searched for 1 pattern, ran 2 shell commands (ctrl+o to expand)

● A schema-invalid round is a final-answer reply that fails to parse into the
  required JSON format. My draft said it "had to be retried", which I haven't
  verified, so I'll drop that.

● Update(evaluation\EVALUATION_REPORT.md)
  ⎿  Added 2 lines, removed 2 lines
      218    candidates.
      219  - **Budget stop:** the model hit a hard limit (4 model steps,
           8 tool calls or 90
      220    seconds) before it finished.
      221 -- **Schema-invalid model round:** a model reply whose final se
          -lection failed                                                
      222 -  validation and had to be retried.                           
      221 +- **Schema-invalid model round:** a model reply, meant as the 
          +final answer, that                                            
      222 +  did not match the required JSON format.                     
      223  - **Retention:** how many of the deterministic baseline's top-
           three and viable
      224    candidates the agent's discovery step kept.
      225  - **Needing deterministic assistance:** responses where the pr
           oduct showed

  Ran 1 shell command (ctrl+o to expand)

● All links and anchors resolve. Two claims I added still need checking: that
  extraction output was identical in every run, and that P20 is the only
  coverage miss in every run.

  Ran 1 shell command (ctrl+o to expand)

● Both claims hold. One last wording fix: I can't prove why the path is a
  temporary folder, so I'll state only what I verified.

● Update(evaluation\EVALUATION_REPORT.md)
  ⎿  Added 5 lines, removed 4 lines
      288  .\.venv\Scripts\python.exe -m pytest backend/tests/test_evalua
           tion_scoring.py -W error
      289  ```
      290 
      291 -The `run.path` field in `scores_2026-12-06.json` names a tempo
          -rary folder: the                                              
      292 -run was scored there before the file was copied into `results/
          -`. The regression                                             
      293 -test re-scores the copy in `results/` and compares the metrics
          -, comparison and                                              
      294 -hashes with the recorded file.                                
      291 +The `run.path` field in `scores_2026-12-06.json` names the tem
          +porary folder the                                             
      292 +run was first scored from, not `results/final_2026-12-06.json`
          +. The two have the                                            
      293 +same start time and base commit. The regression test re-scores
          + the copy in                                                  
      294 +`results/` and compares its metrics, comparison and hashes wit
          +h the recorded                                                
      295 +file.                                                         
      296 
      297  **3. Make a fresh run (not exact).** This calls the local mode
           l for 20
      298  recommendation requests, 60 named audits and 12 extraction exc
           erpts, then scores

● Final diff:

  Ran 1 shell command (ctrl+o to expand)

● I've edited only evaluation/EVALUATION_REPORT.md and changed no code. Nothing
  is committed yet: you asked to see the diff first, so it's below.

  1. How the AI feature is evaluated

  What is tested. 20 made-up student profiles are run against the 22
  scholarships in the catalogue, with the date fixed at 2026-11-12 so results
  don't change over time. Three methods are scored:
  - Deterministic baseline: the rule engine and ranking, with no AI.
  - Raw Qwen: only what the local model chose through its own tool calls.
  - Qwen with assistance: the model's choices plus the rule-based candidates the
    app always shows next to them.

  Where the "right answers" come from. Every label was written by an AI; no
  person checked any of them. There are two sources:
  - The Phase 6B "gold" labels, written by an AI research assistant.
  - The claude-opus-5.5 (AI judge) labels in evaluation/ai_judge/, for
    everything without a gold label. Items the judge couldn't decide are marked
    not_determinable and left out of the counts.

  That is the decision recorded in D6: the planned human review (568
  assignments) was never done, so it was replaced.

  Metric: Eligibility accuracy
  In simple words: Does the system give the right verdict (eligible /
    ineligible / needs verification)?
  How it's computed: Correct ÷ labelled cases. Balanced accuracy is the
    average recall per class.
  Result vs target: 49/58 = 84.5% vs 90%. Not met.
  ────────────────────────────────────────
  Metric: Extraction F1
  In simple words: Can the model pull facts (IELTS minimum, deadline…) out of
    official text?
  How it's computed: Exact matches of (field, value) over 12 excerpts. A wrong
    value counts as both a false positive and a false negative.
  Result vs target: 83.95% vs 85%. Not met.
  ────────────────────────────────────────
  Metric: Precision@3
  In simple words: Of the top 3 programmes shown, how many fit the student?
  How it's computed: Relevant results in the top 3 ÷ 3, averaged over
    profiles.
  Result vs target: Approved definition 1.00 / 0.86 / 1.00 (biased). All 20
    profiles: 0.73 / 0.65 / 0.73. Not met.
  ────────────────────────────────────────
  Metric: Citation coverage
  In simple words: Does every claim have a source link?
  How it's computed: Share of claims with a valid HTTPS URL.
  Result vs target: 100%. Met.
  ────────────────────────────────────────
  Metric: Citation support
  In simple words: Does the linked page actually back the claim?
  How it's computed: Supported ÷ (supported + unsupported).
  Result vs target: 113/114 supported, 1 undecided (the EMINENT funding
    claim), 0 wrong.

  Agent benchmarks. These measure how the model behaves, not whether its answers
  are right:
  - Coverage: did the model return anything?
  - Budget stops: did it hit the limit of 4 steps, 8 tool calls or 90 seconds?
  - Schema errors: was its final answer in the wrong JSON format?
  - Latency: how long requests took.
  - Retention: did the agent keep the rule-based candidates?

  The key numbers:
  - The model alone included the requested programme in only 51 of 60 named
    checks.
  - With the assistance shown alongside, it was there in 60 of 60.

  What the eligibility result really means. All 9 errors are the system saying
  "needs verification" where the judge said "ineligible":
  - 7 are about start years.
  - 2 are about prior qualifications.

  So the system is over-cautious, never wrong in the dangerous direction. Under
  the system's own convention, accuracy would be 100%.

  Main limitations (the report's list plus D6):
  - No human validation. The scores measure agreement with another AI, not
    correctness.
  - One judge, no second annotator. Its errors may line up with the Phase 6B
    annotator's, and both read the same catalogue text the system reads.
  - Labelling conventions decide the results. Eligibility moves between 84.5%
    and 100%, and Precision@3 between 0.73 and 1.00, depending only on how cases
    are labelled or chosen.
  - No eligible cases at all. That class is completely untested.
  - Small samples. 20 profiles, 3 programme families, 12 excerpts, and one trial
    per run.
  - Narrow checks. Citations check only programme names and funding labels.
    Relevance was judged only on programmes some method returned.
  - The run comparisons are mixed. Each run also used a different Ollama
    version, so changes can't be blamed on the code alone.

  2. What I changed in the report, and why

  I checked every number in the report against scores_2026-12-03.json and
  scores_2026-12-06.json, and they all match. These are the fixes:

  1. "The same in both runs" → "all three runs". This was left over from an
     earlier version. I checked that the model digest is identical in the Nov
     13, Dec 3 and Dec 6 runs.
  2. The "never claims eligible" headline is too generous. It's true only
     because the system never predicted eligible and no case is labelled
     eligible. I added that, so an examiner can't catch it out.
  3. Formulas were missing. I added one-line definitions of accuracy, balanced
     accuracy, how extraction F1 is counted, Precision@3, and coverage vs
     support. These are the first things you'll be asked in a defense.
  4. Agent benchmark terms weren't explained. I added a short glossary
     (coverage, budget stop, schema-invalid round, retention, assistance, P95).
     It also says that the one coverage miss in every run is P20, which I
     checked in all three runs.
  5. A new "How to reproduce" section replaces "One command". It covers:
     - setup, including Ollama;
     - exact re-scoring, which needs no model;
     - the regression test command;
     - a fresh run, which takes about 5–6 minutes and won't match exactly
       because the model varies between runs;
     - --resume and baseline-only mode;
     - not overwriting the frozen results.
  6. An odd path in the recorded results. The run.path field in
     scores_2026-12-06.json points to a temporary folder, not results/. I
     checked that the run there has the same start time and commit as the file
     in results/. I explained this in the report rather than editing the file,
     because the rules say recorded results must not be changed.

  What I didn't do:
  - I couldn't run the tests. This checkout has no .venv, so the regression test
    was not run. The edit touches only Markdown. I checked every link and
    anchor in the report, and every new fact against the result files.
  - I left one inconsistency in DECISIONS.md. D6 says 84.5% is "under the
    judge's start-year convention". The nine errors also include two
    prior-qualification cases, so the wording should mention both conventions. I
    didn't touch it because you asked only about the report; it's a one-line
    fix if you want it.
  - That temporary path includes a local Windows user-profile path. It's
    harmless, but worth knowing about.

  The diff (91 lines added, 20 removed)

  @@ Summary
   - The system never claims a student is eligible when they are not, and it
  never
  -  rejects a student who should be kept.
  +  rejects a student who should be kept. The first half holds trivially: the
  +  system made no `eligible` predictions, and no test case is labelled
  +  `eligible`, so that class is untested.
  @@ Method
  -  `0edcdef34593…`, the same in both runs.
  +  `0edcdef34593…`, the same in all three runs.
  @@
  -### One command
  -(two commands + recorded-output note)
  +The commands that produce every number below are in
  +[How to reproduce](#how-to-reproduce).
  @@ Eligibility
  +**Accuracy** is correct predictions ÷ labelled cases (49/58). A case with no
  +prediction for the target would count as wrong; there were none. **Balanced
  +accuracy** is the mean recall of the classes that have labels:
  +(0.775 + 1.000) / 2. It stops the larger `ineligible` class from dominating.
  @@ Extraction
  +Counts are summed over all 12 excerpts (micro-averaged). A pair counts as
  +correct only if both the slot and the value match exactly. A wrong value
  counts
  +as one false positive and one false negative, and any extra slot counts as a
  +false positive. Precision = TP / (TP + FP), recall = TP / (TP + FN), and F1
  is
  +their harmonic mean.
  @@ Precision@3
  +For each profile, Precision@3 is the number of relevant distinct programmes
  in
  +the top three results, divided by three. The denominator is always three, so
  a
  +shorter list is penalised. The method's score is the mean over the profiles
  +scored.
  @@ Citations
  +Coverage only checks that each claim carries a well-formed HTTPS URL. Whether
  +the page actually supports the claim is measured by support. Support is
  +supported ÷ (supported + unsupported); not-determinable claims are left out
  of
  +the denominator and reported separately.
  @@ Agent benchmarks
  +These operational measures have no proposal target and need no labels:
  +- **Candidate coverage:** ... The one miss in every run is P20 (2025 start)
  ...
  +- **Budget stop:** the model hit a hard limit (4 model steps, 8 tool calls or
  90 seconds) ...
  +- **Schema-invalid model round:** a model reply, meant as the final answer,
  that
  +  did not match the required JSON format.
  +- **Retention:** ...  - **Needing deterministic assistance:** ...  - **P95
  latency:** nearest-rank ...
  @@ new section before Limitations
  +## How to reproduce
  +**1. Set up.** README install; Ollama on 127.0.0.1:11434 + `ollama pull
  qwen3:4b-instruct`.
  +**2. Re-score the recorded runs (exact).** score command; should match
  scores_2026-12-06.json;
  +   --run final_2026-12-03.json for the Dec 3 column; scorer refuses changed
  data;
  +   pytest backend/tests/test_evaluation_scoring.py -W error;
  +   note on the `run.path` temporary folder.
  +**3. Make a fresh run (not exact).** run --real-model command; ~5–6 minutes;
  +   --resume; no --real-model → NOT_RUN; numbers will vary; don't overwrite
  results/.

  Run git diff evaluation/EVALUATION_REPORT.md to see every line; the block
  above shortens the longer additions.

  Here is the commit message I'd use:

  Explain the evaluation metrics and add a reproduction guide

  Define accuracy, balanced accuracy, extraction F1, Precision@3 and
  citation coverage/support, and explain the agent benchmark terms. Note that
  the "never falsely eligible" result holds because no eligible case exists.
  Replace "One command" with a "How to reproduce" section, explain the
  temporary run.path in scores_2026-12-06.json, and fix "both runs" to
  "all three runs". Docs only; no code or recorded results changed.

  Co-Authored-By: Claude Opus 5.5 <<email>>

  Should I commit this to darkhan/v1-contribution? It stays local; nothing is
  pushed unless you ask.

❯ Yes, commit the report changes to darkhan/v1-contribution with that message.
  Then also fix the D6 wording in DECISIONS.md: say that 84.5% depends on the
  judge's conventions for both start years (7 cases) and prior qualifications
  (2 cases). Commit that separately.
  Don't touch the recorded results files.
  After that, tell me in 5 bullet points what I should be ready to answer about
  evaluation at the defense.

  Ran 1 shell command (ctrl+o to expand)

● The report is committed as 1812133. Now the D6 wording:

● Update(DECISIONS.md)
  ⎿  Added 3 lines, removed 1 line
      184    may correlate with the Phase 6B annotator and with the catal
           ogue text the
      185    system reads.
      186  - Results depend on labelling conventions. Eligibility accurac
           y is 84.5% under
      187 -  the judge's start-year convention and would be 100% under th
          -e system's.                                                   
      187 +  the judge's conventions for start years (7 cases) and prior 
          +qualifications                                                
      188 +  (2 cases). It would be 100% if those nine cases followed the
          + system's                                                     
      189 +  convention and were labelled `needs_verification`.          
      190 
      191  ## D7. Switching from Codex to Claude Code
      192 

  Ran 1 shell command (ctrl+o to expand)

● I made two separate commits on darkhan/v1-contribution. They are local only;
  nothing was pushed.

  - 1812133 "Explain the evaluation metrics and add a reproduction guide": the
    report changes, with the message you approved.
  - 8304bc0 "Name both labelling conventions behind the 84.5% in D6": the D6
    bullet in DECISIONS.md now reads:
  ▎ Eligibility accuracy is 84.5% under the judge's conventions for start years
  (7 cases) and prior qualifications (2 cases). It would be 100% if those nine
  cases followed the system's convention and were labelled needs_verification.

  Neither commit touches evaluation/results/, and the working tree is clean. I
  didn't run the test suite because this checkout has no .venv. Both commits
  change only Markdown files.

  Five things to be ready to answer at the defense

  1. "Who made the labels, and why should we trust them?" No person did; every
     label came from an AI. The Phase 6B "gold" labels were written by an AI
     research assistant, and the rest by claude-opus-5.5 (AI judge). The planned
     human review (568 assignments) was never started, so D6 replaced it. Say
     plainly that the scores measure agreement with another AI's reading of
     official sources, not proven correctness, and that a human check of a
     sample is the first piece of future work.
  2. "Why is eligibility accuracy below 90%, and does it matter?" All 9 errors
     are the system saying "needs verification" where the judge said
     "ineligible". Seven are about start years and two are about prior
     qualifications, because the engine applies only reviewed rules. There are
     no false eligible verdicts and no wrong ineligible verdicts, so every error
     is on the cautious side. Under the system's convention the score would be
     100%. Be ready to admit that the eligible class is untested: no case has
     that label, and the system never predicted it.
  3. "Your Precision@3 says 1.00. Isn't that suspicious?" Yes, and the team
     found that itself (W-C6). The approved definition scores a profile only
     when three relevant programmes exist in the judged pool. That makes the
     baseline 3/3 by construction. The honest headline is the all-profiles
     score: 0.73 for the baseline and assisted, 0.65 for raw Qwen, both below
     the 0.80 target. Know why profiles are excluded: P13 and P14 had no
     relevant results, and P20 asked for a 2025 start.
  4. "How well does the AI itself do, compared with the rules?" Eligibility
     verdicts are identical for all three methods, because the model calls the
     same rule engine (D1). The model adds little on its own:
     - It kept the named programme in its final answer in only 51 of 60 named
       checks.
     - It hit the step budget 8 times and produced 58 replies in the wrong JSON
       format.
     - The deterministic assistance shown next to its answer brings that to 60
       of 60. This is the safety-net design in D3.

     Extraction F1 is 83.95%, just under 85%, with high recall (91.9%) and
     weaker precision (77.3%).
  5. "Can the results be reproduced, and how reliable are they?" Re-scoring the
     frozen runs is exact, and a regression test checks it. A fresh run takes
     about 5–6 minutes but won't match exactly, because each run is a single
     trial. Dec 3 and Dec 6 differed slightly with the same model, while
     extraction output was identical every time. Know the limits:
     - There is one judge and no measure of agreement between annotators.
     - The samples are small (20 synthetic profiles, 3 programme families, 12
       excerpts).
     - Citation checks cover only programme names and funding labels.
     - Each run used a different Ollama version, so the comparisons between runs
       can't be attributed to code changes alone.
~~~~
