"""Frozen retrieval comparison: named-target recall, operations and miss analysis.

python -m backend.evaluation.final --before BEFORE --after AFTER --output OUTPUT
    [--miss-analysis ANALYSIS]

Proposal metrics (eligibility accuracy, extraction F1, Precision@3 and citation
support) are produced by ``backend.evaluation.score``.
"""

import argparse
import json
from collections import Counter
from pathlib import Path

from backend.app.schemas import ScholarshipQuery
from backend.evaluation.reliability import (
    assisted_candidates,
    input_signature,
    ratio,
    retention_metrics,
    round_metrics,
    unique_index,
    validate_comparable,
)
from backend.evaluation.run import (
    CATALOGUE,
    DATA,
    case_predictions,
    operational_metrics,
    read_json,
    write_checkpoint,
)


def target_predictions(cases: list[dict], runs: list[dict], field: str) -> dict:
    """Read target assessments without accepting substitute programmes."""
    definitions = unique_index(cases, "id")
    indexed = unique_index(runs, "case_id")
    if not set(indexed).issubset(definitions):
        raise ValueError("Unknown named-target case")
    predictions = {}
    for identifier, run in indexed.items():
        expected = definitions[identifier]["scholarship_name"]
        records = (
            assisted_candidates(run) if field == "assisted" else run.get(field, [])
        )
        matches = [item for item in records if item["scholarship_name"] == expected]
        if len(matches) > 1:
            raise ValueError("Duplicate target assessments")
        if matches:
            predictions[identifier] = matches[0]["status"]
    return predictions


def named_recall(cases: list[dict], runs: list[dict], field: str) -> dict:
    predictions = target_predictions(cases, runs, field)
    return {
        "requested_cases": len(cases),
        "targets_returned": len(predictions),
        "recall": ratio(len(predictions), len(cases)),
        "scope": "Named catalogue target retrieval with no relevance assumption",
    }


def _excluded_filters(record: dict, arguments: dict) -> list[str]:
    """Apply the existing public catalogue's literal filter semantics."""
    query = ScholarshipQuery(
        **{
            key: value
            for key, value in arguments.items()
            if key in {"country", "field", "funding_type"}
        }
    )
    excluded = []
    if query.country is not None and not any(
        value.casefold() == query.country.casefold()
        for value in record.get("destination_country") or []
    ):
        excluded.append("country")
    if query.field is not None and not any(
        query.field.casefold() in value.casefold()
        for value in record.get("eligible_study_fields") or []
    ):
        excluded.append("field")
    if (
        query.funding_type is not None
        and query.funding_type.value != record["funding_type"]
    ):
        excluded.append("funding_type")
    return excluded


def analyze_misses(result: dict, cases: list[dict], catalogue: list[dict]) -> dict:
    """Record observed, nonexclusive events in failed model target retrieval."""
    definitions = unique_index(cases, "id")
    records = unique_index(catalogue, "scholarship_name")
    targets = target_predictions(cases, result["agent_cases"], "assessments")
    baseline = unique_index(result["baseline"], "profile_id")
    missed = []
    for run in result["agent_cases"]:
        identifier = run["case_id"]
        if identifier in targets:
            continue
        case = definitions[identifier]
        name = case["scholarship_name"]
        target = next(
            item
            for item in baseline[case["profile_id"]]["assessments"]
            if item["scholarship_name"] == name
        )
        target_id = target["scholarship_id"]
        searches, requested_ids = [], set()
        blocked_without_id = 0
        for event in run["trace"]:
            arguments = event.get("arguments", {})
            if event["name"] == "search_scholarships" and event["status"] == "ok":
                searches.append(
                    {
                        "arguments": arguments,
                        "target_excluded_by": _excluded_filters(
                            records[name], arguments
                        ),
                    }
                )
            if event["name"] == "check_eligibility":
                if "scholarship_id" in arguments:
                    requested_ids.add(arguments["scholarship_id"])
                elif event["status"] == "blocked":
                    blocked_without_id += 1
            if event["name"] == "rank_scholarships":
                requested_ids.update(arguments.get("scholarship_ids", []))
        rounds = run.get("rounds", [])
        wrong_final = sorted(
            {
                value
                for event in rounds
                for value in event.get("final_ids", [])
                if value != target_id
            }
        )
        counts = Counter(event.get("final_validation") for event in rounds)
        preseeded = target_id in run.get("discovery_candidate_ids", [])
        missed.append(
            {
                "case_id": identifier,
                "profile_id": case["profile_id"],
                "scholarship_name": name,
                "target_id": target_id,
                "target_preseeded": preseeded,
                "flags": {
                    "missing_target_assessment": True,
                    "name_matching_failure": not preseeded,
                    "incorrect_search_filters": any(
                        item["target_excluded_by"] for item in searches
                    ),
                    "wrong_requested_ids": bool(requested_ids - {target_id}),
                    "invalid_final_schema": counts["invalid_schema"] > 0,
                    "outside_named_target": counts["outside_named_target"] > 0,
                    "budget_stop": run["status"] == "limit_reached",
                },
                "searches": searches,
                "wrong_requested_ids": sorted(requested_ids - {target_id}),
                "wrong_final_ids": wrong_final,
                "blocked_checks_without_recorded_id": blocked_without_id,
                "final_validation_counts": {
                    key: value for key, value in counts.items() if key is not None
                },
                "status": run["status"],
            }
        )
    flags = Counter(
        key for item in missed for key, value in item["flags"].items() if value
    )
    return {
        "requested_cases": len(cases),
        "missed_targets": len(missed),
        "observed_nonexclusive_flag_counts": dict(sorted(flags.items())),
        "aliases_and_abbreviations": {
            "status": "NOT_ASSESSED",
            "reason": "Frozen case goals use complete canonical programme names",
        },
        "scope": (
            "Observed co-occurrences in missed target assessments. Filter exclusions "
            "use the existing catalogue query rules. A filter exclusion does not "
            "establish ineligibility. Raw invalid model prose was not retained. "
            "Blocked attempts without recorded IDs cannot identify the attempted ID."
        ),
        "cases": missed,
    }


