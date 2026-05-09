# Cycle 1 — Ideas (IDEATION)

생성일: 2026-05-09
입력: research.md
참여 페르소나: pm-user-empathic, dev-architect, qa-edge-case, designer-ux-first, marketer-conversion (R1) / dev-security-paranoid, designer-contrarian, dev-pragmatist (R2) / pm-strategic, pm-metrics-driven (R3)

---

## 라운드 1 — 발산

### PM
- [pm-user-empathic] **A1** (F2.2) "왜 나에게 맞는가" 매칭 뱃지 — 카드 상단 1줄로 0.5초 판단.
- [pm-user-empathic] **A2** (F2.1) 하루 1건 "오늘의 액션" 푸시 — 정보 과부하 방지, 심리적 완결감.
- [pm-user-empathic] **A3** (F2.2/F5.1) "이미 했어요" 자기 보고 버튼 — 누적 카운터 가시화.
- [pm-user-empathic] **A4** (F1.1) 30초 2문항 분기 온보딩 (직장인 vs 자영업자) → 즉시 첫 카드 미리보기.
- [pm-user-empathic] **A5** (F2.2) 카드마다 정량 임팩트 숫자 ("연 XX 만 원 절세").

### Dev
- [dev-architect] **B1** (F3.2) Source 어댑터 추상화 — DART/공공/RSS 동일 인터페이스.
- [dev-architect] **B2** (F4.4) `events(event_type, payload JSONB, occurred_at, user_id?)` append-only 단일 테이블.
- [dev-architect] **B3** (F5.2) `external_link_target` 을 curation_item 과 1:N 분리 — 트랜잭션 모델 확장 대비.
- [dev-architect] **B4** (F3.1) worker / API 별도 entry process. Alembic 단일 owner = API.
- [dev-architect] **B5** `/health` DB ping 포함 + `/ready` 분리.

### QA
- [qa-edge-case] **C1** 외부 API 전체 장애 시 hello 1건 보장 불가 — 비결정 실패.
- [qa-edge-case] **C2** is_duplicate 판정 키 = (제목 n-gram 85% OR 원문 해시) 복합. canonical_hash 컬럼.
- [qa-edge-case] **C3** STOP 평가 모수 < MIN_LABEL_COUNT(20) 시 INSUFFICIENT_DATA 반환.
- [qa-edge-case] **C4** `seeds/hello_curation.json` 정적 픽스처 1건 — 외부 API 다 죽어도 acceptance 충족.

### Designer
- [designer-ux-first] **D1** 액션 정량 카드 (상단 수치 / 중간 매칭 이유 / 하단 단일 Primary CTA).
- [designer-ux-first] **D2** "이미 했어요" 자기 보고는 Primary CTA 보다 작게 (텍스트 링크).
- [designer-ux-first] **D3** 30초 익명 미리보기 → 분기 온보딩 → 피드 진입 (가입은 북마크 시점).
- [designer-ux-first] **D4** 카카오 공유 Z패턴 하단 좌측.
- [designer-ux-first] **D5** 페르소나 태그 칩 피드 헤더 상시 노출.

### Marketer
- [marketer-conversion] **E1** 가입 전 카드 1건 + "이 정보 본 N명" 사회적 증거.
- [marketer-conversion] **E2** "왜 나에게?" 1줄 + CTA 라벨 "12만원 아끼는 방법 보기".
- [marketer-conversion] **E3** 자기 보고 → 랜딩 사회적 증거 역환류 ("평균 9만원 절약 183명").
- [marketer-conversion] **E4** "직장인 부업러" / "소상공인" 2 CTA 분기 + 즉시 미리보기.
- [marketer-conversion] **E5** 이탈 회복 모달 = 카카오 공유 → 익명 합류 루프.

---

## 라운드 2 — 거부

- [reject by dev-security-paranoid] **E3** 자기 보고 → 사회적 증거 역환류: 인증 없는 자유 입력은 위조 벡터. mitigation 없으면 신뢰 조작.
- [reject by dev-security-paranoid] **E1** "이 정보 본 N명" 카운터: 봇 반복 호출로 부풀리기 가능.
- [reject by dev-security-paranoid] **B2** 단일 JSONB: 외부 어댑터가 raw JSON 삽입 시 인덱스 폭발 / 필터 우회. mitigation = Pydantic 화이트리스트 강제 시 조건부 통과.
- [reject by dev-security-paranoid] **D4/E5** 카카오 공유: 카드 제목·요약을 쿼리파라미터에 직접 삽입 시 Open Redirect/XSS. mitigation = 서버사이드 카드 ID 만 받아 렌더링.
- [reject by designer-contrarian] **A3** 자기 보고 버튼: "측정"이 아닌 "보고 의식" 설계. 외부 링크 30초 비복귀 자동 판정으로 대체. (D2도 함께 무력화)
- [reject by designer-contrarian] **D4** Z패턴 공유: 1사이클 트래픽 없음 → 사이클 2 로. URL 복사만 살림.
- [reject by designer-contrarian] **E1** 사회적 증거 N명: 모수 부족할 때 표시하면 서비스 규모 폭로.
- [reject by designer-contrarian] **D5** 페르소나 칩: 온보딩 결과의 중복 UI. 카테고리 태그 1개로 충분.
- [reject by dev-pragmatist] **A1** 매칭 뱃지: hello 1건에는 매칭 로직 불필요.
- [reject by dev-pragmatist] **A2** 1일 1건 푸시: 푸시 인프라 acceptance 밖.
- [reject by dev-pragmatist] **B3** external_link_target 분리: 정규화 시점 너무 일러.
- [reject by dev-pragmatist] **E3** 사회적 증거 역환류: 1사이클에 데이터 자체 없음.

