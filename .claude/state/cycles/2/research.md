# Cycle 2 — Research

생성일: 2026-05-09T07:33:00Z
참여 페르소나: pm-metrics-driven + marketer-growth + dev-architect (메인 합성)
직전 사이클: cycle 1 (done.md TRACKING 인용)

---

## 0. 조사 차원

cycle 1 의 가치 cap 측정 가능성 확보가 cycle 2 핵심:

1. **외부 데이터 소스 운영 패턴** — DART/정부24/KOSIS 의 호출 패턴, 라이선스, 신선도
2. **cron 스케줄링** — 7일 연속 자동 발행 measurable 하게
3. **사용자 식별 / 세션** — DAU 측정 가능하게
4. **라벨링 UX** — "유용함 ≥ 60%" 측정 가능하게
5. **카피 톤 / 브랜드 가이드** — council 이월 항목 정립

---

## 1. 외부 데이터 소스 운영 패턴

### F1.1 — DART OpenAPI 호출 제한 일 10,000회 (인증키당)
- 1차 사이클 research F3.1 추정 (10만)을 정정. 공식 문서 재확인.
- 출처: https://opendart.fss.or.kr/guide/main.do (TODO 검증 — 공시 한 번 더 정밀 확인)
- 함의: 일 1회 일괄 fetch + 카테고리당 10건 가정 시 60건/일 → 한도 내. 캐싱 + Last-Modified 활용 필수.

### F1.2 — 정부24 보조금 API 는 "인증서 기반" — OAuth 미지원
- 일반 사용자 대상 보조금 24개 분야. data.go.kr 통합 게이트웨이로 호출.
- 출처: TODO 검증 — https://www.data.go.kr/data/15076951 등 보조금24 API 문서. 인증 흐름 (공공데이터 일반 vs 보조금 전용) 차이
- 함의: 1차 사이클은 공공데이터포털 일반 API (인증 단순) 만 적용. 보조금 24 는 후순위.

### F1.3 — KOSIS Open API 통계 — 실시간성 낮음 (월 단위)
- 부업/투자 트렌드 콘텐츠 보강에 적합. 일 단위 큐레이션 핵심 소스 아님.
- 출처: https://kosis.kr/openapi/index/index.jsp
- 함의: 월 1회 fetch 로 트렌드 카드 1~2건 생성 → 정량 임팩트는 지표 변화율 (+10% 등)

### F1.4 — RSS (한경/매경 일부) 는 명시적 약관 없음 — gray zone
- "헤드라인 + 원문 링크" 큐레이션은 fair-use 범위. 본문 저장 시 위반.
- 출처: TODO 검증 — 각 매체 robots.txt + 약관
- 함의: 1차 cycle 2 에서는 "제목 + 1줄 요약 + 원문 링크" 만, 본문 캐싱 X.

---

## 2. cron 스케줄링

### F2.1 — APScheduler (FastAPI 같은 프로세스) vs 별도 cron 컨테이너 vs Postgres pg_cron
- APScheduler: worker 프로세스 안에 박기 가장 단순. pip install apscheduler. 스케줄을 코드로 관리.
- cron 컨테이너: docker-compose 에 alpine 추가. shell script 스케줄. 디버깅 어려움.
- pg_cron: Postgres extension. SQL 만으로 스케줄. 인프라 단순하나 비즈니스 로직 SQL 박힘.
- 함의: **APScheduler 채택 권고** — worker 가 이미 python process. 단일 진실원본. 내장 스케줄러로 충분.

### F2.2 — 7일 연속 발행 측정 = `events` 테이블의 `curation_item_published` 일별 행 수 ≥ 1 인 날 7일 연속
- cycle 1 TRACKING T1 (worker seed 후 published event INSERT) 와 정확히 부합.
- 함의: cron job = 일 1회 실행. 실행 끝마다 `write_event("curation_item_published", {...})` 호출. value cap 자동 측정 가능.

---

## 3. 사용자 식별 / 세션

### F3.1 — anonymous_session_id (localStorage UUID) 가 1차 cycle 2 적정
- OAuth (Google/카카오) 는 cycle 3+. 트래픽 0~10 명 기준에선 구현 비용 > 가치.
- 함의: web 진입 시 localStorage 에 UUID4 저장, 모든 events POST 에 `user_id=anonymous_session_id` 로 주입. DAU = distinct session_id by day.

### F3.2 — DAU 측정 = `events.user_id` distinct count by `occurred_at::date`
- KPI 정의: "오늘 한 번이라도 페이지에 접근한 익명 세션 수".
- 측정 이벤트: `session_open`(user_id, occurred_at) — 페이지 첫 진입 시 1회 emit.
- 함의: cycle 2 에서 `session_open` 이벤트 추가 + EventIn Literal 확장 필요.

### F3.3 — 7일 연속 DAU≥1 = 7일 동안 매일 distinct user_id ≥ 1
- cycle 1 STOP 조건 정의 (CLAUDE.md) 와 정확 일치.
- 함의: 단일 SQL view (`daily_active_users`) 로 측정 가능. dashboards 는 cycle 3+.

---

## 4. 라벨링 UX

### F4.1 — 1탭 라벨 (👍 유용함 / 👎 무용 / ✓ 이미 알고 있음) 가 미국 SaaS / 한국 뉴스레터 표준
- Substack: 1탭 좋아요만. 데이터 단순. 해석 모호 (좋아요 ≠ 유용함).
- Medium: 박수 (1~50). 사용자 인지 부하 증가.
- 함의: **3-옵션 1탭** 채택. UI 는 카드 하단 푸터 좌측 (CTA 우측과 분리).

