# AI-judge labels

**These labels were produced by an AI model, not by people.** Every row names the
annotator `claude-opus-5.5 (AI judge)`. No human reviewed or validated them.

They fill the gaps where the Phase 6B evaluation data in [`../data/`](../data/README.md)
has no "verified_gold" label. Those Phase 6B labels were also written by an AI
research assistant. The scorer never lets a judge row overwrite a Phase 6B label;
it fails if both exist for the same item.

| File | Rows | Covers |
| --- | ---: | --- |
| [eligibility.csv](eligibility.csv) | 30 | The 20 provisional and 10 unresolved named-programme eligibility cases |
| [relevance.csv](relevance.csv) | 57 | Every profile/programme pair in the top three of any scored run and method |
| [citations.csv](citations.csv) | 10 | Every emitted claim/source pair without a Phase 6B support label |

Judged on 2026-12-03. Assessment date for all labels: 2026-11-12.

## Columns

- `label`: the judgment, or `not_determinable` when the evidence does not settle it.
  Undecidable items are excluded from metric denominators and counted separately.
- `confidence`: `high`, `medium` or `low`. A qualitative judgment, not a calibrated
  probability.
- `rationale`: at most 700 characters, stating the deciding evidence.
- `evidence_url` / `source_url`: the official page(s) relied on.
- `annotator`, `judged_on`; citations also record `evidence_accessed_on`.

[`backend/evaluation/ai_judge.py`](../../backend/evaluation/ai_judge.py) validates
the columns, label vocabulary, confidence values, annotator, HTTPS evidence URLs,
dates and duplicate keys before any scoring.

## Protocol

**Eligibility** (`eligible`, `ineligible`, `needs_verification`). The correct
class for this record given the synthetic profile and the official evidence on
the assessment date, under the project convention:

- `ineligible` needs a decisive failed condition.
- `needs_verification` means nothing decisive fails but a mandatory condition is
  unconfirmed.
- `eligible` needs every condition confirmed.

Labels were written from the profiles, catalogue records and cited official
pages **before any system prediction was viewed**. Two conventions decide most
`ineligible` labels and are the main source of disagreement with the system:

1. A profile's intended start year that falls outside the cited call's intake
   (for example 2028 for a 2027-2029 edition) is a decisive mismatch for that
   record.
2. A completed high-school or associate qualification fails a stated bachelor's
   entry requirement.

**Relevance** (`relevant`, `not_relevant`). An opportunity is relevant when all of
these hold:

- it fits the profile's study field,
- it fits the profile's funding preference (`fully_funded` requires a fully funded
  record),
- it fits the profile's nationality,
- it fits the profile's goal (master's scholarship candidates),
- its call is not closed on 2026-11-12.

Eligibility, prior qualification and start year are deliberately excluded:
eligibility accuracy measures those separately. Field fit uses the programme's
published field list. Borderline or generic fields (for example "Robotics" for a
computing-only programme, or "Engineering") are `not_determinable`.

**Citation support** (`supported`, `unsupported`). Whether the cited official page
supports the exact emitted claim: the programme identity or the `fully_funded`
label. The five pages were fetched on 2026-12-03 and each rationale quotes them
verbatim. Following the Phase 6B convention, a programme acronym on its own page
identifies the catalogue entity. Full funding needs evidence of tuition coverage
plus a living allowance on the cited page. The EMINENT page mentions only the
allowance, so that claim is `not_determinable`.

## Known limits

The judge is a single AI model with no second annotator, so agreement cannot be
measured. Its errors may correlate with the Phase 6B AI annotator and with the
catalogue text the system itself reads. See the limitations in
[../EVALUATION_REPORT.md](../EVALUATION_REPORT.md).