---

## 라운드 3 — 우선순위 (랭크)

두 PM 의 관점이 부분 충돌 — 의도적으로 둘 다 보존해 SPEC 단계에서 trade-off 명시.

### pm-strategic (구조/포지셔닝 우선)
1. ★★★ **C4** seeds/hello_curation.json — acceptance 단일 진실원본
2. ★★★ **B5** /health + /ready 분리 — acceptance 직접 충족 + 배포 게이트와 정렬
3. ★★★ **B4** worker/API entry 분리 — "능동 수집" 정체성 1사이클부터
4. ★★ **D1** 액션 정량 카드 포맷 — 제품 약속 가시화
5. ★★ **B1** Source 어댑터 — hello 픽스처 + 미래 RSS/API 동일 인터페이스
6. ★★ **A5** 정량 임팩트 숫자 (D1 의 데이터 계약 측면)
7. ★ **C3** STOP 평가 INSUFFICIENT_DATA 가드 — cycles ≤ 12 cap 안전핀
- 보류: A4·D3·E2·E4 (사이클 2), C1·C2 (C4 채택 시 1차 미발화), B2-mitigated, D4-link-copy

### pm-metrics-driven (계측/지표 이동 우선)
1. ★★★ **A5** 정량 임팩트 숫자 — "유용함 ≥ 60%" STOP 조건 직결, has_impact_number A/B
2. ★★★ **D1** 액션 정량 카드 + Primary CTA — "행동 전환 ≥ 5건" 직결, `cta_clicked` 이벤트
3. ★★★ **B2-mitigated** events JSONB + Pydantic — 데이터 파이프라인 신뢰도 측정 가능
4. ★★ **A4** (=E4 병합) 분기 온보딩 — 활성화 깔때기 step 1
5. ★★ **C1+C4** 외부 API 장애 → 정적 seed — 빈 피드 노출 횟수 측정 가능
6. ★★ **C2** 중복 판정 복합키 — `dedup_blocked` 카운터로 retention 영향 측정
7. ★ **D3** 익명 미리보기 — `preview_viewed` 이벤트 (anonymous_session_id 동반 조건부)
- 거부: B1, B4, B5 (지표 이동 없음 — 인프라 정렬 측면만)
- 거부: C3 (운영 로직, tick 스킬 내부 처리)
- 거부: D4-link-copy, E2 (사이클 2)

---

## 합의 (두 랭커 모두 ★★ 이상)

- **D1** 액션 정량 카드 + Primary CTA
- **A5** 카드 정량 임팩트 숫자 필드
- **C4** seeds/hello_curation.json (Strategic ★★★ / Metrics ★★ via C1+C4)

이 3개는 SPEC 진입 시 반드시 acceptance 항목. 나머지 충돌 항목은 SPEC 페이즈에서 1차 사이클 범위 결정 시 trade-off 토론 → spec.md 에 채택/유보 사유 기록.

---

## SPEC 페이즈 입력 요약

- 1차 사이클 acceptance (CLAUDE.md): docker-compose backend+web+db + /health + hello 큐레이션 1건.
- 추가 권고 항목 (IDEATION 합의): D1 카드 포맷, A5 임팩트 숫자 필드, C4 정적 seed.
- 충돌 항목 (SPEC 결정 필요): B4 worker 분리 / B5 /ready 분리 / B2 events JSONB 도입 시점 / A4 분기 온보딩 1차 포함 여부.
- 보안/검증 mitigation (SPEC 박아야): B2 Pydantic 화이트리스트, D4-link-copy URL 복사 한정 (카카오 공유는 사이클 2).
- 측정 인프라 동반 (FIRST BLOCKER 해소): feedback 테이블, cta_events 테이블, schema_validation_errors 카운터. SPEC 에 박지 않으면 동결 차단 대상 (metrics-driven 의견).
