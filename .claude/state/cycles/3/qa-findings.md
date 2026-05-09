# QA Review — cycle 3

작성일: 2026-05-09T12:00:00Z
페르소나: qa-edge-case + qa-regression (메인 종합)

---

## AC 채점 (AC-3.1 ~ AC-3.13)

| AC | 결과 | 근거 |
|----|------|------|
| AC-3.1 Dockerfile multi-stage | PASS | S3 builder/runtime 분리, `appuser` UID 1000, `tests/` 제외. smoke-test.sh 검증 보강 (T10) |
| AC-3.2 DART_API_KEY 미설정 silent skip | PASS | `dart_adapter.py` `if not self.api_key` early return + log.warning. T10 `test_dart_adapter_skip_when_no_key` PASS |
| AC-3.3 5-type whitelist | PASS | `DART_TYPE_TEMPLATES` dict + `_normalize` 필터. T10 `test_dart_adapter_filters_5_whitelist_types` PASS |
| AC-3.4 timeout 이중 가드 | PASS | `httpx.AsyncClient(timeout=10.0)` + `asyncio.wait_for(timeout=15)`. T10 `test_dart_adapter_timeout_returns_empty` PASS |
| AC-3.5 curation_fetch_empty 이벤트 | **UNKNOWN** | emit 코드는 박혀있으나 qa-edge-case #1 의 비원자성 이슈. 운영 영향 추가 검증 필요 |
| AC-3.6 success bool + catch-up 가드 | **UNKNOWN** | 스키마 + 가드는 박혀있으나 qa-regression #2/#3 의 cycle 2 backward 이슈 (실 데이터 마이그레이션 없을 시 catch-up 1회 중복) |
| AC-3.7 ko.ts 9 키 | PASS | 9 키 + CATEGORY 모두 export. 컴포넌트 키 참조 |
| AC-3.8 카피 갱신 | PASS | 헤더/빈상태/에러/seed CTA 모두 갱신 (S1) |
| AC-3.9 copy-guide.md | PASS | 4 섹션 (어휘/톤/형식/이모지 1-rule) |
| AC-3.10 Makefile tunnel + README | PASS | `tunnel` 타깃 + 5명 베타 4-step 가이드 (T9) |
| AC-3.11 CORS + slowapi 60/min | PASS | T8 `test_rate_limit_429_after_60_per_minute` PASS. 단, qa-regression #1 의 cycle 2 회귀 잠재 위험 (현재 conftest는 외부 HTTP 호출이라 미발화) |
| AC-3.12 upsert bulk SELECT | PASS | T7 `test_upsert_bulk_no_n_plus_1` PASS (SELECT count == 1 for 50 items). 단, qa-edge-case #3 의 배치 내 중복 가드 부재 |
| AC-3.13 cycle 1+2 회귀 | **UNKNOWN** | 23 tests collect 통과 (import 깨짐 X). 실제 `make test` 미실행 — DB 환경 기동 후 검증 필요 |

**채점 요약**: PASS 10 / UNKNOWN 3 / FAIL 0

---

## Issues

### 🔴 Critical (cycle 3 안에서 fix 필요)

- **🔴 [qa-edge-case] H1 — `upsert_items` 배치 내 중복 `(source_id, canonical_hash)` 가드 부재**
  - 위치: `app/curation/upsert.py:67-94`
  - 재현: 같은 `source_id` + 동일 title/body 아이템 2개를 같은 `items` 리스트로 호출 → bulk SELECT 가 비어있는 set 반환 → 두 행 모두 `session.add()` → DB unique constraint 부재 시 중복 행 삽입 (또는 IntegrityError)
  - 영향: 피드 카드 중복 노출 + DB 무결성 위반
  - Fix: 검증된 list 처리 시 set 으로 dedup 또는 `existing_hashes` 에 batch 내 캐싱 추가

- **🔴 [qa-edge-case] H2 — scheduler `curation_fetch_empty` + `curation_item_published` 이중 emit 비원자성**
  - 위치: `app/scheduler.py:60-72` (run_daily_jobs)
  - 재현: items_count==0 + 정상 응답 시 두 이벤트가 별도 `write_event` 호출. 첫 emit 후 두 번째 호출 직전에 DB connection 끊기면 `curation_fetch_empty` 만 기록. catch-up `_published_today_kst` 가 published(success=true) 미존재 판단 → 다음 worker 재시작 시 fetch 중복 실행
  - 영향: DART API 불필요한 추가 호출 (rate limit) + 이벤트 중복 적재
  - Fix: 단일 트랜잭션으로 묶거나, fetch_empty emit 을 published(success=true, items_count=0) 의 부수 효과로 통합

### 🟡 Yellow (cycle 4+ 이월 가능)

- **🟡 [qa-regression] R1 — cycle 2 데이터 호환성: 기존 `published` 이벤트(`success` 필드 없음) 가 `_published_today_kst` 의 `payload["success"].astext == "true"` 가드에서 NULL 처리되어 통과 X**
  - 위치: `app/scheduler.py:110`
  - 영향: cycle 2 종료~cycle 3 배포 사이의 published 이벤트가 streak/catch-up 에서 제외 → cycle 3 첫 배포 시 catch-up 1회 추가 발화 (idempotent upsert 라 데이터 오염은 없으나 외부 API 호출 1회 낭비)
  - Mitigation: 의도적 설계 (streak 측정 시작점 = cycle 3, tech-design.md §3.3 명시). README 에 1회 catch-up 발생 명시 추가 권장

