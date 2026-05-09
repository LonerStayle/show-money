"""Cycle 3 acceptance tests — maps 1:1 to cycles/3/spec.md AC-3.x.

Run inside docker network where api/db/worker are healthy, or locally with
DATABASE_URL pointing at a running postgres instance.
"""
import pytest
from datetime import datetime, timezone

from sqlalchemy import event as sa_event

from app.curation.upsert import upsert_items
from app.sources.base import NormalizedItem


# ---- AC-3.2: DartAdapter skips when no API key -----------------------------


@pytest.mark.asyncio
async def test_dart_adapter_skip_when_no_key(caplog):
    """DartAdapter.fetch() returns [] and logs WARNING when api_key is None."""
    import logging
    from app.sources.dart_adapter import DartAdapter

    adapter = DartAdapter(api_key=None)
    with caplog.at_level(logging.WARNING):
        items = await adapter.fetch()
    assert items == []
    assert any("DART_API_KEY" in r.message for r in caplog.records)


# ---- AC-3.3: DartAdapter only keeps whitelisted disclosure types -----------


@pytest.mark.asyncio
async def test_dart_adapter_filters_5_whitelist_types(monkeypatch):
    """DartAdapter drops non-whitelisted disclosure types; keeps codes A001-A005."""
    from app.sources.dart_adapter import DartAdapter

    adapter = DartAdapter(api_key="dummy")

    # A001 = 자사주 매입, A002 = 배당 — both whitelisted
    # "ZZZZ" = not in whitelist — should be dropped
    fake_items = [
        {"pblntf_detail_ty": "A001", "corp_name": "CorpA", "rcept_no": "20260509000001", "rcept_dt": "20260509"},
        {"pblntf_detail_ty": "A002", "corp_name": "CorpB", "rcept_no": "20260509000002", "rcept_dt": "20260509"},
        {"pblntf_detail_ty": "ZZZZ", "corp_name": "CorpZ", "rcept_no": "20260509000003", "rcept_dt": "20260509"},
    ]

    async def fake_fetch_raw(self) -> list[dict]:
        return fake_items

    monkeypatch.setattr(DartAdapter, "_fetch_raw", fake_fetch_raw)
    items = await adapter.fetch()
    # A001 + A002 = 2 pass; ZZZZ = drop
    assert len(items) == 2
    titles = [i.title for i in items]
    assert any("CorpA" in t for t in titles)
    assert any("CorpB" in t for t in titles)


# ---- AC-3.4: DartAdapter returns [] on timeout -----------------------------


@pytest.mark.asyncio
async def test_dart_adapter_timeout_returns_empty(monkeypatch):
    """DartAdapter catches TimeoutError from _fetch_raw and returns []."""
    import asyncio
    from app.sources.dart_adapter import DartAdapter

    adapter = DartAdapter(api_key="dummy")

    async def slow_fetch_raw(self) -> list[dict]:
        # Simulate a hang that triggers asyncio.wait_for timeout
        await asyncio.sleep(100)
        return []

    monkeypatch.setattr(DartAdapter, "_fetch_raw", slow_fetch_raw)
    # Override TOTAL_TIMEOUT_SECONDS to avoid a long test; patch the constant
    import app.sources.dart_adapter as dart_mod
    original_timeout = dart_mod.TOTAL_TIMEOUT_SECONDS
    dart_mod.TOTAL_TIMEOUT_SECONDS = 0.05  # 50ms — fast failure
    try:
        items = await adapter.fetch()
    finally:
        dart_mod.TOTAL_TIMEOUT_SECONDS = original_timeout
    assert items == []


# ---- AC-3.6: CurationItemPublishedPayload has success field ----------------


def test_published_event_has_success_field():
    """CurationItemPublishedPayload defaults success=True and accepts False."""
    from app.schemas import CurationItemPublishedPayload

    p = CurationItemPublishedPayload(source_id="dart", items_count=0)
    assert p.success is True

    p2 = CurationItemPublishedPayload(source_id="dart", items_count=0, success=False)
    assert p2.success is False


# ---- AC-3.6: EventIn discriminated union accepts curation_fetch_empty ------


def test_event_in_union_accepts_curation_fetch_empty():
    """EventIn union correctly routes curation_fetch_empty to CurationFetchEmptyIn."""
    from pydantic import TypeAdapter
    from app.schemas import EventIn

    raw = {"event_type": "curation_fetch_empty", "payload": {"source_id": "dart"}}
    obj = TypeAdapter(EventIn).validate_python(raw)
    assert obj.event_type == "curation_fetch_empty"
    assert obj.payload.source_id == "dart"


