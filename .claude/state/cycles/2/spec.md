# Cycle 2 — SPEC (DRAFT)

생성일: 2026-05-09T07:35:00Z
입력: ideas.md (cycle 2)
auto-freeze: ✅ (`.claude/config/spec-auto-freeze.flag` 존재)

---

## 0. 사이클 2 핵심 약속

> **cycle 1 의 인프라 위에 (anonymous_session + 라벨링 + 자동 발행 cron + Source Adapter + 이벤트 type 4종) 를 얹어 가치 cap 4개 (DAU, 유용함, 행동 전환, 7일 발행) 를 모두 SQL 로 측정 가능하게 만든다.**

cycle 2 는 측정 가능성 활성화 사이클. 신규 사용자 트래픽 자체를 만들진 않음 (그건 cycle 3+).

---

## 1. 채택 (★★★ 합의 + ★★ 핵심)

| ID | 항목 | 출처 | 채택 사유 |
|----|------|------|-----------|
| M1+A4 | anonymous_session_id (web localStorage UUID) + `session_open` 이벤트 + user_id 정규식 화이트리스트 (`^anon_[0-9a-f]{32}$`) | ideas R3 #1 | DAU 가치 cap 직접 측정 |
| M2+Q2+D3 | 카드 푸터 라벨 3-버튼 (👍/👎/✓) + `feedback_label` 이벤트 + (item_id, user_id) 24h dedup + 시각 위계 | ideas R3 #2 | "유용함 ≥ 60%" 측정 |
| A1+A2+M4 | `SourceAdapter` Protocol (`app/sources/base.py`) + `SeedAdapter` 첫 구현체 + APScheduler `app/scheduler.py` (04:00 KST 일 1회, catch-up) + `curation_item_published` 이벤트 emit | ideas R3 #3 | "7일 연속 발행" 측정 |
| M3 | `cta_click` 이벤트 (cycle 1 의 `curation_item_click` 을 그대로 활용 + payload 에 cta_url 추가) | ideas R3 #4 | "행동 전환 5건" 측정 |
| A3 | `EventIn` Annotated[Union, Discriminator("event_type")] — 4 type (`session_open` / `feedback_label` / `curation_item_click` / `curation_item_published`) | ideas R3 #5 | type 폭증 차단 |

## 1-S. Stretch (시간 허용)

| ID | 항목 |
|----|------|
| DART | DART OpenAPI 어댑터 1개 (cycle 3 fallback) |
| F13 | `cta_url` 화이트리스트가 events POST 페이로드에도 적용 |
| F14 | 좁은 화면(320px↓) footer flex-wrap |
| Stretch-IU | `impact_unit` default 단일화 (서버 default 만, alembic + model 정합) |
| Stretch-CH | `canonical_hash NOT NULL` 0002 마이그레이션 |
| C2 | CTA 라벨에 임팩트 인라인 (seed 콘텐츠 갱신) |
| C5+D1 | 빈상태 폴백: "어제의 인사이트 ↓" + 다음 발행 시각 작은 글씨 |
| A5 | `app/copy/ko.py` 카피 dict 모듈 (헤더/CTA/빈상태) |

## 2. Drop (사이클 3+ 또는 영구)

| ID | drop reason |
|----|-------------|
| C1 라벨+CTA 통합 | race + 의도 모호 (qa + dev) |
| C3 사회적 증거 애니메이션 | 모수 < 20 분기 + 복잡도 — cycle 3 |
| M5 `/metrics` 4-필드 통합 JSON | cycle 1 `/metrics` 카운터 + SQL view 손쿼리로 충분, cycle 3 자동화 |
| 정부24 보조금 / KOSIS | 인증 복잡 / 실시간성 낮음 — cycle 3 |
| OAuth 사용자 식별 | 트래픽 0~10 명 기준 비용 > 가치 — cycle 4+ |
| A4 분기 온보딩 / D3 익명 미리보기 | 페르소나 데이터 충분 후 — cycle 3 |
| C4 세션 종료 토스트 | DAU 7일 연속 깔때기 보강 — 우선순위는 ★ 라 cycle 3 |
| F15/F16/F17 (cycle 1 Low) | 인프라 정리 — cycle 3 배포/CI 단계 |
| T2/T3 (성능 자동 측정 / 격리 테스트) | cycle 3 CI |

---

## 3. 사용자 시나리오

### S1 — 재방문 윤지 (cycle 1 첫 방문 후 7일 내 재방문)
- 트리거: 데모 URL 재진입
- 흐름:
  1. localStorage 의 기존 `anon_<uuid>` 발견 → `POST /api/events` `session_open` 1회 emit
  2. `/api/feed` 조회 → 카드 1건 (cycle 1 seed) + (cycle 2 cron 가 추가했다면) 새 카드 표시
  3. 카드 푸터에 👍 큰 버튼 / 👎 ✓ 텍스트 링크 노출
  4. 👍 탭 → `feedback_label` 이벤트 INSERT, 같은 카드의 라벨 (24h 내 동일 user) 이미 있으면 toast "이미 평가했어요"
  5. CTA "신청 페이지로 이동" 탭 → `curation_item_click` 이벤트 INSERT (payload 에 cta_url 포함)
