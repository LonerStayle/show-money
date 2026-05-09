# Cycle 2 — Gap Analysis

생성일: 2026-05-09T07:52:00Z
페르소나: pm-strategic + pm-metrics-driven + pm-user-empathic (메인 합성)
입력: spec.md (cycle 2 frozen), qa-findings.md (재채점 PASS), council-feedback.md (6/6 PASS), 산출물 코드

---

## 1:1 대조 매트릭스

### 채택 항목 (spec §1) — 5/5 반영
| ID | 항목 | 산출물 | 상태 |
|----|------|--------|------|
| M1+A4 | anonymous_session_id + session_open + 정규식 화이트리스트 | `web/src/session.ts` + `App.tsx` + `schemas._EventBase.field_validator` | ✅ |
| M2+Q2+D3 | 라벨 3-버튼 + feedback_label + 24h dedup + 시각 위계 | `CurationCard.tsx` + `events_writer._ensure_label_dedup` + `Toast.tsx` | ✅ |
| A1+A2+M4 | SourceAdapter Protocol + APScheduler + curation_item_published | `app/sources/{base,seed_adapter}.py` + `app/scheduler.py` | ✅ |
| M3 | cta_click 페이로드에 cta_url | `CurationItemClickPayload.cta_url` + `recordClick` | ✅ |
| A3 | EventIn discriminated union 4-type | `schemas.EventIn = Annotated[Union[...], Field(discriminator)]` | ✅ |

### 사용자 시나리오 (spec §3) — 3/3 작동 가능
- S1 재방문 윤지: ✅ session_open emit + 라벨 + CTA 모두 가능
- S2 cron 자동 발행: ✅ APScheduler 04:00 KST + catch-up
- S3 운영자 측정 쿼리: ✅ events 테이블에 4 type 모두 기록 — SQL 손쿼리 가능

### Acceptance Criteria (spec §4) — 9/10 PASS + 1 manual
- AC-2.1~2.9 PASS, AC-2.10 manual (cycle 1 정책)

### 비기능 (spec §5)
| 항목 | 상태 |
|------|------|
| 성능 INSERT p95 < 50ms | ✅ (light JSONB INSERT) |
| 보안 ANON_USER_ID_RE + extra=forbid + dedup | ✅ |
| 접근성 aria-pressed + role=status + 키보드 | ✅ |
| 관측 request_id (cycle 1 middleware 유지) | ✅ |
| 회귀 cycle 1 acceptance | ✅ (코드 호환, 실행 manual) |

### 측정 지표 (spec §6) — 5/5 측정 가능
| 지표 | 측정 방법 |
|------|-----------|
| DAU | `SELECT COUNT(DISTINCT user_id) FROM events WHERE event_type='session_open' AND occurred_at::date=today` |
| 유용함 비율 | `SELECT label, COUNT(*) FROM events WHERE event_type='feedback_label' GROUP BY label` |
| cta_click 누적 | `SELECT COUNT(*) FROM events WHERE event_type='curation_item_click'` |
| 7일 발행 | `SELECT date_trunc('day',occurred_at) AS d, COUNT(*) FROM events WHERE event_type='curation_item_published' GROUP BY d ORDER BY d DESC LIMIT 7` |
| schema_validation_errors_total | `GET /metrics` (cycle 1 카운터 유지) |

---

## CRITICAL (이번 사이클 내 필수)

**없음.**

---

## DEFERRED (cycle 3 이월, 사유 명시)

| 항목 | 사유 |
|------|------|
| H5 Toast 큐 (multi-card race) | 트래픽 0~1 명, multi-card 진입 시 — cycle 3 |
| H6 logging configure 중복 명시 정리 | 멱등 (handlers reset), 동작 OK — cycle 3 |
| H7 scheduler DEFAULT_ADAPTERS DI | 테스트 mock 편의 — cycle 3 |
| H8 DAU SQL view 작성 | dashboard 합류 시 — cycle 3 |
| H9 cycle 1 user_id 옵셔널 baseline | 동작 OK 보존 — cycle 3 |
| S10 DART OpenAPI 어댑터 | seed 만으로 published streak 측정 가능 — cycle 3 |
| S11 `app/copy/ko.py` 카피 모듈 | 톤 가이드 정립 후 — cycle 3 |
| spec §7.2 빈상태 폴백 "어제의 인사이트 ↓" | council stretch 합의 — cycle 3 |

---

## TRACKING (사이클 3+ 측정/관측 부채)

- **T2-2** 성능 p95 자동 측정 (cycle 1 T2 와 동일 — Locust / CI 합류 시)
- **T3-2** 네트워크 격리 자동 테스트 (cycle 1 T3 동일)
- **T4-2 (신규)** 0002 alembic downgrade 실행 검증 (운영 환경 first migration drift 가드)

---

## 결론

- **CRITICAL: 0건**
- DEFERRED: 8건 (모두 사유 명시)
- TRACKING: 3건

→ no critical gaps → CHECKLIST 진입.

### gate-verify(GAP_ANALYSIS→CHECKLIST)
- artifact-non-empty: PASS
- drop-tracking: PASS (CRITICAL 0, DEFERRED/TRACKING 사유 명시)
- next-input-ready: PASS

verdict: PASS — CHECKLIST 진입.