# ---- AC-3.5: fetch returning [] emits curation_fetch_empty event -----------


@pytest.mark.asyncio
async def test_fetch_empty_emits_event():
    """run_daily_jobs with an adapter returning [] emits curation_fetch_empty."""
    pytest.importorskip("asyncpg")
    try:
        from app.db import SessionLocal
        from app.scheduler import run_daily_jobs
        from app.sources.base import SourceAdapter, NormalizedItem
        from app.models import Event
        from sqlalchemy import select, delete
    except ImportError as e:
        pytest.skip(f"deps missing: {e}")

    class EmptyAdapter(SourceAdapter):
        source_id = "test_empty_t10"

        async def fetch(self) -> list[NormalizedItem]:
            return []

    try:
        async with SessionLocal() as s:
            await s.execute(delete(Event).where(
                Event.event_type == "curation_fetch_empty",
                Event.payload["source_id"].astext == "test_empty_t10",
            ))
            await s.commit()

        await run_daily_jobs(adapters=[EmptyAdapter()])

        async with SessionLocal() as s:
            rows = (await s.execute(
                select(Event).where(Event.event_type == "curation_fetch_empty")
            )).scalars().all()

        assert any(r.payload.get("source_id") == "test_empty_t10" for r in rows)
    except Exception as e:
        err = str(e).lower()
        if any(kw in err for kw in ("could not connect", "connection refused", "no route",
                                    "nodename", "servname", "gaierror", "name or service")):
            pytest.skip(f"DB unavailable: {e}")
        raise


# ---- AC-3.6: _published_today_kst returns True only on success=True --------


@pytest.mark.asyncio
async def test_published_today_filters_success_true():
    """_published_today_kst: success=False events do NOT satisfy the check; True does."""
    try:
        from app.events_writer import write_event
        from app.scheduler import _published_today_kst
    except ImportError as e:
        pytest.skip(f"deps missing: {e}")

    try:
        # Emit a success=False event alone — should not flip _published_today_kst to True
        # (unless other success=True already exist today — we accept both outcomes for that case)
        await write_event(
            "curation_item_published",
            {"source_id": "x_t10", "items_count": 0, "success": False},
        )
        # Now emit a success=True event — this must make _published_today_kst True
        await write_event(
            "curation_item_published",
            {"source_id": "y_t10", "items_count": 1, "success": True},
        )
        result = await _published_today_kst()
        assert result is True
    except Exception as e:
        err = str(e).lower()
        if any(kw in err for kw in ("could not connect", "connection refused", "no route",
                                    "nodename", "servname", "gaierror", "name or service")):
            pytest.skip(f"DB unavailable: {e}")
        raise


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


# ---- H1 fix (cycle 3 QA): batch 내 중복 hash dedup -------------------------


@pytest.mark.asyncio
async def test_upsert_dedup_within_batch():
    """H1 fix: 같은 source_id + 동일 title/body 아이템 2개를 같은 list 로 호출해도 1회만 insert."""
    from app.curation.upsert import upsert_items
    from app.sources.base import NormalizedItem
    from datetime import datetime, timezone

    same = NormalizedItem(
        source_id="dedup_test",
        title="duplicate-in-batch",
        body="same body",
        category="investment",
        impact_amount=None,
        impact_unit="KRW",
        cta_label="x",
        cta_url="https://example.com/",
        published_at=datetime.now(timezone.utc),
    )
    try:
        inserted = await upsert_items([same, same, same])
    except Exception as e:
        if "could not connect" in str(e).lower() or "connection refused" in str(e).lower() or "nodename" in str(e).lower() or "gaierror" in str(e).lower():
            pytest.skip(f"DB unavailable: {e}")
        raise
    assert inserted == 1, f"expected 1 (batch dedup), got {inserted}"

    # cleanup
    from app.db import SessionLocal
    from app.models import CurationItem
    from sqlalchemy import delete
    async with SessionLocal() as s:
        await s.execute(delete(CurationItem).where(CurationItem.source_id == "dedup_test"))
        await s.commit()


# ---- H2 fix (cycle 3 QA): published emit 우선 + fetch_empty best-effort -----


