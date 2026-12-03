"""Build the seven-programme batch proposal file from local review evidence."""

import argparse
import json
import re
import sqlite3
from collections import Counter
from contextlib import closing
from pathlib import Path

from backend.collection.dashboard import REVIEW_FIELDS, _blocked, _verified_value
from backend.collection.extraction import ExtractionDraft
from backend.collection.proposals import ProposalDocument

WORK = Path(".local-run/collection")
ARCHIVE = WORK / "phase-08c"
WORKSHEET = ARCHIVE / "scholarship_evidence_review_worksheet.md"
MANIFEST = WORK / "phase-08e-pending/manifest.json"
OUTPUT = WORK / "batch-review-proposals.json"
FIELD_RESEARCH = {
    "scholarship_name": ("Programme name",),
    "university_or_provider": ("Provider",),
    "destination_country": ("Destination",),
    "degree_level": ("Degree",),
    "eligible_study_fields": ("Eligible fields",),
    "funding_type": ("Funding type",),
    "funding_amount": ("Funding amount",),
    "tuition_coverage": ("Funding type",),
    "living_stipend": ("Funding amount",),
    "application_cycle": ("Application cycle",),
    "application_deadline": ("Application deadline",),
    "eligible_nationalities": ("Nationality",),
    "gpa_requirement": ("GPA or academic",),
    "minimum_gpa": ("GPA or academic",),
    "gpa_scale": ("GPA or academic",),
    "language_requirement": ("English or language",),
    "minimum_ielts": ("English or language",),
    "prior_degree_requirement": ("Prior degree",),
    "additional_requirements": ("Work experience", "Return obligation"),
    "notes": ("Application cycle", "Application deadline"),
}
MULTI_SOURCE_QUOTES = {
    ("CH4", "CH3"): ("CH4", "CH4"),
    ("CH1", "CH5"): ("CH5",),
    ("OX1", "OX2", "OX5"): ("OX2",),
    ("UC1", "UC2"): ("UC2",),
    ("UC2", "UC3"): ("UC2",),
    ("UC2", "UC4"): ("UC2",),
    ("UC1", "UC2", "UC5"): ("UC2",),
    ("IT1", "IT2"): ("IT1",),
    ("IT1", "IT3"): ("IT1",),
    ("TR2", "TR3"): ("TR2",),
    ("TR1", "TR2"): ("TR2",),
    ("TR1", "TR5"): ("TR1",),
    ("TR7", "TR1"): ("TR7",),
    ("TR1", "TR5", "TR6"): ("TR1", "TR5", "TR6"),
    ("TR4", "TR1"): ("TR4", "TR4"),
    ("TR8", "TR11"): ("TR8",),
    ("AD4", "AD5"): ("AD4",),
    ("AD1", "AD4"): ("AD4",),
    ("AD2", "AD4"): ("AD4",),
    ("AD1", "AD5"): ("AD5",),
    ("MC3", "MC5", "MC6"): ("MC5", "MC5", "MC3"),
    ("MC1", "MC4"): ("MC4",),
    ("MC3", "MC4"): ("MC3",),
    ("MC4", "MC7"): ("MC4",),
}
SUPPLEMENTAL_FIELDS = {
    "chevening-kz.txt": ("university_or_provider", "application_cycle"),
    "clarendon.txt": ("application_deadline",),
    "uca-cambridge.txt": ("university_or_provider",),
    "maeci-italy.txt": ("destination_country",),
    "turkiye.txt": ("funding_type", "tuition_coverage"),
    "adb-jsp.txt": ("university_or_provider",),
    "mccall-macbain.txt": ("application_deadline",),
}

