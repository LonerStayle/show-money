# Cycle 2 — Implementation Plan

생성일: 2026-05-09T07:37:00Z
입력: spec.md (frozen 07:36Z)
원칙: 한 step = 한 tick = 한 PR 분량. 의존 그래프 선형. cycle 1 회귀 차단.

---

## 진행 마커: `[ ]` 미완료 / `[~]` 진행중 / `[x]` 완료 / `[!]` 실패 (재시도)

---

## S1 [x] — alembic 0002: events_label_lookup_idx + (선택) canonical_hash NOT NULL 정리

- 생성: `alembic/versions/0002_label_dedup_index.py`
  - `op.create_index("events_label_lookup_idx", "events", [sa.text("(payload->>'item_id')"), "user_id", sa.text("occurred_at DESC")], postgresql_where=sa.text("event_type = 'feedback_label'"))`
  - downgrade: drop_index
  - (stretch) `op.alter_column("curation_items", "canonical_hash", nullable=False)` — 단 NULL 행 있으면 fail. 1차는 nullable 유지.
- 검증: `alembic upgrade head` 후 `\di+` 인덱스 존재 확인. AC-2.9.
- 의존: 없음 (cycle 1 0001 위)

## S2 [x] — `app/sources/base.py` Protocol + `app/sources/seed_adapter.py` (cycle 1 seed.py 흡수)

- 생성: `app/sources/__init__.py`, `app/sources/base.py`, `app/sources/seed_adapter.py`
- 정의: `class SourceAdapter(Protocol)` — `source_id: str`, `async def fetch() -> list[NormalizedItem]`. `NormalizedItem` dataclass = CurationItem 생성에 필요한 필드.
- `SeedAdapter.fetch()` = cycle 1 `seed.py` 의 JSON read → NormalizedItem 변환.
- 생성: `app/curation/__init__.py`, `app/curation/upsert.py` — `upsert_items(items: list[NormalizedItem]) -> int` 공통 로직 (canonical_hash idempotent).
- 변경: `app/seed.py` — 기존 함수 deprecated, `app/sources/seed_adapter.py` + `app/curation/upsert.py` 호출로 thin wrapper. (회귀 차단)
- 검증: AC-2.7. 기존 worker idempotent 동작 그대로.
- 의존: 없음

## S3 [x] — `app/scheduler.py` APScheduler + catch-up + curation_item_published emit

- 생성: `app/scheduler.py`
  - `AsyncIOScheduler` 인스턴스, job: 매일 04:00 KST `run_daily_jobs()`
  - `run_daily_jobs()`: SeedAdapter (그리고 향후 어댑터들) fetch → upsert → `write_event("curation_item_published", {source_id, items_count})`
  - 부팅 시 catch-up: 오늘 (KST date) `curation_item_published` 행 0 이면 즉시 1회 실행
- 변경: `app/worker.py` — `seed.run()` 대신 `scheduler.start()`. catch-up 후 idle.
- 의존성 추가: `apscheduler>=3.10` to pyproject.toml
- 검증: AC-2.6. worker 재시작 시 published 행 1건 보장.
- 의존: S2 (Adapter), S4 (published event type)

## S4 [x] — `EventIn` discriminated union + 4 type schemas (S3 보다 먼저 처리됨)

- 변경: `app/schemas.py`
  - 새 클래스: `SessionOpenPayload(BaseModel)`, `FeedbackLabelPayload(BaseModel item_id: PositiveInt, label: Literal['useful','useless','already_known'])`, `CurationItemPublishedPayload(BaseModel source_id, items_count)`
  - 기존 `CurationItemClickPayload` + `cta_url: str | None` 추가
  - `class SessionOpenIn`, `FeedbackLabelIn`, `CurationItemClickIn`, `CurationItemPublishedIn` (각각 event_type Literal + payload)
  - `EventIn = Annotated[Union[...], Field(discriminator="event_type")]`
  - `user_id: str | None` validator 정규식 `^anon_[0-9a-f]{32}$` (None 허용, AC-2.2)
- 변경: `app/events_writer.py` — write_event signature 유지하되 내부에서 `EventIn` discriminator 검증. `feedback_label` type 시 dedup 가드 (24h 이내 (item_id, user_id, label) SELECT → 있으면 raise `EventDuplicateError`).
- 변경: `app/main.py POST /api/events` — EventDuplicateError → 409.
- 검증: AC-2.4, AC-2.8.
- 의존: 없음

## S5 [x] — Web: anonymous_session_id + session_open emit

- 생성: `web/src/session.ts` — `getOrCreateSessionId()` localStorage `show-money-anon-id` 키, 없으면 `anon_<hex32>` 생성.
- 변경: `web/src/api.ts` — `recordClick`, 새 `recordSessionOpen()`, 새 `recordLabel(label, item)`. 모두 sendBeacon 우선 + user_id 자동 첨부.
- 변경: `web/src/App.tsx` — `useEffect` 첫 진입 시 `sessionStorage.getItem('session-open-emitted')` 가드 + `recordSessionOpen()` 1회 emit.
- 검증: AC-2.1, AC-2.5. 새로고침 시 sessionStorage 보존, 같은 탭 중복 emit 안 됨.
- 의존: S4 (session_open type)

## S6 [x] — Web: 카드 푸터 라벨 3-버튼 + 카테고리 헤더 이동

