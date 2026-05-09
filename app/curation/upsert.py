"""Common upsert path for any SourceAdapter.

Idempotency key = (source_id, canonical_hash). cta_url HTTPS prefix is the
single chokepoint for every adapter (seed, DART, RSS) — keep it here so a new
adapter cannot bypass the whitelist.
"""
import hashlib
import logging
from collections import defaultdict

from sqlalchemy import select

from app.curation.normalize import normalize_cta_url
from app.db import SessionLocal
from app.models import CurationItem
from app.sources.base import NormalizedItem

log = logging.getLogger("curation.upsert")

# cycle 4 a2 (AC-4.3): cta_url 화이트리스트는 normalize.py chokepoint 단일화.
# wrapper 함수는 cycle 3 의 ValueError 계약 호환을 위해 유지.
ALLOWED_URL_PREFIXES = ("https://",)


def _canonical_hash(title: str, body: str) -> str:
    return hashlib.sha256(f"{title}\n{body}".encode("utf-8")).hexdigest()


def _validate_cta_url(url: str) -> str:
    cleaned = normalize_cta_url(url)
    if cleaned is None:
        raise ValueError(
            f"cta_url failed normalize_cta_url whitelist (https + no path traversal): {url!r}"
        )
    return cleaned


async def upsert_items(items: list[NormalizedItem]) -> int:
    """Insert items not already present (by source_id + canonical_hash).

    Uses a bulk SELECT per source_id group to avoid N+1 queries.
    Returns count of newly inserted rows.
    """
    if not items:
        log.info("upsert: inserted=0 total=0")
        return 0

    # Step 1: Validate cta_url and compute canonical_hash for all items first
    validated: list[tuple[NormalizedItem, str, str]] = []  # (item, cta_url, canonical_hash)
    for item in items:
        try:
            cta_url = _validate_cta_url(item.cta_url)
        except ValueError as exc:
            log.error("rejecting item %r: %s", item.title, exc)
            continue
        canonical = _canonical_hash(item.title, item.body)
        validated.append((item, cta_url, canonical))

    if not validated:
        log.info("upsert: inserted=0 total=%d", len(items))
        return 0

    # Step 2: Group validated items by source_id
    by_source: dict[str, list[tuple[NormalizedItem, str, str]]] = defaultdict(list)
    for item, cta_url, canonical in validated:
        by_source[item.source_id].append((item, cta_url, canonical))

    inserted = 0
    async with SessionLocal() as session:
        # Step 3: For each source_id, single bulk SELECT to find existing hashes
        for source_id, group in by_source.items():
            hashes = [canonical for _, _, canonical in group]
            rows = await session.execute(
                select(CurationItem.canonical_hash).where(
                    CurationItem.source_id == source_id,
                    CurationItem.canonical_hash.in_(hashes),
                )
            )
            existing_hashes: set[str] = {row[0] for row in rows}

            # Step 4: Add only items whose (source_id, canonical_hash) is not in existing set.
            # H1 fix (cycle 3 QA): existing_hashes 가 batch 내 새로 추가된 hash 도 누적 — DB 에 없는 동일 hash 가
            # 같은 입력 list 에 중복으로 들어와도 1회만 add 되도록 차단.
            for item, cta_url, canonical in group:
                if canonical in existing_hashes:
                    continue
                row = CurationItem(
                    source_id=item.source_id,
                    title=item.title,
                    body=item.body,
                    category=item.category,
                    impact_amount=item.impact_amount,
                    impact_unit=item.impact_unit,
                    cta_label=item.cta_label,
                    cta_url=cta_url,
                    canonical_hash=canonical,
                    published_at=item.published_at,
                )
                session.add(row)
                existing_hashes.add(canonical)
                inserted += 1

        # Step 5: Single commit
        await session.commit()

    log.info("upsert: inserted=%d total=%d", inserted, len(items))
    return inserted