# These are short spans checked on the named official pages on November 29.
# Supplemental corroboration is displayed separately and never used to accept
# a field from a different archived evidence scope.
CROSSCHECKS = {
    "chevening-kz.txt": {
        "Degree": ("CH1", "one-year taught master's courses in the UK."),
        "Application cycle": ("CH1", "Closed for applications"),
    },
    "clarendon.txt": {
        "Application deadline": ("OX2", "no separate scholarship application forms"),
    },
    "uca-cambridge.txt": {
        "Return obligation": ("UC1", "subject to suitable employment being available"),
    },
    "maeci-italy.txt": {
        "Application deadline": ("IT1", "14:00 (Italian time) on March 26th 2026."),
    },
    "turkiye.txt": {
        "Funding amount": ("TR1", "Master’s: 9.500 TL"),
        "Application deadline": ("TR2", "10 January – 20 February 2026"),
    },
    "adb-jsp.txt": {
        "Degree": ("AD1", "approved master’s course at a Designated Institution"),
        "Work experience": ("AD1", "two (2) years of full-time professional"),
        "Return obligation": ("AD1", "return and work in your home country"),
    },
    "mccall-macbain.txt": {
        "Application cycle": ("MC4", "Applications for Summer/Fall 2027 are closed."),
    },
}
CONFLICTING_FUNDING = {"turkiye.txt", "mccall-macbain.txt"}
CHEVENING_DEGREE = "Look for eligible one-year taught master's courses in the UK."
MAECI_NAME = "Scholarships to Study in Italy – 2026/2027 Academic Year"
MAECI_DEADLINE = "14:00 (Italian time) on March 26th 2026."
CLARENDON_TUITION = "Clarendon scholarships cover course fees"
ADB_DEGREE = "approved master’s course at a Designated Institution"
ADB_TUITION = "Full tuition fees"
UCA_NAME = "University of Central Asia Cambridge Scholarship"
MCCALL_NAME = "McCall MacBain Scholarship"
STAGED_VALUES = {
    "chevening-kz.txt": {
        "scholarship_name": ("Chevening in Kazakhstan", "Chevening in Kazakhstan"),
        "destination_country": (["UK"], CHEVENING_DEGREE),
        "degree_level": ("master", CHEVENING_DEGREE),
    },
    "clarendon.txt": {
        "scholarship_name": ("Clarendon Fund", "Clarendon Fund"),
        "tuition_coverage": (CLARENDON_TUITION, CLARENDON_TUITION),
    },
    "uca-cambridge.txt": {
        "scholarship_name": (UCA_NAME, UCA_NAME),
        # The archived list lacks the founding-state priority. Keep the full
        # nationalities and priority in research until they can be linked.
    },
    "maeci-italy.txt": {
        "scholarship_name": (MAECI_NAME, MAECI_NAME),
        "destination_country": (["Italy"], MAECI_NAME),
        "application_cycle": ("2026/2027", MAECI_NAME),
        "application_deadline": ("2026-03-26", MAECI_DEADLINE),
    },
    "turkiye.txt": {
        "scholarship_name": (
            "Graduate Scholarship Program",
            "Graduate Scholarship Program",
        ),
        "destination_country": (
            ["Türkiye"],
            "natural sciences and engineering at prestigious universities in Türkiye",
        ),
    },
    "adb-jsp.txt": {
        "scholarship_name": (
            "ADB-Japan Scholarship Program",
            "ADB-Japan Scholarship Program",
        ),
        "degree_level": ("master", ADB_DEGREE),
        "tuition_coverage": (ADB_TUITION, ADB_TUITION),
        "funding_type": (
            "fully_funded",
            "Full tuition fees\nMonthly subsistence allowance (including housing)",
        ),
        # The archived country example is not the full eligible nationality set.
    },
    "mccall-macbain.txt": {
        "scholarship_name": (MCCALL_NAME, MCCALL_NAME),
        "application_cycle": (
            "2027",
            "Applications open June 1, 2026 for the 2027 cohort.",
        ),
    },
}
CHEVENING_RATIONALES = {
    "degree_level": (
        "The official source explicitly supports one-year taught master's courses "
        "in the United Kingdom."
    ),
    "destination_country": (
        "The official source explicitly identifies the UK as the study destination."
    ),
    "university_or_provider": (
        "The current staged excerpt does not independently identify the "
        "scholarship provider."
    ),
}


def citation(url, day, quote=None):
    return {"source_url": url, "retrieved_on": str(day), "quote": quote}


def unique_citations(citations):
    return list(
        {
            (entry["source_url"], entry["retrieved_on"], entry["quote"]): entry
            for entry in citations
        }.values()
    )