- 변경: `web/src/components/CurationCard.tsx`
  - 카테고리 배지: footer 좌측 → 카드 헤더 (impact 위) 이동
  - 푸터 = 라벨 영역 + separator + Primary CTA 행
  - 라벨 영역: 👍 큰 버튼 (data-testid="label-useful") + 👎 ✓ 텍스트 링크 (label-useless / label-already-known)
  - props 추가: `onLabel?(label, item) => void`
- 변경: `CurationCard.module.css` — `.labelArea`, `.labelPrimary`, `.labelLink`, `.divider` 추가
- 변경: `web/src/App.tsx` — `recordLabel` wire (S5 의 api.ts)
- 검증: AC-2.3. 시각 위계 (D3) 보존.
- 의존: S5

## S7 [x] — 카드 푸터 라벨 클릭 후 toast (409 처리)

- 변경: `web/src/App.tsx` 또는 새 `web/src/components/Toast.tsx`
- recordLabel 결과 409 응답 시 "이미 평가했어요" toast 1.5s 노출 (role=status)
- 200/201 성공 시: 라벨 버튼 disabled 토글 + aria-pressed="true"
- 검증: AC-2.4 의 UI 측면.
- 의존: S6

## S8 [x] — `cta_click` 페이로드에 `cta_url` 추가 + cycle 1 회귀 테스트 갱신

- 변경: `web/src/api.ts recordClick(item)` — payload `{item_id, cta_url, session_id?}`
- 변경: `app/schemas.CurationItemClickPayload` — `cta_url: str | None = None` (S4 와 합류)
- 변경: `tests/test_acceptance.py` — `test_post_event_accepts_valid` 가 새 payload 수용. 기존 cycle 1 회귀 테스트 모두 통과 유지.
- 검증: AC-2.5 + AC-2.10.
- 의존: S4

## S9 [x] — cycle 2 acceptance 테스트 추가

- 생성: `tests/test_cycle2_acceptance.py`
  - test_session_open_event_inserts (AC-2.1)
  - test_invalid_user_id_format_rejected (AC-2.2)
  - test_feedback_label_event_inserts (AC-2.3)
  - test_feedback_label_dedup_409 (AC-2.4)
  - test_curation_item_click_with_url (AC-2.5)
  - test_curation_item_published_after_scheduler_run (AC-2.6) — APScheduler trigger 직접 호출
  - test_seed_adapter_idempotent (AC-2.7)
  - test_event_in_discriminated_union (AC-2.8) — invalid type 422
- 검증: AC-2.10 (cycle 1 회귀 + cycle 2 신규)
- 의존: S1~S8

## S10 [SKIPPED-stretch] — (stretch) DART OpenAPI 어댑터 1개

이월 사유: cycle 2 핵심 acceptance (M1+A4 / M2+Q2+D3 / A1+A2+M4 / M3 / A3) 모두 박혔고
SeedAdapter 만으로 `curation_item_published` streak 측정 가능. DART 는 cycle 3 시작 시
research 진입 권고 — 호출 패턴 검증 후 추가.

- 생성: `app/sources/dart_adapter.py` — `DartAdapter(SourceAdapter)`
- 환경변수: `DART_API_KEY` (.env.example 추가)
- fetch(): https://opendart.fss.or.kr/api/list.json 호출, 최근 공시 N건 NormalizedItem 변환
- 변경: `app/scheduler.py run_daily_jobs` — DART 키 있으면 dart_adapter 도 실행
- 검증: 환경변수 미설정 시 skip + 로그
- 의존: S2, S3
- **보류 가능**: 스케줄러 + seed 만으로도 published 이벤트 측정 가능. cycle 3 으로 이월 가능.

## S11 [SKIPPED-stretch] — (stretch) `app/copy/ko.py` 카피 모듈 + 빈상태 폴백

이월 사유: 카피는 현재 컴포넌트 안에 흩어져 있으나 cycle 2 톤 가이드 (research §5.3) 정립
후에 모듈화 권고 — cycle 3.

- 생성: `app/copy/ko.py` — `COPY = {"empty.fallback": "어제의 인사이트 ↓", ...}` (web 측은 별도 ts 모듈 가능)
- 또는 `web/src/copy/ko.ts` — UI 카피만. 백엔드 카피는 1차 사이클 2 에 안 박음.
- 변경: `App.tsx` 빈상태 → `COPY['empty.fallback']` + 다음 발행 시각 표시
- 보류 가능

---

## Step → AC 매트릭스

| AC | step |
|----|------|
| AC-2.1 | S5 |
| AC-2.2 | S4 |
| AC-2.3 | S6 |
| AC-2.4 | S4 + S7 |
| AC-2.5 | S5 + S8 |
| AC-2.6 | S3 |
| AC-2.7 | S2 |
| AC-2.8 | S4 |
| AC-2.9 | S1 |
| AC-2.10 | S9 |

---

## 컷 / 보류

- DART 어댑터 (S10): cycle 2 stretch. cycle 3 진입 시 우선
- copy 모듈 (S11): stretch
- impact_unit 3중 default 통일 / canonical_hash NOT NULL: cycle 3 (legacy 데이터 가드 후)

---

## 다음 tick 동작

ralph-tick 이 plan.md 첫 `[ ]` step (= S1) 잡아 phase-implement 실행.
