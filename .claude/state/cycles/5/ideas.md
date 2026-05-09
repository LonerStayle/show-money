# Cycle 5 — IDEATION

작성일: 2026-05-09T18:30:00Z
페르소나: 메인 합성 (cycle 5 = 카테고리 ≥5 단일 STOP, dispatch 비용 절감)
입력: cycles/5/research.md + cycles/4/gaps.md (15 이월)

---

## 0. 4 핵심 질문 답변 (research.md §7)

| Q | 답 | 강도 |
|---|----|------|
| Q1. RssAdapter generic vs 2 OpenAPI | **RssAdapter generic** | ★★★ — 비용 절약, 3-layer + normalize chokepoint 재사용 |
| Q2. economy + tax_saving 동시 합류? | **동시 합류** (cycle 5 단일 사이클로 STOP 도달) | ★★★ — cost 4→5/12 만 증가, cycle 6 회피 |
| Q3. V3 published_streak 헤더 stretch | **합류** (cycle 5 종료 시 7일 streak 데이터 있음 — UI 노출 의미) | ★★ |
| Q4. PROJECT_DONE 검증 기준 | **자동 검증 + USER_VERIFY 4 항목 last-failures.md 명시 + `/ralph-stop` 사용자 인가** | ★★ — 사용자 환경 의존 항목은 last-failures.md 그대로 |

---

## 1. 채택 (cycle 5 spec 후보)

| ID | 항목 | 출처 | 채택 사유 |
|----|------|------|----------|
| **G5** | `app/sources/rss_adapter.py` 신규 — `RssAdapter(SourceAdapter)` generic. URL + category mapping 으로 multi-source 지원 | research §3 | STOP 카테고리 ≥5 직결 |
| **G5a** | KOSIS RSS catalog 합류 (`category=economy`) | research §2 A | STOP 신규 카테고리 1 |
| **G5b** | 국세청 RSS catalog 합류 (`category=tax_saving`) | research §2 B | STOP 신규 카테고리 2 |
| **F1** | `feedparser>=6.0` 의존성 추가 + `uv.lock` 갱신 | research §3 | RSS 파싱 표준화 |
| **G3-test** | `tests/test_e2e_scenario.py` 가 5 카테고리 카드 모두 노출 검증 보강 | research §5 | 카테고리 5 회귀 차단 |
| **A6** | `app/curation/normalize.py` 의 `CATEGORY_WHITELIST` 가 economy + tax_saving 이미 포함 (cycle 4 a2 에서 박힘) | normalize.py 검증 | 변경 X |
| **V3** | `published_streak` SQL view + 헤더 노출 (stretch 합류) | cycle 4 council | 7일 streak 데이터 누적 후 의미 |
| **AC-5.x** acceptance | RssAdapter / 카테고리 5 / V3 streak 헤더 | research | 회귀 차단 |

## 1-S. Stretch (cycle 5 안에서 합류 옵션)

| ID | 항목 | 가치/비용 |
|----|------|-----------|
| R4 | `Dockerfile.test uv.lock` 미참조 → `COPY uv.lock + uv sync --frozen --extra dev` | 가치 中 / 비용 낮음. drift 차단 |
| E5 | `/api/stats` 60/min limit storage 격리 fixture | 가치 中 / 비용 中. 운영 hardening |

## 2. Drop (cycle 6+ — PROJECT_DONE 도달 시 운영 단계)

| 항목 | 이유 |
|------|------|
| E3 한글 wide-char | UX 보강 — 운영 단계 |
| E4 멘토링 fixture | adapter 정교화 — 운영 단계 |
| E6 주석 명확화 | docs |
| E7 자정~04:00 streak | "어제까지" 분기 — UX 보강 |
| R2 ValueError 메시지 grep | 운영 alert 룰 |
| R3 limiter CI 격리 | conftest fixture |
| V2 X-Forwarded-For trusted_proxies | reverse proxy 도입 |
| V5-V7 라벨 시각 / 사회적 증거 / OAuth | cycle 6+ UX/인증 |
| LLM 임팩트 정량화 | cycle 6+ GPM |
| D3 라벨 가중치 하향 | 모수 누적 후 |
| M2/M3 referral / 알림 | Activation 안정 후 |

---

## 3. 랭킹 (spec 입력)

cycle 5 STOP 직결 + cost 절약:

1. **G5+F1** RssAdapter generic + feedparser
2. **G5a** KOSIS RSS (economy)
3. **G5b** 국세청 RSS (tax_saving)
4. **G3-test** 카테고리 5 회귀 보강
5. **V3** published_streak 헤더 (stretch 합류 결정)

(stretch) **R4** Dockerfile.test lock / **E5** stats limiter 격리

---

## 4. SPEC freeze 입력 — Acceptance Criteria 후보

- **AC-5.1** `app/sources/rss_adapter.py` `RssAdapter(SourceAdapter)` 신규 — feedparser 기반, URL+category mapping
- **AC-5.2** KOSIS RSS 1+ 카탈로그 합류 → category=`economy` 카드 1+
- **AC-5.3** 국세청 RSS 1+ 카탈로그 합류 → category=`tax_saving` 카드 1+
- **AC-5.4** `feedparser>=6.0` `uv.lock` 갱신 + `Dockerfile.python` 빌드 호환
- **AC-5.5** `_build_default_adapters` 가 RssAdapter 합류 (env `RSS_FEEDS` 활성 시)
- **AC-5.6** `/api/feed` 응답 카테고리 5+ (government_grant + investment + youth_policy + economy + tax_saving) — fixture 또는 실 fetch
- **AC-5.7** `published_streak` SQL view — KST 자정 기준 연속 streak 일수 + `/api/stats.streak_days` 와 정합 + 헤더 노출 컴포넌트 (`StreakBadge`)
- **AC-5.8** cycle 1+2+3+4 acceptance 모두 회귀 통과

---

## 다음 단계

`/ralph-ideation-done` 또는 다음 ralph-tick → gate-verify(IDEATION→SPEC) → phase-spec.

cycle 5 의 spec 핵심 약속: "RssAdapter + 2 RSS 카탈로그 합류 + V3 streak 헤더 = STOP 6/6 충족 → PROJECT_DONE 가능".
