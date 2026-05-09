# Cycle 5 — Implementation Plan

생성일: 2026-05-09T18:45:00Z
입력: spec.md (frozen 18:40Z, AC-5.1~5.8)
원칙: 한 step = 한 tick = 한 PR. cycle 1+2+3+4 회귀 차단.

---

## 진행 마커: `[ ]` 미완료 / `[x]` 완료 / `[!]` 실패

---

## S1 [x] — RSS fixtures 신규 (a3 패턴)

- 생성: `tests/fixtures/rss/kosis.xml` — 통계청 RSS 5+ entries (item title/link/pubDate/description)
- 생성: `tests/fixtures/rss/nts.xml` — 국세청 RSS 5+ entries
- 검증: AC-5.2/5.3 fixture 기반
- 의존: 없음

## S2 [x] — feedparser 의존성 + uv.lock + .env.example

- 수정: `pyproject.toml` — `"feedparser>=6.0"` dependencies 에 추가
- 실행: `uv lock` → `uv.lock` 갱신
- 수정: `.env.example` — `RSS_FEEDS=` placeholder + 형식 가이드 (`url|category|source_id_suffix` 콤마 구분)
- 수정: `app/config.py` — `rss_feeds: str = ""` + `parsed_rss_feeds: list[RssFeed]` property
- 검증: AC-5.4
- 의존: 없음

## S3 [x] — app/sources/rss_adapter.py 신규 (G5)

- 생성: `app/sources/rss_adapter.py`:
  - `@dataclass(frozen=True) class RssFeed: url, category, source_id_suffix`
  - `class RssAdapter(SourceAdapter)`:
    - `source_id="rss"` (단일 — 단 fetch 시 entry 별 source_id_full 매핑)
    - `__init__(feeds: list[RssFeed])`
    - `async fetch()`: feedparser.parse(url) (synchronous → asyncio.to_thread 으로 wrap), entries → `to_normalized_item` 호출 (normalize chokepoint 활용)
    - 빈 feeds 시 silent skip + log.warning
- 검증: AC-5.1, AC-5.2, AC-5.3
- 의존: S1 (fixture), S2 (config + feedparser)

## S4 [x] — scheduler 합류 (G5 일부)

- 수정: `app/scheduler.py:_build_default_adapters` — `if settings.parsed_rss_feeds: adapters.append(RssAdapter(settings.parsed_rss_feeds))`
- 검증: AC-5.5. 어댑터 ≥ 4 (seed + DART + Gov24 + RSS)
- 의존: S3

## S5 [x] — published_streak SQL view + /api/stats 정합 (V3 part 1)

- 생성: `alembic/versions/0003_published_streak_view.py` 신규 (정의: KST 자정 기준 연속 streak 일수 계산하는 VIEW). 단, `app/stats.py` 의 `_compute_streak_days` 가 이미 동일 로직 → SQL view 는 운영자 직접 SQL 조회용 stretch. 본 step 은 stats.py 그대로 재활용 + view 는 stretch
- 결정: SQL view 생략, V4 stats 의 streak_days 그대로 사용 (코드 변경 없음)
- 검증: AC-5.7 (앞부분 — backend 검증 X, frontend 가 V4 응답 사용)
- 의존: 없음 (cycle 4 V4 그대로)

## S6 [ ] — web/src StreakBadge.tsx + useStats.ts (V3 part 2)

- 생성: `web/src/hooks/useStats.ts` — `/api/stats` fetch hook (5 분 polling)
- 생성: `web/src/components/StreakBadge.tsx` — `streak_days >= 3` 시 `{n}일 연속 발행` 노출
- 검증: AC-5.7
- 의존: 없음 (V4 stats 그대로)

## S7 [ ] — ko.ts STREAK_BADGE + App.tsx 헤더 마운트 (V3 part 3)

- 수정: `web/src/copy/ko.ts` — `STREAK_BADGE: "{n}일 연속 발행"` 키 추가
- 수정: `web/src/App.tsx` — 헤더에 `<StreakBadge />` 마운트 + `useStats()` 사용
- 검증: AC-5.7 완료
- 의존: S6

## S8 [ ] — tests/test_cycle5_acceptance.py + 회귀 (AC-5.6, 5.8)

- 생성: `tests/test_cycle5_acceptance.py`:
  - `test_rss_adapter_skip_when_no_feeds` (AC-5.1)
  - `test_rss_adapter_kosis_fixture_economy_category` (AC-5.2)
  - `test_rss_adapter_nts_fixture_tax_saving_category` (AC-5.3)
  - `test_feedparser_in_uv_lock` (AC-5.4)
  - `test_scheduler_includes_rss_when_feeds_set` (AC-5.5)
  - `test_feed_5_categories_with_fixtures` (AC-5.6) — Gov24 + DART + RSS mock 통합 시 카테고리 5 검증
  - `test_streak_badge_logic` (AC-5.7) — useStats hook stub or component snapshot
  - `test_cycle1_2_3_4_5_collect_no_import_error` (AC-5.8)
- 검증: AC-5.6, AC-5.7, AC-5.8
- 의존: S1-S7

---

## Step → AC 매트릭스

| AC | step |
|----|------|
| AC-5.1 RssAdapter | S3 |
| AC-5.2 KOSIS economy | S3 + S1 |
| AC-5.3 국세청 tax_saving | S3 + S1 |
| AC-5.4 feedparser + uv.lock | S2 |
| AC-5.5 scheduler 합류 | S4 |
| AC-5.6 5 카테고리 | S8 |
| AC-5.7 streak 헤더 | S5+S6+S7 |
| AC-5.8 회귀 | S8 |

---

## stretch (IMPLEMENT 진행 중 결정)

- **R4** Dockerfile.test 가 uv.lock 참조 + uv sync --frozen --extra dev (cycle 4 QA R4)
- **E5** /api/stats limiter storage 격리 fixture (cycle 4 QA E5)

---

## 다음 tick

S1 부터 1 step.
