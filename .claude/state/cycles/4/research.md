# Cycle 4 — RESEARCH

작성일: 2026-05-09T14:10:00Z
입력: `cycles/3/gaps.md` (cycle 4 이월 12) + `cycles/3/stop-check.md` (잔여 3 STOP 조건) + CLAUDE.md
페르소나: 메인 합성 (cycle 1 의 5명 dispatch 비용 회피, cycle 2/3 패턴 따름)

---

## 0. cycle 4 의 본질 — 가설

cycle 3 = 5명 베타 트래픽 도입 사이클 (어댑터 1 → 2, 보안 surface, 카피 단일화, 배포 진입로).

cycle 4 = **콘텐츠 다양화 + e2e 검증 + STOP 도달 사이클**. 잔여 STOP 조건 3개 (어댑터 ≥3, 카드 ≥30, e2e 시뮬레이션) 를 모두 닫는 것이 본 사이클의 약속.

cycle 5+ = 운영 단계 — LLM 요약, OAuth, 개인화, 사회적 증거 etc. (build phase 종료 후).

---

## 1. 외부 소스 후보 — 어댑터 ≥ 3 (G1)

cycle 3 에 박힌 2 (seed + DART) 위에 1개 이상 합류해야 STOP 충족. 5명 베타 환경에서 신뢰 가능한 한국 정부/공공 데이터 소스 후보.

### A. 정부24 OpenAPI (1순위 추천)

| 항목 | 값 |
|------|----|
| 도메인 | 정부 지원금 / 사업 (`category=government_grant`) |
| 엔드포인트 | `https://api.odcloud.kr/api/...` (공공데이터포털 카탈로그 다수) |
| 인증 | API key (공공데이터포털 발급, 무료) |
| 갱신 빈도 | 수시 (일 단위 fetch 충분) |
| 데이터 형식 | JSON, 페이지네이션 |
| 라이선스 | 공공누리 1유형 (출처 표시 시 자유 사용) |
| 매력도 | ★★★ — show-money 의 도메인 정의에 가장 정합 ("당신이 받을 수 있는 X 만원") |

**리스크**:
- 공공데이터포털 API 리스트 너무 광범위 — 단일 endpoint 가 아니고 여러 카탈로그 (창업 지원, 청년 정책, 경기도 정책 등) 존재. cycle 4 에서 1~2 카탈로그만 선택.
- 응답 schema 가 카탈로그별로 다름 → DartAdapter 패턴 그대로 재사용 어려움. cycle 4 의 `Gov24Adapter` 가 단일 카탈로그 한정으로 시작 후, cycle 5+ 의 Adapter 추상화 (3-layer split) 시점에 통합.

### B. KOSIS 통계청 RSS (2순위)

| 항목 | 값 |
|------|----|
| 도메인 | 거시 경제 / 시장 트렌드 (`category=stock` 또는 `economy`) |
| 엔드포인트 | RSS feed (예: `https://kostat.go.kr/rss/...`) 또는 OpenAPI |
| 인증 | RSS 무인증 / OpenAPI key |
| 갱신 빈도 | 일/주 단위 |
| 매력도 | ★★ — DART 와 카테고리 겹침 (`investment` 또는 신규 `economy`) |

**리스크**: RSS 기반이면 카드 형식 변환 시 본문 요약 LLM 필요. cycle 4 LLM 미도입 시 RSS 제목 + 1줄 추출만.

### C. 공공데이터포털 카탈로그 — 청년정책 (3순위)

청년 창업 / 청년 주거 / 청년 일자리 카탈로그 묶음. 5명 베타 페르소나 (개발자 본인 + 친구 4명) 가 청년이라면 가치 ★★★. 단 cycle 4 의 IDEATION 에서 페르소나 검증.

### 권고 (메인)

