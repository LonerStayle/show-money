# Cycle 5 — SPEC (DRAFT)

생성일: 2026-05-09T18:35:00Z
입력: ideas.md (cycle 5) + research.md + cycles/4/gaps.md
auto-freeze: ✅

---

## 0. 사이클 5 핵심 약속

> **cycle 4 의 어댑터 3 + e2e + 측정 인프라 위에 RssAdapter generic + KOSIS RSS (economy) + 국세청 RSS (tax_saving) + V3 published_streak 헤더 노출을 얹어 카테고리 ≥5 충족 = STOP 6/6 도달 → PROJECT_DONE 가능 cycle.**

cycle 5 = **PROJECT_DONE 도달 사이클**. cycle 6+ 는 운영 단계.

---

## 1. 채택

| ID | 항목 | 사유 |
|----|------|------|
| G5 | `app/sources/rss_adapter.py` 신규 — `RssAdapter(SourceAdapter)` generic. URL+category mapping list 받아 multi-source. feedparser 기반. 3-layer (`_client.http_get_json` 은 RSS 가 XML 이라 별도 fetcher) | STOP 카테고리 ≥5 |
| G5a | KOSIS RSS catalog 합류 (`category=economy`) — 통계청 새 통계 RSS | 신규 카테고리 1 |
| G5b | 국세청 RSS catalog 합류 (`category=tax_saving`) — 국세청 새소식 RSS | 신규 카테고리 2 |
| F1 | `feedparser>=6.0` `pyproject.toml` + `uv lock` 갱신 | RSS 파싱 |
| V3 | `published_streak` SQL view (`/api/stats.streak_days` 와 동일 로직) + 프론트 `StreakBadge` 컴포넌트 — streak ≥ 3 일 때만 노출 | 7일 streak 노출 |
| G3-test | `tests/test_e2e_scenario.py` 보강 — 카테고리 5 카드 모두 노출 (또는 별도 `test_category_diversity_geq_5`) | 회귀 차단 |

## 1-S. Stretch (cycle 5 안에서 합류 옵션)

- R4 `Dockerfile.test` 가 `uv.lock` 참조 (`COPY uv.lock` + `uv sync --frozen --extra dev`) — drift 차단
- E5 `/api/stats` limiter storage 격리 fixture — 운영자 폴링 충돌 방어

## 2. Drop / 보류 (cycle 6+ — 운영 단계)

cycle 4 council 잔여 14 - V3 = 13 항목 + 본 사이클 stretch 미합류 시 = 모두 이월.

---

## 3. 사용자 시나리오

### S1 — 5 카테고리 카드 노출

- 트리거: 5명 베타 사용자 trycloudflare URL 진입
- 흐름: 카드 노출 시 5 카테고리 (정부 지원금 / 투자 공시 / 청년 정책 / 거시 경제 / 절세) 모두 1+ 건씩 가시
- 기대: STOP 카드 ≥30 + 카테고리 ≥5 충족

### S2 — streak 헤더 노출

- 트리거: cycle 5 종료 시점 ≥ 3일 연속 published(success=true) 이벤트
- 흐름: 헤더 우측에 작은 회색 텍스트 "3일 연속 발행" 표시. streak 0~2 시 미노출
- 기대: 사용자 retention 시그널 (UI 누적 가치)

### S3 — RssAdapter 일반화 검증

- 트리거: 운영자가 `RSS_FEEDS` env 에 새 RSS URL 추가
- 흐름: scheduler 가 RssAdapter 로 fetch + 정규화 + upsert
- 기대: 추가 어댑터 모듈 작성 없이 RSS 카탈로그 확장 가능

---

## 4. Acceptance Criteria

- [ ] **AC-5.1** `app/sources/rss_adapter.py` `RssAdapter(SourceAdapter)` 신규 — `__init__(feeds: list[RssFeed])` 형식. `RssFeed` dataclass = (url, category, source_id_suffix). 미설정 시 silent skip.
- [ ] **AC-5.2** RssAdapter fetch() 가 KOSIS RSS 1+ 카탈로그 호출 시 entries 5+ → category=`economy` NormalizedItem 변환 (fixture 기반 테스트 PASS)
- [ ] **AC-5.3** RssAdapter fetch() 가 국세청 RSS 1+ 카탈로그 호출 시 → category=`tax_saving` NormalizedItem (fixture 기반 테스트 PASS)
- [ ] **AC-5.4** `pyproject.toml` 에 `feedparser>=6.0` 추가 + `uv.lock` 갱신 + Dockerfile builder 가 frozen install 시 feedparser 포함
- [ ] **AC-5.5** `_build_default_adapters` 가 `RSS_FEEDS` env (콤마/세미콜론 구분 URL+category) 활성 시 RssAdapter 합류. seed + DART + Gov24 + RSS = 4 어댑터.
- [ ] **AC-5.6** `/api/feed` 응답이 5 카테고리 (government_grant + investment + youth_policy + economy + tax_saving) 모두 1+ 건씩 포함 (fixture-driven test 또는 사용자 환경)
- [ ] **AC-5.7** `published_streak` 정의: `app/stats.py:_compute_streak_days` 그대로 재활용 (V4 와 동일 로직). 프론트 `web/src/components/StreakBadge.tsx` 신규 — `useStats()` hook 결과 streak_days ≥3 시 헤더 우측 노출
- [ ] **AC-5.8** cycle 1+2+3+4 acceptance (총 25+11+13+25 = 74 + e2e 1 = 75) 모두 회귀 통과 (코드 호환)

