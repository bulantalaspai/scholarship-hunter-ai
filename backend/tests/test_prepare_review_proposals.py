import hashlib
from datetime import date

from backend.collection.extraction import DraftFields, ExtractionDraft
from scripts.prepare_review_proposals import (
    CHEVENING_DEGREE,
    FIELD_RESEARCH,
    STAGED_VALUES,
    citation,
    field_proposals,
    parse_research,
)

SOURCE = "https://example.org/programme"


def proposals(filename, text, supplemental="Supplemental evidence."):
    draft = ExtractionDraft(
        official_source_url=SOURCE,
        retrieved_on=date(2026, 11, 25),
        source_sha256=hashlib.sha256(text.encode()).hexdigest(),
        fields=DraftFields(),
    )
    rows = {
        label: dict(
            field=label,
            rationale="External research is for the reviewer to corroborate.",
            citations=[citation("https://example.org/secondary", "2026-11-28")],
        )
        for labels in FIELD_RESEARCH.values()
        for label in labels
    }
    inputs = {"file": filename, "retrieved_on": "2026-11-28"}
    row = {"source_text": text, "comparison": '{"conflicts":[]}'}
    return {
        item["field"]: item
        for item in field_proposals(
            row, draft, list(rows.values()), inputs, supplemental
        )
    }


def test_only_archived_spans_make_fields_accepted():
    fields = proposals("chevening-kz.txt", CHEVENING_DEGREE)
    assert set(fields) == set(FIELD_RESEARCH)
    assert fields["degree_level"]["value"] == "master"
    assert fields["destination_country"]["value"] == ["UK"]
    assert fields["destination_country"]["evidence"] == [CHEVENING_DEGREE]
    assert fields["destination_country"]["citations"][0] == citation(
        SOURCE, "2026-11-25", CHEVENING_DEGREE
    )
    assert fields["university_or_provider"]["decision"] == "unresolved"
    assert fields["university_or_provider"]["evidence"] == []
    assert (
        citation(SOURCE, "2026-11-28", "Supplemental evidence.")
        in (fields["university_or_provider"]["citations"])
    )
    outside_archive = proposals(
        "chevening-kz.txt", "No degree is stated here.", CHEVENING_DEGREE
    )
    assert outside_archive["degree_level"]["decision"] == "unresolved"


def test_conflicting_funding_does_not_become_accepted(monkeypatch):
    span = "The allowance is GBP 1,500 per month."
    monkeypatch.setitem(
        STAGED_VALUES, "mccall-macbain.txt", {"living_stipend": (span, span)}
    )
    field = proposals("mccall-macbain.txt", span)["living_stipend"]
    assert field["decision"] == "unresolved"
    assert field["value"] is None
    assert "conflict is unresolved" in field["rationale"]


def test_research_separates_quote_source_unresolved_and_contradictions():
    labels = dict.fromkeys(
        label for values in FIELD_RESEARCH.values() for label in values
    )
    rows = [
        f"| {label} | Unresolved | `null`. Evidence missing. [OX1] |"
        for label in labels
        if label != "Application deadline"
    ]
    rows.append(
        "| Application deadline | Unresolved | `null` for a universal date. "
        "Oxford states “no separate scholarship application forms”. [OX1] [OX2] [OX5] |"
    )
    rows.append("**Suggested Reject** the claim of a separate application. [OX2]")
    urls = {key: f"https://example.org/{key}" for key in ("OX1", "OX2", "OX5")}
    research = parse_research("\n".join(rows), urls, "2026-11-28", "clarendon.txt")
    assert len(research) == 16
    deadline = next(
        item for item in research if item["field"] == "Application deadline"
    )
    assert {
        (item["source_url"], item["retrieved_on"])
        for item in deadline["citations"]
        if item["quote"] is not None
    } == {(urls["OX2"], "2026-11-28"), (urls["OX2"], "2026-11-29")}
    assert deadline["decision"] == "unresolved" and deadline["value"] is None
    assert research[-1]["decision"] == "rejected"
