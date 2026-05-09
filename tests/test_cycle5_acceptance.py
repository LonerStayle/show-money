"""Cycle 5 acceptance — AC-5.1 ~ 5.8."""
import pytest


# ---- AC-5.4: feedparser + uv.lock ------------------------------------------


def test_feedparser_in_uv_lock():
    """uv.lock 에 feedparser 가 포함되어 있는지 검증."""
    from pathlib import Path
    repo_root = Path(__file__).parent.parent
    lock = (repo_root / "uv.lock").read_text()
    assert "feedparser" in lock, "feedparser missing in uv.lock — run `uv lock`"


def test_pyproject_has_feedparser():
    from pathlib import Path
    repo_root = Path(__file__).parent.parent
    pyproject = (repo_root / "pyproject.toml").read_text()
    assert "feedparser" in pyproject


def test_settings_has_rss_feeds_field():
    from app.config import Settings
    s = Settings()
    assert hasattr(s, "rss_feeds")
    assert s.rss_feeds == ""  # default empty


# ---- AC-5.1 ~ 5.3: RssAdapter ------------------------------------------------


@pytest.mark.asyncio
async def test_rss_adapter_skip_when_no_feeds(caplog):
    """AC-5.1: feeds 빈 list → silent skip + warning."""
    import logging
    from app.sources.rss_adapter import RssAdapter
    adapter = RssAdapter(feeds=[])
    with caplog.at_level(logging.WARNING):
        items = await adapter.fetch()
    assert items == []
    assert any("RSS_FEEDS" in r.message for r in caplog.records)


def test_parse_rss_feeds_format():
    from app.sources.rss_adapter import parse_rss_feeds, RssFeed

    raw = "https://kostat.go.kr/rss|economy|kosis,https://nts.go.kr/rss|tax_saving|nts"
    feeds = parse_rss_feeds(raw)
    assert len(feeds) == 2
    assert feeds[0] == RssFeed("https://kostat.go.kr/rss", "economy", "kosis")
    assert feeds[1] == RssFeed("https://nts.go.kr/rss", "tax_saving", "nts")


def test_parse_rss_feeds_skips_invalid():
    from app.sources.rss_adapter import parse_rss_feeds
    # 형식 위반 — | 2개 미만
    feeds = parse_rss_feeds("invalid_token,https://valid.com/rss|economy|src")
    assert len(feeds) == 1
    assert feeds[0].source_id_suffix == "src"


@pytest.mark.asyncio
async def test_rss_adapter_kosis_fixture_economy(monkeypatch):
    """AC-5.2: KOSIS fixture 5 entries → economy category NormalizedItem."""
    from pathlib import Path
    from app.sources import rss_adapter as rss_mod
    from app.sources.rss_adapter import RssAdapter, RssFeed

    fixture = Path(__file__).parent / "fixtures" / "rss" / "kosis.xml"
    parsed = __import__("feedparser").parse(str(fixture))

    def fake_fetch(url):
        return list(parsed.entries)

    monkeypatch.setattr(rss_mod, "_fetch_entries", fake_fetch)
    items = await RssAdapter([RssFeed("dummy", "economy", "kosis")]).fetch()
    assert len(items) == 5
    assert all(i.source_id == "rss_kosis" for i in items)
    assert all(i.category == "economy" for i in items)
    assert all(i.cta_url.startswith("https://") for i in items)


@pytest.mark.asyncio
async def test_rss_adapter_nts_fixture_tax_saving(monkeypatch):
    """AC-5.3: 국세청 fixture 5 entries → tax_saving category."""
    from pathlib import Path
    from app.sources import rss_adapter as rss_mod
    from app.sources.rss_adapter import RssAdapter, RssFeed

    fixture = Path(__file__).parent / "fixtures" / "rss" / "nts.xml"
    parsed = __import__("feedparser").parse(str(fixture))

    def fake_fetch(url):
        return list(parsed.entries)

    monkeypatch.setattr(rss_mod, "_fetch_entries", fake_fetch)
    items = await RssAdapter([RssFeed("dummy", "tax_saving", "nts")]).fetch()
    assert len(items) == 5
    assert all(i.source_id == "rss_nts" for i in items)
    assert all(i.category == "tax_saving" for i in items)