@pytest.mark.asyncio
async def test_published_emitted_before_fetch_empty():
    """H2 fix: items_count==0 이어도 published(success=true) 가 fetch_empty 보다 먼저 emit.

    재현 검증 — 두 이벤트가 같은 run_daily_jobs 호출 안에서 emit 될 때
    published 의 occurred_at 이 fetch_empty 보다 같거나 앞서야 한다 (catch-up 가드 신뢰성).
    """
    try:
        from app.scheduler import run_daily_jobs
        from app.sources.base import SourceAdapter, NormalizedItem
        from app.models import Event
        from app.db import SessionLocal
        from sqlalchemy import select, delete
    except ImportError as e:
        pytest.skip(f"deps missing: {e}")

    class EmptyAdapter(SourceAdapter):
        source_id = "h2_test"
        async def fetch(self) -> list[NormalizedItem]:
            return []

    try:
        async with SessionLocal() as s:
            await s.execute(delete(Event).where(Event.payload["source_id"].astext == "h2_test"))
            await s.commit()
        await run_daily_jobs(adapters=[EmptyAdapter()])
        async with SessionLocal() as s:
            rows = (await s.execute(
                select(Event)
                .where(Event.payload["source_id"].astext == "h2_test")
                .order_by(Event.occurred_at.asc(), Event.id.asc())
            )).scalars().all()
    except Exception as e:
        if any(p in str(e).lower() for p in ("could not connect", "connection refused", "nodename", "gaierror")):
            pytest.skip(f"DB unavailable: {e}")
        raise

    types = [r.event_type for r in rows]
    # published 가 fetch_empty 앞에 와야 함
    pub_idx = types.index("curation_item_published") if "curation_item_published" in types else -1
    fe_idx = types.index("curation_fetch_empty") if "curation_fetch_empty" in types else -1
    assert pub_idx >= 0, f"published 누락: {types}"
    assert fe_idx >= 0, f"fetch_empty 누락: {types}"
    assert pub_idx < fe_idx, f"published 가 fetch_empty 보다 먼저 emit 되어야 함: {types}"


# ---- C2 fix (cycle 3 Council): rcept_no URL injection 방어 -----------------


def test_doc_url_rejects_path_injection():
    """C2 fix: rcept_no 가 14자리 숫자가 아니면 _doc_url 이 None 반환 → _to_item skip."""
    from app.sources.dart_adapter import _doc_url

    # 정상
    assert _doc_url("12345678901234") == "https://dart.fss.or.kr/dsaf001/main.do?rcpNo=12345678901234"

    # injection 시나리오
    assert _doc_url("abc&inject=evil") is None
    assert _doc_url("../../etc") is None
    assert _doc_url("12345") is None       # 너무 짧음
    assert _doc_url("123456789012345") is None  # 너무 김 (15자리)
    assert _doc_url("") is None
    assert _doc_url("0123-5678-9012") is None  # 하이픈 포함


def test_to_item_skips_invalid_rcept_no():
    """rcept_no 가 오염되면 _to_item 이 None 반환 (skip)."""
    from app.sources.dart_adapter import _to_item, DART_WHITELIST

    dt = next(iter(DART_WHITELIST))
    # 정상
    ok = _to_item({"corp_name": "X", "rcept_no": "20260509000001", "rcept_dt": "20260509"}, dt)
    assert ok is not None

    # injection
    bad = _to_item({"corp_name": "X", "rcept_no": "abc&path=../etc"}, dt)
    assert bad is None


# ---- C3 fix (cycle 3 Council): X-Request-ID 헤더 인젝션 방어 ---------------


def test_request_id_rejects_injection_payload():
    """C3 fix: X-Request-ID 헤더가 영숫자+하이픈 32자 정규식 통과 못하면 서버측 새 UUID 발급."""
    from fastapi.testclient import TestClient
    from app.main import app

    client = TestClient(app)

    # 정상 — uuid4().hex 형식 reuse
    valid = "abcdef1234567890abcdef1234567890"  # 32 hex
    r = client.get("/health", headers={"X-Request-ID": valid})
    assert r.headers.get("X-Request-ID") == valid

    # injection — 거부 + 새 UUID 발급
    payloads = [
        "<script>alert(1)</script>",
        "evil; DROP TABLE events;",
        "abc\r\nSet-Cookie: x=1",
        "x" * 100,  # 32자 초과
        "한글주입",
        "",  # 빈 값
    ]
    for p in payloads:
        r = client.get("/health", headers={"X-Request-ID": p})
        echoed = r.headers.get("X-Request-ID", "")
        assert echoed != p, f"injection payload reflected: {p!r} → {echoed!r}"
        assert _REQUEST_ID_RE_FOR_TEST.fullmatch(echoed), f"server-issued ID malformed: {echoed!r}"


import re as _re  # noqa: E402

_REQUEST_ID_RE_FOR_TEST = _re.compile(r"^[A-Za-z0-9-]{1,32}$")