def parse_research(body, urls, day, filename):
    decisions = {"Accept": "accepted", "Unresolved": "unresolved"}
    lines = re.findall(
        r"^\| ([^|]+) \| (Accept|Unresolved) \| (.+) \|$", body, re.MULTILINE
    )
    if len(lines) != 15 or len({line[0] for line in lines}) != 15:
        raise ValueError(
            "Expected 15 individually named worksheet fields per programme"
        )
    result = []
    for field, decision, note in lines:
        match = re.match(r"`([^`]+)`[.,]?\s*", note)
        keys = tuple(re.findall(r"\[([A-Z]+\d+)\]", note))
        if not match or not keys:
            raise ValueError(f"Missing proposed value or citations for {field}")
        rationale = re.sub(r"\s*\[[A-Z]+\d+\]", "", note[match.end() :]).strip()
        quotes = re.findall(r"“([^”]+)”", rationale)
        quote_keys = (
            keys * len(quotes)
            if len(keys) == 1
            else MULTI_SOURCE_QUOTES.get(keys, ())
            if quotes
            else ()
        )
        if len(quote_keys) != len(quotes):
            raise ValueError(f"Worksheet quote association needs review for {field}")
        if not set(quote_keys) <= set(keys):
            raise ValueError(
                f"Quote source is outside the worksheet field citations for {field}"
            )
        evidence = [
            citation(urls[key], day, quote)
            for key, quote in zip(quote_keys, quotes, strict=True)
        ]
        evidence.extend(
            citation(urls[key], day) for key in keys if key not in quote_keys
        )
        if field in CROSSCHECKS[filename]:
            key, quote = CROSSCHECKS[filename][field]
            evidence.append(citation(urls[key], "2026-11-29", quote))
        if filename == "mccall-macbain.txt" and field == "Funding amount":
            evidence.extend(
                citation(urls["MC5"], "2026-11-29", quote) for quote in quotes[:2]
            )
        if filename == "turkiye.txt" and field == "Funding amount":
            evidence.append(citation(urls["TR6"], "2026-11-29", quotes[2]))
            rationale = (
                "The full-time programme page and YTB overview still differ. "
                "The Turkish URL now redirects to the English page. Its prior "
                "6,500 TL wording is retained with the worksheet retrieval date. "
                + rationale
            )
        result.append(
            {
                "field": field,
                "decision": decisions[decision],
                "value": None if match[1] == "null" else match[1],
                "rationale": rationale,
                "citations": unique_citations(evidence),
            }
        )
    rejection = re.search(r"^\*\*Suggested Reject\*\* (.+)$", body, re.MULTILINE)
    if not rejection:
        raise ValueError("Missing contradicted-claim section")
    rejection_keys = re.findall(r"\[([A-Z]+\d+)\]", rejection[1])
    rejection_urls = [urls[key] for key in rejection_keys]
    rejection_evidence = [
        item
        for entry in result
        for item in entry["citations"]
        if item["source_url"] in rejection_urls and item["retrieved_on"] == "2026-11-29"
    ]
    rejection_evidence.extend(citation(url, day) for url in rejection_urls)
    result.append(
        {
            "field": "Contradicted claims",
            "decision": "rejected",
            "value": None,
            "rationale": re.sub(r"\s*\[[A-Z]+\d+\]", "", rejection[1]).strip(),
            "citations": unique_citations(rejection_evidence),
        }
    )
    return result


def field_proposals(row, draft, research, supplemental, pending_text):
    filename = supplemental["file"]
    text = row["source_text"]
    draft.validate_source(text)
    supplemental_blocks = (
        ("funding_amount", "living_stipend") if filename in CONFLICTING_FUNDING else ()
    )
    blocked = _blocked(row, draft, supplemental_blocks)
    lookup = {entry["field"]: entry for entry in research}
    result = []
    for field, labels in FIELD_RESEARCH.items():
        references = [item for label in labels for item in lookup[label]["citations"]]
        if field in SUPPLEMENTAL_FIELDS[filename]:
            references.extend(
                citation(draft.official_source_url, supplemental["retrieved_on"], line)
                for line in pending_text.splitlines()
                if line.strip()
            )
        proposed = STAGED_VALUES[filename].get(field)
        evidence = []
        value = None
        if proposed and field not in blocked:
            candidate, span = proposed
            try:
                value = _verified_value(field, candidate, (span,), text)
            except ValueError:
                rationale = (
                    "The archived wording does not meet the field's evidence checks. "
                    "Use the separately cited official material for reference."
                )
            else:
                evidence = [span]
                rationale = (
                    "The archived official excerpt supports this exact field value."
                )
                references.insert(
                    0, citation(draft.official_source_url, draft.retrieved_on, span)
                )
        elif field in blocked:
            rationale = (
                "A source conflict is unresolved. Keep the candidate values separate."
            )
        else:
            rationale = (
                "The archived excerpt leaves this field incomplete. "
                "Review the separately cited official material."
            )
        if value is None:
            rationale += " " + " ".join(lookup[label]["rationale"] for label in labels)
        if filename == "chevening-kz.txt":
            rationale = CHEVENING_RATIONALES.get(field, rationale)
        if value is not None and field == "application_cycle":
            rationale = (
                "The archived source identifies this cycle. Retain it as a dated "
                "cycle. The official references establish its closed status."
            )
        # Preserve candidate archive spans even when they cannot be accepted.
        claim = getattr(draft.fields, field, None)
        if value is None and claim is not None:
            references.insert(
                0, citation(draft.official_source_url, draft.retrieved_on, claim.quote)
            )
        result.append(
            {
                "field": field,
                "decision": "accepted" if value is not None else "unresolved",
                "value": value,
                "evidence": evidence,
                "rationale": rationale,
                "citations": unique_citations(references),
            }
        )
    return result


