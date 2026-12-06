# Scholarship Hunter AI

A Narxoz University final project by Talaspay Bulan, Sayat Nuradil and Tursbekov
Darkhan. It helps students from Kazakhstan find fully funded master's
scholarships abroad and check whether they are eligible. Everything runs on your
own computer.

Project documents:

- [PLAN.md](PLAN.md) and [PROPOSAL.md](PROPOSAL.md): the plan, written before the code
- [DECISIONS.md](DECISIONS.md): the main design decisions and where the agents got things wrong
- [REFLECTION.md](REFLECTION.md): the team's reflection
- [CLAUDE.md](CLAUDE.md): instructions for coding agents
- [agent-logs/](agent-logs/): excerpts from key agent sessions

## What it does

- **Discover scholarships.** Search and filter a catalogue of **22 real,
  source-backed master's scholarships**: 16 full awards and 6 partial awards
  from Erasmus Mundus, DAAD, Stipendium Hungaricum, MEXT, KAIST and GIST. Every
  record links to its official source and shows when it was last checked.
- **Check eligibility.** Enter a student profile: degree, field, GPA, IELTS,
  nationality, start year and funding needs. A deterministic rule engine labels
  each scholarship `eligible`, `ineligible` or `needs_verification` and explains
  every requirement. Missing evidence is never treated as a pass.
- **Get AI recommendations.** An optional local agent uses Qwen through Ollama
  and four tools: search, fetch official page, check eligibility and rank. It
  picks and explains a shortlist. Its eligibility verdicts always come from the
  rule engine. If the model is unavailable, the rest of the app still works.
- **Review new scholarships.** A collection pipeline stages new scholarships
  from official pages as drafts. A local review dashboard lets a person accept
  fields and approve and publish drafts. See the
  [human review workflow](docs/HUMAN_REVIEW_WORKFLOW.md).

The catalogue is not a list of guaranteed or currently open opportunities, and
every result still needs the applicant to verify it. The app needs no database
server, paid API, cloud account or real student data. Data stays in a local
SQLite file, and the servers listen only on `127.0.0.1`. The AI feature is
evaluated in [evaluation/EVALUATION_REPORT.md](evaluation/EVALUATION_REPORT.md).
**Every label used in that evaluation is AI-produced; none were made or checked
by people.**

## Local setup (Windows PowerShell)

These instructions are written for Windows 10 or 11 using Windows PowerShell.

### Prerequisites

Install the following tools:

