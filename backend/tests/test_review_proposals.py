"""The local batch workflow is exercised with synthetic excerpts and databases."""

import hashlib
import json
from datetime import UTC, datetime

import pytest
from fastapi.testclient import TestClient

from backend.app.main import create_app
from backend.app.review_api import ReviewSettings
from backend.collection.extraction import DraftFields, ExtractionDraft
from backend.collection.review import stage

ORIGIN = "http://127.0.0.1:5173"
KEY = "synthetic-proposal-tests-no-real-operator-key"
AUTH = {"Authorization": f"Bearer {KEY}", "Origin": ORIGIN}
ENTRY = "/api/review/proposals"
SOURCE = "https://www.smaccs.eu/practical/scholarships/"
DISPUTED_SOURCE = "https://www.turkiyeburslari.gov.tr/fulltimeprograms"
DEGREE = "Approved master's courses are eligible."
STIPEND = "Living stipend: TRY 9500 monthly during academic terms."


@pytest.fixture
def prepared(tmp_path):
    queue = tmp_path / "queue.sqlite3"
    catalogue = tmp_path / "catalogue.sqlite3"
    file = tmp_path / "proposals.json"
    day = datetime.now(UTC).date()

    def draft(source):
        text = DEGREE + "\n" + STIPEND
        extraction = ExtractionDraft(
            official_source_url=source,
            retrieved_on=day,
            source_sha256=hashlib.sha256(text.encode()).hexdigest(),
            fields=DraftFields(),
        )
        return stage(queue, extraction, text, [], source_kind="manual")["draft_id"]

    first = draft(SOURCE)
    second = draft(DISPUTED_SOURCE)
    evidence = {
        "source_url": SOURCE,
        "retrieved_on": day.isoformat(),
        "quote": DEGREE,
    }
    stipend_link = {
        "source_url": DISPUTED_SOURCE,
        "retrieved_on": day.isoformat(),
        "quote": STIPEND,
    }
    document = {
        "drafts": [
            {
                "draft_id": first,
                "name": "Synthetic scholarship one",
                "fields": [
                    {
                        "field": "degree_level",
                        "decision": "accepted",
                        "value": "master",
                        "rationale": "The programme explicitly accepts this degree.",
                        "citations": [evidence],
                        "evidence": [DEGREE],
                    },
                    {
                        "field": "application_deadline",
                        "decision": "unresolved",
                        "value": None,
                        "rationale": "The staged source gives no deadline.",
                        "citations": [],
                        "evidence": [],
                    },
                ],
                "research": [
                    {
                        "field": "Degree evidence",
                        "decision": "accepted",
                        "value": "master",
                        "rationale": "External context remains a separate suggestion.",
                        "citations": [evidence],
                    }
                ],
            },
            {
                "draft_id": second,
                "name": "Synthetic scholarship two",
                "fields": [
                    {
                        "field": "living_stipend",
                        "decision": "accepted",
                        "value": STIPEND,
                        "rationale": "An exact span does not resolve the conflict.",
                        "citations": [stipend_link],
                        "evidence": [STIPEND],
                    },
                    {
                        "field": "additional_requirements",
                        "decision": "unresolved",
                        "value": None,
                        "rationale": "Available evidence is incomplete.",
                        "citations": [],
                        "evidence": [],
                    },
                ],
                "research": [],
            },
        ]
    }
    file.write_text(json.dumps(document), encoding="utf-8")
    settings = ReviewSettings(queue, KEY, origins=(ORIGIN,), proposal_file=file)
    app = create_app(catalogue, review_settings=settings)
    with TestClient(app, base_url=ORIGIN, client=("127.0.0.1", 54000)) as client:
        yield client, queue, file, document, first, second


def selection(draft_id, field="degree_level", decision="accepted"):
    return {
        "draft_id": draft_id,
        "field": field,
        "decision": decision,
        "rationale": "Reviewed by the synthetic test operator.",
    }


def plan(client):
    response = client.get(ENTRY, headers=AUTH)
    assert response.status_code == 200, response.text
    assert response.headers["cache-control"] == "no-store"
    return response.json()


def confirm(client, revision, *choices, **overrides):
    return client.post(
        ENTRY + "/confirm",
        headers=AUTH,
        json={
            "revision": revision,
            "reviewer": "Synthetic test reviewer",
            "confirm": True,
            "items": choices,
            **overrides,
        },
    )


def draft(client, draft_id):
    response = client.get("/api/review/drafts/" + draft_id, headers=AUTH)
    assert response.status_code == 200, response.text
    return response.json()


def test_proposals_empty_when_unconfigured(tmp_path):
    queue = tmp_path / "queue.sqlite3"
    queue.touch()
    app = create_app(
        tmp_path / "catalogue.sqlite3",
        review_settings=ReviewSettings(queue, KEY, origins=(ORIGIN,)),
    )
    with TestClient(app, base_url=ORIGIN, client=("127.0.0.1", 54000)) as client:
        assert plan(client) == {"revision": None, "drafts": []}


