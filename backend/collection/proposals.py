"""Bounded local proposal documents and explicit batch confirmation requests."""

import hashlib
import re
from datetime import UTC, date, datetime
from pathlib import Path
from typing import Annotated, Literal
from urllib.parse import urlsplit

from pydantic import (
    BaseModel,
    ConfigDict,
    Field,
    StringConstraints,
    field_validator,
    model_validator,
)

Decision = Literal["accepted", "rejected", "unresolved"]
MAX_BATCH_ITEMS = 160
MAX_BATCH_BODY = 2 * 1024 * 1024
MAX_PROPOSAL_FILE = 2 * 1024 * 1024

Identifier = Annotated[str, StringConstraints(pattern=r"^[a-f0-9]{64}$")]
FieldName = Annotated[str, StringConstraints(pattern=r"^[a-z_]{1,64}$")]
ReviewValue = (
    Annotated[str, StringConstraints(min_length=1, max_length=5000)]
    | Annotated[
        list[Annotated[str, StringConstraints(min_length=1, max_length=500)]],
        Field(min_length=1, max_length=100),
    ]
    | int
    | Annotated[float, Field(allow_inf_nan=False)]
)
Span = Annotated[str, StringConstraints(min_length=1, max_length=400)]
Rationale = Annotated[
    str, StringConstraints(strip_whitespace=True, min_length=1, max_length=2000)
]


class StrictModel(BaseModel):
    model_config = ConfigDict(extra="forbid", strict=True)


class Citation(StrictModel):
    source_url: Annotated[str, StringConstraints(max_length=2048)]
    retrieved_on: date
    quote: Span | None

    @field_validator("source_url")
    @classmethod
    def https_only(cls, value: str) -> str:
        parts = urlsplit(value)
        if (
            not value.startswith("https://")
            or not re.fullmatch(r"(?:[a-z0-9-]+\.)+[a-z]{2,63}", parts.hostname or "")
            or parts.username is not None
            or parts.password is not None
            or parts.port not in (None, 443)
            or any(char.isspace() or ord(char) < 32 for char in value)
            or "\\" in value
        ):
            raise ValueError("Citation must be an HTTPS source URL")
        return value

    @field_validator("retrieved_on")
    @classmethod
    def past_or_present(cls, value: date) -> date:
        if value > datetime.now(UTC).date():
            raise ValueError("Citation retrieval date is in the future")
        return value


class ResearchProposal(StrictModel):
    field: Annotated[str, StringConstraints(min_length=1, max_length=150)]
    decision: Decision
    value: ReviewValue | None
    rationale: Rationale
    citations: Annotated[list[Citation], Field(max_length=16)]


class FieldProposal(ResearchProposal):
    field: FieldName
    evidence: Annotated[list[Span], Field(max_length=8)]

    @model_validator(mode="after")
    def match_evidence(self):
        if self.decision == "accepted":
            if self.value is None or not self.evidence:
                raise ValueError("Acceptance needs a value and staged evidence")
        elif self.value is not None or self.evidence:
            raise ValueError("Only acceptance carries a value and staged evidence")
        return self


class DraftProposals(StrictModel):
    draft_id: Identifier
    name: Annotated[str, StringConstraints(min_length=1, max_length=300)]
    fields: Annotated[list[FieldProposal], Field(max_length=64)]
    research: Annotated[list[ResearchProposal], Field(max_length=64)]

    @model_validator(mode="after")
    def unique_fields(self):
        if len({entry.field for entry in self.fields}) != len(self.fields):
            raise ValueError("Duplicate proposal fields")
        return self


class ProposalDocument(StrictModel):
    drafts: Annotated[list[DraftProposals], Field(max_length=32)]

    @model_validator(mode="after")
    def unique_drafts(self):
        if len({entry.draft_id for entry in self.drafts}) != len(self.drafts):
            raise ValueError("Duplicate proposal drafts")
        return self


class ConfirmItem(StrictModel):
    draft_id: Identifier
    field: FieldName
    decision: Decision
    rationale: Rationale


class BatchConfirmation(StrictModel):
    revision: Identifier
    reviewer: Annotated[
        str, StringConstraints(strip_whitespace=True, min_length=1, max_length=100)
    ]
    confirm: Literal[True]
    items: Annotated[list[ConfirmItem], Field(min_length=1, max_length=MAX_BATCH_ITEMS)]

    @field_validator("confirm", mode="before")
    @classmethod
    def explicit_confirmation(cls, value):
        if value is not True:
            raise ValueError("Explicit confirmation is required")
        return value

    @model_validator(mode="after")
    def unique_choices(self):
        if len({(entry.draft_id, entry.field) for entry in self.items}) != len(
            self.items
        ):
            raise ValueError("Duplicate proposal selections")
        return self


def load_proposals(path: Path) -> tuple[str, ProposalDocument]:
    with path.open("rb") as handle:
        raw = handle.read(MAX_PROPOSAL_FILE + 1)
    if len(raw) > MAX_PROPOSAL_FILE:
        raise ValueError("The local proposal document is too large")
    return hashlib.sha256(raw).hexdigest(), ProposalDocument.model_validate_json(raw)
