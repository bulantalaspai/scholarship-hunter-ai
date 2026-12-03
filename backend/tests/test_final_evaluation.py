"""Fictional fixtures test the frozen retrieval comparison and miss analysis."""

import json
import sys
from copy import deepcopy
from pathlib import Path

import pytest

from backend.evaluation import final as final_module
from backend.evaluation.final import analyze_misses, compare_final, named_recall
from backend.evaluation.run import CATALOGUE, DATA, read_json


def candidate(identifier, status="needs_verification"):
    return {
        "scholarship_id": identifier,
        "scholarship_name": f"Fictional Demo Programme {identifier}",
        "status": status,
        "source_url": f"https://example.org/fictional-{identifier}",
        "ranking_reasons": ["Published funding: fully_funded; award not guaranteed."],
    }


def run(**values):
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
        "trace": [],
        "rounds": [],
        **values,
    }


@pytest.fixture
def population():
    records = [candidate(1, "eligible"), candidate(2, "ineligible"), candidate(3)]
    cases = [
        {
            "id": f"DEMO_C{index}",
            "profile_id": "DEMO_P1",
            "scholarship_name": record["scholarship_name"],
            "label_status": "verified_gold",
            "expected_status": record["status"],
        }
        for index, record in enumerate(records, 1)
    ]
    examples = [{"id": "DEMO_S1"}]
    result = {
        "signature": {"inputs": {"demo.json": "hash"}, "as_of": "2026-11-12"},
        "baseline": [run(recommendations=[records[0]], assessments=records)],
        "agent": [
            run(
                recommendations=[records[0]],
                discovery_candidates=[records[0], records[2]],
                discovery_candidate_ids=[1, 3],
            )
        ],
        "agent_cases": [
            run(
                case_id=case["id"],
                assessments=[] if index == 1 else [records[index]],
                discovery_candidates=[records[index]],
            )
            for index, case in enumerate(cases)
        ],
        "extraction": [{"example_id": "DEMO_S1", "fields": {}}],
    }
    return result, cases, examples


@pytest.mark.parametrize("change", ["hash", "cases"])
def test_inconsistent_frozen_population_or_provenance_is_rejected(population, change):
    before, cases, _ = population
    after = deepcopy(before)
    if change == "hash":
        after["signature"]["inputs"]["demo.json"] = "changed"
    else:
        after["agent_cases"].pop()
    with pytest.raises(ValueError):
        compare_final(before, after, cases)


def test_compare_final_reports_operations_for_both_runs(population):
    result, cases, _ = population
    summary = compare_final(result, deepcopy(result), cases)
    assert summary["before"] == summary["after"]
    assert summary["after"]["named_targets"]["assisted_response"]["recall"] == 1


def test_named_recall_excludes_substitute_selections(population):
    result, cases, _ = population
    result["agent_cases"][0]["recommendations"] = [candidate(999)]
    assert named_recall(cases, result["agent_cases"], "recommendations")["recall"] == 0
    assert named_recall(cases, result["agent_cases"], "assessments")["recall"] == 2 / 3
    assert named_recall(cases, result["agent_cases"], "assisted")["recall"] == 1


def test_phase_6c_miss_analysis_uses_observed_traces_without_alias_speculation():
    root = Path(__file__).resolve().parents[2]
    result = read_json(root / "evaluation/results/reliability_after_2026-11-13.json")
    analysis = analyze_misses(
        result,
        read_json(DATA / "eligibility_cases.json")["cases"],
        read_json(CATALOGUE)["scholarships"],
    )
    assert analysis["missed_targets"] == 34
    assert all(case["target_preseeded"] for case in analysis["cases"])
    assert analysis["observed_nonexclusive_flag_counts"] == {
        "budget_stop": 18,
        "incorrect_search_filters": 34,
        "invalid_final_schema": 4,
        "missing_target_assessment": 34,
        "outside_named_target": 17,
        "wrong_requested_ids": 21,
    }
    assert analysis["aliases_and_abbreviations"]["status"] == "NOT_ASSESSED"


def test_cli_compares_the_frozen_benchmarks_without_review_inputs(
    tmp_path, monkeypatch
):
    root = Path(__file__).resolve().parents[2]
    output = tmp_path / "comparison.json"
    monkeypatch.setattr(
        sys,
        "argv",
        [
            "final",
            "--before",
            str(root / "evaluation/results/reliability_after_2026-11-13.json"),
            "--after",
            str(root / "evaluation/results/final_2026-11-13.json"),
            "--output",
            str(output),
        ],
    )
    final_module.main()
    result = json.loads(output.read_text(encoding="utf-8"))
    assert set(result) == {
        "schema_version",
        "as_of",
        "input_hashes",
        "before",
        "after",
        "sources",
    }
    assert result["after"]["named_targets"]["raw_tool_assessment"]["recall"] == 1
