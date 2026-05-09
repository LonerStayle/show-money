"""Common upsert path for any SourceAdapter.

Idempotency key = (source_id, canonical_hash). cta_url HTTPS prefix is the
single chokepoint for every adapter (seed, DART, RSS) — keep it here so a new
adapter cannot bypass the whitelist.
"""
import hashlib
import logging

from sqlalchemy import select

from app.db import SessionLocal
from app.models import CurationItem
from app.sources.base import NormalizedItem

log = logging.getLogger("curation.upsert")

ALLOWED_URL_PREFIXES = ("https://",)


def _canonical_hash(title: str, body: str) -> str:
    return hashlib.sha256(f"{title}\n{body}".encode("utf-8")).hexdigest()


def _validate_cta_url(url: str) -> str:
    if not isinstance(url, str) or not url.startswith(ALLOWED_URL_PREFIXES):
        raise ValueError(
            f"cta_url must start with one of {ALLOWED_URL_PREFIXES}, got: {url!r}"
        )
    return url


async def upsert_items(items: list[NormalizedItem]) -> int:
    """Insert items not already present (by source_id + canonical_hash).

    Returns count of newly inserted rows.
    """
    inserted = 0
    async with SessionLocal() as session:
        for item in items:
            try:
                cta_url = _validate_cta_url(item.cta_url)
            except ValueError as exc:
                log.error("rejecting item %r: %s", item.title, exc)
                continue

            canonical = _canonical_hash(item.title, item.body)
            existing = (
                await session.execute(
                    select(CurationItem).where(
                        CurationItem.source_id == item.source_id,
                        CurationItem.canonical_hash == canonical,
                    )
                )
            ).scalar_one_or_none()
            if existing is not None:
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
            inserted += 1
        await session.commit()

    log.info("upsert: inserted=%d total=%d", inserted, len(items))
    return inserted
