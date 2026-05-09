# Cycle 4 — Implementation Plan

생성일: 2026-05-09T14:40:00Z
입력: spec.md (frozen 14:35Z, AC-4.1~4.10) + cycle 3 패턴
원칙: 한 step = 한 tick = 한 PR. cycle 1+2+3 회귀 차단.

---

## 진행 마커: `[ ]` 미완료 / `[~]` 진행중 / `[x]` 완료 / `[!]` 실패 (재시도)

---

## S1 [x] — `tests/fixtures/{dart,gov24}/*.json` snapshot 추가 (a3)

- 생성: `tests/fixtures/dart/list.json` — DART API 응답 stub (5-type 중 3 type 샘플 + 1 type-X 노이즈)
- 생성: `tests/fixtures/gov24/youth_policy.json` — 공공데이터포털 청년 정책 응답 stub (5+ items)
- 검증: AC-4.5
- 의존: 없음 (DB 미접속)

## S2 [x] — `app/sources/_client.py` HTTP fetch 공통 추출 (A1 1/3)

- 생성: `app/sources/_client.py` — `async def http_get_json(url, params, *, client_timeout=10.0, total_timeout=15.0) -> dict` (httpx + asyncio.wait_for 이중 가드. DartAdapter 의 `_fetch_raw` 패턴 일반화)
- 검증: AC-4.2 (1/3)
- 의존: S1

## S3 [x] — `app/sources/_filter.py` + `_normalize.py` 추출 (A1 2/3, 3/3)

- 생성: `app/sources/_filter.py` — `whitelist_filter(raw_list, key_fn, allowed_codes) -> list` 일반화
- 생성: `app/sources/_normalize.py` — `to_normalized_item(raw, **fields) -> NormalizedItem | None` 헬퍼
- 검증: AC-4.2 (2/3, 3/3)
- 의존: S2

## S4 [x] — `app/sources/dart_adapter.py` refactor → 3-layer 사용

- 수정: `app/sources/dart_adapter.py` — `_fetch_raw` 를 `_client.http_get_json` 호출, `_filter.whitelist_filter` 로 교체, `_normalize.to_normalized_item` 사용. `BaseSourceAdapter` 외부 계약 (`source_id="dart"`, `async fetch()`) 보존
- 검증: cycle 3 의 `test_dart_adapter_*` 3 테스트 회귀 통과
- 의존: S3

## S5 [x] — `app/curation/normalize.py` 공통 chokepoint (a2)

- 생성: `app/curation/normalize.py` — `normalize_cta_url(url) -> str | None` (https + path traversal 차단), `normalize_summary(text, max_chars=80) -> str` (요약 trim), `normalize_category(raw) -> str` (whitelist: government_grant/investment/youth_policy/economy/tax_saving)
- 수정: `app/curation/upsert.py` — `_validate_cta_url` 을 `normalize.normalize_cta_url` 위임 (호환 유지 wrapper) — 또는 직접 호출 교체
- 수정: `app/sources/_normalize.py` — to_normalized_item 이 normalize.py 헬퍼 사용
- 검증: AC-4.3 + cycle 3 의 cta_url 검증 회귀 통과
- 의존: S3

## S6 [x] — `app/sources/gov24_adapter.py` 신규 + scheduler 합류 (G1)

- 생성: `app/sources/gov24_adapter.py` — `class Gov24Adapter(BaseSourceAdapter)`. `source_id="gov24"`. fetch() 가 `_client.http_get_json` 으로 청년 정책 카탈로그 호출, `_filter` 로 카테고리 필터, `_normalize` 로 변환
- 수정: `app/scheduler.py` `_build_default_adapters` — `if settings.gov24_api_key: adapters.append(Gov24Adapter(...))`
- 수정: `app/config.py` — `gov24_api_key: str | None = None` + `.env.example` placeholder
- 생성/수정: `tests/test_cycle4_acceptance.py` — `test_gov24_adapter_skip_when_no_key`, `test_gov24_adapter_filters_youth_policy_catalog` (fixture 사용)
- 검증: AC-4.1, AC-4.8
- 의존: S2, S3, S5

## S7 [x] — `uv.lock` 생성 + Dockerfile builder `uv sync --frozen` (V1)

- 실행: `uv lock` (사용자 환경에서 1회) → 결과 `uv.lock` 커밋
- 수정: `Dockerfile.python` builder stage — `uv pip install --system ".[dev]"` → `uv sync --frozen --all-extras --no-cache` 또는 동등 (lock 강제)
- 수정: `Makefile` `test-build` 도 lock 사용 (`Dockerfile.test` 가 `Dockerfile.python` 위에 빌드되므로 자동 상속)
- 검증: AC-4.6. lock 누락 시 빌드 실패 검증 → `tests/test_cycle4_acceptance.py:test_uv_lock_in_repo` (Path 존재 검증)
- 의존: 없음 (S1-S6 의 의존성 변동 후 lock 재생성)

