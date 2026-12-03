"""Load and validate AI-judge labels for metrics that lack existing gold labels.

Every row in ``evaluation/ai_judge`` was produced by an AI model acting as a
judge. No human reviewed these labels. Rows the judge could not decide carry
``not_determinable`` and are excluded from metric denominators.
"""

import csv
import hashlib
from datetime import date
from pathlib import Path
from urllib.parse import urlsplit

ROOT = Path(__file__).resolve().parents[2]
JUDGE_DIR = ROOT / "evaluation" / "ai_judge"
ANNOTATOR = "claude-opus-5.5 (AI judge)"
NOT_DETERMINABLE = "not_determinable"
CONFIDENCE = ("high", "medium", "low")
MAX_RATIONALE = 700

SCHEMAS = {
    "eligibility": (
        "eligibility.csv",
        (
            "case_id",
            "profile_id",
            "scholarship_name",
            "label",
            "confidence",
            "rationale",
            "evidence_url",
            "annotator",
            "judged_on",
        ),
        ("eligible", "ineligible", "needs_verification", NOT_DETERMINABLE),
        ("case_id",),
    ),
    "relevance": (
        "relevance.csv",
        (
            "profile_id",
            "scholarship_name",
            "label",
            "confidence",
            "rationale",
            "evidence_url",
            "annotator",
            "judged_on",
        ),
        ("relevant", "not_relevant", NOT_DETERMINABLE),
        ("profile_id", "scholarship_name"),
    ),
    "citations": (
        "citations.csv",
        (
            "scholarship_name",
            "field",
            "claim_value",
            "source_url",
            "label",
            "confidence",
            "rationale",
            "evidence_accessed_on",
            "annotator",
            "judged_on",
        ),
        ("supported", "unsupported", NOT_DETERMINABLE),
        ("scholarship_name", "field", "claim_value", "source_url"),
    ),
}


class JudgeLabelError(ValueError):
    """Raised when an AI-judge label file is malformed."""


def _https(value: str) -> bool:
    try:
        parsed = urlsplit(value)
        _ = parsed.port
    except ValueError:
        return False
    return parsed.scheme == "https" and bool(parsed.hostname) and not parsed.username


def _past_date(value: str, column: str, where: str, today: date) -> None:
    try:
        parsed = date.fromisoformat(value)
    except ValueError as error:
        raise JudgeLabelError(f"{where}: {column} must be an ISO date") from error
    if parsed > today:
        raise JudgeLabelError(f"{where}: {column} is in the future")


def read_labels(
    kind: str, directory: Path = JUDGE_DIR, *, today: date | None = None
) -> list[dict]:
    """Read one label file, rejecting unknown columns, values and duplicates."""
    filename, columns, labels, key = SCHEMAS[kind]
    today = today or date.today()
    path = directory / filename
    with path.open(encoding="utf-8-sig", newline="") as handle:
        reader = csv.DictReader(handle)
        if tuple(reader.fieldnames or ()) != columns:
            raise JudgeLabelError(f"{filename}: columns must be {', '.join(columns)}")
        rows = list(reader)
    seen = set()
    for number, row in enumerate(rows, 2):
        where = f"{filename}:{number}"
        if any(value is None for value in row.values()):
            raise JudgeLabelError(f"{where}: incomplete row")
        row.update({name: value.strip() for name, value in row.items()})
        if row["label"] not in labels:
            raise JudgeLabelError(f"{where}: unknown label {row['label']!r}")
        if row["confidence"] not in CONFIDENCE:
            raise JudgeLabelError(f"{where}: confidence must be high, medium or low")
        if row["annotator"] != ANNOTATOR:
            raise JudgeLabelError(f"{where}: annotator must be {ANNOTATOR!r}")
        if not 0 < len(row["rationale"]) <= MAX_RATIONALE:
            raise JudgeLabelError(f"{where}: rationale must be 1-{MAX_RATIONALE} chars")
        url = row.get("evidence_url") or row.get("source_url")
        if not url or not all(_https(part) for part in url.split()):
            raise JudgeLabelError(f"{where}: evidence must be HTTPS official URLs")
        _past_date(row["judged_on"], "judged_on", where, today)
        if "evidence_accessed_on" in row:
            _past_date(
                row["evidence_accessed_on"], "evidence_accessed_on", where, today
            )
        identity = tuple(row[name] for name in key)
        if not all(identity) or identity in seen:
            raise JudgeLabelError(f"{where}: missing or duplicate key {identity}")
        seen.add(identity)
    return rows


def load_judge(directory: Path = JUDGE_DIR, *, today: date | None = None) -> dict:
    return {kind: read_labels(kind, directory, today=today) for kind in SCHEMAS}


def label_hashes(directory: Path = JUDGE_DIR) -> dict[str, str]:
    """Hash label files with normalized newlines so checkouts compare equally."""
    hashes = {}
    for filename, *_ in SCHEMAS.values():
        content = (directory / filename).read_bytes().removeprefix(b"\xef\xbb\xbf")
        normalized = content.replace(b"\r\n", b"\n").replace(b"\r", b"\n")
        hashes[f"evaluation/ai_judge/{filename}"] = hashlib.sha256(
            normalized
        ).hexdigest()
    return hashes