def prepare(queue, worksheet, manifest):
    sheet = worksheet.read_text(encoding="utf-8")
    sections = re.findall(r"^## [1-7]\. ([^\n]+)\n(.*?)(?=^## |\Z)", sheet, re.M | re.S)
    day = re.search(r"\*\*Reference review date\*\* (\d{4}-\d{2}-\d{2})", sheet)
    if len(sections) != 7 or not day or set(FIELD_RESEARCH) != REVIEW_FIELDS:
        raise ValueError(
            "Worksheet or dashboard fields changed. Review the mappings first."
        )
    urls = dict(re.findall(r"^\[([A-Z]+\d+)\]: (https://\S+)$", sheet, re.M))
    items = json.loads(manifest.read_text(encoding="utf-8"))["sources"]
    by_id = {entry["original_draft_id"]: entry for entry in items}
    if len(items) != 7 or len(by_id) != 7:
        raise ValueError("Expected seven unique supplemental draft mappings")
    drafts = []
    with closing(
        sqlite3.connect(queue.resolve().as_uri() + "?mode=ro", uri=True)
    ) as db:
        db.row_factory = sqlite3.Row
        for name, body in sections:
            draft_id_match = re.search(r"^Draft `([a-f0-9]{64})`", body, re.M)
            if not draft_id_match:
                raise ValueError(f"Missing draft identifier for {name}")
            draft_id = draft_id_match[1]
            supplemental = by_id.pop(draft_id)
            filename = supplemental["file"]
            row = db.execute("SELECT * FROM drafts WHERE id=?", (draft_id,)).fetchone()
            if row is None:
                raise ValueError(f"Staged draft not found for {name}")
            draft = ExtractionDraft.model_validate_json(row["draft"])
            if (
                str(draft.official_source_url) != supplemental["official_source_url"]
                or filename not in SUPPLEMENTAL_FIELDS
                or supplemental["collector_policy_dry_run"] != "manual"
                or supplemental["status"] != "pending_manual_review"
            ):
                raise ValueError(
                    f"Supplemental evidence provenance mismatch for {name}"
                )
            pending_text = (manifest.parent / filename).read_text(encoding="utf-8")
            research = parse_research(body, urls, day[1], filename)
            fields = field_proposals(row, draft, research, supplemental, pending_text)
            drafts.append(
                {
                    "draft_id": draft_id,
                    "name": name,
                    "fields": fields,
                    "research": research,
                }
            )
    return ProposalDocument.model_validate_json(json.dumps({"drafts": drafts}))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--queue", type=Path, default=ARCHIVE / "review.sqlite3")
    parser.add_argument("--worksheet", type=Path, default=WORKSHEET)
    parser.add_argument("--manifest", type=Path, default=MANIFEST)
    parser.add_argument("--output", type=Path, default=OUTPUT)
    args = parser.parse_args()
    if args.output.suffix != ".json":
        parser.error("Output must be a new JSON file")
    document = prepare(args.queue, args.worksheet, args.manifest)
    with args.output.open("x", encoding="utf-8", newline="\n") as output:
        output.write(document.model_dump_json(indent=2) + "\n")
    for index, draft in enumerate(document.drafts, start=1):
        counts = Counter(item.decision for item in draft.fields)
        supported, unresolved = counts["accepted"], counts["unresolved"]
        print(f"{index}. {supported} supported, {unresolved} unresolved")
    print(args.output.resolve())


if __name__ == "__main__":
    main()
