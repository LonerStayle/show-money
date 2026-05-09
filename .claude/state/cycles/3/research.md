# Cycle 3 — Research

생성일: 2026-05-09T07:57:00Z
참여 페르소나: marketer-growth + pm-strategic + dev-pragmatist + dev-security-paranoid (메인 self-synth)
직전 사이클: cycle 2 (done.md TRACKING + RESEARCH 입력 권고 인용)

---

## 0. 조사 차원

cycle 2 의 측정 인프라 위에서 다음 4축:

1. **DART OpenAPI 어댑터** 실제 fetch / 파싱 / 카드 변환
2. **사용자 트래픽 유입** 채널 + 배포 환경 (현재 docker-compose 단일 호스트)
3. **카피 톤 가이드 + 헤더/CTA 강화** (cycle 1+2 council 누적 권고)
4. **인프라 정리** — H5-H9 (cycle 2) + F14-F17 (cycle 1) + T2-T4 (cycle 1+2)

---

## 1. DART OpenAPI 어댑터

### F1.1 — DART 인증키 발급 무료 + 일 10,000회 호출 (재확인)
- 출처: https://opendart.fss.or.kr/intro/main.do (TODO 검증 — 실 API 페이지에서 호출 한도 정확 확인)
- 함의: 일 1회 fetch + 카테고리당 10건 = 60건/일 호출 → 한도 1.6% 사용. 충분.

### F1.2 — DART 공시는 "정보" 가 아니라 "이벤트" — 카드 변환 매핑이 핵심
- 공시 종류 1500+ 종 (주요사항보고 / 정기공시 / 주식변동 / 임원변동 등)
- 일반 사용자에게 "돈 되는 정보" 로 의미 있는 건: 자사주 매입, 배당, 무상증자, 합병, 신사업 진출 정도
- 함의: cycle 3 어댑터는 상위 5~10 공시 type 만 화이트리스트, 나머지는 skip.

### F1.3 — 사용자 화이트리스트 매핑 — 공시 raw → "행동 가이드" 변환 비용
- 공시 raw text: "당사는 2026.05.05일 자기주식 1,000주 (1억 원) 취득 결정"
- 사용자 카드 변환: title="삼성전자 자사주 1억 원 매입 결정" body="자사주 매입 = 주가 부양 신호" cta_label="공시 원문 보기" impact_amount=null
- 함의: LLM 요약이 cycle 3 본격 등장. OpenAI/Anthropic API 비용 평가 필요. cycle 1 research F4.3 "LLM 요약 commodity 화 전 GPM 구간" 인용.

### F1.4 — `cta_url` 화이트리스트 prefix 가 cycle 1 의 `https://` 만 — DART URL 도통과 OK
- DART 공시 URL: `https://dart.fss.or.kr/dsaf001/main.do?rcpNo=...`
- 함의: 추가 화이트리스트 변경 불필요. F13 (events POST whitelist) 만 동시 fix.

---

## 2. 사용자 트래픽 유입

### F2.1 — cycle 1+2 누적 사용자 0명 — 가치 cap 측정값 누적 시작 못 함
- 현재 docker-compose 로컬 단일 호스트만 — 외부 접근 불가.
- 함의: 클라우드 배포 또는 cloudflared tunnel / ngrok 등 임시 노출이 cycle 3 진입에 필수.

### F2.2 — Geoffrey Huntley Ralph Wiggum 스타일: "5명 베타" 가 cycle 3 까지 초기 트래픽 가설
- 개발자 본인 + 친구 4 = 5명 (개발자 페르소나 + 자영업자 페르소나 분포)
- 7일 연속 DAU ≥ 1 = 5명 중 매일 1명 이상 방문 — 발화 가능성 50~70%
- 함의: 배포 + 5명 초대 링크 + cycle 3 종료 시점부터 가치 cap 측정 진짜 시작.

### F2.3 — 배포 옵션:
- A. Cloudflare Tunnel (무료, 즉시) — 도메인 임시
- B. Vercel (frontend) + Railway/Render (backend+db) — 무료 tier 가능
- C. AWS / GCP — 유료, 안정성 ↑
- 함의: cycle 3 는 A 또는 B. C 는 cycle 5+ 매출 추정 후.

---

## 3. 카피 톤 가이드 + 헤더/CTA 강화

### F3.1 — 누적 council 권고 (cycle 1 + cycle 2 marketer-brand)
- 헤더 "show-money — 오늘의 카드" → "오늘의 인사이트" 또는 "오늘, 돈이 되는 정보"
- placeholder "정량 임팩트 추정 불가" → "금액 효과는 개인 상황에 따라 달라요" (cycle 2 적용)
- CTA "신청 페이지로 이동" → "지금 신청하기 →" 또는 "D-30, 바로 신청하기"
- 빈상태 → "오늘의 인사이트를 가져오고 있어요 — 곧 보여드릴게요" (cycle 2 적용)

### F3.2 — `app/copy/ko.py` (또는 `web/src/copy/ko.ts`) 키 dict 모듈
- 모든 사용자 노출 카피를 한 모듈에 모음. 컴포넌트는 키만 참조.
- i18n 진입 시점 (cycle 5+) 자연스레 확장.
- 함의: cycle 2 S11 stretch — cycle 3 정식 채택.

