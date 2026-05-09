# Cycle 4 — SPEC (DRAFT)

생성일: 2026-05-09T14:30:00Z
입력: ideas.md (cycle 4) + research.md + cycles/3/gaps.md
auto-freeze: ✅ (`.claude/config/spec-auto-freeze.flag` 존재)

---

## 0. 사이클 4 핵심 약속

> **cycle 3 의 5명 베타 트래픽 진입로 + 보안 surface + 측정 인프라 위에 (Gov24 어댑터 + 3-layer 추출 + e2e 시나리오 + /api/stats 측정 가시화) 4 축을 얹어 STOP 조건 6 중 5 충족시킨다 (카테고리 ≥5 만 cycle 5 이월).**

cycle 4 본질 = **콘텐츠 다양화 + e2e 검증 + STOP 도달**. cycle 5+ = LLM 요약 / 인증 / 개인화 / 운영 단계.

---

## 1. 채택 (★★★ 합의 + ★★ 핵심)

| ID | 항목 | 출처 | 채택 사유 |
|----|------|------|-----------|
| G1 | `app/sources/gov24_adapter.py` 신규 — 청년 정책 카탈로그 (공공데이터포털 OpenAPI) | ideas R4 #1 | STOP 어댑터 ≥3 + 카드 ≥30 직결 |
| A1 | 3-layer 추출 — `app/sources/_client.py` (HTTP) + `app/sources/_filter.py` (whitelist) + `app/sources/_normalize.py` (NormalizedItem 변환). `BaseSourceAdapter` 외부 계약 보존 | ideas R4 #2 | DartAdapter+Gov24Adapter 동일 패턴 → 부채 차단 |
| a2 | `app/curation/normalize.py` 공통 chokepoint (cta_url scheme + 요약 trim + category 매핑) | ideas R4 #3 | C2 fix 이후 cta_url 검증 단일 지점 강화 |
| G3 | `tests/test_e2e_scenario.py` — pytest+httpx, session→feedback→click 4 이벤트 자동 시뮬레이션 | ideas R4 #4 | STOP e2e 직결 |
| a3 | `tests/fixtures/{dart,gov24}/*.json` snapshot — offline 결정성 | ideas R4 #5 | DART_API_KEY 미설정 환경에서도 G2 카드 30 검증 |
| V1 | `uv.lock` 커밋 + `Dockerfile.python` 빌드 시 `uv sync --frozen` | ideas R4 #6 | 5명 베타 트래픽 빌드 안정성 |
| V4 | `GET /api/stats` 엔드포인트 — 6 지표 SQL 집계 (DAU / 유용함 비율 / cta_click / 7일 streak / dart_success_rate / gov24_success_rate) | ideas R4 #7 | funnel drop 가시화 + retention baseline |

## 1-S. Stretch (cycle 4 안에서 합류 옵션, IMPLEMENT 시점 결정)

| ID | 항목 | 채택 조건 |
|----|------|-----------|
| A2 | `ADAPTER_REGISTRY: dict[str, Callable]` + `enabled_adapters` settings 플래그 | A1 추출 후 ≤2 step 추가 비용이면 합류 |
| a1 | AdapterHealth 메트릭 (events 재사용, last_run/success_rate/item_count 별도 event_type) | V4 stats 와 자연 동조 |
| D4 | 출처 신뢰도 배지 (정부 공식 vs 커뮤니티) — `source_trust_level` 컬럼 + 프론트 배지 | normalize 공통 chokepoint 와 함께 정의 시 |
| M1 | "오늘 카드 유효기간 D-day 카운트다운" — `expires_at` 컬럼 + 프론트 뱃지 | DB migration 0003 추가 비용 감안 시 |
| G2-stretch | DART_API_KEY 미설정 환경에서 Gov24 단독 카탈로그 페이지네이션 30 충족 검증 | acceptance test 1건 추가 |

## 2. Drop / 보류 (cycle 5+)

