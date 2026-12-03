"""Evaluation counts with explicit denominators.

Labels are supplied independently of predictions. Every label used here was
produced by an AI annotator (the Phase 6B gold set or the AI judge); no human
annotations exist. Items an annotator could not decide are excluded and counted.
"""

import json
from collections import Counter
from urllib.parse import urlsplit

STATUSES = ("eligible", "ineligible", "needs_verification")
SUPPORT_LABELS = ("supported", "unsupported", "not_determinable")
TARGETS = {
    "eligibility_accuracy": 0.90,
    "extraction_f1": 0.85,
    "precision_at_3": 0.80,
    "citation_coverage": 1.0,
}


def _ratio(numerator: int, denominator: int) -> float | None:
    return numerator / denominator if denominator else None


def _unique_ids(items: list[dict]) -> None:
    identifiers = [item["id"] for item in items]
    if len(set(identifiers)) != len(identifiers):
        raise ValueError("Evaluation IDs must be unique")


def classification_metrics(labels: dict[str, str], predictions: dict) -> dict:
    """Score every labelled case, counting absent predictions as incorrect.

    Per-class precision uses only labelled cases. A class without labelled
    cases has no recall and is listed in ``classes_without_labels``.
    """
    if any(value not in STATUSES for value in labels.values()):
        raise ValueError("Eligibility labels must use the three engine classes")
    confusion = {
        expected: {**dict.fromkeys(STATUSES, 0), "missing_or_invalid": 0}
        for expected in STATUSES
    }
    correct = predicted = 0
    for identifier, expected in labels.items():
        actual = predictions.get(identifier)
        if actual not in STATUSES:
            actual = "missing_or_invalid"
        else:
            predicted += 1
        confusion[expected][actual] += 1
        correct += actual == expected
    class_mix = Counter(labels.values())
    per_class = {}
    for status in STATUSES:
        tp = confusion[status][status]
        predicted_as = sum(confusion[expected][status] for expected in STATUSES)
        precision = _ratio(tp, predicted_as)
        recall = _ratio(tp, class_mix[status])
        per_class[status] = {
            "labelled": class_mix[status],
            "predicted": predicted_as,
            "correct": tp,
            "precision": precision,
            "recall": recall,
            "f1": (
                2 * precision * recall / (precision + recall)
                if precision and recall
                else (0.0 if precision is not None and recall is not None else None)
            ),
        }
    recalls = [item["recall"] for item in per_class.values() if item["labelled"]]
    accuracy = _ratio(correct, len(labels))
    return {
        "labelled_cases": len(labels),
        "predicted_cases": predicted,
        "correct": correct,
        "accuracy": accuracy,
        "balanced_accuracy": sum(recalls) / len(recalls) if recalls else None,
        "prediction_coverage": _ratio(predicted, len(labels)),
        "class_mix": {status: class_mix[status] for status in STATUSES},
        "classes_without_labels": [s for s in STATUSES if not class_mix[s]],
        "per_class": per_class,
        "confusion_matrix": confusion,
        "target": TARGETS["eligibility_accuracy"],
        "target_achieved": (
            accuracy >= TARGETS["eligibility_accuracy"]
            if accuracy is not None
            else None
        ),
    }


def _value_key(value: object) -> tuple:
    # JSON numbers compare by value, while boolean assertions remain distinct.
    if isinstance(value, bool):
        return "boolean", value
    if isinstance(value, int | float):
        return "number", value
    if isinstance(value, str):
        return "string", value
    return "other", json.dumps(value, sort_keys=True, ensure_ascii=False)


def _assertions(fields: dict) -> set[tuple]:
    return {
        (name, _value_key(value)) for name, value in fields.items() if value is not None
    }


def extraction_metrics(examples: list[dict], predictions: dict) -> dict:
    """Micro-average exact (slot, value) pairs in source-checked excerpts.

    A wrong value produces both a false positive and a false negative. All
    unsupported non-null slots count as false positives, including extra keys.
    """
    _unique_ids(examples)
    checked = [
        example
        for example in examples
        if example.get("annotation_status") == "source_checked"
    ]
    tp = fp = fn = predicted = 0
    for example in checked:
        expected = _assertions(example["expected_fields"])
        result = predictions.get(example["id"])
        predicted += isinstance(result, dict)
        observed = _assertions(result) if isinstance(result, dict) else set()
        tp += len(expected & observed)
        fp += len(observed - expected)
        fn += len(expected - observed)
    f1 = _ratio(2 * tp, 2 * tp + fp + fn) if tp + fn else None
    return {
        "examples": len(checked),
        "excluded_examples": len(examples) - len(checked),
        "predicted_examples": predicted,
        "gold_assertions": tp + fn,
        "predicted_assertions": tp + fp,
        "tp": tp,
        "fp": fp,
        "fn": fn,
        "precision": _ratio(tp, tp + fp),
        "recall": _ratio(tp, tp + fn),
        "f1": f1,
        "target": TARGETS["extraction_f1"],
        "target_achieved": f1 >= TARGETS["extraction_f1"] if f1 is not None else None,
    }


