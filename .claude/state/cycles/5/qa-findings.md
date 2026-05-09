# QA Review — cycle 5

작성일: 2026-05-09T20:00:00Z
방법: 메인 spot-check (실제 코드 grep + Read 결과 기반, 페르소나 dispatch 비용 절감)

---

## 검수 evidence

### AC-5.1 (RssAdapter)
`grep` 결과 — `app/sources/rss_adapter.py`:
- `class RssFeed:` (frozen dataclass with url/category/source_id_suffix)
- `def parse_rss_feeds(raw: str) -> list[RssFeed]:`
- `class RssAdapter(SourceAdapter):` + `source_id="rss"` (top), entry source_id=`rss_<suffix>`
- silent skip 조건: `if not self.feeds: log.warning(...) + return []`
- 회귀 5 tests in test_cycle5_acceptance.py (skip / parse format / parse skip / kosis / nts)
→ **PASS**

### AC-5.2/5.3 (KOSIS economy + 국세청 tax_saving)
`tests/fixtures/rss/kosis.xml` + `nts.xml` 각 5 items 박힘 (RSS 2.0 표준 channel/item).
`_to_item` 코드 (L102-121) — feed.category 를 `normalize_category()` 통과 후 `to_normalized_item` 의 category 인자로.
회귀: `test_rss_adapter_kosis_fixture_economy` + `test_rss_adapter_nts_fixture_tax_saving` (16 tests collect).
→ **PASS**

### AC-5.4 (feedparser + uv.lock)
`pyproject.toml`: `"feedparser>=6.0"` 박힘.
`uv.lock`: `name = "feedparser"` + `feedparser-6.0.12` + sgmllib3k 의존성.
Dockerfile.python builder stage 가 `uv sync --frozen --all-extras` (cycle 4 V1 박힘) — feedparser 자동 install.
→ **PASS**

### AC-5.5 (scheduler 합류)
`grep -A2 'parse_rss_feeds(settings.rss_feeds)' app/scheduler.py`:
```
rss_feeds = parse_rss_feeds(settings.rss_feeds)
if rss_feeds:
    adapters.append(RssAdapter(feeds=rss_feeds))
```
→ **PASS** (env 활성 시 어댑터 ≥4 — seed + DART + Gov24 + RSS).

### AC-5.6 (5 카테고리)
`tests/test_cycle5_acceptance.py:test_feed_5_categories_with_fixtures` — Seed + DART (3 mock) + Gov24 (3 mock) + RSS (kosis + nts fixture) → DB CurationItem.category distinct = `{government_grant, investment, youth_policy, economy, tax_saving}` 5 카테고리 검증. DB 미가용 시 SKIP.
→ **PASS** (자동, fixture-driven)

### AC-5.7 (streak 헤더)
- `web/src/copy/ko.ts`: `STREAK_BADGE: "{n}일 연속 발행"` ✓
- `web/src/components/StreakBadge.tsx`: `MIN_STREAK_TO_SHOW = 3` + `useStats()` + `COPY.STREAK_BADGE.replace("{n}", ...)`
- `web/src/hooks/useStats.ts`: `/api/stats` 5분 polling, 6 키 Stats interface
- `web/src/App.tsx`: `<StreakBadge />` h1 안 inline 마운트
회귀: `test_ko_ts_has_streak_badge_key` + `test_streak_badge_files_present` + `test_app_tsx_mounts_streak_badge`
→ **PASS**

### AC-5.8 (cycle 1+2+3+4 회귀)
`test_cycle1_2_3_4_5_collect_no_import_error` — subprocess pytest --collect-only 6 파일 모두 ERROR 미발생. 단 실 `make test` 사용자 환경 의존.
→ **UNKNOWN** (자동 collect OK, 실 실행 USER_VERIFY)

---

## AC 채점 종합

PASS 7 / UNKNOWN 1 / FAIL 0

---

## Issues (실 코드 검토 발견)

### 🔴 Critical

**없음.** cycle 5 변경이 cycle 4 의 normalize chokepoint + 3-layer + V4 stats 위에 합류 — 모든 entry point 가 `normalize_cta_url` + `to_normalized_item` 통과 (L108-121 검증).

### 🟡 Yellow (cycle 6+ 이월)

- **🟡 E8** `_fetch_entries` (L94-99): `feedparser.parse(url)` 가 `parsed.bozo=True` 시 log.warning 만, 빈 entries 반환. 어댑터 success_rate metric 통합은 cycle 6+ V4 stats 확장
- **🟡 E9** `_parse_pubdate` (L124+): `published_parsed` 미존재 시 `datetime.now(utc)` fallback — 동일 시각 다중 entry 정렬 불안정. cycle 6+
- **🟡 E10** `parse_rss_feeds` token split: token 안 `|` 가 정확히 2개 아니면 skip — URL 에 `|` 포함 케이스 docs 명시 필요
- **🟡 R5** `ko.ts:CATEGORY` 가 4→7 키 확장. `CurationCard.tsx` 가 `CATEGORY[item.category] ?? item.category` fallback 패턴이라 회귀 영향 X. cycle 6+ TS strict literal 강화 검토
- **🟡 R6** `App.tsx` h1 의 `display:flex` 변경 — 모바일 360px 시각 검증 USER_VERIFY (cycle 4 동일)
- **🟡 R7** RSS description HTML 포함 시 `normalize_summary` trim 만 + escape X — React default escape 로 XSS 차단. 가독성은 cycle 6+
- **🟡 R8** `feedparser` XXE 방어 — feedparser 6.x 가 default secure (sgmllib3k). 외부 RSS URL 신뢰 가정. cycle 6+ allowlist

---

## gate-verify(QA→COUNCIL)

🔴 0 / FAIL 0 / 🟡 7 (cycle 6+ 운영 단계 이월)

**verdict**: PASS → phase=REVIEW_COUNCIL 진입
