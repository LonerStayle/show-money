# Cycle 5 — RESEARCH

작성일: 2026-05-09T18:25:00Z
입력: cycles/4/stop-check.md (FAIL=카테고리≥5) + cycles/4/gaps.md (cycle 5 이월 15)
페르소나: 메인 합성

---

## 0. cycle 5 의 본질

cycle 5 = **카테고리 ≥5 STOP 충족 사이클**. cycle 4 종료 시점 STOP 6 중 5 충족, 카테고리 ≥5 만 미달 (현재 3 = government_grant + investment + youth_policy). cycle 5 종료 후 PROJECT_DONE 가능.

**가설**: 카테고리 cap 충족이 핵심. stretch 14 항목은 보조이며 cycle 5 안에 모두 합류는 비용 폭증 — IDEATION 에서 1-2개 선택.

---

## 1. 추가 카테고리 후보

cycle 4 까지 카테고리 3 + 추가 2+ 필요. 신규 카테고리 후보 (CLAUDE.md "사용자에게 돈이 되는 정보" 도메인 정합):

| 카테고리 ID | 한국어 라벨 | 대상 데이터 소스 후보 | 매력도 |
|------------|-------------|---------------------|--------|
| `economy` | 거시 경제 / 시장 트렌드 | KOSIS RSS, 한국은행 통계 | ★★★ — 데이터 신뢰 + 무료 |
| `tax_saving` | 절세 가이드 | 국세청 RSS, 정부24 절세 카탈로그 | ★★★ — show-money 도메인 핵심 |
| `side_income` | 부업 / 사이드 인컴 | 커뮤니티 RSS (제한 있음), 정부 부업 카탈로그 | ★★ — 신뢰도 ↓ |
| `real_estate` | 부동산 | 한국부동산원 RSS, 청년 주거 (이미 youth_policy 와 겹침) | ★ — 중복 |
| `stock` | 주식 시장 트렌드 | DART 와 겹침 — DART category="investment" 인데 별도 신호 추출 가능 | ⚠️ 기존 스코프 |

→ **권고**: KOSIS (`economy`) + 국세청 (`tax_saving`) 2 어댑터 합류 = 카테고리 5 충족 (government_grant + investment + youth_policy + economy + tax_saving).

---

## 2. 데이터 소스 디테일

### A. KOSIS — `economy`

| 항목 | 값 |
|------|----|
| 기관 | 통계청 (kostat.go.kr) |
| 인터페이스 | OpenAPI + RSS |
| 인증 | OpenAPI key (무료, 일 호출 한도) |
| 갱신 빈도 | 일/주 |
| 매력도 | ★★★ — 거시 경제 지표 (CPI, 금리, 실업률) 가 "다음에 어떻게 돈을 벌고/아낄 것인가" 의 컨텍스트 |

### B. 국세청 절세 — `tax_saving`

| 항목 | 값 |
|------|----|
| 기관 | 국세청 / 정부24 절세 카탈로그 |
| 인터페이스 | RSS (국세청 새소식) 또는 정부24 OpenAPI |
| 인증 | RSS 무인증 / OpenAPI key |
| 매력도 | ★★★ — show-money 의 도메인 핵심 ("절세") |

→ cycle 5 = 1 task = 두 어댑터 동시 합류 또는 단일 합류 후 cycle 6 ?

**결정 후보 (IDEATION 에서)**:
- (a) 두 어댑터 동시 (cycle 5 의 IMPLEMENT 비용 ↑ but 1 사이클로 PROJECT_DONE)
- (b) 1 어댑터만 cycle 5, 다른 1 cycle 6 (안전 but cost 5/12 → 6/12)
- (c) 통합 RSS 어댑터 (`RssAdapter` generic) + URL 1-2 카탈로그 mapping (구조 우위 but 복잡도 ↑)

권고: **(c) RssAdapter generic + 2 카탈로그**. cycle 4 의 3-layer 추출 + normalize chokepoint 가 이미 박혀있어 RssAdapter 가 이 패턴 재사용. 비용 ≤ (a) 대비 작음.