def precision_at_3(
    runs: list[dict], relevance: dict[tuple[str, str], bool | None]
) -> dict:
    """Relevance-only Precision@3 over profiles with three relevant opportunities.

    ``relevance`` maps (profile ID, programme name) to True, False or None
    (not determinable). The denominator is always three, so short lists are
    penalised. A profile is scored when its judged pool holds at least three
    relevant programmes and every returned top-three record has a determinate
    label. With a small pool this condition favours profiles whose results are
    all relevant, so ``all_profiles_precision_at_3`` also scores every profile,
    counting empty and undetermined slots as not relevant (a lower bound).
    """
    positives = Counter(key[0] for key, value in relevance.items() if value is True)
    profiles = []
    identifiers = set()
    for run in runs:
        identifier = run["profile_id"]
        if identifier in identifiers:
            raise ValueError("Each profile must have one recommendation run")
        identifiers.add(identifier)
        names = []
        for item in run["recommendations"][:3]:
            if item["scholarship_name"] not in names:
                names.append(item["scholarship_name"])
        labels = [relevance.get((identifier, name), "unjudged") for name in names]
        if "unjudged" in labels:
            raise ValueError(f"Returned record for {identifier} has no relevance label")
        hits = sum(value is True for value in labels)
        undetermined = sum(value is None for value in labels)
        enough = positives[identifier] >= 3
        status = (
            "scored"
            if enough and not undetermined
            else "fewer_than_three_relevant"
            if not enough
            else "undetermined_slot"
        )
        profiles.append(
            {
                "profile_id": identifier,
                "relevant_opportunities_in_pool": positives[identifier],
                "returned_slots": len(run["recommendations"][:3]),
                "distinct_returned": len(names),
                "relevant_hits": hits,
                "undetermined_slots": undetermined,
                "precision_at_3": hits / 3 if status == "scored" else None,
                "lower_bound_precision_at_3": hits / 3,
                "status": status,
            }
        )
    scored = [item["precision_at_3"] for item in profiles if item["status"] == "scored"]
    bounded = [item["lower_bound_precision_at_3"] for item in profiles]
    value = sum(scored) / len(scored) if scored else None
    return {
        "profiles": profiles,
        "profiles_with_three_relevant": sum(positives[i] >= 3 for i in identifiers),
        "scored_profiles": len(scored),
        "excluded_profiles": Counter(
            item["status"] for item in profiles if item["status"] != "scored"
        ),
        "precision_at_3": value,
        "all_profiles_precision_at_3": sum(bounded) / len(bounded) if bounded else None,
        "all_profiles": len(bounded),
        "target": TARGETS["precision_at_3"],
        "target_achieved": value >= TARGETS["precision_at_3"]
        if value is not None
        else None,
    }


def _https_reference(value: object) -> bool:
    if not isinstance(value, str):
        return False
    try:
        parsed = urlsplit(value)
        _ = parsed.port  # Access validates port syntax without a network request.
        return (
            parsed.scheme == "https"
            and bool(parsed.hostname)
            and parsed.username is None
            and parsed.password is None
        )
    except ValueError:
        return False


def citation_key(name: str, field: str, value: object, source_url: str | None):
    return name, field, _value_key(value), source_url


def annotation_support(examples: list[dict]) -> dict[tuple, str]:
    """Read decided claim support from source-checked excerpt annotations."""
    labels = {}
    for example in examples:
        if example.get("annotation_status") != "source_checked":
            continue
        for claim in example.get("claims", []):
            if claim["support"] not in {"supported", "unsupported"}:
                continue
            key = citation_key(
                example["scholarship_name"],
                claim["field"],
                claim["value"],
                example["source_url"],
            )
            if labels.get(key, claim["support"]) != claim["support"]:
                raise ValueError("Conflicting citation support annotations")
            labels[key] = claim["support"]
    return labels


def citation_metrics(facts: list[dict], support: dict[tuple, str]) -> dict:
    """Measure HTTPS reference presence and labelled claim/source support.

    ``support`` maps ``citation_key`` tuples to supported, unsupported or
    not_determinable. Claims without any label are counted as ``unlabelled``.
    """
    if any(value not in SUPPORT_LABELS for value in support.values()):
        raise ValueError("Unknown citation support label")
    counts = Counter()
    for fact in facts:
        counts["linked"] += _https_reference(fact.get("source_url"))
        key = citation_key(
            fact["scholarship_name"],
            fact["field"],
            fact["value"],
            fact.get("source_url"),
        )
        counts[support.get(key, "unlabelled")] += 1
    decided = counts["supported"] + counts["unsupported"]
    coverage = _ratio(counts["linked"], len(facts))
    return {
        "claims": len(facts),
        "linked_claims": counts["linked"],
        "supported_claims": counts["supported"],
        "unsupported_claims": counts["unsupported"],
        "not_determinable_claims": counts["not_determinable"],
        "unlabelled_claims": counts["unlabelled"],
        "citation_coverage": coverage,
        "citation_support_rate": _ratio(counts["supported"], decided),
        "fully_supported_share": _ratio(counts["supported"], len(facts)),
        "decided_share": _ratio(decided, len(facts)),
        "target": TARGETS["citation_coverage"],
        "target_achieved": coverage == 1.0 if coverage is not None else None,
        "scope": "Emitted programme names and published funding labels",
    }
