# Cycle 3 — Ideas (IDEATION)

생성일: 2026-05-09T07:59:00Z
입력: research.md (cycle 3)
참여 페르소나 (R1):
- pm-metrics-driven (실제 dispatch)
- dev-architect (실제 dispatch)
- marketer-brand (실제 dispatch)
- qa-edge-case (실제 dispatch)
- designer-ux-first + dev-pragmatist (메인 self-synth — UI/실용주의 보강)

---

## 라운드 1 — 발산

### PM (pm-metrics-driven, dispatch)
- **M1** (F2.1) Cloudflare Tunnel + 5명 베타 초대 링크 — DAU ≥ 1 × 7일 측정 시작. KPI: `session_open` 첫 발생일 + 7일 streak.
- **M2** (F2.1) 신규 방문자에게 "공시 카드 1건 클릭해보기 →" 온보딩 빈상태 CTA — `cta_click` 5건 누적 STOP 조건 가속. negative metric: bounce 증가 시 session_length 모니터링.
- **M3** (F1.2) DART 5종 화이트리스트 (자사주 매입/배당/무상증자/합병/신사업) 카드 한정 — 그 외 skip. KPI: `useful_label_rate` ≥ 60%. negative metric: `published_count` 0인 날 모니터링.
- **M4** (F1.3) LLM vs 규칙 기반 A/B 플래그 (`source=rule|llm`) — cycle 4 LLM 합류 시 비교 가능. cycle 3 한정 = rule 만.
- **M5** (F2.1) `published_streak` 카운터 헤더 노출 — 사용자 신뢰 시그널 + 운영자 STOP 추적.

### Dev (dev-architect, dispatch)
- **A1** (F-A1) DartAdapter 단일 클래스 + 메서드 분할 (3 레이어 분리는 cycle 4 RSS 합류 시) — 3번 룰 미충족.
- **A2** (F-A2) Dockerfile multi-stage `builder` (uv install + .[dev] 컴파일) → `runtime` (slim + app/alembic/seeds + non-root `appuser` UID 1000). alembic prod deps 재분류 필요.
- **A3** (F-A3) `DART_API_KEY` env-only + `.env.example` placeholder + `.gitignore` 확정 + pre-commit/deploy.sh 가드 (`git ls-files | grep '^\.env$'`).
- **A4** (F-A4) CORS 화이트리스트 + `slowapi` rate-limit (events POST 60req/min) + Cloudflare Tunnel `X-Forwarded-For` 신뢰. `*.trycloudflare.com` 와일드카드 비권장 → 고정 도메인 발급.
- **A5** (F-A5) LLM 요약 cycle 3 보류 — `DartNormalizer.title_template[disclosure_type]` dict 규칙 기반 시작. 카피 톤은 F-B 가이드로 보완.

### Marketer (marketer-brand, dispatch)
- **B1** (F3.1) 헤더 인격 고정 — `"오늘, 돈이 되는 정보"` h1, 서비스명은 `<title>` + favicon.
- **B2** (F3.1) CTA 카피 능동화 + seed 즉시 반영 — `"D-30, 지금 신청하기 →"`. seed 에 `D-숫자` 또는 별도 badge 필드 분리, `ko.ts` 상수 관리.
- **B3** (F3.3) 이모지 1-rule — 라벨 영역 3곳만 (👍 👎 ✓), 나머지 텍스트 전용. 톤 = 절제된 데이터 큐레이터.
- **B4** (F3.1) 에러 vs 빈상태 카피 심각도 분리 — 빈상태 "워커 수집 중" / 에러 "연결 문제".
- **B5** (F3.2) `ko.ts` 키 9개 정의 — `HEADER_TITLE / EMPTY_STATE_BODY / ERROR_BODY / ERROR_RETRY / CTA_FALLBACK / LABEL_USEFUL / LABEL_USELESS / LABEL_KNOWN / IMPACT_PLACEHOLDER`. 컴포넌트는 키만 참조.

### QA (qa-edge-case, dispatch)
- **Q1** DART API timeout 무방어 — `httpx.AsyncClient(timeout=10.0)` + `asyncio.wait_for(..., timeout=15)` 이중 가드. (`scheduler.py:41`)
- **Q2** DART schema 변경 silent drop — `items_count == 0` 시 `curation_fetch_empty` 경보 이벤트 별도 기록. (`scheduler.py:43-46`)
- **Q3** Rate limit + 컨테이너 재시작 시 catch-up 누락 — `curation_item_published` 페이로드에 `success: bool` 추가, catch-up 시 마지막 success=true 만 신뢰.
- **Q4** LLM 비용 폭주 — `items[:MAX_ITEMS_PER_RUN]` 상한 (env 튜닝). cycle 4 LLM 도입 시 적용.
- **Q5** upsert N+1 SELECT — `SELECT canonical_hash IN (...)` 일괄 조회 + bulk insert. DART 100+ 건 시 분 단위 지연 차단. (`upsert.py:49-56`)