---

## 3. RssAdapter 추가 vs OpenAPI 추가

| 비교 | RssAdapter (generic) | OpenAPI Adapter (DartAdapter / Gov24Adapter 패턴) |
|------|---------------------|--------------------------------------------------|
| 신규 모듈 수 | 1 (`rss_adapter.py`) | 2 (`kosis_adapter.py` + `nts_adapter.py`) |
| 응답 schema | RSS 표준 (title/link/pubDate/description) | 카탈로그별 다름 |
| 의존성 추가 | `feedparser>=6.0` (Python RSS lib) | 추가 X (httpx 만) |
| 카테고리 매핑 | RSS source 별 hardcode (URL → category) | 어댑터 자체가 source_id + category 결정 |
| cycle 5 비용 | 1 모듈 + 1 의존성 + 1 카테고리 매핑 | 2 모듈 + 어댑터 등록 |

→ RssAdapter generic 이 비용 절약. 단 의존성 1개 (feedparser) 추가 — uv.lock 갱신.

---

## 4. cycle 5 안에서 다룰 stretch (cycle 4 council 잔여)

cycle 5 의 critical path 외, IDEATION 에서 합류 결정:

| ID | 항목 | 합류 후보? |
|----|------|----------|
| V3 | published_streak 헤더 노출 | ★★ — cycle 5 후 1주 streak 데이터 누적 시 효과 측정 가능 |
| E5 | /api/stats 60/min rate-limit storage 격리 | ★ — 운영 hardening |
| R4 | Dockerfile.test uv.lock 미참조 | ★ — drift 차단 |
| 나머지 | E3/E4/E6/E7/R2/R3/V2/V5/V6/V7/LLM/D3/M2/M3 | cycle 6+ (PROJECT_DONE 후 운영 단계) |

권고: **V3 합류** (cycle 5 stretch). RssAdapter + V3 = cycle 5 spec 후보.

---

## 5. 측정 지표 가설 (cycle 5 종료)

| 지표 | cycle 4 baseline | cycle 5 기대 |
|------|------------------|--------------|
| 카테고리 수 | 3 | 5 (economy + tax_saving 합류) |
| 어댑터 수 | 3 | 4-5 (RssAdapter 1 generic 또는 2 OpenAPI) |
| 카드 수 | ≥30 (fixture) | ≥30 + RSS 추가 (실 환경 시) |
| 7일 streak | 1 | 7+ (cycle 5 종료일 = 누적 ≥7) |
| `/api/stats` 6 지표 | 박힘 | + RssAdapter 의 success_rate (8 지표 가능) |

---

## 6. 위험 / 가설

- **R1**: KOSIS / 국세청 OpenAPI key 발급 의존 — 사용자 액션 필요 (DART/Gov24 와 동일)
- **R2**: RSS 응답 schema 카탈로그별 차이 — `feedparser` 가 표준화하지만 description 의 HTML/요약 추출 시 정합 검증
- **R3**: feedparser 라이센스 (BSD) — 공급망 acceptable
- **R4**: cycle 5 IMPLEMENT 비용 = ~7-9 step (RssAdapter + 의존성 + 매핑 + 테스트 + scheduler 합류 + V3 stretch). cost 4→5/12 도달 후 여유 7

---

## 7. cycle 5 IDEATION 에 넘길 핵심 질문

1. RssAdapter generic vs 2 OpenAPI 어댑터?
2. economy + tax_saving 동시 합류? 또는 1 + 1 (cycle 6)?
3. V3 published_streak 헤더 cycle 5 합류? cycle 6?
4. PROJECT_DONE 도달 시 last cycle 의 최종 검증 기준 (사용자 `make test` 실행 강제 vs 자동 SKIP) ?

---

## 다음 단계

`/ralph-research-done` 또는 다음 ralph-tick 이 gate-verify(RESEARCH→IDEATION) → IDEATION 진입.
