# Cycle 2 — Ideas (IDEATION)

생성일: 2026-05-09T07:34:00Z
입력: research.md (cycle 2)
참여 페르소나: pm-metrics-driven, dev-architect, marketer-conversion (R1 dispatch) + qa-edge-case, designer-ux-first, dev-pragmatist (R1/R2 메인 합성, cycle 1 council 패턴 활용)

---

## 라운드 1 — 발산

### PM (pm-metrics-driven)
- **M1** (F3.1/F3.2) `session_open` 이벤트 + `daily_active_users` SQL view → DAU 측정 가능 (가치 cap 1개)
- **M2** (F4.1/F4.2) 카드 푸터 3-버튼 1탭 라벨 + `feedback_label` 이벤트 → "유용함 ≥ 60%" 측정 가능
- **M3** (행동 전환) `cta_click` 이벤트 = 행동 전환 proxy. 누적 5건 = 가치 cap 마지막 조건. DAU 전에도 측정 시작
- **M4** (F2.2) APScheduler 실행 끝마다 `curation_item_published` 이벤트 INSERT → 7일 연속 발행 측정
- **M5** (지표 통합) `GET /metrics` 대시보드 4-필드 JSON (DAU/useful/cta/streak)

### Dev (dev-architect)
- **A1** `SourceAdapter` 프로토콜 → `app/sources/base.py`. seed 도 한 어댑터로 흡수, `app/curation/upsert.py` 분리
- **A2** `app/scheduler.py` 분리 + APScheduler in-process. `misfire_grace_time` + 부팅 시 catch-up 1회
- **A3** `EventIn` Annotated[Union, Discriminator("event_type")] — 이벤트 type 3개 이상 시 분기 폭발 차단
- **A4** anonymous_session_id = web 단독 책임. 서버는 `^anon_[0-9a-f]{32}$` 정규식 화이트리스트만
- **A5** `app/copy/ko.py` dict 모듈로 헤더/CTA/빈상태 카피 키 단일화

### Marketer (marketer-conversion)
- **C1** (F4.1) "유용해요 →" 버튼이 라벨+CTA 동시 트리거 (마찰 0)
- **C2** (F5.1) CTA 라벨에 임팩트 숫자 인라인 — "예상 절세액 OO만원 확인 →"
- **C3** (F4.2) 라벨 직후 사회적 증거 0.8초 인라인 ("이미 OOO명이 같은 반응", 모수 < 20 시 "첫 평가자가 되세요")
- **C4** (F3.1) 세션 종료 토스트 — "이어서 볼 수 있어요 — 내일 다시 오면 여기서 시작"
- **C5** (F5.3) 빈 상태에 cron 시간 노출 — "오전 4시에 새 인사이트 도착, 지금은 어제 것도 유용해요"

### QA (qa-edge-case — 메인 합성)
- **Q1** cron 미발화 시 streak 측정 미동작 → A2 catch-up 가드 필수, alert 로깅 추가
- **Q2** anonymous user_id 스푸핑 가능 → label 동일 (item_id, user_id) 페어 24h dedup 필요 (모수 부풀림 차단)
- **Q3** label + CTA atomic 보장 어려움 (race risk) → C1 거부 (별도 트리거 권고)

### Designer (designer-ux-first — 메인 합성)
- **D1** 빈 상태 cron 시간 노출 (C5) 은 인지 부하 — "어제의 인사이트 ↓" 폴백 우선
- **D2** 카드 푸터 = CTA + 라벨 3버튼 + 카테고리 → 3요소 압축. 카테고리 배지는 카드 헤더로 이동 또는 제거 검토
- **D3** 라벨 3버튼 시각 위계 — 👍 큰 버튼 / 👎/✓ 텍스트 링크. 데이터 모수 부풀림 방지 + 시선 위계 보존

---

## 라운드 2 — 거부

