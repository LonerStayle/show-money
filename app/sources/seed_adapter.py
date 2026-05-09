"""SeedAdapter — read static `seeds/hello_curation.json`, normalize for upsert.

This wraps cycle 1 seed logic in the cycle 2 SourceAdapter shape so the
scheduler can treat seed and (future) DART/RSS the same way.
"""
import json
import logging
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from app.sources.base import NormalizedItem, SourceAdapter

log = logging.getLogger("seed_adapter")

DEFAULT_SEED_PATH = Path(__file__).resolve().parent.parent.parent / "seeds" / "hello_curation.json"


def _normalize_impact(raw: object) -> Decimal | None:
    if raw is None:
        return None
    try:
        value = Decimal(str(raw))
    except Exception:
        return None
    return value if value > 0 else None


class SeedAdapter(SourceAdapter):
    source_id: str = "seed"

    def __init__(self, path: Path = DEFAULT_SEED_PATH) -> None:
        self.path = path

    async def fetch(self) -> list[NormalizedItem]:
        if not self.path.exists():
            log.warning("seed file not found: %s", self.path)
            return []

        raw_items = json.loads(self.path.read_text(encoding="utf-8"))
        out: list[NormalizedItem] = []
        for item in raw_items:
            try:
                normalized = NormalizedItem(
                    source_id=item.get("source_id", self.source_id),
                    title=item["title"],
                    body=item["body"],
                    category=item["category"],
                    impact_amount=_normalize_impact(item.get("impact_amount")),
                    impact_unit=item.get("impact_unit", "KRW"),
                    cta_label=item["cta_label"],
                    cta_url=item["cta_url"],
                    published_at=datetime.fromisoformat(item["published_at"]),
                )
            except (KeyError, ValueError) as exc:
                log.error("seed item rejected (%s): %s", exc, item)
                continue
            out.append(normalized)
        return out