def test_preview_requires_access_and_is_read_only(prepared):
    client, queue, _, _, first, second = prepared
    before = queue.read_bytes()
    assert client.get(ENTRY).status_code == 401
    assert client.post(ENTRY + "/confirm", json={}).status_code == 401
    assert (
        client.get(ENTRY, headers={**AUTH, "Origin": "http://example.org"}).status_code
        == 403
    )
    proposals = plan(client)
    assert [item["draft_id"] for item in proposals["drafts"]] == [first, second]
    initial, disputed = proposals["drafts"]
    assert initial["fields"][0]["can_confirm"] is True
    assert initial["fields"][0]["citations"][0]["quote"] == DEGREE
    assert disputed["fields"][0]["can_confirm"] is False
    assert disputed["fields"][0]["can_override"] is True
    assert "Conflicting evidence" in disputed["fields"][0]["blocked_reason"]
    assert queue.read_bytes() == before


def test_explicit_confirmation_and_scrutinized_batch(prepared):
    client, queue, _, _, first, second = prepared
    payload = plan(client)
    revision = payload["revision"]
    original = queue.read_bytes()
    assert confirm(client, revision, selection(first), confirm=False).status_code == 422
    assert confirm(client, revision, selection(first), confirm=1).status_code == 422
    assert confirm(client, revision, selection(first), reviewer=" ").status_code == 422
    assert (
        confirm(client, revision, selection(first), selection(first)).status_code == 422
    )
    broken = confirm(
        client, revision, selection(first), selection(second, "living_stipend")
    )
    assert broken.status_code == 409
    assert queue.read_bytes() == original

    result = confirm(
        client,
        revision,
        selection(first),
        selection(second, "living_stipend", "unresolved"),
        selection(second, "additional_requirements", "rejected"),
    )
    assert result.status_code == 200, result.text
    assert result.json() == {"recorded": 3}
    first_record, second_record = draft(client, first), draft(client, second)
    assert (
        first_record["field_reviews"]["degree_level"]["reviewer"]
        == "Synthetic test reviewer"
    )
    assert first_record["field_reviews"]["degree_level"]["evidence"] == [DEGREE]
    assert second_record["field_reviews"]["living_stipend"]["decision"] == "unresolved"
    assert (
        second_record["field_reviews"]["additional_requirements"]["decision"]
        == "rejected"
    )
    for record in (first_record, second_record):
        assert record["state"] == "pending_review"
        assert not record["dashboard_approved"]
        assert record["published_id"] is None
        assert record["history"] == []
    assert client.get("/api/scholarships").json()["total"] == 0
    assert plan(client)["drafts"][0]["fields"][0]["can_confirm"] is False
    assert plan(client)["drafts"][0]["fields"][0]["can_override"] is False
    replay = confirm(
        client,
        revision,
        selection(first),
        selection(first, "application_deadline", "unresolved"),
    )
    assert replay.status_code == 409
    assert set(draft(client, first)["field_reviews"]) == {"degree_level"}


def test_stale_revision_and_misattributed_evidence_are_rejected(prepared):
    client, queue, file, document, first, _ = prepared
    initial = plan(client)["revision"]
    document["drafts"][0]["fields"][0]["citations"][0]["source_url"] = DISPUTED_SOURCE
    file.write_text(json.dumps(document), encoding="utf-8")
    before = queue.read_bytes()
    assert confirm(client, initial, selection(first)).status_code == 409
    current = plan(client)
    field = current["drafts"][0]["fields"][0]
    assert field["can_confirm"] is False
    assert "staged source" in field["blocked_reason"]
    assert confirm(client, current["revision"], selection(first)).status_code == 409
    assert queue.read_bytes() == before


def test_forged_value_and_no_evidence_accept_are_rejected(prepared):
    client, queue, _, _, first, _ = prepared
    before = queue.read_bytes()
    revision = plan(client)["revision"]
    forged = {**selection(first), "value": "bachelor"}
    assert confirm(client, revision, forged).status_code == 422
    assert (
        confirm(client, revision, selection(first, "application_deadline")).status_code
        == 409
    )
    assert queue.read_bytes() == before


def test_unsafe_citation_fails_closed(prepared):
    client, queue, file, document, _, _ = prepared
    before = queue.read_bytes()
    document["drafts"][0]["fields"][0]["citations"][0]["source_url"] = (
        "javascript:alert(1)"
    )
    file.write_text(json.dumps(document), encoding="utf-8")
    assert client.get(ENTRY, headers=AUTH).status_code == 409
    assert queue.read_bytes() == before