## S8 [ ] — `GET /api/stats` 엔드포인트 (V4)

- 수정: `app/main.py` — `@app.get("/api/stats", response_model=StatsResponse)` + `@limiter.limit("60/minute")` (rate-limit 적용)
- 수정: `app/schemas.py` — `class StatsResponse(BaseModel): dau, useful_ratio, cta_clicks, streak_days, dart_success, gov24_success`
- 신규 SQL 집계 (`app/main.py` 또는 `app/stats.py` 헬퍼):
  - `dau` = count(distinct user_id) where event_type='session_open' and occurred_at >= today_kst_start
  - `useful_ratio` = useful_count / total_label_count (event_type='feedback_label')
  - `cta_clicks` = count(*) where event_type='curation_item_click'
  - `streak_days` = 연속 success=true published 일수 (windowing)
  - `dart_success` = sum(success=true and source_id=dart) / sum(source_id=dart)
  - `gov24_success` = same for source_id=gov24
- 검증: AC-4.7. `tests/test_cycle4_acceptance.py:test_stats_endpoint_returns_6_keys`
- 의존: S6 (gov24 source 존재)

## S9 [ ] — `tests/test_e2e_scenario.py` 신규 (G3)

- 생성: `tests/test_e2e_scenario.py` — `test_session_to_click_funnel`:
  - fixture 가 `X-Anonymous-Session-Id: anon_<32hex>` 주입
  - GET /api/feed → 카드 1+ 건 (a3 fixture 시드)
  - POST /api/events session_open → 201
  - POST /api/events feedback_label item_id label=useful → 201
  - POST /api/events curation_item_click item_id cta_url → 201
  - DB SELECT — 4 이벤트 + payload 검증
- 검증: AC-4.4. DB 미가용 시 SKIP 패턴 (cycle 3 동일)
- 의존: S6 (multi-adapter), S5 (normalize)

## S10 [ ] — `tests/test_cycle4_acceptance.py` + cycle 1+2+3 회귀 (AC-4.10)

- 생성/누적: `tests/test_cycle4_acceptance.py` — AC-4.1~4.10 모든 자동 검증 (S6/S7/S8 에서 누적된 것 외 보강):
  - `test_gov24_adapter_*` (S6 누적)
  - `test_normalize_chokepoint_blocks_path_traversal` (S5)
  - `test_uv_lock_in_repo` (S7)
  - `test_stats_endpoint_returns_6_keys` (S8 누적)
  - `test_3layer_adapter_contract_preserved` (S4 회귀)
  - `test_feed_length_geq_30_with_fixtures` (AC-4.9)
- 검증: cycle 1+2+3 acceptance 합산 33+ + cycle 4 신규 ≥ 6 = 40+ collect/PASS
- 의존: 모든 이전 step

## S11 [SKIPPED-stretch] — A2 ADAPTER_REGISTRY (cycle 5 prep)
## S12 [SKIPPED-stretch] — a1 AdapterHealth event_type
## S13 [SKIPPED-stretch] — D4 source_trust_level + 배지 (alembic 0003)
## S14 [SKIPPED-stretch] — M1 expires_at + D-day 뱃지 (alembic 0003)
## S15 [SKIPPED-stretch] — G2 Gov24 단독 30건 충족 검증 (a3 fixture 페이지네이션)

stretch step 은 IMPLEMENT 진행 중 IDEATION 합의 (가치/비용 검토) 후 결정. 본 사이클의 STOP 충족 (어댑터 ≥3 + 카드 ≥30 + e2e) 이 우선.

---

## Step → AC 매트릭스

| AC | step |
|----|------|
| AC-4.1 Gov24Adapter | S6 |
| AC-4.2 3-layer | S2 + S3 + S4 |
| AC-4.3 normalize chokepoint | S5 |
| AC-4.4 e2e 시나리오 | S9 |
| AC-4.5 fixture | S1 |
| AC-4.6 uv.lock | S7 |
| AC-4.7 /api/stats | S8 |
| AC-4.8 어댑터 ≥3 | S6 |
| AC-4.9 카드 ≥30 | S10 (`test_feed_length_geq_30`) |
| AC-4.10 cycle 1+2+3 회귀 | S10 |

---

## 다음 tick

ralph-tick 이 plan.md 첫 `[ ]` step (= S1) 잡아 phase-implement 실행.
