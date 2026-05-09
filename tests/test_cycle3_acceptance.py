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


# ---- AC-3.11 ---------------------------------------------------------------


def test_rate_limit_429_after_60_per_minute():
    """61st POST /api/events returns 429 (slowapi 60/min/IP)."""
    from fastapi.testclient import TestClient
    from app.main import app

    # raise_server_exceptions=False so that DB-unavailable 500s don't crash
    # the test client — we only care about the 429 from the rate limiter.
    client = TestClient(app, raise_server_exceptions=False)
    body = {"event_type": "session_open", "payload": {}}
    statuses = []
    for _ in range(61):
        r = client.post("/api/events", json=body)
        statuses.append(r.status_code)

    assert any(s == 429 for s in statuses), f"expected at least one 429, got {set(statuses)}"
    # First 60 should be 201/409/422/500 (not 429) — limiter allows first 60
    first_60 = statuses[:60]
    assert 429 not in first_60, f"unexpected 429 in first 60: indexes {[i for i,s in enumerate(first_60) if s==429]}"