| 항목 | 이유 |
|------|------|
| V3 published_streak 헤더 노출 | streak 단독 효과 측정 어려움 — cycle 5 측정 인프라 안정 후 (cycle 4 V4 stats 가 streak 카운트 노출은 함) |
| Playwright 헤드리스 e2e | YAGNI — pytest+httpx 충분 |
| V2 X-Forwarded-For trusted_proxies | reverse proxy 도입 시점 |
| V5 라벨 버튼 시각 피드백 | 모수 누적 후 |
| V6 사회적 증거 ("N명이 봤어요") | 데이터 누적 후 |
| V7 OAuth (anon localStorage 오염) | 인증 도입 시점 |
| LLM 임팩트 정량화 / A/B 플래그 | cycle 5+ GPM 별도 |
| D3 "이미 알고 있음" → 소스 가중치 하향 | 라벨 모수 누적 후 |
| M2 친구 초대 referral / M3 알림 동의 | Activation 안정 후 |
| QA 잔여 V8 (R1-R4 + H4 + H5) | cycle 5+ hardening batch |
| 카테고리 ≥ 5 STOP 완화 | 해자 보호 — cycle 5 까지 연장 |

---

## 3. 사용자 시나리오

### S1 — 5명 베타 사용자 (cycle 3 진입로 + 새 카드 30+ 흐름)

- 트리거: 친구가 보낸 trycloudflare URL 클릭 (cycle 3 동일)
- 흐름:
  1. localStorage `anon_<32hex>` 발급 + `session_open` emit (cycle 2)
  2. 헤더 "오늘, 돈이 되는 정보"
  3. 카드 30+ 건 표시 — seed 1 + DART (5-type) + Gov24 (청년 정책) 다중 카테고리
  4. 라벨 3-버튼 + CTA "정보 확인하기 →" (cycle 3 C1) 또는 어댑터별 cta_label
  5. 👍 → `feedback_label` (cycle 2 dedup 24h)
  6. CTA → `curation_item_click` (cycle 1 chokepoint + cycle 4 a2 normalize.py 강화)
- 기대: 5명 평균 2 라벨 + 2 CTA 클릭 → cta_click 누적 ≥ 10

### S2 — 운영자 funnel 점검 (V4 stats 신규)

- 트리거: 운영자가 베타 1주차 결과 점검 시도
- 흐름:
  1. `GET /api/stats` (인증 X — 5명 베타 한정, cycle 5 OAuth 도입 시 게이트)
  2. 응답 JSON: `{dau: 3, useful_ratio: 0.6, cta_clicks: 12, streak_days: 7, dart_success: 0.95, gov24_success: 0.92}`
  3. 운영자 funnel drop 위치 파악 가능
- 기대: 1주차 회고 회의 시 Activation→Retention 단절 위치 가시화

### S3 — e2e 자동 시뮬 (G3 신규)

- 트리거: `make test` 또는 CI
- 흐름:
  1. pytest fixture 가 `X-Anonymous-Session-Id` 헤더 주입
  2. `GET /api/feed` → 카드 1+ 건 (a3 fixture 의 stub items)
  3. `POST /api/events session_open` → 201
  4. `POST /api/events feedback_label item_id=X label=useful` → 201
  5. `POST /api/events curation_item_click item_id=X cta_url=https://...` → 201
  6. DB SELECT — 4 이벤트 모두 적재 + payload 검증
- 기대: STOP e2e 시뮬 자동 회귀

### S4 — 운영자 빌드 (V1 lock 검증)

- 트리거: 새 환경 `docker compose build`
- 흐름:
  1. Dockerfile builder stage 가 `uv sync --frozen` 으로 lock 기반 install
  2. lock 누락/스키마 불일치 시 빌드 즉시 실패 (silent CVE/breaking change 차단)
- 기대: 매 빌드 동일 의존성 버전

---

## 4. Acceptance Criteria