# ---- AC-5.5: scheduler RssAdapter 합류 -------------------------------------


def test_scheduler_includes_rss_when_feeds_set(monkeypatch):
    from app import scheduler as sched_mod
    from app.config import Settings

    monkeypatch.setenv("RSS_FEEDS", "https://x.com/rss|economy|x")
    monkeypatch.setenv("DART_API_KEY", "")
    monkeypatch.setenv("GOV24_API_KEY", "")
    fresh = Settings()
    monkeypatch.setattr(sched_mod, "settings", fresh)
    adapters = sched_mod._build_default_adapters()
    source_ids = {a.source_id for a in adapters}
    assert "rss" in source_ids
    assert "seed" in source_ids


# ---- AC-5.7 backend: V4 stats.streak_days 재활용 ---------------------------


def test_streak_days_reused_from_v4_stats():
    """S5 결정: published_streak SQL view 생략, V4 stats.streak_days 그대로 재활용.

    StatsResponse 가 streak_days 필드를 노출하면 V3 StreakBadge frontend 가
    그대로 사용 가능. 새 컬럼/엔드포인트 추가 없이 V3 충족.
    """
    from app.schemas import StatsResponse
    fields = StatsResponse.model_fields
    assert "streak_days" in fields, "V4 StatsResponse must expose streak_days for V3 reuse"
    assert fields["streak_days"].annotation is int


# ---- AC-5.7 frontend: StreakBadge / useStats files exist -------------------


def test_streak_badge_files_present():
    """frontend StreakBadge + useStats 파일 존재 (TS 컴파일 검증은 사용자 환경)."""
    from pathlib import Path
    repo_root = Path(__file__).parent.parent
    assert (repo_root / "web/src/hooks/useStats.ts").exists()
    assert (repo_root / "web/src/components/StreakBadge.tsx").exists()
    assert (repo_root / "web/src/components/StreakBadge.module.css").exists()
    # streak_days 임계값 명시 (3) — 회귀 차단
    badge = (repo_root / "web/src/components/StreakBadge.tsx").read_text()
    assert "MIN_STREAK_TO_SHOW = 3" in badge


# ---- AC-5.7 frontend: ko.ts STREAK_BADGE + App.tsx StreakBadge 마운트 ------


def test_ko_ts_has_streak_badge_key():
    from pathlib import Path
    repo_root = Path(__file__).parent.parent
    ko = (repo_root / "web/src/copy/ko.ts").read_text()
    assert "STREAK_BADGE:" in ko
    assert "{n}일 연속 발행" in ko


def test_ko_ts_has_5_categories():
    """AC-5.6 일부: ko.ts CATEGORY 가 5+ 카테고리 매핑 보유."""
    from pathlib import Path
    repo_root = Path(__file__).parent.parent
    ko = (repo_root / "web/src/copy/ko.ts").read_text()
    for cat in ("government_grant", "investment", "youth_policy", "economy", "tax_saving"):
        assert f'{cat}:' in ko, f"missing category in ko.ts CATEGORY: {cat}"


def test_app_tsx_mounts_streak_badge():
    from pathlib import Path
    repo_root = Path(__file__).parent.parent
    app = (repo_root / "web/src/App.tsx").read_text()
    assert "import { StreakBadge }" in app
    assert "<StreakBadge />" in app


# ---- AC-5.6: 5 카테고리 통합 (Gov24 + DART + RSS) -------------------------