- [Git](https://git-scm.com/download/win)
- [Python 3.14](https://www.python.org/downloads/windows/)
- [Node.js 24](https://nodejs.org/en/download) with npm 11
- [Ollama](https://ollama.com/download/windows)

Reopen PowerShell and verify the installation:

```powershell
git --version
py -3.14 --version
node --version
npm.cmd --version
ollama --version
```

Download the local AI model:

```powershell
ollama pull qwen3:4b-instruct
```

### Clone the repository

```powershell
git clone https://github.com/bulantalaspai/scholarship-hunter-ai.git
cd scholarship-hunter-ai
```

For a first-time installation, complete the dependency setup below before using the one-click launcher.


### One-click start and stop

On Windows 10 or 11, double-click **Start Scholarship Hunter AI.bat** in the
repository root. The launcher checks the project's Python 3.14 environment,
Node.js 24, npm, installed dependencies and local Ollama model. It reuses an
available Ollama service or starts `ollama serve` on loopback. It verifies the
curated SQLite catalogue, then opens **http://localhost:5173** in your default
browser after FastAPI, the Vite page and the Vite API proxy respond.

Double-click **Stop Scholarship Hunter AI.bat** when you finish. It stops the
services owned by this checkout's launcher. An Ollama instance that was already
running stays available. Opening Start again reuses a healthy launcher session.

The launcher uses the default SQLite file or the `SCHOLARSHIP_DATABASE_PATH`
inherited by the Start process. On a fresh or partial database it imports only
missing curated identities using the existing initializer and importer. Existing
rows, including local edits and additional records, are preserved. The backend
uses Uvicorn without auto-reload and the frontend uses the configured Vite dev
server. Both bind to `127.0.0.1`.

| Startup issue | What to check |
| --- | --- |
| Missing Python environment or packages | Use the setup commands below and retry. |
| Missing Node.js, npm or frontend packages | Use Node.js 24 and run `npm.cmd --prefix frontend ci` from the repository root. |
| Ollama unavailable or model missing | Install or start Ollama locally, then run `ollama pull qwen3:4b-instruct` once if the model is missing. |
| Port 8000, 5173 or 11434 unavailable | Close the conflicting manual server or other application. The launcher reports the port and leaves unrelated processes alone. |
| Startup fails or a service exits | Open the latest timestamped folder under `.local-run/` and read `launcher.log`, `backend.log`, `frontend.log` or `ollama.log`. The Ollama log is present when the launcher starts that service. |

Logs remain local and are ignored by Git. For terminal-based verification without
opening a browser, run `& '.\Start Scholarship Hunter AI.bat' --no-browser`.

### Dependency setup and manual startup

The project was tested with Python **3.14.2**, Node.js **24.19.0** and npm
**11.17.0**. Commands use `npm.cmd` to avoid PowerShell's `npm.ps1` execution
policy restriction, so you don't need to change the execution policy or
activate the virtual environment.

From the repository root, create the root virtual environment once:

```powershell
py -3.14 -m venv .venv
```

If `.venv` already exists with Python 3.14, reuse it. Then install dependencies:

```powershell
.\.venv\Scripts\python.exe -m pip install -r backend/requirements-dev.txt
npm.cmd --prefix frontend ci
```

Start the backend in one terminal from the repository root:

```powershell
.\.venv\Scripts\python.exe -m uvicorn backend.app.main:app --reload --host 127.0.0.1 --port 8000
```

The manual Uvicorn command creates missing catalogue tables. Use the import
instructions below to populate the catalogue when starting it manually.

Start the frontend in a second terminal from the repository root:

```powershell
npm.cmd --prefix frontend run dev
```

Open **http://127.0.0.1:5173**. The page checks the API automatically and supports
retrying after a failure. Checks time out after five seconds. Ports 5173 and
8000 must be available; the frontend does not silently choose another port.

Import the curated records using the database instructions below before browsing.
A fresh, unseeded database correctly shows an empty catalogue; the UI never
substitutes demonstration records.

## Using the frontend

- **Home** (`#/`): enter a study field to begin searching, open your profile,
  or retry the existing API connection check.
- **Explorer** (`#/explore`): browse cards and apply country, study-field, and
  funding filters together. Filters and pagination live in the hash URL, so
  browser Back/Forward and shared search links work. Country is an exact name;
  field is a literal substring search. There is no unsupported name/keyword API.
- **Scholarship details** (`#/scholarships/{id}`): read funding descriptions,
  deadlines, requirements and caveats, with official links and verification dates.
  Missing data is visibly unconfirmed; a source date does not prove a call is open.
- **My profile** (`#/profile`): enter only academic information, scores and funding
  preferences. A detail-page eligibility action preserves the selected scholarship.
  GPA and scale must be supplied together; optional blank scores stay null.
  Degree completion can explicitly remain unspecified. Validation errors are
  linked to controls and move focus to the first field needing correction.
- **Eligibility results** (`#/results/{id}`): view the backend verdict, separate
  admission/funding/application checks, missing information, explanations,
  suggestions and supporting sources. Unverified conditions are never converted
  into positive results. A check never guarantees admission or an award.
- **My matches** (`#/matches`): compare the submitted profile against the catalogue.
  Eligible, Needs verification and Ineligible records remain separate, with
  global counts, backend ranking explanations and pagination. When none are
  verified eligible, the interface says so explicitly.
- **AI recommendations** (`#/agent`): explicitly submit your in-memory profile
  and a short goal to the local model. Read deterministic assessments, missing
  evidence, sources and the actual tool-attempt trace. Nothing calls the model
  automatically; ordinary matches remain available when Ollama is offline.

Profiles exist only in React memory, with no cookies, local/session storage,
accounts or external authentication. Submitting requests sends the profile only
to the local FastAPI application using its existing POST endpoints; nothing is
saved in the application database. Use **Clear profile** on the profile page to
remove it, or refresh/close the tab. Direct result links after a refresh ask for
a new profile. Never put student scores or nationality into shared URLs.

The interface includes keyboard navigation, a skip link, visible focus, labeled
controls, status announcements, reduced-motion support, and layouts for mobile
through desktop. Loading, empty, invalid-link, not-found and retryable failure
states are explicit. Official links open a new tab safely. Requests are cancelled
when obsolete; health checks time out after 5 seconds and catalogue/eligibility
requests after 15 seconds. Unexpected response shapes, inconsistent eligibility
summaries and unsafe source URLs produce errors rather than guessed results.

No frontend dependencies were added. The app uses React, native hash navigation,
the browser Fetch API, and the existing Vite `/api` proxy. TypeScript contracts
mirror the actual backend schemas; the backend remains the decision authority.

- Health endpoint: **http://127.0.0.1:8000/api/health**
- Interactive API documentation: **http://127.0.0.1:8000/docs**
- OpenAPI schema: **http://127.0.0.1:8000/openapi.json**

Vite forwards `/api` requests to `http://127.0.0.1:8000`, keeping browser requests
on the same origin without permissive CORS settings. The frontend production
build is generated in `frontend/dist`; a deployed frontend will need an
equivalent `/api` reverse proxy. Production deployment is outside this phase.

## Database initialization and import

By default, the database is **`backend/data/scholarships.sqlite3`**, resolved
relative to the backend package rather than the terminal's working directory.
Database files and journals are ignored by Git. Initialize and populate it from
the repository root:

```powershell
.\.venv\Scripts\python.exe -m backend.app.import_catalogue init
.\.venv\Scripts\python.exe -m backend.app.import_catalogue import backend/data/curated_scholarships.json
```

Both commands are safe to repeat. Initialization creates missing tables without
dropping records; it is not a schema migration system. The importer validates
the whole file before writing and commits all records in a single transaction.
It prints JSON counts for `created`, `updated`, `unchanged`, and `skipped_older`.

Record identity is the normalized scholarship name, provider, and application
cycle, backed by a unique database constraint. Case and whitespace variations do
not create duplicate records; different cycles remain separate. Exact duplicates
within a file collapse, while conflicting duplicates reject the entire import.
Same-date or newer complete snapshots can update existing records without
changing their IDs; older verification dates cannot overwrite newer records.
An import is a complete record snapshot, not a patch: `null` replaces a prior
value with unknown information. No records are deleted by import. Renamed
programmes or corrected cycle identities need manual reconciliation.

To use another **local file**, configure the API and importer with the same path:

```powershell
$env:SCHOLARSHIP_DATABASE_PATH = 'C:\local-data\scholarships.sqlite3'
```

Alternatively, override the import command's path explicitly (before the subcommand):

```powershell
.\.venv\Scripts\python.exe -m backend.app.import_catalogue --database-path backend/data/other.sqlite3 init
```

Relative custom paths resolve from the current working directory. URLs and UNC
network shares are rejected. Do not configure a remote filesystem or cloud sync
location for the database.

### Curated JSON format and unknown values

Use [the curated JSON file](backend/data/curated_scholarships.json) as the import
template and [source notes](backend/data/SOURCES.md) for its official evidence.
The document has `schema_version: 1`, `data_kind: "curated"`, and a `scholarships`
array. Each record requires a nonblank name/provider, an official HTTPS source
URL, and a non-future ISO verification date. Unknown keys and invalid values are
rejected. Do not change verification dates without checking the sources again.
The importer reads local JSON only; it does not scrape or contact any API.

- `destination_country` is a nullable **list of country names** to preserve
  joint programmes' international mobility. A single string is also accepted
  on import and normalized to a list.
- `eligible_study_fields` and `eligible_nationalities` are nullable, nonempty
  lists of documented values. `null` means unknown; an empty list is rejected.
  `Worldwide` is a descriptive source scope, not a country code.
- Missing GPA, IELTS, funding amounts, restrictions, dates, or study fields stay
  `null`, never zero, an empty list, or an implied waiver. `funding_type` defaults
  to `unknown`; its other values are `fully_funded` and `partially_funded`.
- Minimum GPA requires a positive known scale and cannot exceed it. IELTS scores
  must be between 0 and 9. Alternative language evidence and conditional rules
  belong in `additional_requirements`; a numeric score alone is not an
  eligibility decision.
- `tuition_coverage` and `living_stipend` are nullable descriptions, preserving
  currency, duration and limitations. Fully funded records require both fields
  and a curator's review of official funding terms; the importer cannot prove
  that arbitrary source content is authentic. DAAD's initial record excludes
  tuition and is therefore **partially funded**.
- `application_deadline` and `last_verified_at` use ISO calendar dates
  (`YYYY-MM-DD`); the latter is required. Supplementary official links, caveats,
  and any uncertainty belong in `notes`. Import does not establish that a call
  is currently open, or that its deadline applies to every nationality.

### Verified data expansion and quality report

The 20 additions were reviewed against official programme, university or provider
pages on **2026-11-12**. The original two records and their **2026-11-11** source
dates are unchanged. The importer, schema and existing import command are reused;
there is no automatic scraping, separate database service or paid API.

- [Source index](backend/data/SOURCES.md) and
  [per-source evidence](backend/data/catalogue_evidence.json) document claims,
  supplementary admission/funding pages and unresolved conditions.
- [Quality summary](backend/data/QUALITY_REPORT.md) and
  [machine-readable report](backend/data/QUALITY_REPORT.json) record funding,
  null fields, duplicates, dates, per-record gaps and excluded research leads.
- The snapshot has **0 duplicate identities**, **16 fully funded** and **6
  partially funded** schemes. Eight deadlines are unknown; two are past and
  retained as closed historical calls. Future dates never prove opening status.
- No complete structured eligibility policy was inferred from narrative pages.
  Conditional language routes, non-comparable GPA criteria and scholarship
  selection conditions remain explicit. Admission and award selection are
  separate; all 22 require further eligibility verification.

Regenerate the offline JSON report without touching SQLite or contacting sources:

```powershell
.\.venv\Scripts\python.exe -m backend.app.catalogue_quality --as-of 2026-11-12 --evidence backend/data/catalogue_evidence.json
```

Omit `--as-of` to use the server's current UTC date. For a saved UTF-8 report in
Windows PowerShell, pipe to `Set-Content -Encoding utf8`; its plain `>` redirection
may otherwise write UTF-16. The CLI checks source metadata/provenance coverage and
completeness; authenticating official facts still requires manual source review.
Do not advance source dates or roll deadlines forward without that review.

New primary official URLs are individually added to the existing AI fetcher's
exact allowlist. Domain wildcards, arbitrary URLs and local-network access remain
disallowed. A source page can still fail the existing size, timeout or redirect
limits; the agent keeps missing evidence unresolved.

Fictional demo data is clearly labeled under `backend/tests/fixtures/` and is
never seeded at startup. The CLI rejects `data_kind: "fictional_demo"`; only tests
explicitly opt into importing it into temporary databases.

## Scholarship API

The following examples work after importing the curated file and starting the API:

```powershell
Invoke-RestMethod 'http://127.0.0.1:8000/api/scholarships'
Invoke-RestMethod 'http://127.0.0.1:8000/api/scholarships/1'
Invoke-RestMethod 'http://127.0.0.1:8000/api/scholarships?country=Germany'
Invoke-RestMethod 'http://127.0.0.1:8000/api/scholarships?field=Engineering'
Invoke-RestMethod 'http://127.0.0.1:8000/api/scholarships?funding_type=fully_funded'
Invoke-RestMethod 'http://127.0.0.1:8000/api/scholarships?country=Finland&field=Engineering&page=1&page_size=10'
```

Use an ID returned by the list endpoint for detail requests. Country filtering
matches an entire destination name; field filtering finds a literal substring
within an individual documented field. Both ignore case (including Unicode),
and multiple filters combine with AND. SQL parameters are bound; `%` and `_`
are literal characters, not wildcard operators. Unknown fields or destinations
do not match filters; this does **not** mean an applicant is ineligible.

The list response has this shape, including for an empty catalogue:

```json
{"items": [], "total": 0, "page": 1, "page_size": 20}
```

`total` counts all matches before pagination. Results sort by stable record ID.
`page` defaults to 1 (range 1–1,000,000); `page_size` defaults to 20 (range 1–100).
An out-of-range result page is an empty list with the matching total. Blank or
overlong filters, unsupported funding values, invalid IDs, and unknown query
parameters return **422** with FastAPI's standard `detail` validation errors.
An absent positive ID returns **404** with `{"detail": "Scholarship not found"}`.
Detail responses return a scholarship object with explicit nullable fields,
official source URL, and verification date. No catalogue write endpoints are exposed.
The health endpoint retains its original JSON contract.

## Eligibility API

`POST /api/eligibility/check` accepts a scholarship ID and a student profile.
Use an ID returned by the catalogue. Profiles are evaluated in memory; they are
not saved to SQLite or logged by the application. Do not send names, contact
details, documents, or credentials. Extra input fields are rejected.

```powershell
$request = @{
  scholarship_id = 2
  profile = @{
    nationality = 'Kazakhstan'
    degree_level = 'bachelor'
    degree_completed = $true
    field_of_study = 'Computer Science'
    gpa = 3.5
    gpa_scale = 4.0
    ielts_overall = 7.0
    intended_start_year = 2027
    funding_preference = 'fully_funded'
  }
} | ConvertTo-Json -Depth 4
Invoke-RestMethod 'http://127.0.0.1:8000/api/eligibility/check' -Method Post -ContentType 'application/json' -Body $request
```

Nationality, degree level, field, start year, and funding preference are required.
Degree levels are `high_school`, `associate`, `bachelor`, `master`, `doctorate`,
and `other`. `degree_completed` is optional: omitting it does not prove completion.
GPA and scale may both be omitted (unknown), but must otherwise be supplied
together as finite numbers, with `0 <= gpa <= gpa_scale` and a positive scale.
IELTS overall is optional and must be a finite number between 0 and 9.
Funding preference is `fully_funded` or `any_funding` (full or partial acceptable).
Years are integer calendar years (1900–2200); a past start year fails the current
intake check. Invalid input returns 422; an absent scholarship returns 404.

The response includes the following fields (this is an illustrative **excerpt**
for an incompletely reviewed record, not a promise about any programme):

```json
{
  "scholarship_id": 2,
  "status": "needs_verification",
  "admission_status": "needs_verification",
  "funding_status": "needs_verification",
  "application_status": "needs_verification",
  "requirements": [
    {
      "requirement": "language",
      "scope": "admission",
      "status": "unknown",
      "explanation": "Language alternatives, exemptions, or test conditions are unresolved.",
      "suggestion": "Verify language evidence, exemptions, and required component scores."
    }
  ],
  "unknown_requirements": ["language"]
}
```

Full responses also contain the scholarship name, matched/failed/unknown
requirement names, deduplicated suggestions, an overall explanation, official
source URL, catalogue verification date, applicable rule sources and review date,
server evaluation date, and a disclaimer. Individual results are `met`, `failed`,
or `unknown`; the full requirement list is authoritative, while the name lists
are convenient summaries.

### Decision rules

- `eligible`: every modeled mandatory condition is positively verified.
- `ineligible`: at least one confirmed condition fails for this record and the
  supplied funding preference. Failures take precedence over unknowns.
- `needs_verification`: no confirmed failure exists, but at least one mandatory
  condition is unknown.

Admission, funding, and application statuses are calculated separately. Partial
funding can fail a full-funding preference while admission conditions still pass.
Neither admission checks nor advertised funding imply selection or an award.

Nationality and fields use normalized **exact** matches (Unicode, whitespace and
case normalization). Related fields, aliases, and grade equivalences are not
guessed. Nonmatching values are failures only when a curator has explicitly
verified an exhaustive restriction list. A catalogue `Worldwide` scope is
recognized. Other missing or non-exhaustive scopes require verification.

The awarded `degree_level` must be master; accepted **prior** qualifications are
a separate reviewed rule. An unfinished matching degree needs confirmation of
completion timing. GPA is compared only on exactly matching scales, without
ratio conversions. An absent GPA threshold is unknown unless an explicit
no-minimum rule is reviewed.

IELTS comparisons are decisive only for a reviewed unconditional IELTS-only
route. Conditional routes, alternatives, exemptions, and missing required
component scores remain unknown. A low overall score cannot disqualify a student
when another language route may apply. Suggestions are limited to documented
gaps and further verification, not promises of approval.

Deadline checks use the **server's UTC calendar date**. A passed deadline fails
for that record; it is never rolled forward to another year. Deadline-today is
unknown because time and timezone are not stored. A future deadline does not
prove a call is open. Intake years come from explicit reviewed rules, never from
parsing a descriptive application-cycle label. Opening status and funding
availability must be reviewed separately.

### Curator-reviewed rules

Phase 2 records remain valid and unchanged. Their free-text notes are not parsed
into executable conditions. None of the 22 current real records has a complete
structured review, so they cannot receive an overall `eligible` result
until unresolved requirements are verified. Confirmed failures can still apply.

Curators can optionally add `eligibility_rules` to a record in the existing
JSON import format. For example, the following describes **fictional test
conditions only**, and must never be copied onto a real programme without evidence:

```json
{
  "source_urls": ["https://example.org/fictional-engineering"],
  "verified_at": "2026-01-01",
  "nationality_scope": "listed_only",
  "field_scope": "listed_only",
  "accepted_prior_degrees": ["bachelor", "master"],
  "gpa_requirement": "minimum",
  "language_requirement": "ielts_only",
  "minimum_ielts_component": null,
  "intake_year": 2027,
  "call_open": true,
  "funding_available": true,
  "no_additional_admission_requirements": true,
  "no_additional_funding_requirements": true
}
```

All unprovided rule conditions default to unknown/unreviewed. Nationality and
field scope may be `listed_only`, `any`, or `unknown`; listed-only rules use the
catalogue's nonempty lists. GPA requirement is `minimum`, `none`, or `unknown`.
Language requirement is `ielts_only`, `none`, `conditional`, or `unknown`.
Minimum rules require corresponding catalogue thresholds. Explicit waivers
cannot contradict numeric thresholds. A component minimum prevents an overall
IELTS score alone from satisfying the language condition.

The two `no_additional_*_requirements` assertions mean **no unmodelled mandatory
student conditions remain**, not merely that the page has been read. Experience,
prior awards, degree equivalence, component scores, or separate admission
requirements that are not represented in the profile must remain unresolved.
Opening and availability flags refer to applying for a published opportunity,
not to approval of an individual student's award.

Rules are stored in an additive `scholarship_eligibility_policies` table created
at initialization/startup; existing scholarship columns are unchanged. Foreign
keys are enforced. Each policy is bound to a fingerprint of all catalogue facts.
Changes invalidate a mismatched policy. Complete snapshot imports replace rules;
omitting rules removes the old policy. Policy-only updates are counted as updates,
and older facts or rule reviews cannot overwrite newer ones. All changes remain
in the same atomic import transaction.

Rule review dates must be non-future and on/after the catalogue verification date.
Only matching policies reviewed within **30 days** of evaluation are used. This
is a conservative review window, not a guarantee that a source has not changed.
Expired or invalid policies cannot prove eligibility; ask the provider to
reconfirm even within the window. No student request can supply rules, a review
date, or an evaluation-date override. The fictional example above is intentionally
historical and is not valid current evidence.

### Profile matching and ranking

`POST /api/eligibility/matches` takes `{ "profile": { ... }, "page": 1,
"page_size": 20 }` using the same profile contract. It returns separate
`eligible`, `needs_verification`, and `ineligible` arrays, plus global `counts`,
`total`, `page`, and `page_size`. Each item contains its complete `assessment`
and human-readable `ranking_reasons`.

All records are assessed before global pagination. Group order is eligible,
needs verification, then ineligible. Within a group, published full funding
precedes partial funding and unknown funding, then exact field matches precede
unmatched fields; record ID breaks ties. Confirmed preference failures stay in
the ineligible group. No eligibility percentages or admission probabilities are
generated. Counts cover all results, not only the page. Page bounds match the
catalogue API, and an empty database yields empty groups.

This simple matcher scans the local catalogue and is intended for the small
course-project dataset. It does not perform fuzzy matching, infer unstructured
restrictions, convert GPA scales, process alternative test documents, or assess
conditions absent from the profile. Additional profile fields and structured
rules require further design before those conditions can be automated safely.

## Local AI agent

Run **Ollama** on **127.0.0.1:11434** with the **qwen3:4b-instruct** model. The
project was tested with Ollama 0.40.16 to 0.40.21. Download the model once:

```powershell
ollama pull qwen3:4b-instruct
```

The app never downloads models itself and needs no SDK or cloud inference. Check
that Ollama is available:

```powershell
Invoke-RestMethod http://127.0.0.1:11434/api/version
Invoke-RestMethod http://127.0.0.1:11434/api/tags
```

Start FastAPI and Vite with the usual commands above. The **AI recommendations**
navigation item reuses the student profile form and requires an explicit request.
An Ollama outage never prevents startup or ordinary search/eligibility/matching.

### Request and response

`POST /api/agent/recommend` takes `profile` with the exact existing
`StudentProfile` schema and an optional trimmed `goal` (1–300 characters).
The serialized profile is limited to 1,500 UTF-8 bytes for the small context.
Synthetic example, from PowerShell:

```powershell
$body = @{
  profile = @{
    nationality = 'Kazakhstan'; degree_level = 'bachelor'; degree_completed = $true
    field_of_study = 'Computer Science'; gpa = 3.5; gpa_scale = 4.0
    ielts_overall = 7.0; intended_start_year = 2027
    funding_preference = 'fully_funded'
  }
  goal = "Find funded master's candidates related to my field."
} | ConvertTo-Json -Depth 4
Invoke-RestMethod http://127.0.0.1:8000/api/agent/recommend -Method Post -ContentType 'application/json' -Body $body
```

The typed response contains `status`, `model`, `evaluated_on`, `steps`,
`tool_calls`, `recommendations`, `message`, `warnings`, `tool_trace` and
`disclaimer`, plus `fallback_recommendations` and `fallback_reason`.
`discovery_candidates` retains the first three deterministic assessments and
`discovery_candidate_ids` records the complete retained candidate pool.
`discovery_scope` identifies catalogue discovery or a resolved programme target.
`name_resolution` records the normalized lookup outcome, matching method and
official-source options.
`model_explanations` contains model-selected requirement keys rendered as the
existing canonical requirement results.
Each recommendation uses the existing `RankedProgramme` contract with a full
deterministic `assessment` and `ranking_reasons`, including official
source links, catalogue/rule review dates, unknowns and individual checks.
Statuses are `completed`, `needs_verification`, `no_matches`, `limit_reached`,
`ambiguous_match` or `model_error`.
The overall agent status does not replace individual eligibility classifications;
confirmed failures still take precedence over unknown requirements.

Before inference, the existing matching service discovers the full catalogue's
candidates and seeds up to three IDs for model-directed tools. Discovery remains
visible across empty, partial and failed model responses. A resolved programme
name retains that target's assessment, including disqualifications. Unicode/case
normalization, documented aliases and conservative long-name spelling matches
support lookup. Ambiguous names return choices with official links. Unknown
explicit names return a clear no-match response. Both outcomes use zero inference
steps. Spelling interpretations appear in the response. General discovery retains
candidates without confirmed failures. [Programme lookup rules](docs/PROGRAMME_ALIASES.md)

Empty selections, budget stops and model errors can include up to three cached
`needs_verification` assessments in `fallback_recommendations`. Canonical discovery
also retains eligible or ineligible named-target results with their classifications.
The UI displays each programme once and identifies the source of its selection.
Only successful model-requested eligibility/ranking work authorizes raw
`recommendations`. Bootstrap and fallback assessments receive separate attribution.

Trace entries expose validated tool arguments, a safe summary and outcome;
successful page reads also include their source and retrieval timestamp.
Rejected arguments, raw pages, model prose/thinking and student profiles are
not included in the trace. The application does not log or persist profiles,
prompts, traces or agent results. Only the local Ollama service receives the
profile; outbound source requests contain no profile or goal.

Validation errors return **422**. Handled Ollama failures return **200** with
`status: "model_error"`, a `model_error` value of `unavailable`, `busy`, `timeout`
or `invalid_response`, and retained deterministic assessments. Clients should
inspect the typed status. One inference request per backend process is admitted
at a time. Busy responses perform local discovery without starting model work.

### Tools, grounding and limits

Qwen chooses tool calls and arguments from the supplied candidate context and
live results. Deterministic discovery and recovery are labeled separately.

- `search_scholarships(programme_name?, country?, field?, funding_type?)` supports
  names and aliases alongside existing SQLite discovery filters, returning at most
  three candidates. An explicitly requested programme takes priority over optional
  discovery filters. The tool reports `filters_ignored` and a notice in that case.
  Funding preferences and disqualifications still pass through eligibility checks.
  Country filters describe destinations. The model receives the programme-name
  argument after a name has been resolved.
- `fetch_official_page(url)`: reads only a discovered record's approved source.
  An additional exact URL allowlist covers the reviewed catalogue sources.
  HTTPS/443, public-IP checks on every hop, DNS-pinned TLS, at most two approved
  redirects, a six-second deadline, 64 KiB bodies and content-type limits apply.
  Environment proxies, private/local/reserved IPs, arbitrary query parameters
  and unapproved redirects are disallowed. DNS work is bounded to two workers.
- `check_eligibility(scholarship_id)`: the existing deterministic engine,
  always using the original submitted profile and the server's evaluation date.
- `rank_scholarships(scholarship_ids)`: the existing ranking service, at most
  three discovered IDs, with eligibility classifications preserved.

Every argument and service result is validated. Model-selected recommendations
require IDs discovered and assessed through model-requested tools. The model selects
IDs and requirement keys. Server services render factual text and determine order.
Model-written claims, invented IDs and attempted classification/profile overrides
are rejected. Web excerpts are explicitly untrusted; they cannot update catalogue
facts, review dates or eligibility rules. Reading a page is not verification by
a curator, and missing evidence remains `needs_verification`.

Limits are **four model steps**, **eight total attempted tool calls** (invalid
attempts count), **90 seconds overall**, **45 seconds per model call**, and
**4,096 context tokens** with at most 384 output tokens. Tool results are bounded
to 3,200 UTF-8 bytes; page text is further reduced to 600 characters. A conservative
input-size heuristic stops oversized conversations before inference; reported
Ollama prompt-token counts are checked too. The heuristic is not a tokenizer.
Budget exhaustion returns an explicit model status. Deterministic discovery
provides cached recovery assessments within the same resource limits.

The 4B model may choose poor filters or miss candidates. This is a small curated
catalogue assistant, not an exhaustive scholarship search or a new eligibility
authority. All 22 current records still lack complete reviewed rules. Strict source
limits can reject large, compressed or redirected official pages; these failures
remain visible and never establish missing requirements. No automatic extraction,
database mutation, model downloads, accounts or admission guarantees are added.

### Optional real-model smoke test

Normal tests mock Ollama and network transport. To explicitly exercise the real
installed model against the typed endpoint using **synthetic academic input** and
a temporary database seeded from the unchanged curated catalogue:

```powershell
.\.venv\Scripts\python.exe -m backend.scripts.smoke_agent
```

The command prints HTTP status, timing, actual per-round prompt-token counts,
requested tools, the complete response and execution trace. It never writes to
the application database or pulls a model. Exit codes: 0 for a completed response
(including no matches), 1 for HTTP/model errors, 2 for a step/context budget stop.
See [the recorded Phase 5 live example](docs/AGENT_SMOKE.md) for measured behavior
against the original two-record catalogue. The expanded catalogue can produce
different candidates and model-selected plans; normal limits still apply.

## Academic evaluation

All proposal metrics are produced automatically. **Every label is AI-produced; no
human annotation or validation was performed.** The full method, results against
the proposal targets and limitations are in
[evaluation/EVALUATION_REPORT.md](evaluation/EVALUATION_REPORT.md).

- [Evaluation data](evaluation/data/README.md) defines 20 synthetic profiles,
  60 named-programme eligibility cases, 80 relevance judgments and 12 short
  official-source extraction examples. Its "verified_gold" labels were written by
  an AI research assistant in Phase 6B.
- [AI-judge labels](evaluation/ai_judge/README.md) cover the items without gold
  labels: 30 eligibility cases, 57 pooled profile/programme relevance pairs and
  10 claim/source citation pairs. Each row has a label, a confidence level, a
  short evidence-based rationale and the annotator
  `claude-opus-5.5 (AI judge)`. Undecidable items are `not_determinable`.

Run the deterministic baseline only (no model; agent metrics are marked `NOT_RUN`):

```powershell
.\.venv\Scripts\python.exe -m backend.evaluation.run --output "$env:TEMP\scholarship-baseline-evaluation.json"
```

Run the installed local model on all 20 recommendation requests, 60 named-programme
audits and 12 extraction examples. The finished file contains every metric:

```powershell
.\.venv\Scripts\python.exe -m backend.evaluation.run --real-model --output "$env:TEMP\scholarship-evaluation.json"
```

Continue an interrupted run with the same output path by adding `--resume`. The
runner uses temporary SQLite data, writes an atomic checkpoint after each request,
and on resume verifies input and implementation hashes, the fixed assessment date,
Ollama version and model digest.

Re-score saved runs, and compare them, with one command:

```powershell
.\.venv\Scripts\python.exe -m backend.evaluation.score --run evaluation/results/final_2026-12-06.json --before evaluation/results/final_2026-11-13.json --output "$env:TEMP\scholarship-scores.json"
```

The scorer rejects a run whose catalogue or evaluation data differ from the local
files, records hashes of the AI-judge files, and reports whether the run's agent
code matches the current checkout. The recorded result is
[scores_2026-12-06.json](evaluation/results/scores_2026-12-06.json).

Earlier phase reports remain as history:
[EVALUATION_REPORT.md](docs/EVALUATION_REPORT.md) (Phase 6B),
[RELIABILITY_REPORT.md](docs/RELIABILITY_REPORT.md) (Phase 6C) and
[FINAL_EVALUATION.md](docs/FINAL_EVALUATION.md) (Phase 6D). Their
"NOT EVALUABLE" statements reflect a human-review plan that was removed on
2026-12-03 without any review being completed. The Phase 6C/6D comparison
commands (`backend.evaluation.reliability` and `backend.evaluation.final`) still
work for operational before/after comparisons.

## Tests and checks

Run from the repository root:

```powershell
.\.venv\Scripts\python.exe -m pytest
.\.venv\Scripts\python.exe -m ruff check backend
.\.venv\Scripts\python.exe -m ruff format --check backend
.\.venv\Scripts\python.exe -m pip check
npm.cmd --prefix frontend test
npm.cmd --prefix frontend run lint
npm.cmd --prefix frontend run build
```

Backend tests use isolated temporary SQLite files, including the original health
tests. They cover schema creation and constraints, persistence, import and update,
duplicate prevention, transaction rollback, unknown requirements, filters,
pagination, invalid parameters, 404s, and API documentation. No live source
requests or production database writes occur during pytest. Frontend tests cover
loading, valid and invalid responses, network failures, retry, and cancellation.
Agent tests additionally exercise real tool dispatch behind scripted model replies,
malformed arguments/results, prompt injection, model-selected alternative plans,
unknown evidence, tool/context/time budgets, safe source fetching and Ollama
outages. Browser AI responses are mocked so browser tests do not require a GPU;
existing catalogue/eligibility browser flows still use the real local backend.

Install the browser once, then run the end-to-end tests:

```powershell
npm.cmd --prefix frontend exec -- playwright install chromium
npm.cmd --prefix frontend run test:e2e
```

End-to-end tests start both servers automatically and seed the existing curated
records into a **temporary SQLite database**, never the local application database.
The test server fixes eligibility evaluation at **2026-11-12** so the recorded
source snapshot's outcomes do not drift as real deadlines pass; production still
uses its UTC clock. Tests exercise the real React → Vite → FastAPI flow, discovery,
filters, details, profile submission, conservative eligibility, matching groups,
empty/404/error recovery, refresh privacy, keyboard use and mobile overflow. The
original three connection tests remain intact. Stop manually running servers on
ports 8000 and 5173 first. Test servers stop after the run. The first browser
installation requires internet access.

Frontend Vitest tests cover the existing health check, complete runtime-validated
API contracts, profile validation, supported filters, detail/eligibility journeys,
all three verdicts, matching, privacy and failure recovery. All mock programme
records are explicitly fictional and restricted to test files. TypeScript is
checked by `npm.cmd --prefix frontend run build` before bundling.

The browser-test Python wrapper is also checked with Ruff:

```powershell
.\.venv\Scripts\python.exe -m ruff check backend frontend/e2e/start_test_api.py
.\.venv\Scripts\python.exe -m ruff format --check backend frontend/e2e/start_test_api.py
```

For a local build preview while the backend is running:

```powershell
npm.cmd --prefix frontend run preview
```

Open **http://127.0.0.1:4173**. This preview also proxies `/api` locally; it is
not a production server.

## Libraries and data sources

### Libraries

Exact versions are pinned in
[backend/requirements.txt](backend/requirements.txt),
[backend/requirements-dev.txt](backend/requirements-dev.txt) and
[frontend/package-lock.json](frontend/package-lock.json).

| Area | Library | Used for |
| --- | --- | --- |
| Backend | FastAPI 0.162, Uvicorn 0.54 | HTTP API and server |
| Backend | Pydantic 2.14 | Request, response and model-output validation |
| Backend | SQLAlchemy 2.0, SQLite (Python standard library) | Local scholarship database |
| Backend tests | pytest 9.2, httpx2 2.16 | Tests and FastAPI's test client |
| Backend quality | Ruff 0.17 | Linting and formatting |
| Frontend | React 19.3, TypeScript 6.0, Vite 8.3 | User interface and build |
| Frontend tests | Vitest 5.1, Testing Library, jsdom | Component tests |
| Frontend tests | Playwright 1.65 (Chromium) | End-to-end browser tests |
| Frontend quality | ESLint 10 with typescript-eslint | Linting |
| AI model | Ollama with `qwen3:4b-instruct` | Local inference through Ollama's HTTP API. The app uses no SDK or cloud service. |

### Data sources

- **Scholarship catalogue.** 22 records in
  [backend/data/curated_scholarships.json](backend/data/curated_scholarships.json),
  checked against official pages on 11–12 November 2026. They come from
  programme, university and government sites only, never aggregators: Erasmus
  Mundus consortia, DAAD, Tempus Public Foundation (Stipendium Hungaricum), the
  MEXT Kazakhstan embassy route, KAIST and GIST. Each record's sources and
  evidence are listed in [backend/data/SOURCES.md](backend/data/SOURCES.md) and
  [backend/data/catalogue_evidence.json](backend/data/catalogue_evidence.json).
- **Collection sources.** New candidate scholarships are collected only from the
  approved official sources in
  [backend/collection/sources.json](backend/collection/sources.json). They stay
  drafts until a person approves them.
- **Evaluation data.** All of it is synthetic and AI-labelled:
  [evaluation/data/](evaluation/data/README.md) has 20 synthetic student
  profiles, eligibility cases, relevance judgments and short official-source
  excerpts. [evaluation/ai_judge/](evaluation/ai_judge/README.md) has the
  AI-judge labels. **All evaluation labels were produced by AI models, not by
  people.**
- **No personal data.** The app and tests use no real student records.
  Fictional test records live only under `backend/tests/fixtures/`.

## Repository layout

```text
backend/app/             FastAPI application, eligibility engine and AI agent
backend/collection/      Official-source collection pipeline and review logic
backend/evaluation/      Evaluation runner and scorer
backend/tests/           pytest tests
backend/tests/fixtures/  Explicitly fictional demo data for tests only
backend/data/            Reviewed source JSON and provenance; local ignored database
frontend/src/            React UI, API client, and component tests
frontend/e2e/            Playwright integration tests
evaluation/              Evaluation data, AI-judge labels, results and report
docs/                    Phase reports and workflow guides
scripts/                 Windows launcher helpers
agent-logs/              Excerpts from key coding-agent sessions
PROPOSAL.md, PLAN.md     The project plan
DECISIONS.md             Design decisions
REFLECTION.md            Team reflection
CLAUDE.md                Instructions for coding agents
pyproject.toml           pytest and Ruff configuration
```

The project is released under the [MIT License](LICENSE).

Local `.vscode/`, `.venv/`, SQLite files, dependencies, build output, and test artifacts are
ignored by Git. Frontend dependency versions are recorded in `package-lock.json`;
Python direct dependencies are pinned in the backend requirements files.

The frontend pins a `minimatch` override to 11.0.1 because the current lint tools
request versions affected by [GHSA-g3hv-75wg-m249](https://github.com/advisories/GHSA-g3hv-75wg-m249).
Linting and builds are checked with this override; remove it when upstream
dependencies adopt a patched version.
