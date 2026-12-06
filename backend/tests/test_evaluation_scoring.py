"""AI-judge labels and the single scoring command.

Synthetic fixtures use fictional programmes. The committed label checks read
the real AI-judge files and frozen results without contacting any service.
"""

import csv
import json
import shutil
from datetime import date
from pathlib import Path

import pytest

from backend.evaluation.ai_judge import (
    ANNOTATOR,
    JUDGE_DIR,
    SCHEMAS,
    JudgeLabelError,
    load_judge,
    read_labels,
)
from backend.evaluation.metrics import citation_key
from backend.evaluation.reliability import assisted_candidates
from backend.evaluation.run import DATA, ROOT, output_facts, read_json
from backend.evaluation.score import (
    PROVENANCE,
    citation_support,
    eligibility_labels,
    relevance_labels,
    score_files,
    score_run,
)

RESULTS = ROOT / "evaluation" / "results"
# The main run is on the current agent code; the 2026-12-03 run predates PR #16.
FRESH = RESULTS / "final_2026-12-06.json"
SCORES = RESULTS / "scores_2026-12-06.json"
PREVIOUS = RESULTS / "final_2026-12-03.json"
PREVIOUS_SCORES = RESULTS / "scores_2026-12-03.json"
BEFORE = RESULTS / "final_2026-11-13.json"


