# Cycle 1 — Review Council Feedback

생성일: 2026-05-09T07:18:00Z
활성 역할: pm + dev + qa(regression) + designer + marketer
입력: spec.md, qa-findings.md (re-review), 모든 변경 코드

---

## 라운드 1 — 발화

### [pm-user-empathic] PASS (단 1건 확인 권고)
- spec §1 채택 6개 모두 산출물 식별 가능. S1 시나리오 (시선 멈춤 → 매칭 이해 → CTA 클릭) 작동.
- 권고: `recordClick` 가 실제 `POST /api/events` 호출 작동 확인 (이미 F7 + 코드 확인됨 — PASS).
- 단 seed body "사업자 등록 6개월 이내 대상" 이 직장인 부업러에게는 비매칭 가능 → seed 콘텐츠 선택 이슈 (spec 범위 밖, 사이클 2 백로그).

### [dev-architect] REVISE
- **events writer 우회 경로**: 현재 `EventIn` 화이트리스트는 `POST /api/events` 핸들러에만 강제. worker/cron 이 `Event(event_type=...)` ORM 직접 INSERT 시 schema 우회. 사이클 2 에 신규 event_type 추가 시 부채.
- **fix**: `app/events_writer.py` 단일 진입점 함수 만들기 (Pydantic 검증 → ORM INSERT). 현 main.py 가 이걸 호출. ORM 직접 사용 금지를 컨벤션 + 1줄 docstring 으로 명시.
- 모델↔alembic↔seed 의 `impact_unit` default 가 3중 — 통일 권고 (low priority, stretch).

### [qa-regression] REVISE
- **`test_ready_alembic` CI 간헐 실패 위험** — `_wait_seed(client)` 선행 호출 누락. seed 적재 전 호출되면 503 → 테스트 fail.
- **fix**: `test_ready_alembic` 에 `_wait_seed(client)` 추가 (1줄).
- 추가 발견: `canonical_hash NULL` 인 legacy 행이 있는 DB 에서 F1 fix 가 무효 (NULL ≠ hash 비교 가드 필요). 1차 사이클은 새 설치만이라 OK, 사이클 2 에 0002 마이그레이션 권고.

### [designer-pixel-perfect] REVISE
- **4배수 체계 이탈 3건**:
  - `CardSkeleton.module.css:9` gap 14px → **16px** (CurationCard 와 일치, loading→ready 전환 점프 제거)
  - `CurationCard.module.css:48` footer `margin-top: 8px` 제거 (`.card` gap:16 과 누산되어 24px 팽창)
  - `CurationCard.module.css:54` badge padding `4px 10px` → `4px 8px` (4배수 토큰)
- 색대비·타이포 스케일 PASS.

### [marketer-brand] REVISE
- **에러 상세 노출 제거**: `App.tsx` 의 `"상세: {feed.reason}"` `<p>` 제거 (사용자에게 HTTP 코드 노출은 신뢰 손상). `console.error` 로만 남기기.
- **placeholder 표현 개선**: `"정량 임팩트 추정 불가"` → `"금액 효과는 개인 상황에 따라 달라요"` (정보 부재 → 개인화 여지로 톤 전환).
- **CTA 라벨 강화** (seed 콘텐츠 — stretch): `"신청 페이지로 이동"` → `"지금 신청하기 →"`. 1차는 seed 1건이라 영향 작지만 톤 가이드 박아두기.
- 빈상태 카피, 헤더 톤 — 사이클 2 권고.

---

## 라운드 2 — 합의 (pm-strategic 종합)

| 페르소나 | 의견 |
|---------|------|
| pm-user-empathic | PASS |
| dev-architect | REVISE (events writer 단일 진입점) |
| qa-regression | REVISE (test fix + canonical_hash NULL 가드) |
| designer-pixel-perfect | REVISE (4배수 정렬 3건) |
| marketer-brand | REVISE (에러 상세 제거 + placeholder 표현) |

→ **verdict: REVISE** (4/5 REVISE)

### 우선 처리 항목 (FIXING_COUNCIL 에서 1~3 tick 안에)

1. **C1 [qa-regression] `test_ready_alembic` 에 `_wait_seed(client)` 1줄 추가** ✅ DONE 2026-05-09T07:19Z
2. **C2 [marketer + dev] 에러 상세 노출 제거 + placeholder 카피 개선** ✅ DONE 2026-05-09T07:20Z
3. **C3 [designer] CSS 4배수 정렬** ✅ DONE 2026-05-09T07:21Z
4. **C4 [dev-architect] `app/events_writer.py` 단일 진입점** ✅ DONE 2026-05-09T07:22Z

stretch (사이클 1 시간 허용 시):
- impact_unit default 3중 통일
- worker 시작 시 alembic head 가드

이월 (사이클 2):
- canonical_hash NOT NULL 0002 마이그레이션
- seed 콘텐츠 페르소나 매칭 정확도
- 헤더 / CTA 카피 강화 (브랜드 톤 가이드 정립 후)

---

## 다음

`phase: REVIEW_COUNCIL → FIXING_COUNCIL`. 다음 tick 부터 C1→C4 순차 fix.

---

## review-council Re-Run 2026-05-09T07:23:00Z (after C1-C4 fixes)

### 페르소나별 우려 → fix 매핑

| 페르소나 | R1 우려 | fix | 현재 |
|---------|---------|-----|------|
| pm-user-empathic | (PASS, recordClick 작동 확인 권고) | 코드 확인됨 | PASS |
| dev-architect | events writer 우회 경로 | C4 — `app/events_writer.py` 단일 진입점 | PASS |
| qa-regression | test_ready_alembic 누락 _wait_seed | C1 — `_wait_seed` 추가 + 503 negative test | PASS |
| designer-pixel-perfect | 4배수 체계 이탈 3건 | C3 — Skeleton gap 16, footer margin 0, badge 8px | PASS |
| marketer-brand | 에러 상세 노출 + placeholder 표현 + CTA 톤 | C2 — 상세 제거, placeholder 부드럽게, "인사이트" 톤 일관 | PASS (CTA 라벨은 seed 콘텐츠 — 사이클 2 백로그) |

### 합의

**verdict: PASS** (5/5)

stretch (이월):
- impact_unit 3중 default 통일 → 사이클 2
- worker 시작 시 alembic head 가드 → 사이클 2
- canonical_hash NOT NULL 0002 마이그레이션 → 사이클 2
- seed 콘텐츠 페르소나 매칭 정확도 → 사이클 2
- 헤더 / CTA 카피 강화 (브랜드 톤 가이드 정립 후) → 사이클 2

### gate-verify(COUNCIL→GAP_ANALYSIS)

- artifact-non-empty: PASS (council-feedback.md, R1 5명 + 재검토)
- drop-tracking: PASS (4 우려 모두 fix 매핑, 5 stretch 사유 명시)
- next-input-ready: PASS (GAP_ANALYSIS 입력 = 동결 spec.md + 산출물 코드)

verdict: **PASS** — GAP_ANALYSIS 진입.