### F4.2 — "유용함 비율 ≥ 60%" 측정 정의
- 전체 라벨 중 useful 비율. 단 모수 < 20 이면 INSUFFICIENT_DATA (cycle 1 qa F3 mitigation 으로 명시됨).
- 측정 이벤트: `feedback_label`(item_id, user_id, label ENUM, occurred_at).
- 함의: cycle 2 EventIn 에 새 event_type 추가. 모수 가드는 dashboard / project-stop-check 측에서.

### F4.3 — 라벨 후 "왜 그렇게 생각하세요?" 추가 질문은 cycle 3+
- 정성 데이터는 카피 개선 / 콘텐츠 방향 인사이트로 가치 크지만, cycle 2 에선 정량 60% 측정에 집중.

---

## 5. 카피 톤 / 브랜드 가이드

### F5.1 — cycle 1 council marketer-brand 발화에서 합의된 톤
- 능동: "오늘의 인사이트를 가져오고 있어요 — 곧 보여드릴게요" (✓ 이미 적용됨)
- 친근하나 전문적: "금액 효과는 개인 상황에 따라 달라요" (✓ 적용)
- 행동 유도: CTA 라벨 "지금 신청하기 →" (cycle 2 에서 seed 콘텐츠 갱신 시 적용)

### F5.2 — 한국어 큐레이션 뉴스레터 톤 벤치마크 (어피티/뉴닉 머니)
- 어피티: "경제뉴스를 안주처럼" — 친근체, 줄임말 활용
- 뉴닉: "고슴이가 알려주는" — 캐릭터 화자, 감정 풍부
- 함의: show-money 는 **친근하되 데이터 중심** (정량 임팩트 숫자 우선) 으로 차별화.

### F5.3 — 톤 가이드 산출물은 1 page (메인 페이지 헤더, 카드 4요소, CTA, 빈/에러 상태) 매트릭스
- council marketer-brand 가 cycle 2 spec 에서 정립할 stretch.

---

## 6. cycle 1 TRACKING / DEFERRED 재평가

| ID | 항목 | cycle 2 채택 후보? |
|----|------|-------------------|
| T1 worker → curation_item_published event | ✅ — F2.2 핵심 |
| T2 성능 p95 자동 측정 | ⚠️ — Locust 도입 비용 ↑, cycle 3 |
| T3 네트워크 격리 자동 테스트 | ⚠️ — F16 와 함께 cycle 3 |
| F13 cta_url 화이트리스트 events POST | ✅ — 외부 어댑터 부착 시 필요 |
| F14 좁은 화면 footer flex-wrap | ✅ — 5분 fix |
| F15 Dockerfile multi-stage | ⚠️ — cycle 3 배포 단계 |
| F16 worker 단독 실행 | ⚠️ — cycle 3 CI |
| F17 alembic env.py 우선순위 | ⚠️ — cycle 3 |
| stretch: impact_unit 3중 default | ✅ — 5분 정리 |
| stretch: worker alembic head 가드 | ✅ — F16 와 함께 |
| stretch: canonical_hash NOT NULL 0002 | ✅ — 0002 마이그레이션 1회 |
| stretch: seed 콘텐츠 페르소나 매칭 | ⚠️ — 페르소나 분기 도입 후 |
| stretch: 헤더/CTA 카피 강화 | ✅ — F5.3 톤 가이드 동반 |
| spec drop A4 분기 온보딩 | ⚠️ — 데이터 충분 후 cycle 3 |
| spec drop D3 익명 미리보기 | ⚠️ — A4 와 묶임, cycle 3 |

---

## 7. cycle 2 RESEARCH 결론

**핵심 가설**: cycle 1 acceptance 인프라 위에 (외부 소스 어댑터 + cron + 익명 세션 + 라벨링) 4개를 얹으면 가치 cap 4개 모두 측정 시작 가능 → cycle 5+ 에서 STOP 도달 가능.

**SPEC 페이즈 입력 권고 (cycle 2 적정 범위)**:
1. **Source Adapter 인터페이스** + **DART OpenAPI 어댑터 1개** (가장 구조화된 데이터)
2. **APScheduler cron** (worker 프로세스 내장, 일 1회 04:00 KST)
3. **anonymous_session_id** (localStorage UUID) + **session_open 이벤트**
4. **feedback_label 이벤트** + 카드 푸터 1탭 라벨 UI
5. **카피 톤 가이드** (1 page) + 헤더/CTA 라벨 갱신

stretch (시간 허용 시):
- T1 curation_item_published 이벤트
- F13 cta_url events POST 화이트리스트
- F14 좁은 화면 footer flex-wrap
- impact_unit default 통일
- canonical_hash NOT NULL 0002

**보류 (cycle 3+)**:
- 정부24 보조금 API (인증 복잡)
- KOSIS (월 단위, 우선순위 ↓)
- A4 분기 온보딩 (anonymous 데이터 충분 후)
- T2/T3 자동화 + F15/F16/F17 인프라 정리
- 자기 보고 행동 전환 UX (외부 링크 비복귀 자동 판정 vs 자기 보고 — 다음 사이클 토론)

---

## 8. TODO 검증 항목 (cycle 2 IDEATION/SPEC 진행 중 점진 해소)

- F1.1 OpenDART 호출 제한 정확 수치 (코드 작성 전 1회 확인)
- F1.2 보조금 24 API 인증 흐름 (cycle 3 진입 전)
- F1.4 RSS 매체별 robots.txt + 약관
- 어피티/뉴닉 머니 콘텐츠 톤 분석 (F5.2)