**1차 합류**: 정부24 OpenAPI 의 단일 카탈로그 (예: 청년 창업 지원금) → `app/sources/gov24_adapter.py`. DartAdapter 패턴 재사용. seed + DART + Gov24 = 3 어댑터 STOP 충족.

**2차 합류** (cycle 4 stretch 또는 cycle 5): KOSIS RSS 또는 청년정책 카탈로그.

---

## 2. 카드 ≥ 30 (G2) — 누적 시나리오

cycle 4 종료 시점 카드 수 추정:

| 출처 | 1회 fetch 카드 수 | cycle 4 종료 누적 |
|------|------------------|-------------------|
| seed | 1 | 1 |
| DART (5-type whitelist) | 일 0~10 (공시 빈도 의존) | 7일 가정 시 0~70 |
| Gov24 청년 창업 카탈로그 | 1회 fetch 약 20~50 (페이지네이션 1회) | 1회만 적재 후 일별 갱신 작은 수 |

**fetch 시점 적재 추정**: Gov24 1회 fetch 만으로도 카드 30 충족 가능. DART 7일 누적 + Gov24 1회 + seed 1 = 70+ 도달.

→ **G1 어댑터 합류 자체가 G2 의 자연 충족**. 단, DART_API_KEY 미설정 시 DART 기여 0.

**카테고리 ≥ 5**:
- cycle 3 시점 카테고리 = `government_grant` (seed) + `investment` (DART). 2개.
- cycle 4: + `youth_policy` (Gov24 청년 카탈로그) 또는 `economy` (KOSIS) — 3개. 5개 충족 부족.
- cycle 4 stretch 또는 cycle 5: KOSIS + 부업/사이드인컴 RSS + 절세 가이드 RSS = 5+ 도달.

→ **카테고리 ≥ 5 는 cycle 4 단일 사이클로 충족 어려움**. STOP 조건 완화 협상 필요 (사용자 결정) 또는 cycle 5 까지 연장.

---

## 3. e2e 시뮬레이션 (G3) — 도구 후보

5명 베타 대신 자동 테스트가 사용자 역할 — "카드 노출 → 유용함 라벨 → 외부 링크 클릭 → events 기록" 시나리오.

### A. Playwright (헤드리스 브라우저, 1순위)

| 장점 | 실 사용자에 가장 가까운 시뮬레이션. localStorage `anon_<32hex>` 자동 생성, CSS 깨짐 시각 검증 가능 |
| 단점 | docker compose 에 추가 컨테이너 필요 (Playwright Python image 약 1GB). CI 비용 증가 |

### B. pytest + httpx 시나리오 (2순위)

| 장점 | docker 추가 의존성 없음. 기존 cycle 1+2 acceptance 패턴 재사용 |
| 단점 | localStorage / fetch 흐름은 직접 시뮬레이션 (anon_id 헤더 + POST 직접 호출). UI 깨짐은 검증 불가. 그러나 STOP 조건이 "API 호출로 시뮬" 명시 — 충분 |

### 권고

**B 채택**: pytest + httpx 시나리오. cycle 4 의 핵심 1 task로 `tests/test_e2e_scenario.py` 추가.
- localStorage 발급 흉내 → `X-Anonymous-Session-Id` 헤더 직접 주입 또는 conftest fixture
- GET /api/feed → 카드 1+ 건 확인
- POST /api/events (`session_open`) → 201
- POST /api/events (`feedback_label`) → 201
- POST /api/events (`curation_item_click`) → 201
- DB 검증: 4 이벤트 모두 적재됨

cycle 5+ 에서 Playwright 합류 시 본격 헤드리스. cycle 4 = API 시뮬로 충족.

---

## 4. cycle 3 의 잔여 hardening (V1-V8) — cycle 4 합류 가치

### 4.1 즉시 합류 권고 (cycle 4 본 사이클)

