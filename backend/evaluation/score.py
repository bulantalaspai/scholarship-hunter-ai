"""Score an evaluation run: every proposal metric from one command.

python -m backend.evaluation.score --run RUN [--before BEFORE] --output OUTPUT

Labels come from two AI-produced sources and no human annotations:
the Phase 6B "verified_gold" labels in ``evaluation/data`` (written by an AI
research assistant) and AI-judge labels in ``evaluation/ai_judge``. A fresh
real-model run (``python -m backend.evaluation.run --real-model``) is scored by
this module automatically; this command re-scores saved runs and compares them.
"""

import argparse
import json
from collections import Counter
from pathlib import Path

from backend.evaluation.ai_judge import (
    ANNOTATOR,
    JUDGE_DIR,
    NOT_DETERMINABLE,
    label_hashes,
    load_judge,
)
from backend.evaluation.final import operational_summary, target_predictions
from backend.evaluation.metrics import (
    STATUSES,
    TARGETS,
    annotation_support,
    citation_key,
    citation_metrics,
    classification_metrics,
    extraction_metrics,
    precision_at_3,
)
from backend.evaluation.reliability import (
    assisted_candidates,
    input_signature,
    validate_comparable,
)
from backend.evaluation.run import (
    DATA,
    INPUT_FILES,
    ROOT,
    case_predictions,
    file_hashes,
    operational_metrics,
    output_facts,
    read_json,
    write_checkpoint,
)

GOLD = "phase6b_ai_gold"
JUDGE = "ai_judge"
METHODS = (
    "deterministic_baseline",
    "raw_qwen",
    "qwen_with_deterministic_assistance",
)
PROVENANCE = (
    "All labels were produced by AI, not humans. The Phase 6B 'verified_gold' "
    "labels were written by an AI research assistant from official sources; the "
    f"remaining labels were written by {ANNOTATOR}. No human validation was done."
)


def eligibility_labels(cases: list[dict], judged: list[dict]) -> dict:
    definitions = {case["id"]: case for case in cases}
    labels, sources = {}, {}
    for case in cases:
        if case["label_status"] == "verified_gold":
            if case.get("expected_status") not in STATUSES:
                raise ValueError(f"Gold case {case['id']} lacks a class")
            labels[case["id"]], sources[case["id"]] = case["expected_status"], GOLD
    undetermined = []
    for row in judged:
        case = definitions.get(row["case_id"])
        if (
            case is None
            or case["profile_id"] != row["profile_id"]
            or case["scholarship_name"] != row["scholarship_name"]
        ):
            raise ValueError(f"AI-judge row does not match case {row['case_id']}")
        if row["case_id"] in labels:
            raise ValueError(f"Case {row['case_id']} already has a gold label")
        if row["label"] == NOT_DETERMINABLE:
            undetermined.append(row["case_id"])
            continue
        labels[row["case_id"]], sources[row["case_id"]] = row["label"], JUDGE
    unlabelled = sorted(set(definitions) - set(labels) - set(undetermined))
    return {
        "labels": labels,
        "sources": sources,
        "not_determinable": sorted(undetermined),
        "unlabelled": unlabelled,
    }


def relevance_labels(judgments: list[dict], judged: list[dict]) -> dict:
    labels, sources = {}, {}
    for item in judgments:
        if item["label_status"] == "verified_gold" and isinstance(
            item.get("relevant"), bool
        ):
            key = item["profile_id"], item["scholarship_name"]
            labels[key], sources[key] = item["relevant"], GOLD
    for row in judged:
        key = row["profile_id"], row["scholarship_name"]
        if key in labels:
            raise ValueError(f"Relevance pair {key} already has a gold label")
        labels[key] = {"relevant": True, "not_relevant": False}.get(row["label"])
        sources[key] = JUDGE
    return {"labels": labels, "sources": sources}