- [ ] **AC-4.1** `app/sources/gov24_adapter.py` `Gov24Adapter(BaseSourceAdapter)` 신규 — 청년 정책 카탈로그 1회 fetch + 5+ NormalizedItem 변환 (실 응답 또는 fixture)
- [ ] **AC-4.2** 3-layer 분리 — `app/sources/_client.py` HTTP fetch 공통, `app/sources/_filter.py` 어댑터별 whitelist, `app/sources/_normalize.py` raw→NormalizedItem. `BaseSourceAdapter` 외부 계약 (`source_id`, `async fetch()`) 보존
- [ ] **AC-4.3** `app/curation/normalize.py` 신규 — `normalize_cta_url(url) -> str | None` (scheme + path traversal 차단) + `normalize_summary(text, max_chars) -> str` (요약 1줄 trim) + `normalize_category(raw) -> str` (whitelist 매핑)
- [ ] **AC-4.4** `tests/test_e2e_scenario.py` — `test_session_to_click_funnel` (4 이벤트 자동 시뮬 + DB 검증)
- [ ] **AC-4.5** `tests/fixtures/dart/list.json` + `tests/fixtures/gov24/youth_policy.json` snapshot 파일 + 어댑터 단위 테스트 fixture monkeypatch
- [ ] **AC-4.6** `uv.lock` 커밋 + `Dockerfile.python` builder stage 가 `uv sync --frozen` 사용 + 미존재 시 빌드 실패
- [ ] **AC-4.7** `GET /api/stats` JSON 응답 — `{dau, useful_ratio, cta_clicks, streak_days, dart_success, gov24_success}` 6 키 (rate-limit 60/min 적용)
- [ ] **AC-4.8** scheduler 가 `_build_default_adapters` 에서 `Gov24Adapter` 자동 합류 (env `GOV24_API_KEY` 설정 시) → 어댑터 ≥ 3 (seed + DART + Gov24)
- [ ] **AC-4.9** `/api/feed` 응답 길이 ≥ 30 (실 fetch 또는 fixture 시드 기반 — `make seed-cycle4` 타깃 추가)
- [ ] **AC-4.10** cycle 1+2+3 acceptance (`tests/test_acceptance.py` + `test_cycle2_acceptance.py` + `test_cycle3_acceptance.py`) 모두 회귀 통과 (코드 호환)

---

## 5. 비기능 요구

| 영역 | 기준 |
|------|------|
| 성능 | Gov24 fetch + upsert 50건 < 5s. `/api/stats` 응답 < 200ms (6 SQL 집계) |
| 보안 | normalize.py chokepoint 단일화 — cta_url + 요약 + category 모두 화이트리스트. GOV24_API_KEY env-only (cycle 3 DART 패턴 동일) |
| 관측 | AdapterHealth event_type (stretch) — V4 stats 의 success rate 집계 baseline |
| 회귀 | cycle 1+2+3 acceptance 누적 33+ 테스트 + cycle 4 의 신규 ≥ 6 테스트 = 40+ 통과 |
| 결정성 | a3 fixture 격리로 offline 빌드/테스트 가능 — DART/Gov24 키 없이도 e2e + acceptance 통과 |

---

## 6. 측정 지표 가설

| 지표 | cycle 3 baseline | cycle 4 기대 | 측정 |
|------|------------------|--------------|------|
| DAU | ≥ 1 | ≥ 3 (5명 60% 활성) | `/api/stats.dau` |
| 유용함 비율 | 모수 0~5 | 모수 ≥ 10 (5명 × 2) | `/api/stats.useful_ratio` |
| cta_click 누적 | 0~5 | ≥ 10 (STOP 베이스라인) | `/api/stats.cta_clicks` |
| 7일 streak | 0 → 1 | 7 (cycle 4 종료일 = 7일) | `/api/stats.streak_days` |
| DART 성공률 | n/a | ≥ 90% | `/api/stats.dart_success` |
| Gov24 성공률 | n/a | ≥ 90% | `/api/stats.gov24_success` |
| e2e PASS | n/a | 100% | `tests/test_e2e_scenario.py` |
| 카드 수 (`/api/feed` len) | 1 | ≥ 30 (Gov24 합류 후) | AC-4.9 |
| 카테고리 수 | 2 | 3+ (government_grant, investment, youth_policy) | spec §0 (5는 cycle 5 이월) |

