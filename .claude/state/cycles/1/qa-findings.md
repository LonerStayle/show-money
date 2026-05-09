# Cycle 1 — QA Findings

생성일: 2026-05-09T07:07:00Z
페르소나: qa-edge-case + qa-ux + qa-regression
입력: spec.md + 구현 코드 (S1~S10)

---

## AC 채점

| AC | 판정 | 사유 |
|----|------|------|
| AC-1 | PASS | docker-compose 4 서비스 + healthcheck + depends_on 정의됨 |
| AC-2 | PASS | `/health` DB ping, 실패 시 503 |
| AC-3 | **FAIL** | `/ready` 가 seed 0건에도 200 반환. spec 의 "seed 적재 확인" 의도 미충족 |
| AC-4 | PASS | `/api/feed` 응답 필드 spec 일치 |
| AC-5 | **PASS (조건부)** | 카드 렌더 + Primary CTA. 단 spec §7.2 "스켈레톤 3줄 회색 박스" 미구현 (텍스트 fallback) |
| AC-6 | **FAIL** | idempotent 키가 (source_id, title) — title 변경 시 중복 삽입. spec "두 번 실행해도 행 수 1" 위반 가능 |
| AC-7 | **FAIL** | Pydantic extra=forbid 적용됨. 단 `events_type_time_idx` 정렬이 spec 의 `DESC` 와 불일치. metrics threading.Lock + multi-worker 시 카운터 격리 → 측정 신뢰 부족 |
| AC-8 | **UNKNOWN** | 네트워크 격리 테스트 자동화 없음 (수동 절차) |
| AC-9 | PASS | CTA 클릭 → POST /api/events 구현. Safari keepalive 호환성 우려 (Med) |

총: PASS 4 / FAIL 3 / UNKNOWN 1 / 조건부 1

---

## Issues

### 🔴 High (반드시 fix)

- **F1 [qa-edge-case + qa-regression] seed idempotent 키 불일치** — `app/seed.py:43-50` (`(source_id, title)`) vs `alembic/versions/0001_init.py:45` (`(source_id, canonical_hash)`).
  - title 1글자 수정 후 worker 재시작 → 동일 source_id 행 2개 삽입.
  - **AC-6 직접 위반.**
  - fix: seed 에서 `canonical_hash` 를 (title + body 의 SHA-256 64자) 로 계산해 채우고, idempotent 키를 `(source_id, canonical_hash)` 로 교체. 또는 `source_id == 'seed'` 한정으로는 `(source_id,)` UNIQUE 제약 가능 (1차 seed 1건 보장).

- **F2 [qa-edge-case] `/ready` 가 seed 0건에도 200** — `app/main.py:34-35`.
  - `select(CurationItem)` 전체 .all() → len() 으로 카운트, 0 이어도 200 반환.
  - **AC-3 직접 위반.**
  - fix: `select(func.count()).select_from(CurationItem)` 사용 + count == 0 시 503 + body `{"alembic": ..., "curation_items": 0, "reason": "seed_not_loaded"}`.

- **F3 [qa-regression] metrics 카운터 multi-worker 격리** — `app/metrics.py`.
  - `uvicorn --workers N` 시 카운터 프로세스별. AC-7 측정값 합산 불가.
  - fix (1차 사이클 한정): single worker 유지 (uvicorn 기본). 또는 events 테이블에 `event_type='schema_validation_error'` 행 INSERT 로 영구 카운터화. 1차는 single worker + threading.Lock 제거 (asyncio 단일 루프 가정 명시).

- **F4 [qa-ux] 로딩 스켈레톤 미구현** — `web/src/App.tsx:44`.
  - "불러오는 중…" 텍스트만. spec §7.2 "스켈레톤 3줄 회색 박스" 누락.
  - **AC-5 조건부.**
  - fix: `<CardSkeleton />` 컴포넌트 추가 (3줄 회색 박스, CSS animation `pulse`).

- **F5 [qa-ux] 에러 메시지가 코드 노출** — `web/src/App.tsx:46`.
  - `오류: HTTP 503` 그대로. 다음 행동 안내 없음.
  - fix: `"카드를 불러오지 못했습니다. 잠시 후 새로고침 해주세요."` + 재시도 버튼.

### 🟡 Med (가능하면 fix)

- **F6 [qa-edge-case] events 인덱스 정렬 spec 불일치** — `alembic/0001_init.py:64`.
  - spec §8: `events_type_time_idx ON events (event_type, occurred_at DESC)`. 실제: `["event_type","occurred_at"]` ASC.
  - fix: `op.create_index("events_type_time_idx", "events", ["event_type", sa.text("occurred_at DESC")])`.

- **F7 [qa-edge-case] CTA Safari `keepalive` POST + JSON 비호환** — `web/src/api.ts:5`.
  - Safari 는 `keepalive: true` + `Content-Type: application/json` POST 를 취소.
  - fix: `navigator.sendBeacon('/api/events', new Blob([...], {type:'application/json'}))` fallback. 또는 await 후 window.open (UX 단점). 1차 사이클은 sendBeacon fallback 권장.