@pytest.mark.asyncio
async def test_feed_5_categories_with_fixtures(monkeypatch):
    """AC-5.6: DART (investment) + Gov24 (youth_policy) + RSS (economy + tax_saving)
    + seed (government_grant) = 5 카테고리 모두 DB 적재 → /api/feed 가 5 카테고리 카드 노출.
    """
    try:
        from sqlalchemy import select, delete
        from app.db import SessionLocal
        from app.models import CurationItem
        from app.scheduler import run_daily_jobs
        from app.sources.dart_adapter import DartAdapter
        from app.sources.gov24_adapter import Gov24Adapter
        from app.sources.rss_adapter import RssAdapter, RssFeed
        from app.sources.seed_adapter import SeedAdapter
        from app.sources import dart_adapter as dart_mod
        from app.sources import gov24_adapter as gov_mod
        from app.sources import rss_adapter as rss_mod
    except ImportError as e:
        pytest.skip(f"deps missing: {e}")

    # mock dart
    async def fake_dart_get_json(url, params=None, **kwargs):
        return {"status": "000", "list": [
            {"corp_name": f"X{i}", "rcept_no": f"2026050900{i:04d}",
             "rcept_dt": "20260509", "pblntf_detail_ty": "A001"}
            for i in range(3)
        ]}

    # mock gov24
    async def fake_gov_get_json(url, params=None, **kwargs):
        return {"data": [
            {"policy_id": f"R{i}", "policy_name": f"청년 {i}", "category": "youth_policy",
             "sub_category": "창업", "support_amount_krw": 1000000,
             "deadline": "2026-12-31", "summary": f"청년 {i} 요약",
             "apply_url": f"https://gov.kr/{i}", "issuer": "X", "trust_level": "official"}
            for i in range(3)
        ]}

    # mock RSS — feedparser parse fixtures (kosis + nts)
    from pathlib import Path
    fp_kosis = __import__("feedparser").parse(str(Path(__file__).parent / "fixtures/rss/kosis.xml"))
    fp_nts = __import__("feedparser").parse(str(Path(__file__).parent / "fixtures/rss/nts.xml"))

    def fake_rss_fetch(url):
        if "kostat" in url or "kosis" in url:
            return list(fp_kosis.entries)
        return list(fp_nts.entries)

    monkeypatch.setattr(dart_mod, "http_get_json", fake_dart_get_json)
    monkeypatch.setattr(gov_mod, "http_get_json", fake_gov_get_json)
    monkeypatch.setattr(rss_mod, "_fetch_entries", fake_rss_fetch)

    try:
        async with SessionLocal() as s:
            await s.execute(delete(CurationItem).where(
                CurationItem.source_id.in_(["dart", "gov24", "rss_kosis", "rss_nts"])
            ))
            await s.commit()

        await run_daily_jobs(adapters=[
            SeedAdapter(),
            DartAdapter(api_key="dummy"),
            Gov24Adapter(api_key="dummy"),
            RssAdapter(feeds=[
                RssFeed("https://kostat.go.kr/rss", "economy", "kosis"),
                RssFeed("https://nts.go.kr/rss", "tax_saving", "nts"),
            ]),
        ])

        async with SessionLocal() as s:
            rows = (await s.execute(
                select(CurationItem.category).distinct()
            )).all()
        categories = {r[0] for r in rows}
    except Exception as e:
        if any(p in str(e).lower() for p in ("could not connect", "connection refused", "nodename", "gaierror")):
            pytest.skip(f"DB unavailable: {e}")
        raise

    expected = {"government_grant", "investment", "youth_policy", "economy", "tax_saving"}
    assert expected.issubset(categories), f"missing categories: {expected - categories}, got {categories}"


# ---- AC-5.8: cycle 1+2+3+4+5 회귀 collect -----------------------------------


def test_cycle1_2_3_4_5_collect_no_import_error():
    import subprocess
    import sys
    from pathlib import Path

    repo_root = Path(__file__).parent.parent
    targets = [
        "tests/test_acceptance.py",
        "tests/test_cycle2_acceptance.py",
        "tests/test_cycle3_acceptance.py",
        "tests/test_cycle4_acceptance.py",
        "tests/test_cycle5_acceptance.py",
        "tests/test_e2e_scenario.py",
    ]
    result = subprocess.run(
        [sys.executable, "-m", "pytest", "--collect-only", "-q"] + targets,
        cwd=repo_root,
        capture_output=True,
        text=True,
        timeout=60,
    )
    assert "ERROR" not in result.stdout, f"collection errors:\n{result.stdout[-2000:]}"