### Designer (designer-ux-first, 메인 합성)
- **D1** 헤더 인격 (B1) 와 일관 — 카드 헤더의 카테고리 배지도 ko.ts 키 참조 (예: `CATEGORY.GOVERNMENT_GRANT = "정부 지원금"`)
- **D2** D-Day 표시 (B2) 의 시각 위치 — title 옆 작은 빨간 배지 (긴급성) 또는 CTA 라벨 인라인 둘 중 택 1. CTA 인라인 권고 (스캔 속도).
- **D3** `published_streak` 카운터 (M5) UI — h1 옆 작은 회색 텍스트 "N일 연속" / 단 streak < 3 일 때 미표시 (수치 약하면 신뢰 ↓).

### Dev (dev-pragmatist, 메인 합성)
- **P1** DART 어댑터 fetch 만 cycle 3 — template dict 인라인 OK, 분리는 cycle 4 RSS 합류 시 (A2 와 동일 결론).
- **P2** Cloudflare Tunnel 명령은 `Makefile` `tunnel` 타깃 + README 1줄 — 인프라 자동화는 cycle 4.
- **P3** 톤 가이드 1 page = `docs/copy-guide.md` markdown — 코드 영향 없음, 컴포넌트 변경 시 자연스레 적용.

---

## 라운드 2 — 거부

- [reject by dev-pragmatist] **A1 + A2 (3 레이어 분리 + multi-stage 동시) + LLM cycle 3 도입** — 변경량 폭증. ★★★ 후보들끼리 충돌. 결정: A1=단일 클래스 / A2=multi-stage 진행 / LLM 보류.
- [reject by qa-edge-case] **A4 의 `*.trycloudflare.com` 와일드카드 CORS** — 보안상 비권장. 고정 도메인 발급 후 진행. 또는 cycle 3 한정 단일 origin 만 화이트리스트.
- [reject by dev-pragmatist] **M2 신규 방문자 온보딩 CTA** — 빈상태에서 CTA 클릭 강요는 cycle 3 트래픽 5명 환경에서 noise 만들 가능성. 카드 1건 표시 시 자연스러운 클릭 유도가 더 자연. 보류.
- [reject by marketer-brand] **M5 + D3 published_streak 헤더 노출** (streak < 3 미표시 가드 후 OK) — 가드 후 채택.
- [reject by qa-edge-case] **Q4 MAX_ITEMS_PER_RUN** — cycle 3 는 LLM 미도입 = 비용 폭주 X. 단 DART 응답 100+ 건 시 N+1 (Q5) 와 함께 발화 → Q5 로 통합 처리.

---

## 라운드 3 — 우선순위

pm-strategic 합성:

1. ★★★ **A2 + A3 (Dockerfile multi-stage + DART_API_KEY env 보안)** — 사용자 트래픽 도입 직전 보안 surface 정리 필수
2. ★★★ **M3 + A1 + A5 + Q1 + Q2 + Q3 (DART 어댑터 5 type 화이트리스트 + 안전성 가드)** — cycle 3 핵심 측정값 누적
3. ★★★ **B1 + B2 + B3 + B4 + B5 + D1 (카피 톤 가이드 + `web/src/copy/ko.ts` 9 키 + 헤더/CTA/빈상태/에러/seed 갱신)** — 사용자 노출 카피 단일화
4. ★★ **M1 + P2 (Cloudflare Tunnel + Makefile + README)** — 5명 베타 초대 링크
5. ★★ **A4 (CORS 화이트리스트 + slowapi rate-limit)** — 트래픽 도입 보안 layer
6. ★★ **Q5 (upsert bulk SELECT)** — DART 100+ 건 N+1 차단
7. ★ **M5 + D3 (published_streak 헤더, streak ≥ 3 가드)** — 사용자 신뢰 + 운영 추적

stretch:
- T2 성능 측정 httpx 벤치마크 스크립트
- F14 좁은 화면 footer flex-wrap
- H5 Toast 큐
- T3 네트워크 격리 자동 테스트
- T4-2 0002 downgrade 실행 검증

거부 / 보류 (cycle 4+):
- M2 신규 방문자 온보딩 CTA
- M4 LLM A/B 플래그 (cycle 4 LLM 도입 시 부착)
- A1 의 3 레이어 분리 (cycle 4)
- A5 LLM 요약 (cycle 4)
- Q4 MAX_ITEMS (cycle 4 LLM 도입 시)

---

## 합의 (★★★ 3개)

- **A2+A3**: 보안 surface (Dockerfile + env)
- **M3+A1+A5+Q1+Q2+Q3**: DART 어댑터 + 안전성
- **B1-B5+D1**: 카피 톤 가이드 + ko.ts 모듈

이 3개가 cycle 3 SPEC acceptance 핵심.
★★ 3개 (M1+P2 / A4 / Q5) 는 SPEC 에서 trade-off.
★ 1개 (M5+D3) 는 stretch 후보.

---

## SPEC 입력 요약

- 1차 cycle 3 acceptance:
  - DART 5 type 화이트리스트 카드 1건+ published (Q1-Q3 안전성 포함)
  - Dockerfile multi-stage + non-root + tests/ 제외
  - `web/src/copy/ko.ts` 9 키 + 컴포넌트 키 참조 + 카피 갱신 (헤더/CTA/빈상태/에러/seed)
- 권고: M1 Cloudflare Tunnel make + README, A4 CORS+rate-limit, Q5 upsert bulk
- 보안: A3 .env 가드 + A4 화이트리스트 origin
- 측정: published_streak SQL view (M5 노출은 stretch)