def citation_support(examples: list[dict], judged: list[dict]) -> dict:
    labels = annotation_support(examples)
    sources = dict.fromkeys(labels, GOLD)
    for row in judged:
        key = citation_key(
            row["scholarship_name"], row["field"], row["claim_value"], row["source_url"]
        )
        if key in labels:
            raise ValueError(f"Citation pair {key[:2]} already has a gold label")
        labels[key], sources[key] = row["label"], JUDGE
    return {"labels": labels, "sources": sources}


def method_runs(result: dict) -> dict[str, list[dict]]:
    raw = [
        run | {"error": run.get("error") or run.get("model_error")}
        for run in result["agent"]
    ]
    return {
        "deterministic_baseline": result["baseline"],
        "raw_qwen": raw,
        "qwen_with_deterministic_assistance": [
            run | {"recommendations": assisted_candidates(run)} for run in raw
        ],
    }


def _source_counts(sources: dict, keys) -> dict:
    counts = Counter(sources[key] for key in keys if key in sources)
    return {GOLD: counts[GOLD], JUDGE: counts[JUDGE]}


def score_eligibility(result: dict, cases: list[dict], labelled: dict) -> dict:
    labels, sources = labelled["labels"], labelled["sources"]
    predictions = {
        "deterministic_baseline": case_predictions(cases, result["baseline"]),
        "raw_qwen": target_predictions(cases, result["agent_cases"], "assessments"),
        "qwen_with_deterministic_assistance": target_predictions(
            cases, result["agent_cases"], "assisted"
        ),
    }
    methods = {}
    for name, predicted in predictions.items():
        methods[name] = classification_metrics(labels, predicted) | {
            "by_label_source": {
                source: classification_metrics(
                    {
                        key: value
                        for key, value in labels.items()
                        if sources[key] == source
                    },
                    predicted,
                )
                for source in (GOLD, JUDGE)
            }
        }
    return {
        "cases": len(cases),
        "labelled_cases": len(labels),
        "label_sources": _source_counts(sources, labels),
        "not_determinable_cases": labelled["not_determinable"],
        "unlabelled_cases": labelled["unlabelled"],
        "methods": methods,
        "scope": (
            "Named-programme cases. Raw Qwen uses its own tool assessments; "
            "missing target assessments count as incorrect."
        ),
    }


def score_relevance(runs: dict[str, list[dict]], labelled: dict) -> dict:
    labels, sources = labelled["labels"], labelled["sources"]
    pooled = {
        (run["profile_id"], item["scholarship_name"])
        for method in runs.values()
        for run in method
        for item in run["recommendations"][:3]
    }
    values = Counter(labels[key] for key in pooled if key in labels)
    return {
        "judged_pool_pairs": len(pooled),
        "pool_label_sources": _source_counts(sources, pooled),
        "pool_labels": {
            "relevant": values[True],
            "not_relevant": values[False],
            "not_determinable": values[None],
        },
        "methods": {
            name: precision_at_3(method, labels) for name, method in runs.items()
        },
        "scope": (
            "Relevance only: field, funding preference, nationality and goal fit, "
            "and a call that is not closed on the assessment date. Pooled judging "
            "over the top three of all scored runs and methods."
        ),
    }


def score_citations(runs: dict[str, list[dict]], labelled: dict) -> dict:
    labels, sources = labelled["labels"], labelled["sources"]
    methods = {}
    for name, method in runs.items():
        facts = output_facts(method)
        keys = {
            citation_key(
                fact["scholarship_name"],
                fact["field"],
                fact["value"],
                fact["source_url"],
            )
            for fact in facts
        }
        methods[name] = citation_metrics(facts, labels) | {
            "unique_claim_source_pairs": len(keys),
            "pair_label_sources": _source_counts(sources, keys),
        }
    return {"methods": methods}