---

## 7. UI Spec

### 7.1 변경

cycle 3 UI 그대로 유지. cycle 4 의 UI 추가 X (V3 streak 헤더 cycle 5 이월).

### 7.2 stretch — D4 신뢰도 배지

`source_trust_level: "official" | "community"` 컬럼 추가 + 카드 우측 상단 작은 배지 (정부/공식 = ✓, 커뮤니티 = ⚠️). cycle 4 IMPLEMENT 시점 비용 평가 후 합류.

### 7.3 stretch — M1 D-day 뱃지

`expires_at: datetime | None` 컬럼 + 프론트 카드 헤더 옆 "D-X" 뱃지 (X<7 시 빨간색). cycle 4 IMPLEMENT 시점 결정.

---

## 8. 데이터 모델 변경

### 8.1 신규 alembic 0003 (옵션)

기본 cycle 4 = 마이그레이션 없음. cycle 3 의 0001+0002 위에서 코드 호환만 변경.

stretch 합류 시:
- D4: `curation_items.source_trust_level: text NULL DEFAULT 'community'`
- M1: `curation_items.expires_at: timestamptz NULL`

→ 0003_metadata_columns.py — IMPLEMENT 시점 결정 (D4/M1 합류 합의 시).

### 8.2 Pydantic 스키마

신규 시드 — `app/schemas.py`:
```python
class StatsResponse(BaseModel):
    dau: int
    useful_ratio: float  # 0.0 ~ 1.0
    cta_clicks: int
    streak_days: int
    dart_success: float
    gov24_success: float
```

### 8.3 EventIn Union (옵션, AdapterHealth stretch)

현재 5-type. AdapterHealth (a1) 합류 시 6-type:
- adapter_health: `{source_id, last_run, success_rate, item_count}`

→ a1 stretch 채택 시 schemas.py 확장.

---

## 9. 컴포넌트 경계 (cycle 4 추가)

```
app/
  sources/
    base.py             # cycle 2
    seed_adapter.py     # cycle 2
    dart_adapter.py     # cycle 3 (3-layer 분리 대상)
    gov24_adapter.py    # cycle 4 G1 신규
    _client.py          # cycle 4 A1 신규 (HTTP fetch 공통)
    _filter.py          # cycle 4 A1 신규 (whitelist 추상)
    _normalize.py       # cycle 4 A1 신규 (NormalizedItem 변환)
  curation/
    upsert.py           # cycle 3 (변경 없음)
    normalize.py        # cycle 4 a2 신규 (cta_url + summary + category chokepoint)
  schemas.py            # cycle 4 신규 StatsResponse + (옵션) AdapterHealth
  scheduler.py          # cycle 4 _build_default_adapters 에 Gov24Adapter 추가
  main.py               # cycle 4 GET /api/stats 추가
  config.py             # cycle 4 gov24_api_key 추가

tests/
  test_e2e_scenario.py  # cycle 4 G3 신규
  test_cycle4_acceptance.py # cycle 4 신규 (AC-4.x 검증)
  fixtures/
    dart/list.json      # cycle 4 a3 신규
    gov24/youth_policy.json # cycle 4 a3 신규

uv.lock                 # cycle 4 V1 신규
Dockerfile.python       # cycle 4 V1 builder stage 수정 (uv sync --frozen)
.env.example            # cycle 4 GOV24_API_KEY placeholder
```

---

## 10. auto-freeze (다음 tick 자동 진입)

`.claude/config/spec-auto-freeze.flag` 존재 → 다음 ralph-tick 이 `cycles/4/spec-frozen.flag` 자동 생성 + IMPLEMENT 진입.