| ID | 항목 | 합류 사유 |
|----|------|-----------|
| V1 | `uv.lock` + CI `uv sync --frozen` | 5명 베타 트래픽 본격화 직전 빌드 안정성. 1 task |
| V3 | `published_streak` SQL view + 헤더 노출 | cycle 4 에서 7일 streak 측정 시작 — 헤더 노출 시점 적정 |
| V4 | 운영자 집계 쿼리 README 4줄 또는 `/api/stats` | 베타 트래픽 누적 시작 후 1주차에 운영자 조회 도구 필수 |

### 4.2 합류 보류 (cycle 5+)

| ID | 항목 | 보류 사유 |
|----|------|-----------|
| V2 | X-Forwarded-For trusted_proxies | reverse proxy 도입 시점 |
| V5 | 라벨 버튼 시각 피드백 | UX 보강은 모수 누적 후 |
| V6 | 사회적 증거 ("N명이 봤어요") | 데이터 누적 후 |
| V7 | OAuth (anon localStorage 오염 해결) | 인증 도입 시점 |
| V8 | QA 잔여 (R1-R4, H4, H5) | cycle 4 안에서 합류는 옵션 — IDEATION 에서 결정 |
| G4 | LLM 요약 / A/B | cycle 5+ GPM |

---

## 5. 측정 지표 가설 (cycle 4 종료 시점)

| 지표 | cycle 3 baseline | cycle 4 기대 |
|------|------------------|--------------|
| DAU | ≥ 1 (개발자 본인) | ≥ 3 (5명 중 활성 60%) |
| 카드 노출 (`/api/feed` 응답) | seed 1 | ≥ 30 (Gov24 합류 후) |
| 유용함 비율 모수 | 0~5 | ≥ 10 (5명 × 평균 2 라벨) |
| cta_click 누적 | 0~5 | ≥ 10 (외부 링크 클릭 본격) |
| 7일 published streak | 0 → 1 시작 | 7 (cycle 4 종료일 = streak 1주) |
| DART API 성공률 | n/a | ≥ 90% |
| Gov24 API 성공률 (신규) | n/a | ≥ 90% |
| e2e 시나리오 PASS | n/a | 100% (자동 회귀) |

---

## 6. 위험 / 가설 검증 필요

- **R1**: 정부24 OpenAPI 카탈로그 선택 — 잘못 고르면 5명 베타 페르소나에 무관한 데이터 (예: 농업 보조금) 가 카드 30 채움 → cycle 4 IDEATION 에서 페르소나 fit 검증 필수
- **R2**: DART_API_KEY 가 사용자 환경에서 미설정이면 카드 30 추정의 70% 가 0 — Gov24 단독으로 30 충족 가능한지 카탈로그 선택 시 검증
- **R3**: pytest e2e 시나리오가 실 브라우저 동작과 괴리 — localStorage 발급/parsing 차이가 있을 수 있어 conftest fixture 명시
- **R4**: 카테고리 ≥ 5 STOP 조건 — cycle 4 단일 사이클로 어려움. 사용자에게 STOP 조건 완화 (`≥ 3 카테고리`) 제안 또는 cycle 5 연장 결정 필요

---

## 7. cycle 4 IDEATION 에 넘길 핵심 질문

1. 정부24 카탈로그 단일 선택 — 청년 창업 / 일반 사업 지원 / 청년정책 중?
2. e2e 시나리오 도구 — Playwright vs pytest+httpx?
3. V3 streak 헤더 + V4 stats 합류 — 본 사이클 vs cycle 5?
4. STOP 조건 카테고리 ≥ 5 완화 — `≥ 3` 으로 PR 또는 cycle 5 까지 연장?

---

## 다음 단계

`/ralph-research-done` 또는 다음 ralph-tick 이 gate-verify(RESEARCH→IDEATION) 실행 → IDEATION 진입.

cycle 4 ideas.md 의 발산 입력으로 본 research.md 의 7 핵심 질문 + 12 이월 항목 + 외부 소스 후보 3개 활용.
