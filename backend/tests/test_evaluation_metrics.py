"""Metric regressions use explicit synthetic annotations, never official facts."""

import pytest

from backend.evaluation.metrics import (
    annotation_support,
    citation_key,
    citation_metrics,
    classification_metrics,
    extraction_metrics,
    precision_at_3,
)


def example(identifier, fields, annotation_status="source_checked"):
    return {
        "id": identifier,
        "expected_fields": fields,
        "annotation_status": annotation_status,
    }


def test_classification_reports_accuracy_class_mix_and_per_class_results():
    result = classification_metrics(
        {"C1": "ineligible", "C2": "ineligible", "C3": "needs_verification"},
        {"C1": "ineligible", "C2": "needs_verification", "C3": "needs_verification"},
    )
    assert result["accuracy"] == pytest.approx(2 / 3)
    assert result["class_mix"] == {
        "eligible": 0,
        "ineligible": 2,
        "needs_verification": 1,
    }
    assert result["classes_without_labels"] == ["eligible"]
    ineligible = result["per_class"]["ineligible"]
    assert (ineligible["precision"], ineligible["recall"]) == (1, 0.5)
    unknown = result["per_class"]["needs_verification"]
    assert (unknown["precision"], unknown["recall"]) == (0.5, 1)
    assert result["per_class"]["eligible"]["recall"] is None
    assert result["balanced_accuracy"] == pytest.approx(0.75)
    assert result["target_achieved"] is False


def test_missing_prediction_is_in_the_denominator_and_confusion_matrix():
    result = classification_metrics(
        {"C1": "eligible", "C2": "ineligible"}, {"C1": "eligible"}
    )
    assert result["accuracy"] == result["prediction_coverage"] == 0.5
    assert result["confusion_matrix"]["ineligible"]["missing_or_invalid"] == 1


def test_perfect_classification_meets_the_target():
    labels = {"C1": "eligible", "C2": "ineligible", "C3": "needs_verification"}
    result = classification_metrics(labels, dict(labels))
    assert result["accuracy"] == 1 and result["target_achieved"] is True
    assert result["per_class"]["eligible"]["f1"] == 1


def test_classification_without_labels_has_no_accuracy_value():
    result = classification_metrics({}, {})
    assert result["accuracy"] is result["prediction_coverage"] is None
    assert result["target_achieved"] is None


def test_classification_rejects_labels_outside_the_engine_classes():
    with pytest.raises(ValueError, match="three engine classes"):
        classification_metrics({"C1": "not_determinable"}, {})


def test_extraction_wrong_values_count_false_positive_and_false_negative():
    result = extraction_metrics(
        [example("E1", {"minimum_ielts_overall": 6.5, "tuition_covered": True})],
        {
            "E1": {
                "minimum_ielts_overall": 7.0,
                "tuition_covered": True,
                "minimum_gpa": 3.0,
            }
        },
    )
    assert (result["tp"], result["fp"], result["fn"]) == (1, 2, 1)
    assert result["precision"] == pytest.approx(1 / 3)
    assert result["recall"] == 0.5
    assert result["f1"] == 0.4
    assert result["target_achieved"] is False


def test_null_slots_are_not_positive_claims_but_false_is():
    result = extraction_metrics(
        [example("E1", {"minimum_gpa": None, "tuition_covered": False})],
        {"E1": {"minimum_gpa": None, "tuition_covered": False}},
    )
    assert result["gold_assertions"] == result["predicted_assertions"] == 1
    assert result["tp"] == 1 and result["f1"] == 1
    assert result["target_achieved"] is True


def test_unknown_strings_are_unsupported_non_null_assertions():
    result = extraction_metrics(
        [example("E1", {"minimum_ielts_overall": 6.5, "minimum_gpa": None})],
        {"E1": {"minimum_ielts_overall": "unknown", "minimum_gpa": "unknown"}},
    )
    assert (result["tp"], result["fp"], result["fn"]) == (0, 2, 1)
    assert result["precision"] == result["recall"] == result["f1"] == 0


def test_boolean_and_number_are_distinct_extraction_values():
    result = extraction_metrics(
        [example("E1", {"tuition_covered": True, "stipend_amount": 1400})],
        {"E1": {"tuition_covered": 1, "stipend_amount": 1400.0}},
    )
    assert (result["tp"], result["fp"], result["fn"]) == (1, 1, 1)


def test_malformed_extraction_counts_all_expected_assertions_as_missed():
    result = extraction_metrics(
        [example("E1", {"minimum_ielts_overall": 6.5})], {"E1": "not JSON"}
    )
    assert result["precision"] is None
    assert result["recall"] == result["f1"] == 0
    assert result["predicted_examples"] == 0 and result["fn"] == 1


def test_unchecked_annotations_do_not_produce_a_perfect_extraction_score():
    result = extraction_metrics(
        [example("E1", {"minimum_ielts_overall": 6.5}, "provisional")],
        {"E1": {"minimum_ielts_overall": 6.5}},
    )
    assert result["examples"] == 0 and result["excluded_examples"] == 1
    assert result["precision"] is result["recall"] is result["f1"] is None
    assert result["target_achieved"] is None