- [reject by qa-edge-case + dev-pragmatist] **C1** 라벨+CTA 통합 — race + 사용자 의도 모호 (라벨 의도와 클릭 의도 분리 측정 필요). 별도 트리거 유지.
- [reject by designer-ux-first] **C3** 사회적 증거 애니메이션 — 모수 < 20 분기 + 0.8s 애니메이션 = cycle 2 복잡도 ↑. cycle 3 라벨 모수 누적 후.
- [reject by dev-pragmatist] **M5** `GET /metrics` 4-필드 통합 — cycle 1 에 이미 in-memory `/metrics` 카운터 있음. SQL view 만으로 사람이 손쿼리로 충분. 통합 JSON 은 cycle 3 자동화 시.
- [reject by dev-pragmatist] **A5** `app/copy/ko.py` 모듈 — 카피 키 dict 좋지만 cycle 2 강제는 과함. 컴포넌트 카피 변경 시 자연스레 추출. **stretch 로 강등**.
- [reject by designer-ux-first + qa-edge-case] **C5 원안** 빈상태 cron 시간 노출 — D1 폴백 후. **수정안 채택**: 빈 상태 = "어제의 인사이트 ↓" + 작은 글씨로 다음 갱신 시각.

---

## 라운드 3 — 우선순위 (랭크)

pm-strategic 합성:

1. ★★★ **M1 + A4** anonymous_session_id + `session_open` 이벤트 + 정규식 화이트리스트 — **DAU 가치 cap 직접 측정**, 비용 낮음, 사이클 3+ OAuth 마이그레이션 비용 0
2. ★★★ **M2 + Q2 + D3** 라벨 3-버튼 + `feedback_label` 이벤트 + (item_id, user_id) 24h dedup + 시각 위계 — **"유용함 ≥ 60%" 측정**
3. ★★★ **A1 + A2 + M4** SourceAdapter + APScheduler + `curation_item_published` — **"7일 연속 발행" 측정** + cycle 3 RSS/DART 진입 비용 ↓
4. ★★ **M3 + F13** `cta_click` 이벤트 + URL 화이트리스트 — **"행동 전환 5건" 측정**
5. ★★ **A3** EventIn discriminated union — 이벤트 type 3개 진입 시점에 박는 게 비용 가장 작음
6. ★★ **DART OpenAPI 어댑터 1개 (research.md F1.1)** — A1 첫 구현체. 인증 단순 + 일별 fetch 자연스러움
7. ★ **C2** CTA 라벨 임팩트 인라인 — research F5.2 "데이터 중심 차별화" 실행
8. ★ **C5 수정안 + D1** 빈상태 폴백 — "어제의 인사이트 ↓" 우선
9. ★ **C4** 세션 종료 토스트 — DAU 7일 연속 깔때기 보강

stretch (시간 허용):
- A5 `app/copy/ko.py` 카피 모듈
- F14 좁은 화면 footer flex-wrap
- impact_unit 3중 default 통일
- canonical_hash NOT NULL 0002
- worker alembic head 가드

거부:
- C1 라벨+CTA 통합
- C3 사회적 증거 애니메이션 (cycle 3)
- M5 /metrics JSON 통합 (cycle 3)
- 정부24 보조금 / KOSIS — 인증 복잡 / 실시간성 낮음 (cycle 3)
- A4 분기 온보딩 / D3 익명 미리보기 — cycle 3 (페르소나 데이터 충분 후)

---

## 합의 (★★★ 3개)

- **M1+A4**: DAU 측정 인프라
- **M2+Q2+D3**: 라벨링 측정 인프라
- **A1+A2+M4**: 자동 발행 측정 인프라

이 3개는 SPEC 진입 시 반드시 acceptance. cycle 2 의 본질 = "가치 cap 측정 가능성 활성화".

★★ 4개 (M3, A3, DART 어댑터, F13) 은 SPEC 에서 1차 사이클 범위 결정 시 trade-off 검토.
★ 3개 (C2, C5 수정, C4) 와 stretch 5개는 시간 허용 시.

---

## SPEC 페이즈 입력 요약

- 1차 cycle 2 acceptance 후보 (CLAUDE.md cycle 2 "spec 동결 조건" 으로 다시 정의):
  - DAU 측정 가능 (session_open + view + /api/metrics)
  - 라벨링 측정 가능 (feedback_label + UI + dedup)
  - 자동 발행 측정 가능 (Adapter + APScheduler + published event)
  - 행동 전환 측정 가능 (cta_click + URL whitelist)
- 추가 권고: A3 discriminated union (3개 이상 이벤트 진입 시점 박기)
- 카피 톤 가이드 산출물은 stretch (A5)
- 보안 mitigation: A4 정규식 화이트리스트, F13 cta_url events POST, Q2 라벨 dedup
- 측정 미정 차단: M5 통합 대시보드는 cycle 3 보류, 단 cycle 2 에서 SQL view 로 사람이 손쿼리로 측정 가능해야 함