- 기대 결과: 1 session_open + 1 feedback_label + 1 curation_item_click 이벤트 누적

### S2 — cron 자동 발행
- 트리거: APScheduler 04:00 KST 일 1회 (in-process)
- 흐름:
  1. SeedAdapter 의 fetch() 호출 → seed.json 읽기
  2. canonical_hash 기반 upsert (cycle 1 로직 재사용)
  3. job 완료 시 `curation_item_published` 이벤트 INSERT (payload: source_id, items_count)
  4. 부팅 시 catch-up: 오늘 (KST) `curation_item_published` 행 0 이면 즉시 1회 실행
- 기대 결과: 매일 자동 published 이벤트 1행 → `published_streak` SQL view 가능

### S3 — 운영자 측정 쿼리
- `SELECT COUNT(DISTINCT user_id) FROM events WHERE event_type='session_open' AND occurred_at::date = CURRENT_DATE` → DAU
- `SELECT label, COUNT(*) FROM events WHERE event_type='feedback_label' GROUP BY label` → 유용함 비율 (모수 < 20 INSUFFICIENT_DATA)
- `SELECT COUNT(*) FROM events WHERE event_type='curation_item_click'` → 행동 전환 누적
- `SELECT date_trunc('day', occurred_at) AS d, COUNT(*) FROM events WHERE event_type='curation_item_published' GROUP BY d ORDER BY d DESC LIMIT 7` → 7일 연속 발행

---

## 4. Acceptance Criteria

- [ ] **AC-2.1** web 첫 진입 시 localStorage 에 `anon_<32hex>` 발급, `POST /api/events {event_type: "session_open", user_id: anon_..., payload: {}}` 1회 emit (페이지당 최대 1회 — sessionStorage 가드).
- [ ] **AC-2.2** events POST 의 `user_id` 가 정규식 `^anon_[0-9a-f]{32}$` 또는 NULL 이 아니면 422.
- [ ] **AC-2.3** 카드 푸터에 라벨 3-버튼 (`data-testid` 각각 `label-useful` / `label-useless` / `label-already-known`). 클릭 시 `POST /api/events {event_type: "feedback_label", payload: {item_id, label}, user_id: anon_...}`.
- [ ] **AC-2.4** 동일 (item_id, user_id, label) 페어가 24h 내 이미 있으면 두 번째 INSERT 차단 + 응답 409 + UI toast "이미 평가했어요". DB 측 partial unique index `events_label_dedup_idx`.
- [ ] **AC-2.5** CTA 클릭 시 기존 `curation_item_click` 이벤트 emit, payload 에 `cta_url` 포함. user_id = 익명 세션 ID.
- [ ] **AC-2.6** APScheduler 가 worker 프로세스 안에서 매일 04:00 KST 1회 SeedAdapter.fetch() → upsert → `curation_item_published` 이벤트 emit. 부팅 시 오늘 published 행 0 이면 즉시 catch-up 1회.
- [ ] **AC-2.7** `app/sources/base.py` 에 `SourceAdapter` Protocol (`source_id: str`, `async def fetch() -> list[NormalizedItem]`). `SeedAdapter` 가 첫 구현체로 cycle 1 의 `seed.py` 로직 흡수. `app/curation/upsert.py` 에 공통 upsert 함수.
- [ ] **AC-2.8** `EventIn` 가 `Annotated[Union[SessionOpen, FeedbackLabel, CurationItemClick, CurationItemPublished], Field(discriminator="event_type")]`. 잘못된 event_type 또는 payload 형식은 422 + `schema_validation_errors_total` 카운터 +1.
- [ ] **AC-2.9** alembic 0002 마이그레이션이 `events_label_dedup_idx` partial unique index 추가. downgrade 가능.
- [ ] **AC-2.10** 기존 cycle 1 acceptance (AC-1~AC-9) 모두 그대로 통과 (회귀 없음).

---

## 5. 비기능 요구

| 영역 | 기준 |
|------|------|
| 성능 | 신규 이벤트 INSERT p95 < 50ms (events 단순 INSERT). cron job 1회 < 5s |
| 보안 | A4 정규식 화이트리스트 + Q2 dedup + (stretch F13) cta_url events 화이트리스트 |
| 접근성 | 라벨 3-버튼 키보드 포커스 + Enter 활성화. 👍 큰 버튼은 `aria-pressed` 토글 |
| 관측 | 모든 events INSERT 가 request_id 와 함께 로깅. cron job 도 동일 |
| 회귀 | cycle 1 acceptance 9개 모두 PASS 유지 (test_acceptance.py 변경 X) |

