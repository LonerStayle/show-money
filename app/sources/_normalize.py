"""Common NormalizedItem builder helper (cycle 4 A1 3/3).

raw dict → NormalizedItem 변환 시 모든 어댑터가 거치는 공통 검증/변환 단계를
한 곳에 묶는다. cycle 4 a2 (`app/curation/normalize.py`) 와 협력 — 본 모듈은
adapter 측 helper, normalize.py 는 chokepoint (cta_url + summary + category).
"""
import logging
from datetime import datetime, timezone
from decimal import Decimal

from app.sources.base import NormalizedItem

log = logging.getLogger("sources._normalize")


def to_normalized_item(
    *,
    source_id: str,
    title: str,
    body: str,
    category: str,
    cta_label: str,
    cta_url: str | None,
    published_at: datetime | None = None,
    impact_amount: Decimal | None = None,
    impact_unit: str = "KRW",
) -> NormalizedItem | None:
    """Build a NormalizedItem with strict validation. Returns None on rejection.

    Rejection conditions (caller must skip None):
    - cta_url is None or empty (어댑터 단계에서 normalize_cta_url 통과 못함)
    - title or body empty
    """
    if not cta_url:
        log.error(
            "to_normalized_item rejected: cta_url empty source=%s title=%r",
            source_id,
            title,
        )
        return None
    if not title or not body:
        log.error("to_normalized_item rejected: empty title/body source=%s", source_id)
        return None

    return NormalizedItem(
        source_id=source_id,
        title=title,
        body=body,
        category=category,
        impact_amount=impact_amount,
        impact_unit=impact_unit,
        cta_label=cta_label,
        cta_url=cta_url,
        published_at=published_at or datetime.now(tz=timezone.utc),
    )
