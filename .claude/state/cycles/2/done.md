# Cycle 2 — Done

종료일: 2026-05-09T07:54:00Z
verdict: PASS (CHECKLIST 19/0/3, project-stop-check CONTINUE)

---

## 요약

cycle 2 본질 = **가치 cap 측정 가능성 활성화**. cycle 1 인프라 (FastAPI/Postgres/worker/events) 위에 (anonymous_session_id + 라벨링 + 자동 발행 cron + Source Adapter + 4-type discriminated event) 5 축을 얹어, 4 STOP 조건 모두를 SQL 한 줄로 측정 가능한 상태로 만들었다.

총 tick: 약 22회 (cycle 2 한정 — research → ideation → spec → implement S1-S9 → QA H1-H4 → council → gap → checklist).

## 산출물 인덱스 (cycles/2/)

- `research.md` — 5차원 14 finding (cycle 1 done.md TRACKING 직접 인용)
- `ideas.md` — R1 5역할 24 ideas / R2 5 거부 / R3 9 랭크
- `spec.md` — 채택 5 + stretch 8 / drop 9 / AC 10 / data model 0002 / UI wire / 컴포넌트 경계
- `plan.md` — S1~S9 [x], S10/S11 [SKIPPED-stretch]
- `qa-findings.md` — H1 critical (dedup SQL) + 4 Med fix, 5 Low cycle 3 이월
- `council-feedback.md` — self-synth 6/6 PASS
- `gaps.md` — CRITICAL 0, DEFERRED 8, TRACKING 3
- `checklist-result.md` — 19 PASS / 0 FAIL / 3 UNKNOWN(manual)
- `stop-check.md` — CONTINUE
- `gate-verifies.md` — 모든 게이트 PASS

## 코드 산출물 (cycle 2 신규/수정)

신규:
- `app/sources/{__init__,base,seed_adapter}.py`
- `app/curation/{__init__,upsert}.py`
- `app/scheduler.py`
- `alembic/versions/0002_label_dedup_index.py`
- `tests/test_cycle2_acceptance.py`
- `web/src/session.ts`
- `web/src/components/Toast.{tsx,module.css}`

수정:
- `app/seed.py` (thin wrapper, 회귀 차단)
- `app/worker.py` (scheduler.start)
- `app/schemas.py` (4-type discriminated union, ANON_USER_ID_RE)
- `app/events_writer.py` (label dedup 24h, NULL-safe user_id, top-level imports)
- `app/main.py` (409 EventDuplicateError)
- `web/src/api.ts` (recordSessionOpen + recordLabel + sendBeacon)
- `web/src/App.tsx` (session_open emit, handleLabel, Toast wire)
- `web/src/components/CurationCard.{tsx,module.css}` (라벨 영역, 카테고리 헤더)
- `pyproject.toml` (apscheduler)
- `Makefile` (test 디렉토리 전체)
- `tests/test_acceptance.py` (cta_url payload 회귀)

## 가치 cap 측정 인프라 매트릭스

| STOP 조건 | 측정 SQL/이벤트 | cycle 2 상태 |
|-----------|----------------|--------------|
| 7일 연속 발행 | `events.event_type='curation_item_published'` 일별 카운트 | ✅ 인프라 박힘 |
| DAU ≥ 1, 7일 연속 | `events.event_type='session_open'` distinct user_id/일 | ✅ |
| 유용함 ≥ 60% | `events.event_type='feedback_label'` label 비율 | ✅ (모수 < 20 시 INSUFFICIENT_DATA) |
| 행동 전환 ≥ 5건 | `events.event_type='curation_item_click'` 누적 | ✅ |

---

## TRACKING (cycle 3 입력 자동 인용)

### qa Med (cycle 2 발견)
- H5 Toast 큐 (multi-card race)
- H6 logging configure 중복 명시
- H7 scheduler DEFAULT_ADAPTERS DI
- H8 DAU SQL view 작성
- H9 cycle 1 user_id 옵셔널 baseline

### spec stretch (cycle 2 미실행)
- S10 DART OpenAPI 어댑터
- S11 `app/copy/ko.py` 카피 모듈
- spec §7.2 빈상태 폴백 "어제의 인사이트 ↓"

### cycle 1 → cycle 2 → cycle 3 누적 부채
- F14 좁은 화면 footer flex-wrap
- F15 Dockerfile multi-stage 분리
- F16 worker 단독 실행 의존
- F17 alembic env.py 우선순위
- T2 성능 자동 측정 (Locust / CI)
- T3 네트워크 격리 자동 테스트
- T4-2 0002 downgrade 실행 검증
- council stretch: impact_unit default 통일
- council stretch: worker alembic head 가드
- council stretch: canonical_hash NOT NULL 0003
- A4 분기 온보딩 (anonymous 데이터 충분 후)
- D3 익명 미리보기 (A4 와 묶임)

---

## cycle 3 RESEARCH 입력 권고 차원

stop-check.md 의 우선순위와 일치:

1. **DART OpenAPI 어댑터** + 정부24 보조금 — 카드 다양성 + 라벨 모수 누적 가속
2. **사용자 트래픽 유입** (배포 + 베타) — DAU/라벨 모수 측정값 진짜 의미 있음
3. **카피 톤 가이드** + 헤더/CTA 강화 (cycle 1 + cycle 2 council 누적 권고)
4. **인프라 정리** — Toast 큐 / scheduler DI / SQL view / multi-stage Docker / CI 자동화

---

## 사람 수동 검증 권고

cycle 3 진입 전 한 번:

```bash
bash .claude/scripts/deploy.sh
bash .claude/scripts/smoke-test.sh
make test  # cycle 1 + cycle 2 합산 17+ 테스트
```

브라우저로 http://localhost:5173 확인:
- 카드 헤더에 카테고리 배지
- 라벨 3-버튼 (👍/👎/✓) 클릭 → API 1건 INSERT
- 같은 라벨 재클릭 → 409 + "이미 평가했어요" toast (실제 cycle 2 fix 검증)
- 새로고침 → session_open 1회만 emit (sessionStorage)
