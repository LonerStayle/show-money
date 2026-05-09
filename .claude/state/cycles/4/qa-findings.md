# QA Review — cycle 4

작성일: 2026-05-09T17:15:00Z
페르소나: qa-edge-case + qa-regression (메인 종합)

---

## AC 채점 (AC-4.1 ~ AC-4.10)

| AC | 결과 | 근거 |
|----|------|------|
| AC-4.1 Gov24Adapter | PASS | gov24_adapter.py + fixture 5 items + 회귀 테스트 |
| AC-4.2 3-layer | PASS | _client + _filter + _normalize 분리 + DartAdapter refactor + 외부 계약 보존 |
| AC-4.3 normalize chokepoint | PASS | normalize_cta_url + summary + category + upsert 위임 |
| AC-4.4 e2e 시나리오 | PASS | tests/test_e2e_scenario.py 4 이벤트 funnel |
| AC-4.5 fixture | PASS | tests/fixtures/{dart,gov24}/*.json 박힘 |
| AC-4.6 uv.lock | PASS | uv.lock 185KB + Dockerfile uv sync --frozen + 회귀 테스트 |
| AC-4.7 /api/stats | PASS | 6 키 (dau/useful_ratio/cta_clicks/streak_days/dart_success/gov24_success) |
| AC-4.8 어댑터 ≥3 | PASS | seed + DART + Gov24 — STOP 조건 충족 |
| AC-4.9 카드 ≥30 | **UNKNOWN** | fixture-driven test 박힘. 실 실행 사용자 환경 의존 |
| AC-4.10 cycle 1+2+3 회귀 | **UNKNOWN** | collect 검증 박힘. 실 실행 사용자 환경 의존 |

채점: PASS 8 / UNKNOWN 2 / FAIL 0

---

## Issues

### 🔴 Critical (cycle 4 안에서 fix 필요)

- **🔴 E1 [qa-edge-case] `app/stats.py:119` — naive datetime + `astimezone(KST)` 시스템 TZ 의존**
  - 위치: `_compute_streak_days` 의 `occurred.astimezone(KST)`
  - 재현: SQLAlchemy 가 `TIMESTAMP WITHOUT TIME ZONE` 컬럼에서 naive datetime 반환 시, `astimezone()` 가 시스템 TZ 를 UTC 로 잘못 해석. 컨테이너 TZ 가 UTC 가 아니면 streak ±9시간 이동
  - Fix: `if occurred.tzinfo is None: occurred = occurred.replace(tzinfo=timezone.utc)` 추가 또는 SQL 단계에서 UTC enforcement

- **🔴 E2 [qa-edge-case] `app/sources/dart_adapter.py:195-196` — `return items` 중복 dead code**
  - 위치: `_fetch_raw` 마지막 두 줄
  - 영향: 현재 동작 무영향. 그러나 195-196 사이 코드 삽입 시 195 return 이 무효화 → 리뷰 실수 유발
  - Fix: 196 줄 제거

- **🔴 R1 [qa-regression] `cycle 3 test_dart_adapter_timeout_returns_empty` — fetch() 래퍼에 `asyncio.wait_for` 없음 → 실제 timeout 경로 미발화**
  - 위치: `app/sources/dart_adapter.py:fetch()` (S4 refactor 직후)
  - 재현: cycle 3 test 가 `_fetch_raw` 를 `slow_fetch_raw` (100s sleep) 로 monkeypatch + `TOTAL_TIMEOUT_SECONDS=0.05` 패치. 그러나 cycle 4 의 fetch() 가 더 이상 `await asyncio.wait_for(self._fetch_raw(), ...)` 호출 안 함 → 100s sleep 그대로 hang. test 가 timeout 이 아닌 다른 이유로 빈 list 반환 또는 무한 hang
  - Fix: fetch() 안에서 `await asyncio.wait_for(self._fetch_raw(), timeout=TOTAL_TIMEOUT_SECONDS)` 다시 도입. 이중 timeout = http_get_json (이중 안에서 1번) + fetch() wrapping (1번) = cycle 3 monkeypatch 호환

### 🟡 Yellow (cycle 5+ 이월 또는 council 결정)

- **🟡 E3 [qa-edge-case]** `normalize_summary` 한글 wide-char 잘림 — 코드포인트 80 ≠ 화면 폭 80 (UI 레이아웃 영향) — cycle 5 UX 보강
- **🟡 E4 [qa-edge-case]** gov24 fixture 5번 멘토링(비금전) 가 `sub_category="창업"` 으로 화이트리스트 통과 — 어댑터 주석 ↔ 동작 불일치. **결정**: 비금전 정책 통과 OK 로 의도 명시 (cycle 5+ 에서 `support_amount_krw>0` 가드 추가 검토)
- **🟡 E5 [qa-edge-case]** `/api/stats` 60/min rate-limit — 운영자 모니터링 폴링 충돌 가능. cycle 5+ 운영 패턴 정교화 시 storage 격리
- **🟡 E6 [qa-edge-case]** `normalize_cta_url` 주석 ↔ 동작 의도 명확화 (코멘트만, cycle 5+ 문서 정리)
- **🟡 E7 [qa-edge-case]** `_compute_streak_days` 자정~04:00 사이 streak=0 — 운영 패턴 (cycle 5+ "어제까지의 streak 표시" 분기)
- **🟡 R2 [qa-regression]** `_validate_cta_url` ValueError 메시지 변경 — 운영 grep 의존성 미확인. cycle 5+ 운영 alert 룰 점검
- **🟡 R3 [qa-regression]** `/api/stats` limiter 카운터 격리 — slowapi storage 가 endpoint+ip key 라 격리 OK. 단 단독/전체 suite 실행 차이 검증 필요 (cycle 5 CI hardening)
- **🟡 R4 [qa-regression]** `Dockerfile.test` 가 `uv.lock` 미참조 — runtime image 가 lock 기반인데 test image 는 비-frozen → drift risk. cycle 5+ infra 정리

---

## 다음 단계

🔴 E1 + E2 + R1 → **status=FIXING_QA**. 다음 ralph-tick 이 E1 fix → E2 → R1 순으로 1 step 씩.

🟡 8건은 GAP_ANALYSIS / cycle 5+ 이월.

UNKNOWN AC 2건 (AC-4.9, AC-4.10): 사용자 환경 의존 — CHECKLIST 단계 처리.

---

## QA Re-review (2 차) — 2026-05-09T17:40:00Z

E1 + E2 + R1 fix 후 메인 재검수 (cycle 3 패턴 — 좁은 변경 범위 + 회귀 테스트 박힘).

### Fix 검증
- **E1 (commit `e3222f9`)**: `app/stats.py:_compute_streak_days` — naive datetime 에 `timezone.utc` 부여 후 astimezone(KST). 회귀 테스트 PASS → ✅
- **E2 (commit `79aabce`)**: `app/sources/dart_adapter.py:_fetch_raw` — 중복 `return items` 1줄 제거 → ✅
- **R1 (commit `ec9dc40`)**: `app/sources/dart_adapter.py:fetch()` — `asyncio.wait_for(self._fetch_raw(), timeout=TOTAL_TIMEOUT_SECONDS)` 재도입. 이중 timeout 가드 복원. 회귀 테스트 (sleep 100 → 즉시 []) PASS → ✅

### gate-verify(QA→COUNCIL)

🔴 0 / FAIL 0 / 🟡 잔여 8건 (cycle 5+ 이월)

**verdict**: PASS → phase=REVIEW_COUNCIL 진입 가능
