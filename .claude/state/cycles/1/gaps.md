# Cycle 1 — Gap Analysis

생성일: 2026-05-09T07:24:00Z
페르소나: pm-strategic + pm-metrics-driven + pm-user-empathic (메인 합성)
입력: spec.md (frozen), qa-findings.md (재채점), council-feedback.md (재검토), 산출물 코드

---

## 1:1 대조 매트릭스

### 채택 항목 (spec §1) — 6/6 반영됨
| ID | 항목 | 산출물 | 상태 |
|----|------|--------|------|
| C4 | seeds/hello_curation.json | `seeds/hello_curation.json` + `app/seed.py` | ✅ |
| B5 | /health + /ready | `app/main.py` health + ready (count=0 시 503) | ✅ |
| D1 | 액션 정량 카드 + Primary CTA | `web/src/components/CurationCard.tsx` | ✅ |
| A5 | 정량 임팩트 숫자 필드 | `models.CurationItem.impact_amount` + `formatImpact()` | ✅ |
| B4 | worker / API 별도 entry | `app/worker.py` + `app/main.py` (compose 별도 service) | ✅ |
| B2-mit | events JSONB + Pydantic | `app/events_writer.py` 단일 진입점 + `EventIn` whitelist | ✅ |

### 사용자 시나리오 (spec §3) — 2/2 작동 가능
- S1 (윤지): 카드 1건 + 임팩트 숫자 + CTA 클릭 → ✅
- S2 (운영자): docker-compose + /health + /ready + worker seed → ✅

### Acceptance Criteria (spec §4) — 9/9 PASS
- AC-1~9 모두 PASS (qa-findings.md 재채점 기준, AC-8 manual 검증)

### 비기능 (spec §5)
| 항목 | 산출물 | 상태 |
|------|--------|------|
| 성능 p95 < 200ms | 구현 — 모든 엔드포인트 light query | ✅ (자동 측정 미구현 — TRACKING) |
| 보안 Pydantic + cta_url prefix | events_writer + seed `_validate_cta_url` | ✅ |
| 접근성 WCAG AA + 키보드 + lang="ko" | dark 테마 + focus-visible + index.html lang | ✅ |
| i18n 한국어 단일 | 모든 UI 텍스트 한국어 | ✅ |
| **관측 request_id** | **미구현** | ❌ **CRITICAL** |

### 측정 지표 (spec §6)
| 지표 | 측정 가능? | 상태 |
|------|----------|------|
| /health 200 응답률 | docker healthcheck 로그 | ✅ |
| curation_item_published 일별 카운트 | worker 가 seed 후 events 에 INSERT 안 함 | ⚠️ TRACKING |
| curation_item_click 카운트 | events 테이블 + events_writer | ✅ |
| schema_validation_errors_total | metrics 카운터 + /metrics 엔드포인트 | ✅ |
| Weekly Useful Actions (North-star) | 1차 baseline 측정 불가 (spec 명시) | DEFERRED |

---

## CRITICAL (이번 사이클 내 처리 필수)

- [ ] **G1 — `request_id` 미들웨어 미구현** (spec §5 비기능 관측 요구)
  - 영향: 모든 HTTP 요청에 request_id 발급 + 로그 포함이 spec 에 명시됐으나 코드에 없음.
  - fix: `app/middleware.py` 또는 `app/main.py` 에 ASGI 미들웨어 — request 마다 UUID4 생성, `X-Request-ID` 헤더로 응답 + Python logging context 에 주입.
  - 추정 시간: 10분.
  - file: `app/main.py` (`app.add_middleware(...)`) + 새 `app/middleware.py`.

---

## DEFERRED (drop 검증 완료 / 사이클 2 명시 이월)

| 항목 | drop reason / 이월 사유 |
|------|--------------------------|
| F13 cta_url 화이트리스트 events POST 경로 | 사이클 2 외부 어댑터 부착 시 필요. 현재 events 는 클라이언트 클릭만 — Pydantic 검증으로 충분 |
| F14 좁은 화면(320px↓) footer flex-wrap | UI 미세 정렬 — 1차 사용자 트래픽 0 |
| F15 Dockerfile.python multi-stage 분리 | 프로덕션 surface 최적화 — 사이클 2 배포 단계 |
| F16 worker 단독 실행 시 api 의존 | CI 시나리오 — 1차는 docker-compose 단일 흐름만 |
| F17 alembic env.py 우선순위 | 1차 동작 OK, 사이클 2 alembic.ini 변경 시 재검토 |
| council stretch: impact_unit 3중 default 통일 | 응집도 — 동작 OK |
| council stretch: worker alembic head 가드 | 1차는 api healthy 후 worker 시작이라 race 미발화 |
| council stretch: canonical_hash NOT NULL 0002 | 1차 init 만 — legacy 데이터 없음 |
| council stretch: seed 콘텐츠 페르소나 매칭 | 콘텐츠 큐레이션 정책 — 사이클 2 |
| council stretch: 헤더/CTA 카피 강화 | 브랜드 톤 가이드 정립 후 |
| A4 분기 온보딩 (직장인/자영업) | 1차 hello 1건만 — 분기 의미 없음 |
| D3 익명 미리보기 | anonymous_session_id 인프라 사이클 2 |

---

## TRACKING (다음 사이클로 이월 — 측정/관측 부채)

- **T1** worker 가 seed 적재 후 `events` 에 `event_type='curation_item_published'` INSERT 권고
  - 현재: seed 후 idle. published 이벤트 미기록.
  - ETA cycle 2 (RSS 어댑터 합류 시 자연스럽게 추가)
- **T2** 성능 p95 자동 측정 (Locust 또는 simple httpx 벤치마크 스크립트)
  - 현재: spec 기준만 명시, 측정 자동화 없음
  - ETA cycle 2 (CI 합류 시)
- **T3** AC-8 네트워크 격리 자동 테스트 (`docker network disconnect` 통합 테스트)
  - 현재: tests/test_acceptance.py 는 정상 네트워크 가정
  - ETA cycle 2 (F16 와 함께)

---

## 결론

- **CRITICAL: 1건** (G1 request_id 미들웨어)
- DEFERRED: 12건 (모두 명시 사유)
- TRACKING: 3건 (사이클 2 백로그)

→ status=FIXING_GAP, 다음 tick 에서 G1 fix. 이후 GAP_ANALYSIS 재진입 → no gaps → CHECKLIST.

---

## Re-Run 2026-05-09T07:26:00Z (after G1 fix)

| gap | 이전 | 현재 |
|-----|------|------|
| G1 request_id 미들웨어 | CRITICAL | ✅ FIXED — `app/middleware.py` + `app.add_middleware(RequestIdMiddleware)` |

CRITICAL: 0건 → CHECKLIST 진입 가능.
DEFERRED 12건, TRACKING 3건 — 모두 사이클 2 백로그 명시.

### gate-verify(GAP_ANALYSIS→CHECKLIST)
- artifact-non-empty: PASS
- drop-tracking: PASS (CRITICAL 1건 모두 fix, DEFERRED/TRACKING 사유 명시)
- next-input-ready: PASS (CHECKLIST 가 verify-checklist.md 항목 채점 가능)

verdict: PASS — CHECKLIST 진입.