def operational_summary(result: dict, cases: list[dict]) -> dict:
    raw = [
        run | {"error": run.get("error") or run.get("model_error")}
        for run in result["agent"]
    ]
    assisted = [run | {"recommendations": assisted_candidates(run)} for run in raw]
    case_runs = result["agent_cases"]
    baseline_targets = case_predictions(cases, result["baseline"])
    raw_final_targets = target_predictions(cases, case_runs, "recommendations")
    assisted_targets = target_predictions(cases, case_runs, "assisted")
    return {
        "baseline": operational_metrics(result["baseline"]),
        "raw_qwen": operational_metrics(raw),
        "qwen_with_deterministic_assistance": operational_metrics(assisted),
        "retention": retention_metrics(result["baseline"], raw),
        "named_targets": {
            "deterministic_baseline": {
                "requested_cases": len(cases),
                "targets_returned": len(baseline_targets),
                "recall": ratio(len(baseline_targets), len(cases)),
                "scope": "Full-catalogue deterministic assessments",
            },
            "raw_tool_assessment": named_recall(cases, case_runs, "assessments"),
            "raw_final_selection": named_recall(cases, case_runs, "recommendations"),
            "assisted_response": named_recall(cases, case_runs, "assisted"),
        },
        "case_operational": operational_metrics(
            [
                run | {"error": run.get("error") or run.get("model_error")}
                for run in case_runs
            ]
        ),
        "general_rounds": round_metrics(raw),
        "case_rounds": round_metrics(case_runs),
        "explicit_fallback_responses": sum(
            bool(run.get("fallback_recommendations")) for run in raw
        ),
        "case_explicit_fallback_responses": sum(
            bool(run.get("fallback_recommendations")) for run in case_runs
        ),
        "case_assistance_needed_requests": len(
            set(assisted_targets) - set(raw_final_targets)
        ),
    }


def compare_final(before: dict, after: dict, cases: list[dict]) -> dict:
    """Compare two runs over identical inputs and named-target populations."""
    validate_comparable(before, after)
    expected_cases = set(unique_index(cases, "id"))
    for result in (before, after):
        if set(unique_index(result["agent_cases"], "case_id")) != expected_cases:
            raise ValueError("Named-target benchmark population is incomplete")
    return {
        "schema_version": 2,
        "as_of": input_signature(after)[1],
        "input_hashes": input_signature(after)[0],
        "before": operational_summary(before, cases),
        "after": operational_summary(after, cases),
    }


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--before", type=Path, required=True)
    parser.add_argument("--after", type=Path, required=True)
    parser.add_argument("--output", type=Path, required=True)
    parser.add_argument("--miss-analysis", type=Path)
    arguments = parser.parse_args()
    before, after = read_json(arguments.before), read_json(arguments.after)
    cases = read_json(DATA / "eligibility_cases.json")["cases"]
    result = compare_final(before, after, cases)
    result["sources"] = {
        "before": arguments.before.as_posix(),
        "after": arguments.after.as_posix(),
    }
    write_checkpoint(arguments.output, result)
    if arguments.miss_analysis:
        analysis = analyze_misses(before, cases, read_json(CATALOGUE)["scholarships"])
        analysis["input_hashes"] = input_signature(before)[0]
        analysis["source_result"] = arguments.before.as_posix()
        write_checkpoint(arguments.miss_analysis, analysis)
    print(json.dumps(result["after"]["named_targets"], indent=2))


if __name__ == "__main__":
    main()