---

## 5. 비기능 요구

| 영역 | 기준 |
|------|------|
| 성능 | RSS 파싱 5+ 카탈로그 < 5s. /api/stats < 200ms 유지 (V3 streak 컴포넌트 로딩) |
| 보안 | RSS 응답 cta_url 도 `normalize_cta_url` chokepoint 통과. feedparser 가 XML XXE 안전 (default secure) |
| 회귀 | cycle 1~4 누적 75 테스트 collect/PASS |
| 결정성 | RSS fixture (`tests/fixtures/rss/{kosis,nts}.xml`) offline 검증 |

---

## 6. 측정 지표 가설

| 지표 | cycle 4 baseline | cycle 5 기대 |
|------|------------------|--------------|
| 카테고리 수 | 3 | **5** ← STOP 충족 |
| 어댑터 수 | 3 | **4** (RssAdapter 1개 generic 으로 2 카탈로그) |
| 7일 streak 헤더 노출 | 미구현 | streak≥3 시 ✅ |
| /api/feed 길이 | ≥30 | ≥30 + RSS 카드 추가 |

---

## 7. UI Spec

### 7.1 변경 — V3 StreakBadge

`web/src/components/StreakBadge.tsx` 신규:
```tsx
{streak >= 3 && (
  <span className="streak-badge">{streak}일 연속 발행</span>
)}
```
- 위치: 헤더 우측 (`App.tsx` 의 `<header>` 안)
- 스타일: 작은 회색 텍스트 (`color: #999, font-size: 0.85em`)
- 데이터 소스: `GET /api/stats` 응답의 `streak_days`

### 7.2 카피 (ko.ts 추가)

```typescript
STREAK_BADGE: "{n}일 연속 발행"
```

---

## 8. 데이터 모델 변경

### 8.1 신규 alembic 0003

**없음.** cycle 5 = 코드 호환 변경만. 기존 0002 위에서 RssAdapter 가 `source_id` 별 row 추가.

### 8.2 신규 schemas

`RssFeed` dataclass (`app/sources/rss_adapter.py` 내부):
```python
@dataclass(frozen=True)
class RssFeed:
    url: str
    category: str
    source_id_suffix: str  # e.g. "kosis", "nts"
```

`Settings` 추가 (`app/config.py`):
```python
rss_feeds: str = ""  # "url1|economy|kosis,url2|tax_saving|nts"
```

---

## 9. 컴포넌트 경계 (cycle 5 추가)

```
app/
  sources/
    rss_adapter.py     # cycle 5 G5 신규 — RssAdapter + RssFeed
  config.py            # cycle 5: rss_feeds 추가
  scheduler.py         # cycle 5: RssAdapter 합류
  stats.py             # 변경 없음 (V3 가 _compute_streak_days 재활용)

web/
  src/components/
    StreakBadge.tsx    # cycle 5 V3 신규
  src/hooks/
    useStats.ts        # cycle 5 신규 — /api/stats 폴링 hook
  src/copy/ko.ts       # cycle 5: STREAK_BADGE 키 추가
  src/App.tsx          # cycle 5: 헤더에 StreakBadge 마운트

tests/
  test_cycle5_acceptance.py  # 신규
  fixtures/rss/{kosis,nts}.xml  # cycle 5 a3 신규

pyproject.toml         # cycle 5: feedparser>=6.0
uv.lock                # cycle 5: 갱신
.env.example           # cycle 5: RSS_FEEDS placeholder
```

---

## 10. auto-freeze

`.claude/config/spec-auto-freeze.flag` 활성 → 다음 ralph-tick 이 `cycles/5/spec-frozen.flag` 자동 생성 + IMPLEMENT 진입.