---

## 6. 측정 지표 가설

| 지표 | baseline (cycle 1 종료) | cycle 2 기대 | 측정 |
|------|------------------------|-----------|------|
| DAU (session_open distinct user_id/day) | 0 | ≥ 1 (개발자 본인 검증) | SQL |
| 유용함 비율 | 측정 불가 (라벨 없음) | 모수 ≥ 5 시 비율 보고 | SQL view |
| cta_click 누적 | 0 | ≥ 1 (개발자 본인) | SQL |
| 7일 연속 발행 | 0 | cycle 2 종료부터 1일 시작 | published_streak view |
| schema_validation_errors_total | 0/일 | 0/일 (회귀 없음) | metrics |

cycle 2 종료 시점에 가치 cap 충족은 X (모수/일자 부족) — cycle 5+ 도달 가능. 단 **측정 인프라가 작동** 해야 cycle 2 PASS.

---

## 7. UI Spec

### 7.1 카드 푸터 (재설계)

```
┌────────────────────────────────────┐
│ ... (impact / title / body) ...     │
│                                     │
│  👍 도움 됐어요                      │  ← Primary 라벨 버튼 (큰 버튼)
│  👎 별로  /  ✓ 이미 알아요            │  ← 텍스트 링크 (작게)
│  ─────────────────                  │
│  [신청 페이지로 →]                    │  ← Primary CTA (기존 위치 유지)
└────────────────────────────────────┘
```

- **카테고리 배지**: 카드 헤더 (impact 위) 로 이동
- **라벨 영역**: 👍 큰 버튼, 👎/✓ 작은 텍스트 링크 (data 모수 부풀림 방지)
- **CTA**: 라벨 영역 아래 separator 후 별도 행 (race 차단)

### 7.2 빈/에러 상태 (stretch C5+D1)

- 빈 배열 + cron 실행 안 됨: "어제의 인사이트 ↓" + 작은 글씨 "다음 갱신: 04:00"
- 에러: cycle 1 그대로

### 7.3 라벨 후 toast (AC-2.4)

- "이미 평가했어요" — 1.5s, 자동 사라짐, role=status

### 7.4 컴포넌트 변경

- `CurationCard.tsx` props 에 `onLabel(label, item)` 콜백 추가
- `App.tsx` 에서 `recordLabel(label, item)` 함수 (api.ts 신규) 와 wire
- `web/src/api.ts` 에 `recordLabel` + `recordSessionOpen` 추가, 모두 sendBeacon 우선

---

## 8. 데이터 모델 변경 (alembic 0002)

```sql
-- 0002_label_dedup_and_event_index

CREATE UNIQUE INDEX events_label_dedup_idx
  ON events ((payload->>'item_id'), user_id)
  WHERE event_type = 'feedback_label'
    AND occurred_at > now() - interval '24 hours';
-- NOTE: time-window unique index 는 Postgres 가 직접 지원 X.
-- 실제 구현: events_writer 에서 SELECT 가드 (24h 윈도우) + DB unique index 는 (item_id, user_id, day_bucket) 형식 또는
-- partial unique index 없이 application-level dedup 만.
```

→ **결정**: DB 측 partial unique index 는 Postgres 시간 윈도우 미지원이므로 **application-level dedup** (`events_writer.write_event` 안에서 SELECT 가드) + 간단한 (item_id, user_id, label) 복합 인덱스만 추가. 0002 마이그레이션은 인덱스만.

```sql
CREATE INDEX events_label_lookup_idx
  ON events ((payload->>'item_id'), user_id, occurred_at DESC)
  WHERE event_type = 'feedback_label';
```

---

## 9. 컴포넌트 경계 (cycle 2 추가)

```
app/
  sources/
    base.py        # SourceAdapter Protocol + NormalizedItem dataclass
    seed_adapter.py  # SeedAdapter (cycle 1 seed.py 흡수)
  curation/
    upsert.py      # 어댑터 출력 → curation_items 공통 upsert
  scheduler.py     # APScheduler 인스턴스 + jobs (1: SeedAdapter daily)
  events_writer.py  # write_event + 이제 label dedup 체크 추가
  schemas.py       # discriminated union
```

worker entrypoint 변경: `seed.run()` → `scheduler.start()` (자체적으로 catch-up + daily 실행).

---

## 10. 사람 인가 체크 (auto-freeze)

`.claude/config/spec-auto-freeze.flag` 존재 → 다음 tick 에서 ralph-tick 이 `cycles/2/spec-frozen.flag` 자동 생성 후 IMPLEMENT 진입.

위 spec 이 의문 시 사용자가 수동 개입 (수정 후 다시 phase=SPEC 으로 돌리기) 권고.
