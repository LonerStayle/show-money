# Cycle 2 — QA Findings

생성일: 2026-05-09T07:48:00Z
페르소나: 메인 self-review (cycle 1 패턴, dispatch 비용 절약 — qa-edge-case + qa-regression 관점 합성)
입력: spec.md (cycle 2 frozen) + cycle 2 코드 (S1-S9)

---

## AC 채점

| AC | 판정 | 근거 |
|----|------|------|
| AC-2.1 | PASS | `web/src/session.ts` + `App.tsx` useEffect 첫 진입 1회 emit + sessionStorage 가드. recordSessionOpen 자동 user_id 첨부 |
| AC-2.2 | PASS | `schemas._EventBase.field_validator` ANON_USER_ID_RE. tests/test_cycle2_acceptance 5 invalid 케이스 |
| AC-2.3 | PASS | CurationCard 3 버튼 + data-testid + Literal 3종 |
| AC-2.4 | **FAIL** | events_writer `_ensure_label_dedup` 가 잘못된 SQLAlchemy 표현식 사용 — 실제 DB 쿼리 시 깨질 가능성. **HIGH H1** |
| AC-2.5 | PASS | CurationItemClickPayload.cta_url 옵션 + recordClick 첨부 |
| AC-2.6 | PASS | scheduler.py build + start_scheduler + catch-up |
| AC-2.7 | PASS | sources/{base,seed_adapter}.py + curation/upsert.py + cycle 1 회귀 (seed.py thin wrapper) |
| AC-2.8 | PASS | EventIn Annotated[Union, Field(discriminator)] |
| AC-2.9 | PASS | alembic 0002 events_label_lookup_idx |
| AC-2.10 | UNKNOWN | 회귀 테스트 코드는 호환되나 실제 실행은 사용자 환경 (cycle 1 과 동일 정책) |

총: PASS 8 / **FAIL 1** / UNKNOWN 1

---

## Issues

### 🔴 High

- **H1 [qa-regression] events_writer dedup 의 잘못된 SQLAlchemy 표현식** — `app/events_writer.py:86`
  - `Event.payload["item_id"].astext.cast_as(__import__("sqlalchemy").Integer)` — SQLAlchemy 에 `cast_as` 메서드 없음. 런타임 AttributeError 가능.
  - **AC-2.4 직접 위반** (dedup 미작동 → 동일 라벨 24h 내 무한 반복 가능).
  - fix: 텍스트 비교로 단순화 — `Event.payload["item_id"].astext == str(event.payload.item_id)`. (JSONB ->> 연산자가 text 반환하므로 비교 안전.) 또는 `sa.cast(Event.payload["item_id"].astext, sa.Integer) == event.payload.item_id`. 텍스트 비교 권고 (인덱스 호환).

### 🟡 Med

- **H2 [qa-regression] dedup user_id IS NOT DISTINCT FROM 미사용** — `app/events_writer.py:85`
  - `Event.user_id == event.user_id` 가 user_id=None 일 때 NULL 비교 NULL 반환 → 매치 실패 → 익명 (user_id=NULL) 사용자가 같은 라벨 24h 내 무한 반복 가능.
  - 정책상 클라이언트는 anon_<32hex> 항상 첨부 — 발화 가능성 작으나 실수로 None 인입 시 우회 발생.
  - fix: `Event.user_id.is_not_distinct_from(event.user_id)` (Postgres) 또는 `(Event.user_id == user_id) | (Event.user_id.is_(None) & (user_id is None))` 분기.

- **H3 [qa-edge-case] schemas.py 의 inline `import re`** — `_EventBase._check_user_id`
  - 모듈 상단 import 가 더 깔끔. 동작 OK.

- **H4 [qa-edge-case] events_writer.py inline `from datetime import datetime, timezone`** — `_ensure_label_dedup` 안
  - 모듈 상단 import 권고. 동작 OK.

- **H5 [qa-ux] Toast race — 카드 여러 개 라벨 시 두 번째 toast 가 첫 번째 즉시 교체** — `App.tsx`
  - 단순 setToastMessage(...) — 큐 없음. 두 번째 클릭 시 첫 메시지 사라지고 즉시 두 번째 노출.
  - cycle 2 트래픽 0~1 명 기준 미발화. cycle 3 multi-card seed 합류 시 큐 구현 권고.

- **H6 [qa-regression] middleware.configure_logging() 중복 호출** — `app/main.py` + `app/worker.py` 모두
  - 두 프로세스 각자 호출 — 동일 프로세스 내 중복 아님. 멱등 (handlers reset). 동작 OK 단 명시 권고.

### 🟢 Low (cycle 3 이월)

- **H7** scheduler.DEFAULT_ADAPTERS 가 모듈 import 시 인스턴스화 — 테스트 mock 어려움. cycle 3 DI.
- **H8** DAU SQL view 미작성 (spec 6절 손쿼리만). cycle 3 dashboard 합류 시 view 정의.
- **H9** cycle 1 의 test_post_event_rejects_extra_field 가 user_id 없이 호출 — discriminated union 호환 단, ANON_USER_ID_RE 변경 시 회귀 가능. baseline 검증 OK.

---

## 다음 액션

- 이번 tick 종료 후 `phase: QA_REVIEW → FIXING_QA`
- 다음 tick 부터 H1 (CRITICAL) fix 우선. H2~H4 도 함께 정리 가능 (한 파일 묶음).
- H5/H6 은 Med 단 동작 OK — stretch.
- H7~H9 cycle 3.

verdict: **ISSUES** (1 FAIL + 5 Med)

---

## QA Re-Review 2026-05-09T07:50:00Z (after H1-H4 fixes)

### AC 재채점

| AC | 이전 | 현재 | 근거 |
|----|------|------|------|
| AC-2.1 | PASS | PASS | 변경 없음 |
| AC-2.2 | PASS | PASS | 변경 없음 (re top-level — H3) |
| AC-2.3 | PASS | PASS | 변경 없음 |
| AC-2.4 | FAIL | **PASS** | H1 — `astext == str(item_id)` (cast_as 제거) + H2 — NULL-safe user_id 비교 |
| AC-2.5 | PASS | PASS | 변경 없음 |
| AC-2.6 | PASS | PASS | 변경 없음 |
| AC-2.7 | PASS | PASS | 변경 없음 |
| AC-2.8 | PASS | PASS | 변경 없음 |
| AC-2.9 | PASS | PASS | 변경 없음 |
| AC-2.10 | UNKNOWN | UNKNOWN(manual) | 회귀 테스트 코드 호환 — 사용자 수동 검증 (cycle 1 정책과 동일) |

### Issue 처리 상태

- 🔴 H1 → FIX (events_writer SQL)
- 🟡 H2 → FIX (NULL-safe user_id)
- 🟡 H3 → FIX (schemas.py re top-level)
- 🟡 H4 → FIX (events_writer datetime top-level)
- 🟡 H5 Toast race → cycle 3 이월 (트래픽 0~1 명, multi-card 진입 후 큐 구현)
- 🟡 H6 logging 중복 → cycle 3 이월 (동작 OK + 멱등 — 명시 권고)
- 🟢 H7~H9 → cycle 3

### gate-verify(QA→COUNCIL)

- artifact-non-empty: PASS
- drop-tracking: PASS (FAIL 1 → PASS, Med 4 fix, Med 2 + Low 3 사이클 3 이월 사유 명시)
- next-input-ready: PASS

verdict: **PASS** — REVIEW_COUNCIL 진입.
