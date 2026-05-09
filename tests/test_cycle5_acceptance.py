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