def recommendations(profile, *names):
    return {
        "profile_id": profile,
        "recommendations": [{"scholarship_name": name} for name in names],
    }


THREE = {("P01", name): True for name in ("A", "B", "C")}


def test_precision_scores_relevance_without_requiring_eligibility():
    result = precision_at_3([recommendations("P01", "A", "B", "C")], THREE)
    assert result["precision_at_3"] == 1 and result["target_achieved"] is True
    assert result["scored_profiles"] == 1


def test_precision_denominator_stays_three_for_a_short_list():
    result = precision_at_3([recommendations("P01", "A")], THREE)
    assert result["precision_at_3"] == pytest.approx(1 / 3)
    assert result["target_achieved"] is False


def test_repeated_recommendation_does_not_count_as_three_hits():
    result = precision_at_3([recommendations("P01", "A", "A", "A")], THREE)
    assert result["precision_at_3"] == pytest.approx(1 / 3)


def test_profiles_without_three_relevant_are_excluded_but_lower_bounded():
    labels = {("P01", "A"): True, ("P01", "B"): False}
    result = precision_at_3([recommendations("P01", "A", "B")], labels)
    assert result["precision_at_3"] is None and result["scored_profiles"] == 0
    assert result["excluded_profiles"] == {"fewer_than_three_relevant": 1}
    assert result["all_profiles_precision_at_3"] == pytest.approx(1 / 3)


def test_undetermined_slot_excludes_profile_and_counts_as_miss_in_lower_bound():
    labels = THREE | {("P01", "D"): None}
    result = precision_at_3([recommendations("P01", "A", "B", "D")], labels)
    assert result["precision_at_3"] is None
    assert result["excluded_profiles"] == {"undetermined_slot": 1}
    assert result["all_profiles_precision_at_3"] == pytest.approx(2 / 3)


def test_empty_selection_scores_zero_when_three_relevant_exist():
    result = precision_at_3([recommendations("P01")], THREE)
    assert result["precision_at_3"] == 0


def test_unjudged_returned_record_is_rejected():
    with pytest.raises(ValueError, match="no relevance label"):
        precision_at_3([recommendations("P01", "Z")], THREE)


def test_duplicate_profile_runs_are_rejected():
    with pytest.raises(ValueError, match="one recommendation run"):
        precision_at_3([recommendations("P01"), recommendations("P01")], THREE)


def citation_example(support="supported", annotation_status="source_checked"):
    return {
        "scholarship_name": "Fictional Award",
        "source_url": "https://example.org/fictional",
        "annotation_status": annotation_status,
        "claims": [
            {"field": "funding_type", "value": "fully_funded", "support": support}
        ],
    }


def citation_fact(source_url="https://example.org/fictional"):
    return {
        "scholarship_name": "Fictional Award",
        "source_url": source_url,
        "field": "funding_type",
        "value": "fully_funded",
    }


def test_citation_link_presence_is_separate_from_claim_support():
    facts = [citation_fact(), citation_fact("https://example.org/other")]
    result = citation_metrics(facts, annotation_support([citation_example()]))
    assert result["citation_coverage"] == 1 and result["target_achieved"] is True
    assert result["supported_claims"] == 1
    assert result["unlabelled_claims"] == 1
    assert result["citation_support_rate"] == 1
    assert result["fully_supported_share"] == 0.5


def test_unsupported_and_undetermined_citations_are_counted_separately():
    key = citation_key(
        "Fictional Award", "funding_type", "fully_funded", "https://example.org/a"
    )
    other = citation_key(
        "Fictional Award", "funding_type", "fully_funded", "https://example.org/b"
    )
    result = citation_metrics(
        [
            citation_fact("https://example.org/a"),
            citation_fact("https://example.org/b"),
        ],
        {key: "unsupported", other: "not_determinable"},
    )
    assert result["citation_support_rate"] == 0
    assert result["unsupported_claims"] == result["not_determinable_claims"] == 1
    assert result["decided_share"] == 0.5


@pytest.mark.parametrize(
    "url",
    [
        None,
        "",
        "http://example.org",
        "javascript:alert(1)",
        "https://u:p@example.org",
        "https://example.org:bad",
    ],
)
def test_malformed_or_non_https_references_do_not_count_as_citations(url):
    result = citation_metrics([citation_fact(url)], {})
    assert result["linked_claims"] == 0
    assert result["citation_coverage"] == 0
    assert result["target_achieved"] is False


def test_empty_citation_sample_has_no_perfect_score():
    result = citation_metrics([], {})
    assert result["citation_coverage"] is result["citation_support_rate"] is None
    assert result["target_achieved"] is None


def test_unresolved_or_unchecked_annotations_supply_no_support_label():
    assert annotation_support([citation_example("unresolved")]) == {}
    assert annotation_support([citation_example(annotation_status="provisional")]) == {}


def test_conflicting_claim_support_annotations_are_rejected():
    with pytest.raises(ValueError, match="Conflicting"):
        annotation_support(
            [citation_example("supported"), citation_example("unsupported")]
        )
