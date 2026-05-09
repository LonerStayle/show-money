"""E2E 자동 시나리오 (cycle 4 G3, AC-4.4) — pytest+httpx, 4 이벤트 funnel.

5명 베타 대신 자동 테스트가 사용자 역할:
  session_open → feed 조회 → feedback_label → curation_item_click

각 단계는 TestClient (in-process FastAPI app) 로 호출. DB 미가용 시 SKIP —
docker compose 안에서 실행하면 PASS.
"""
import pytest


def _db_unavailable(exc: Exception) -> bool:
    return any(p in str(exc).lower() for p in (
        "could not connect", "connection refused", "nodename", "gaierror"
    ))


@pytest.mark.asyncio
async def test_session_to_click_funnel():
    """5명 베타 1명의 4 이벤트 funnel — session→feedback→click 자동 시뮬."""
    from fastapi.testclient import TestClient
    from sqlalchemy import select, delete
    from app.main import app
    from app.db import SessionLocal
    from app.models import Event, CurationItem
    from app.sources.base import NormalizedItem
    from app.curation.upsert import upsert_items
    from datetime import datetime, timezone

    anon_id = "anon_" + "e" * 32  # 고정 anon_id (테스트 격리용)

    # 0. cleanup + seed test card
    test_item = NormalizedItem(
        source_id="e2e_test",
        title="E2E 테스트 카드",
        body="자동 시뮬용 카드 — funnel 4 이벤트 검증.",
        category="investment",
        impact_amount=None,
        impact_unit="KRW",
        cta_label="확인",
        cta_url="https://example.com/e2e",
        published_at=datetime.now(timezone.utc),
    )
    try:
        async with SessionLocal() as s:
            await s.execute(delete(Event).where(Event.user_id == anon_id))
            await s.execute(delete(CurationItem).where(CurationItem.source_id == "e2e_test"))
            await s.commit()
        await upsert_items([test_item])
        async with SessionLocal() as s:
            row = (await s.execute(
                select(CurationItem.id).where(CurationItem.source_id == "e2e_test")
            )).first()
            assert row is not None, "test card insert failed"
            test_item_id = row[0]
    except Exception as e:
        if _db_unavailable(e):
            pytest.skip(f"DB unavailable: {e}")
        raise

    client = TestClient(app, raise_server_exceptions=False)

    # 1. GET /api/feed — 카드 1+ 건
    r = client.get("/api/feed")
    assert r.status_code == 200, r.text
    feed = r.json()
    assert isinstance(feed, list) and len(feed) >= 1
    titles = [c.get("title") for c in feed]
    assert "E2E 테스트 카드" in titles, f"e2e card not in feed: {titles}"

    # 2. POST /api/events session_open
    r = client.post("/api/events", json={
        "event_type": "session_open",
        "payload": {},
        "user_id": anon_id,
    })
    assert r.status_code == 201, f"session_open: {r.status_code} {r.text}"

    # 3. POST /api/events feedback_label (useful)
    r = client.post("/api/events", json={
        "event_type": "feedback_label",
        "payload": {"item_id": test_item_id, "label": "useful"},
        "user_id": anon_id,
    })
    assert r.status_code == 201, f"feedback_label: {r.status_code} {r.text}"

    # 4. POST /api/events curation_item_click
    r = client.post("/api/events", json={
        "event_type": "curation_item_click",
        "payload": {"item_id": test_item_id, "cta_url": "https://example.com/e2e"},
        "user_id": anon_id,
    })
    assert r.status_code == 201, f"curation_item_click: {r.status_code} {r.text}"

    # 5. DB 검증 — 3 이벤트 (session_open + feedback_label + curation_item_click) 모두 적재
    try:
        async with SessionLocal() as s:
            rows = (await s.execute(
                select(Event).where(Event.user_id == anon_id).order_by(Event.id.asc())
            )).scalars().all()
    except Exception as e:
        if _db_unavailable(e):
            pytest.skip(f"DB unavailable post-events: {e}")
        raise

    types = [r.event_type for r in rows]
    assert "session_open" in types, f"session_open missing: {types}"
    assert "feedback_label" in types, f"feedback_label missing: {types}"
    assert "curation_item_click" in types, f"curation_item_click missing: {types}"

    # cleanup
    try:
        async with SessionLocal() as s:
            await s.execute(delete(Event).where(Event.user_id == anon_id))
            await s.execute(delete(CurationItem).where(CurationItem.source_id == "e2e_test"))
            await s.commit()
    except Exception:
        pass
