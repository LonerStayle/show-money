import hashlib
import json
import logging
from datetime import datetime
from decimal import Decimal
from pathlib import Path

from sqlalchemy import select

from app.db import SessionLocal
from app.models import CurationItem


def _canonical_hash(title: str, body: str) -> str:
    return hashlib.sha256(f"{title}\n{body}".encode("utf-8")).hexdigest()


def _normalize_impact(raw: object) -> Decimal | None:
    if raw is None:
        return None
    try:
        value = Decimal(str(raw))
    except Exception as exc:
        raise ValueError(f"impact_amount must parse as Decimal, got: {raw!r}") from exc
    if value <= 0:
        # treat 0 / negative as "no quantitative estimate" rather than reject the row.
        return None
    return value

log = logging.getLogger("seed")

SEED_PATH = Path(__file__).resolve().parent.parent / "seeds" / "hello_curation.json"

ALLOWED_URL_PREFIXES = ("https://",)


def _validate_cta_url(url: str) -> str:
    if not isinstance(url, str) or not url.startswith(ALLOWED_URL_PREFIXES):
        raise ValueError(
            f"cta_url must start with one of {ALLOWED_URL_PREFIXES}, got: {url!r}"
        )
    return url


async def run() -> int:
    if not SEED_PATH.exists():
        log.warning("seed file not found: %s", SEED_PATH)
        return 0

    items = json.loads(SEED_PATH.read_text(encoding="utf-8"))
    inserted = 0

    async with SessionLocal() as session:
        for item in items:
            try:
                cta_url = _validate_cta_url(item["cta_url"])
            except ValueError as exc:
                log.error("rejecting seed item %r: %s", item.get("title"), exc)
                continue

            canonical = _canonical_hash(item["title"], item["body"])
            existing = (
                await session.execute(
                    select(CurationItem).where(
                        CurationItem.source_id == item["source_id"],
                        CurationItem.canonical_hash == canonical,
                    )
                )
            ).scalar_one_or_none()
            if existing is not None:
                continue
            try:
                impact = _normalize_impact(item.get("impact_amount"))
            except ValueError as exc:
                log.error("rejecting seed item %r: %s", item.get("title"), exc)
                continue

            row = CurationItem(
                source_id=item["source_id"],
                title=item["title"],
                body=item["body"],
                category=item["category"],
                impact_amount=impact,
                impact_unit=item.get("impact_unit", "KRW"),
                cta_label=item["cta_label"],
                cta_url=cta_url,
                canonical_hash=canonical,
                published_at=datetime.fromisoformat(item["published_at"]),
            )
            session.add(row)
            inserted += 1
        await session.commit()

    log.info("seed run: inserted=%d total=%d", inserted, len(items))
    return inserted
