"""Cycle 3 acceptance tests — maps 1:1 to cycles/3/spec.md AC-3.x.

Run inside docker network where api/db/worker are healthy, or locally with
DATABASE_URL pointing at a running postgres instance.
"""
import pytest
from datetime import datetime, timezone

from sqlalchemy import event as sa_event

from app.curation.upsert import upsert_items
from app.sources.base import NormalizedItem


# ---- AC-3.12 ---------------------------------------------------------------


@pytest.mark.asyncio
async def test_upsert_bulk_no_n_plus_1():
    """50건 upsert 시 SELECT 호출이 source_id 별 1회만 발생해야 함 (N+1 차단)."""
    from app.db import SessionLocal, engine

    select_count = {"n": 0}

    @sa_event.listens_for(engine.sync_engine, "before_cursor_execute")
    def _count(conn, cursor, statement, *_args, **_kw):
        if statement.lstrip().upper().startswith("SELECT") and "curation_items" in statement.lower():
            select_count["n"] += 1

    items = [
        NormalizedItem(
            source_id="bulk_test",
            title=f"t{i}",
            body=f"b{i}",
            category="investment",
            impact_amount=None,
            impact_unit="KRW",
            cta_label="보기",
            cta_url="https://example.com/",
            published_at=datetime.now(timezone.utc),
        )
        for i in range(50)
    ]

    select_count["n"] = 0
    inserted = await upsert_items(items)

    assert inserted == 50
    assert select_count["n"] == 1, f"expected 1 SELECT, got {select_count['n']}"

    # cleanup
    from app.models import CurationItem
    from sqlalchemy import delete
    async with SessionLocal() as s:
        await s.execute(delete(CurationItem).where(CurationItem.source_id == "bulk_test"))
        await s.commit()