def _targets(metrics: dict) -> dict:
    eligibility = metrics["eligibility_accuracy"]["methods"]
    relevance = metrics["precision_at_3"]["methods"]
    citations = metrics["citations"]["methods"]
    extraction = metrics["extraction_f1"]
    return {
        "eligibility_accuracy": {
            "target": TARGETS["eligibility_accuracy"],
            "labels": "Phase 6B AI gold + AI judge",
            "methods": {
                name: {
                    "value": item["accuracy"],
                    "achieved": item["target_achieved"],
                }
                for name, item in eligibility.items()
            },
        },
        "extraction_f1": {
            "target": TARGETS["extraction_f1"],
            "labels": "Phase 6B AI source annotations",
            "methods": {
                "qwen_excerpt_extraction": {
                    "value": extraction.get("f1"),
                    "achieved": extraction.get("target_achieved"),
                }
            },
        },
        "precision_at_3": {
            "target": TARGETS["precision_at_3"],
            "labels": "AI judge + Phase 6B AI gold negatives",
            "methods": {
                name: {
                    "value": item["precision_at_3"],
                    "achieved": item["target_achieved"],
                    "scored_profiles": item["scored_profiles"],
                }
                for name, item in relevance.items()
            },
        },
        "precision_at_3_all_profiles": {
            "target": TARGETS["precision_at_3"],
            "labels": "AI judge + Phase 6B AI gold negatives",
            "methods": {
                name: {
                    "value": item["all_profiles_precision_at_3"],
                    "achieved": item["all_profiles_precision_at_3"]
                    >= TARGETS["precision_at_3"]
                    if item["all_profiles_precision_at_3"] is not None
                    else None,
                    "scored_profiles": item["all_profiles"],
                }
                for name, item in relevance.items()
            },
        },
        "citation_coverage": {
            "target": TARGETS["citation_coverage"],
            "labels": "None needed (HTTPS link presence)",
            "methods": {
                name: {
                    "value": item["citation_coverage"],
                    "achieved": item["target_achieved"],
                }
                for name, item in citations.items()
            },
        },
        "citation_support": {
            "target": "manual check in the proposal; all claims supported",
            "labels": "Phase 6B AI source annotations + AI judge",
            "methods": {
                name: {
                    "value": item["citation_support_rate"],
                    "achieved": item["supported_claims"] == item["claims"]
                    if item["claims"]
                    else None,
                }
                for name, item in citations.items()
            },
        },
    }


def score_run(
    result: dict,
    *,
    cases: list[dict],
    examples: list[dict],
    judgments: list[dict],
    judge: dict,
) -> dict:
    """Compute every metric for one run. Agent metrics need a real-model run."""
    real = result.get("signature", {}).get("real_model", True)
    if not real:
        return {
            "label_provenance": PROVENANCE,
            "real_model": False,
            "baseline_operational": operational_metrics(result["baseline"]),
            "status": "NOT_RUN",
            "reason": "Real-model experiments were not run; use --real-model.",
        }
    runs = method_runs(result)
    extracted = {item["example_id"]: item["fields"] for item in result["extraction"]}
    metrics = {
        "label_provenance": PROVENANCE,
        "real_model": True,
        "eligibility_accuracy": score_eligibility(
            result, cases, eligibility_labels(cases, judge["eligibility"])
        ),
        "extraction_f1": extraction_metrics(examples, extracted)
        | {"scope": "Qwen excerpt probe on 12 short official-source excerpts"},
        "precision_at_3": score_relevance(
            runs, relevance_labels(judgments, judge["relevance"])
        ),
        "citations": score_citations(
            runs, citation_support(examples, judge["citations"])
        ),
        "agent_benchmarks": operational_summary(result, cases),
    }
    metrics["proposal_targets"] = _targets(metrics)
    return metrics


