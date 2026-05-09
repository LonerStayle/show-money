"""SourceAdapter Protocol + NormalizedItem dataclass.

Every external data source (seed JSON, DART OpenAPI, future RSS) implements
the same `fetch() -> list[NormalizedItem]` interface so that
`app.curation.upsert.upsert_items` can write them all uniformly through
`canonical_hash`-based idempotency.
"""
from dataclasses import dataclass
from datetime import datetime
from decimal import Decimal
from typing import Protocol, runtime_checkable


@dataclass(frozen=True)
class NormalizedItem:
    source_id: str
    title: str
    body: str
    category: str
    impact_amount: Decimal | None
    impact_unit: str
    cta_label: str
    cta_url: str
    published_at: datetime


@runtime_checkable
class SourceAdapter(Protocol):
    source_id: str

    async def fetch(self) -> list[NormalizedItem]: ...