def write_rows(directory: Path, kind: str, rows: list[dict]) -> None:
    filename, columns, *_ = SCHEMAS[kind]
    with (directory / filename).open("w", encoding="utf-8", newline="") as handle:
        writer = csv.DictWriter(handle, columns, lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def relevance_row(**values):
    return {
        "profile_id": "DEMO_P1",
        "scholarship_name": "Fictional Programme A",
        "label": "relevant",
        "confidence": "high",
        "rationale": "Fictional field matches the fictional programme.",
        "evidence_url": "https://example.org/fictional",
        "annotator": ANNOTATOR,
        "judged_on": "2026-12-01",
        **values,
    }


@pytest.mark.parametrize(
    ("change", "message"),
    [
        ({"label": "maybe"}, "unknown label"),
        ({"confidence": "0.9"}, "confidence"),
        ({"annotator": "Fictional Human"}, "annotator"),
        ({"rationale": ""}, "rationale"),
        ({"evidence_url": "http://example.org"}, "HTTPS"),
        ({"judged_on": "2027-01-01"}, "future"),
        ({"judged_on": "yesterday"}, "ISO date"),
    ],
)
def test_malformed_judge_rows_are_rejected(tmp_path, change, message):
    write_rows(tmp_path, "relevance", [relevance_row(**change)])
    with pytest.raises(JudgeLabelError, match=message):
        read_labels("relevance", tmp_path, today=date(2026, 12, 3))


def test_duplicate_judge_rows_and_unexpected_columns_are_rejected(tmp_path):
    write_rows(tmp_path, "relevance", [relevance_row(), relevance_row()])
    with pytest.raises(JudgeLabelError, match="duplicate"):
        read_labels("relevance", tmp_path, today=date(2026, 12, 3))
    (tmp_path / "relevance.csv").write_text("profile_id,label\n", encoding="utf-8")
    with pytest.raises(JudgeLabelError, match="columns"):
        read_labels("relevance", tmp_path)


def demo_case(identifier, status, label_status="verified_gold"):
    return {
        "id": identifier,
        "profile_id": "DEMO_P1",
        "scholarship_name": f"Fictional {identifier}",
        "label_status": label_status,
        "expected_status": status,
    }


def judged_case(case, label):
    return {
        "case_id": case["id"],
        "profile_id": case["profile_id"],
        "scholarship_name": case["scholarship_name"],
        "label": label,
    }


def test_eligibility_labels_combine_gold_and_judge_and_skip_undeterminable():
    cases = [
        demo_case("C1", "ineligible"),
        demo_case("C2", "needs_verification", "provisional"),
        demo_case("C3", None, "unresolved"),
        demo_case("C4", None, "unresolved"),
    ]
    labelled = eligibility_labels(
        cases,
        [
            judged_case(cases[1], "ineligible"),
            judged_case(cases[2], "not_determinable"),
        ],
    )
    assert labelled["labels"] == {"C1": "ineligible", "C2": "ineligible"}
    assert labelled["sources"] == {"C1": "phase6b_ai_gold", "C2": "ai_judge"}
    assert labelled["not_determinable"] == ["C3"]
    assert labelled["unlabelled"] == ["C4"]


def test_judge_cannot_overwrite_gold_or_mislabel_a_case():
    cases = [demo_case("C1", "ineligible")]
    with pytest.raises(ValueError, match="gold"):
        eligibility_labels(cases, [judged_case(cases[0], "needs_verification")])
    wrong = judged_case(cases[0], "ineligible") | {"profile_id": "DEMO_P2"}
    with pytest.raises(ValueError, match="does not match"):
        eligibility_labels(cases, [wrong])


def test_relevance_and_citation_judges_cannot_overwrite_gold():
    gold = [
        {
            "profile_id": "DEMO_P1",
            "scholarship_name": "Fictional Programme A",
            "label_status": "verified_gold",
            "relevant": False,
        }
    ]
    with pytest.raises(ValueError, match="gold"):
        relevance_labels(gold, [relevance_row()])
    labelled = relevance_labels([], [relevance_row(label="not_determinable")])
    assert labelled["labels"] == {("DEMO_P1", "Fictional Programme A"): None}
    example = {
        "scholarship_name": "Fictional Award",
        "source_url": "https://example.org/fictional",
        "annotation_status": "source_checked",
        "claims": [
            {"field": "funding_type", "value": "fully_funded", "support": "supported"}
        ],
    }
    row = {
        "scholarship_name": "Fictional Award",
        "field": "funding_type",
        "claim_value": "fully_funded",
        "source_url": "https://example.org/fictional",
        "label": "unsupported",
    }
    with pytest.raises(ValueError, match="gold"):
        citation_support([example], [row])


def candidate(identifier, status="needs_verification"):
    return {
        "scholarship_id": identifier,
        "scholarship_name": f"Fictional C{identifier}",
        "status": status,
        "source_url": f"https://example.org/fictional-{identifier}",
        "ranking_reasons": ["Published funding: fully_funded; award not guaranteed."],
    }


def demo_run(**values):
    return {
        "profile_id": "DEMO_P1",
        "seconds": 1,
        "status": "completed",
        "error": None,
        "model_error": None,
        "recommendations": [],
        "assessments": [],
        "discovery_candidates": [],
        "discovery_candidate_ids": [],
        "fallback_recommendations": [],
        "trace": [],
        "rounds": [],
        "warnings": [],
        **values,
    }


def synthetic_result():
    records = [candidate(1, "ineligible"), candidate(2), candidate(3)]
    cases = [
        demo_case("C1", "ineligible"),
        demo_case("C2", "needs_verification", "provisional"),
    ]
    result = {
        "signature": {
            "inputs": {"demo.json": "hash"},
            "as_of": "2026-11-12",
            "real_model": True,
        },
        "baseline": [demo_run(recommendations=records, assessments=records)],
        "agent": [demo_run(recommendations=records[1:2], discovery_candidates=records)],
        "agent_cases": [
            demo_run(case_id="C1", assessments=records[:1]),
            demo_run(case_id="C2", assessments=[]),
        ],
        "extraction": [{"example_id": "S1", "fields": {"stipend_amount": 1}}],
    }
    examples = [
        {
            "id": "S1",
            "annotation_status": "source_checked",
            "expected_fields": {"stipend_amount": 1},
            "claims": [],
        }
    ]
    judge = {
        "eligibility": [judged_case(cases[1], "needs_verification")],
        "relevance": [
            {
                "profile_id": "DEMO_P1",
                "scholarship_name": record["scholarship_name"],
                "label": "relevant" if index else "not_relevant",
            }
            for index, record in enumerate(records)
        ],
        "citations": [],
    }
    return result, cases, examples, judge


def test_score_run_produces_every_metric_with_provenance():
    result, cases, examples, judge = synthetic_result()
    metrics = score_run(
        result, cases=cases, examples=examples, judgments=[], judge=judge
    )
    assert "not humans" in metrics["label_provenance"]
    eligibility = metrics["eligibility_accuracy"]
    assert eligibility["label_sources"] == {"phase6b_ai_gold": 1, "ai_judge": 1}
    raw = eligibility["methods"]["raw_qwen"]
    assert raw["accuracy"] == 0.5 and raw["prediction_coverage"] == 0.5
    assert raw["by_label_source"]["phase6b_ai_gold"]["accuracy"] == 1
    assert metrics["extraction_f1"]["f1"] == 1
    relevance = metrics["precision_at_3"]["methods"]
    assert relevance["deterministic_baseline"]["all_profiles_precision_at_3"] == (
        pytest.approx(2 / 3)
    )
    assert relevance["raw_qwen"]["all_profiles_precision_at_3"] == pytest.approx(1 / 3)
    citations = metrics["citations"]["methods"]["deterministic_baseline"]
    assert citations["citation_coverage"] == 1 and citations["unlabelled_claims"] == 6
    assert set(metrics["proposal_targets"]) == {
        "eligibility_accuracy",
        "extraction_f1",
        "precision_at_3",
        "precision_at_3_all_profiles",
        "citation_coverage",
        "citation_support",
    }
    assert metrics["agent_benchmarks"]["named_targets"]["raw_tool_assessment"][
        "recall"
    ] == pytest.approx(0.5)


def test_offline_runs_report_agent_metrics_as_not_run():
    result, cases, examples, judge = synthetic_result()
    result["signature"]["real_model"] = False
    metrics = score_run(
        result, cases=cases, examples=examples, judgments=[], judge=judge
    )
    assert metrics["status"] == "NOT_RUN" and metrics["label_provenance"] == PROVENANCE
    assert metrics["baseline_operational"]["requests"] == 1


def test_committed_judge_labels_use_the_ai_annotator_and_cover_non_gold_cases():
    judge = load_judge()
    assert {row["annotator"] for rows in judge.values() for row in rows} == {ANNOTATOR}
    cases = read_json(DATA / "eligibility_cases.json")["cases"]
    non_gold = {case["id"] for case in cases if case["label_status"] != "verified_gold"}
    assert {row["case_id"] for row in judge["eligibility"]} == non_gold


@pytest.mark.parametrize("path", [FRESH, PREVIOUS, BEFORE])
def test_committed_relevance_and_citation_labels_cover_every_scored_output(path):
    result = read_json(path)
    judge = load_judge()
    gold = read_json(DATA / "relevance_judgments.json")["judgments"]
    relevance = relevance_labels(gold, judge["relevance"])["labels"]
    examples = read_json(DATA / "source_annotations.json")["examples"]
    support = citation_support(examples, judge["citations"])["labels"]
    methods = [
        result["baseline"],
        result["agent"],
        [
            run | {"recommendations": assisted_candidates(run)}
            for run in result["agent"]
        ],
    ]
    for runs in methods:
        for run in runs:
            for item in run["recommendations"][:3]:
                assert (run["profile_id"], item["scholarship_name"]) in relevance
        for fact in output_facts(runs):
            key = citation_key(
                fact["scholarship_name"],
                fact["field"],
                fact["value"],
                fact["source_url"],
            )
            assert key in support


@pytest.mark.parametrize(
    ("run", "scores"), [(FRESH, SCORES), (PREVIOUS, PREVIOUS_SCORES)]
)
def test_recorded_scores_reproduce_from_frozen_runs_and_labels(run, scores):
    recorded = read_json(scores)
    rescored = score_files(run, BEFORE, JUDGE_DIR)
    for key in ("comparison", "label_hashes", "input_hashes"):
        assert json.loads(json.dumps(rescored[key])) == recorded[key]
    assert (
        json.loads(json.dumps(rescored["run"]["metrics"]))
        == (recorded["run"]["metrics"])
    )


def test_score_files_rejects_changed_evaluation_data(tmp_path):
    result = read_json(FRESH)
    result["signature"]["inputs"] = {"changed.json": "hash"}
    path = tmp_path / "run.json"
    path.write_text(json.dumps(result), encoding="utf-8")
    with pytest.raises(ValueError, match="differ"):
        score_files(path, None, JUDGE_DIR)


def test_score_files_accepts_a_copied_judge_directory(tmp_path):
    shutil.copytree(JUDGE_DIR, tmp_path / "judge")
    scored = score_files(FRESH, None, tmp_path / "judge")
    assert "before" not in scored and "comparison" not in scored
    assert scored["run"]["agent_code_matches_current"] in {True, False}