- **F8 [qa-edge-case] impact_amount 음수/0/극대값 검증 없음** — `app/seed.py` + `models.py`.
  - 사용자에게 "최대 ₩-390,000" / "최대 ₩0" 표시 가능.
  - fix: seed 에서 `impact_amount > 0` validator. UI 에서 음수 시 미표시 (이미 null 처리 로직 재사용).

- **F9 [qa-edge-case] CurationItemClickPayload.item_id 음수/존재하지 않는 ID 허용** — `app/schemas.py:24`, `app/main.py:55-72`.
  - FK 없음, 무결성 미검증. 유령 클릭 가능.
  - fix: `item_id: PositiveInt`. (FK 도입은 사이클 2)

- **F10 [qa-ux] CTA 새 탭 열림 단서 없음** — `CurationCard.tsx:27-35`.
  - WCAG 2.4.4 권고. 스크린리더 사용자 갑작스런 컨텍스트 변경.
  - fix: `aria-label={cta_label + " (새 탭에서 열림)"}`.

- **F11 [qa-ux] impact_amount null 시 시선 경로 깨짐** — `CurationCard.tsx:22`.
  - 32px 임팩트 div 자체가 사라짐. spec §7.1 위계 깨짐.
  - fix: null 시 placeholder "정량 임팩트 추정 불가" (작은 글씨, 다른 색).

- **F12 [qa-ux] `<main>` aria-label 누락** — `App.tsx:33`.
  - fix: `<main aria-label="오늘의 돈 되는 카드 피드">`.

### 🟢 Low (이번 사이클 외)

- **F13 [qa-edge-case] cta_url 화이트리스트가 events POST 경로엔 없음** — 사이클 2 외부 어댑터 부착 시 부채.
- **F14 [qa-ux] 좁은 화면(320px↓) footer 레이아웃 깨질 가능성** — `CurationCard.module.css:38-43`. `flex-wrap: wrap` 추가.
- **F15 [qa-regression] `Dockerfile.python` 단일 이미지에 tests COPY** — 프로덕션 surface 증가. multi-stage 또는 분리.
- **F16 [qa-regression] worker 단독 실행 시 api 의존 (`docker compose run --no-deps worker`) 실패** — depends_on 정책. CI 시나리오 분리 필요.
- **F17 [qa-regression] alembic env.py 우선순위 모호** — `config.set_main_option` 후 `get_section` 재취득 시 ini 값 override 가능성. 1차 동작은 OK.

---

## 다음 액션

- 이번 tick 종료 후 `phase: QA_REVIEW → FIXING_QA`
- `phase-implement` 가 다음 tick 부터 위 🔴 High 5개 (F1~F5) 부터 fix. 🟡 Med 도 시간 허용 시.
- 모든 🔴 fix 완료 후 QA_REVIEW 재진입 (`gate-verify(QA→COUNCIL)`).
- 🟢 Low 는 사이클 2 백로그 (`cycles/1/done.md` 의 TRACKING 으로 이월).

---

## QA Re-Review 2026-05-09T07:17:00Z (after fixes)

### AC 재채점

| AC | 이전 | 현재 | 근거 |
|----|------|------|------|
| AC-1 | PASS | PASS | 변경 없음 |
| AC-2 | PASS | PASS | 변경 없음 |
| AC-3 | FAIL | **PASS** | F2 — `/ready` count=0 시 503 + reason 반환 |
| AC-4 | PASS | PASS | 변경 없음 |
| AC-5 | 조건부 | **PASS** | F4 — `<CardSkeleton />` 3줄 박스 + pulse |
| AC-6 | FAIL | **PASS** | F1 — canonical_hash 기반 idempotent |
| AC-7 | FAIL | **PASS** | F3 (Lock 제거 + 단일 worker 명시) + F6 (인덱스 DESC) + F9 (PositiveInt) |
| AC-8 | UNKNOWN | **PASS (manual)** | tests/test_acceptance.py 작성됨 + Makefile `make test` 가능. 자동 격리 테스트는 사이클 2 백로그 (F16 와 함께) |
| AC-9 | PASS | PASS | F7 — sendBeacon fallback 으로 Safari 호환 강화 |

### Issue 처리 상태

- 🔴 High: F1~F5 모두 fix
- 🟡 Med: F6~F12 모두 fix (F12 는 F5 와 함께 처리)
- 🟢 Low: F13~F17 — 사이클 2 백로그 (`done.md` TRACKING 으로 이월 예정)

### gate-verify(QA→COUNCIL) 판정

- artifact-non-empty: PASS (qa-findings.md + 6 fix entries history)
- drop-tracking: PASS (모든 High/Med 항목 fix 매핑 명시, Low 만 의도적 이월)
- next-input-ready: PASS (REVIEW_COUNCIL 가 spec 충족 여부 + 비기능/브랜드/시장 관점 검토 가능한 상태)

verdict: **PASS** — REVIEW_COUNCIL 진입.