def _headline(metrics: dict) -> dict:
    targets = metrics["proposal_targets"]
    agent = metrics["agent_benchmarks"]
    named = agent["named_targets"]
    return {
        **{
            f"{metric}.{method}": item["value"]
            for metric, entry in targets.items()
            for method, item in entry["methods"].items()
        },
        "general.raw_qwen.recommendation_coverage": agent["raw_qwen"][
            "recommendation_coverage"
        ],
        "general.raw_qwen.budget_stops": agent["raw_qwen"]["budget_stops"],
        "general.raw_qwen.p95_latency_seconds": agent["raw_qwen"][
            "p95_latency_seconds"
        ],
        "named.raw_tool_assessment_recall": named["raw_tool_assessment"]["recall"],
        "named.raw_final_selection_recall": named["raw_final_selection"]["recall"],
        "named.assisted_response_recall": named["assisted_response"]["recall"],
        "named.budget_stops": agent["case_operational"]["budget_stops"],
        "named.tool_success_rate": agent["case_operational"]["tool_success_rate"],
    }


def compare(before: dict, after: dict) -> dict:
    old, new = _headline(before), _headline(after)
    return {
        key: {
            "before": old[key],
            "after": new[key],
            "change": new[key] - old[key]
            if isinstance(new[key], int | float) and isinstance(old[key], int | float)
            else None,
        }
        for key in new
    }


def _agent_code_matches(result: dict) -> bool:
    recorded = result.get("signature", {}).get("implementation", {})
    agent = {
        name: digest
        for name, digest in recorded.items()
        if name.startswith("backend/app/") or name.endswith("programme_aliases.json")
    }
    return bool(agent) and agent == file_hashes([ROOT / name for name in agent])


def score_files(run_path: Path, before_path: Path | None, judge_dir: Path) -> dict:
    run = read_json(run_path)
    if input_signature(run)[0] != file_hashes(INPUT_FILES):
        raise ValueError("Local catalogue or evaluation data differ from the run")
    cases = read_json(DATA / "eligibility_cases.json")["cases"]
    examples = read_json(DATA / "source_annotations.json")["examples"]
    judgments = read_json(DATA / "relevance_judgments.json")["judgments"]
    judge = load_judge(judge_dir)
    context = {
        "cases": cases,
        "examples": examples,
        "judgments": judgments,
        "judge": judge,
    }
    output = {
        "schema_version": 2,
        "as_of": input_signature(run)[1],
        "input_hashes": input_signature(run)[0],
        "label_hashes": label_hashes(judge_dir),
        "label_provenance": PROVENANCE,
        "run": {
            "path": run_path.as_posix(),
            "started_at_utc": run.get("started_at_utc"),
            "git_base_commit": run.get("git_base_commit"),
            "ollama_version": run["signature"].get("ollama_version"),
            "model_digest": run["signature"].get("model_digest"),
            "agent_code_matches_current": _agent_code_matches(run),
            "metrics": score_run(run, **context),
        },
    }
    if before_path is not None:
        before = read_json(before_path)
        validate_comparable(before, run)
        before_metrics = score_run(before, **context)
        output["before"] = {
            "path": before_path.as_posix(),
            "started_at_utc": before.get("started_at_utc"),
            "git_base_commit": before.get("git_base_commit"),
            "ollama_version": before["signature"].get("ollama_version"),
            "model_digest": before["signature"].get("model_digest"),
            "agent_code_matches_current": _agent_code_matches(before),
            "metrics": before_metrics,
        }
        output["comparison"] = compare(before_metrics, output["run"]["metrics"])
    return output


def main() -> None:
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--run", type=Path, required=True)
    parser.add_argument("--before", type=Path)
    parser.add_argument("--judge-dir", type=Path, default=JUDGE_DIR)
    parser.add_argument("--output", type=Path, required=True)
    arguments = parser.parse_args()
    result = score_files(arguments.run, arguments.before, arguments.judge_dir)
    write_checkpoint(arguments.output, result)
    print(json.dumps(result["run"]["metrics"]["proposal_targets"], indent=2))


if __name__ == "__main__":
    main()