- **🟡 [qa-regression] R2 — POST /api/events 의 60/min/IP rate-limit 이 CI 반복 실행 시 cycle 2 회귀 테스트 (`test_invalid_user_id_format_rejected` 5회 + `test_feedback_label_dedup_409` 3회) 합산 임계 도달 가능**
  - 위치: `app/main.py:86`, `tests/test_acceptance.py`/`test_cycle2_acceptance.py`
  - Mitigation: 현재 conftest 는 외부 HTTP 호출 (`http://api:8000`) 이라 매 테스트가 별도 컨테이너 IP — 영향 X. CI 에서 같은 IP 반복 시 위험. 테스트 fixture 에서 Limiter reset 추가 또는 storage_uri 격리

- **🟡 [qa-edge-case] H3 — DART `_doc_url(rcept_no)` path injection 미검증**
  - 위치: `app/sources/dart_adapter.py:84-85`
  - 영향: DART API 응답이 신뢰 가능하다는 가정 하 SSRF 가능성 낮음. cycle 4+ 의 `_validate_cta_url` 강화 시 정규식 추가 (rcept_no 가 8자리 숫자만 통과)
  - 이월 사유: cycle 3 의 `_validate_cta_url` 은 scheme 만 검증 (cycle 1 chokepoint 설계 그대로)

- **🟡 [qa-edge-case] H4 — slowapi `X-Forwarded-For` 헤더 위조로 rate-limit 우회**
  - 위치: `app/main.py:29`, slowapi `get_remote_address` 기본 동작
  - 영향: Cloudflare Tunnel 뒤가 아닌 직접 노출 시 우회 가능. 5명 베타 환경에서 위협 모델 X
  - 이월 사유: cycle 5+ 에서 reverse proxy / Cloudflare Worker 도입 시 키 함수 교체

- **🟡 [qa-regression] R3 — `upsert_items` single commit 롤백 범위 확대**
  - 위치: `app/curation/upsert.py:97`
  - 영향: cycle 2 의 per-item commit 대비 batch 단위 commit. 한 아이템 제약 위반 시 같은 source_id 의 다른 정상 아이템 전체 롤백 → `run_daily_jobs` 의 `except` 가 `success=False` 로 처리 → 다음 fetch 까지 0건
  - Mitigation: cycle 4 multi-adapter 합류 시 source_id 별로 분리된 try/except 추가. 현재 cycle 3 단일 worker 환경에선 영향 적음

- **🟡 [qa-regression] R4 — Dockerfile.python multi-stage 의 runtime 이미지에 `app/sources/`, `app/curation/`, `app/middleware.py`, `app/scheduler.py`, `app/events_writer.py` 누락 가능성 미검증**
  - 위치: `Dockerfile.python:40-44` `COPY app ./app`
  - Mitigation: `COPY app ./app` 가 디렉토리 전체 복사이므로 하위 모듈 모두 포함됨. import 체인 검증 step 을 smoke-test.sh 에 추가 권장 (`docker run --rm show-money-api python -c "from app.scheduler import build_scheduler"`)

- **🟡 [qa-edge-case] H5 — KST 자정 경계 race**
  - 위치: `app/scheduler.py:104` (`_today_start_kst`)
  - 영향: Python 3.10+ `datetime.combine(today_kst, datetime.min.time(), tzinfo=KST)` 정상. clock 오차 1ms 수준의 자정 경계는 실제 발화 거의 없음
  - Mitigation: 현재 안전. cycle 4+ 분산 worker 도입 시 재검토

---

## 다음 단계

이슈 ≥ 1 (🔴 H1, H2) 발생 → **status=FIXING_QA**. 다음 ralph-tick 이 H1, H2 fix 를 phase-implement 1 step 으로 처리.

🟡 항목 7건은 GAP_ANALYSIS 단계에서 cycle 4 이월 또는 즉시 fix 결정.

UNKNOWN AC 3건 (AC-3.5, AC-3.6, AC-3.13):
- AC-3.5/3.6 는 H1/H2 fix 후 자동 해결
- AC-3.13 은 사용자 수동 `make test` 검증 필요 (CHECKLIST 단계에서 발화)

---

## QA Re-review (2 차) — 2026-05-09T12:35:00Z

H1 + H2 fix 후 메인 재검수 (페르소나 dispatch 절감 — 좁은 변경 범위).

### Fix 검증
- **H1 (commit `c5351de`)**: `app/curation/upsert.py:96` — `existing_hashes.add(canonical)` 박힘. batch 내 중복 hash 시 두 번째 add 차단. 회귀 테스트 `test_upsert_dedup_within_batch` 추가 → ✅ Spec 일치
- **H2 (commit `bc463a7`)**: `app/scheduler.py:60-78` — published emit 을 fetch_empty 앞으로 이동, fetch_empty 는 inner try/except. published 가 catch-up 가드의 single source of truth 로 보장됨. 회귀 테스트 `test_published_emitted_before_fetch_empty` 추가 → ✅ Spec 일치

### AC 재채점

| AC | 1차 | 2차 | 변경 사유 |
|----|-----|-----|-----------|
| AC-3.5 curation_fetch_empty 이벤트 | UNKNOWN | **PASS** | H2 fix 로 best-effort emit 명시 + 회귀 테스트 |
| AC-3.6 success bool + catch-up 가드 | UNKNOWN | **PASS** | H2 fix 로 published atomic emit 보장 (catch-up 가드 신뢰성 회복) |
| AC-3.13 cycle 1+2 회귀 | UNKNOWN | UNKNOWN | 코드 변경이 좁아 회귀 위험 낮으나 사용자 `make test` 환경 의존 — CHECKLIST 단계 처리 |

**채점 요약**: PASS 12 / UNKNOWN 1 (사용자 환경 의존) / FAIL 0

### gate-verify(QA→COUNCIL)

🔴 0 / FAIL 0 / 🟡 잔여 7건 (GAP_ANALYSIS 이월 후보)

**verdict**: PASS → phase=REVIEW_COUNCIL 진입 가능