### F3.3 — 톤 가이드 1 page 산출물
- 어휘 (능동 / 친근 / 데이터 중심)
- 감정 톤 (격려 / 비난 없음 / 사용자 권한 인정)
- 형식 (이모지 사용 시점 / 줄임말 / 숫자 표기)

---

## 4. 인프라 정리 누적 부채

cycle 1+2 누적 14건 — cycle 3 채택 우선순위:

### F4.1 — 사용자 트래픽 도입 직전 필수 (보안/안정성)
- F15 Dockerfile multi-stage 분리 (프로덕션 surface, tests COPY 제거)
- F16 worker 단독 실행 의존성 (CI 시나리오)
- T2 성능 자동 측정 (Locust 또는 simple httpx 벤치마크) — 5명 동시 접속 부하

### F4.2 — 배포 후 first-bug 가드
- T3 네트워크 격리 자동 테스트 — 외부 API 장애 시 워커 정상 작동
- T4-2 0002 alembic downgrade 실행 검증

### F4.3 — UX 미세 (cycle 3 트래픽 5 명 환경에서도 발화 가능)
- F14 좁은 화면 footer flex-wrap (모바일 진입 시)
- H5 Toast 큐 (multi-card race) — DART 어댑터 부착 시 카드 늘어나면 발화

### F4.4 — 차후 (cycle 4+)
- H6 logging 중복 명시
- H7 scheduler DI
- H8 DAU SQL view (dashboard 합류 시)
- H9 cycle 1 user_id 옵셔널 baseline
- F17 alembic env.py 우선순위
- council stretch: impact_unit / worker alembic head / canonical_hash NOT NULL

---

## 5. 다음 STOP 도달 경로 평가

### F5.1 — cycle 3 종료 시점 = 측정 시작점
- DAU 7일 연속 시작
- 라벨 모수 누적 시작 (모수 < 20 → INSUFFICIENT_DATA)
- cta_click 누적 시작
- published streak 시작

### F5.2 — cycle 5 종료 = 7일 누적 가능 시점 (현실적 STOP 도달 가능성)
- 5명 베타 × 7일 × DAU 1 = 35 visits → DAU 충족 가능
- 라벨 클릭률 5% × 35 = 1.75 → 모수 부족 — cycle 6+ 까지 누적 필요
- 행동 전환 5건 = cta_click 5번. 베타 5명 × 7일 = 1주에 가능.

### F5.3 — STOP 충족 가장 어려운 조건 = 유용함 ≥ 60% 모수 ≥ 20
- 라벨 모수 누적 = 트래픽 + 시간 + 콘텐츠 다양성
- DART 어댑터 부착 + 7~14일 운영 시 모수 30~50 가능 (가설)
- cycle 6~8 즈음 STOP 도달 가능성

### F5.4 — 비용 cap (cycles ≤ 12) 여유
- cycle 3 종료 시 cost = 3/12 = 25%
- 9 사이클 여유 — 가치 cap 4 모두 자연 도달 가능

---

## 6. cycle 3 RESEARCH 결론

**핵심 가설**: cycle 3 = "DART 어댑터 + 사용자 트래픽 유입 + 카피 톤 가이드" 3축 + "Dockerfile multi-stage + worker CI 시나리오" 인프라. 본격 사용자 트래픽 누적 = cycle 4+.

**SPEC 입력 권고 (cycle 3 적정 범위)**:
1. **DART OpenAPI 어댑터** — 5~10 공시 type 화이트리스트 + raw → 카드 변환 (LLM 또는 규칙 기반)
2. **카피 톤 가이드** + `web/src/copy/ko.ts` 모듈 + 헤더/CTA/빈상태 갱신
3. **Dockerfile multi-stage 분리** — 프로덕션 이미지에서 tests/ 제외
4. **worker 단독 실행 의존 분리** — `docker compose run --no-deps worker` 동작
5. **배포 가이드** — Cloudflare Tunnel 또는 무료 tier 호스팅 가이드 README

stretch:
- T2 성능 측정 (httpx 벤치마크 스크립트)
- F14 좁은 화면 footer flex-wrap
- H5 Toast 큐
- T3 네트워크 격리 자동 테스트
- T4-2 0002 downgrade 실행

**보류 (cycle 4+)**:
- H6/H7/H8/H9 (cycle 4 인프라 정리)
- impact_unit/canonical_hash NOT NULL (cycle 4)
- A4 분기 온보딩 (cycle 5, 데이터 충분 시)
- D3 익명 미리보기 (A4 와 묶임)
- 정부24 보조금 / KOSIS (cycle 4+)
- OAuth (cycle 5+)

---

## 7. TODO 검증 (cycle 3 IDEATION/SPEC 진행 중)

- F1.1 OpenDART 호출 한도 정확 수치 (구현 직전 1회)
- F2.3 Cloudflare Tunnel vs Vercel/Railway 의 실제 무료 tier 한도
- F3.1 어피티/뉴닉 머니 콘텐츠 톤 분석 (cycle 1 F5.2 보류)
- LLM 요약 비용 (gpt-4o-mini / claude-haiku 토큰당) — DART raw 1건 변환 추정
