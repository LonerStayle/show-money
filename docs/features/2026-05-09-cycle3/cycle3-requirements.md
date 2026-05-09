# 요구사항: cycle3

> **For agentic workers:** This document is the PRD (planning-level only). NEXT STEP: invoke `designing-direction` skill (or run `/design`) to produce `cycle3-tech-design.md` from this document. Do NOT add tech decisions or implementation details here — those belong in the next two artifacts.

> **Mode:** PRD (default).
> **Note:** 이 문서는 ralph-loop 자율 사이클의 cycle 3 spec (`.claude/state/cycles/3/spec.md`) 을 js-super PRD 형식으로 재정리한 것이다. 단일 피처가 아니라 한 사이클 단위 묶음이라는 점을 인지한 채 읽을 것 — 6개 서브시스템(보안 surface, DART 어댑터, 카피 모듈, 배포 진입로, 트래픽 보호 layer, upsert 성능) 이 한 사이클 약속으로 묶여있다.

---

## 1. 배경/목적

show-money 는 "사용자에게 돈이 되는 정보(투자/부업/지원금/절세)" 를 매일 큐레이션하는 정보 흡수 플랫폼이다. cycle 1 (docker-compose 풀스택 + /health + seed 카드 1건) 과 cycle 2 (anonymous_session_id + 라벨 3-버튼 + APScheduler cron + EventIn 4-type union + alembic partial index) 로 측정 인프라가 박혔다.

cycle 3 는 **그 측정 인프라 위에 4축을 얹어 5명 베타 트래픽 누적을 시작 가능하게 만드는 사이클**이다.

| 축 | 왜 지금인가 |
|----|-------------|
| DART OpenAPI 어댑터 | 외부 정보 소스 ≥ 3 STOP 조건 진척 + 콘텐츠 다양화 시작 (seed 1건 → DART 5 type 다중 카드) |
| Dockerfile multi-stage 보안 | 트래픽 도입 전 surface 정리 — non-root + tests/ 제외 + key env-only |
| ko.ts 카피 모듈 | 5명 베타 노출 카피 단일화 + 톤 일관성 (현재 컴포넌트별 산재) |
| Cloudflare Tunnel 배포 | 5명 베타 트래픽 진입로 — `make tunnel` 한 줄로 외부 URL 발급 |

cycle 4+ 는 LLM 요약 / 라벨 모수 누적 / 정부24/KOSIS 어댑터 / e2e 시뮬레이션 / STOP 도달 단계.

---

## 2. 사용자 스토리 / 시나리오

### S1 — 새 베타 사용자 (Cloudflare Tunnel URL 진입)

- **누가**: 친구가 보낸 링크를 처음 클릭한 5명 베타 사용자
- **무엇을**: `https://<random>.trycloudflare.com` 진입 → 카드 보고 라벨/CTA 클릭
- **왜**: "오늘 돈이 되는 정보가 뭐냐" 를 30초 안에 흡수하기 위해
- **흐름**:
  1. localStorage `anon_<32hex>` 발급 + `session_open` 1회 emit
  2. 헤더 "오늘, 돈이 되는 정보" 표시
  3. 카드 1+ 건 렌더 — seed 1건 + DART 5 type 중 오늘 발행된 카드들
  4. 카드별 카테고리 배지 + 임팩트 + 제목 + 라벨 3-버튼 + CTA
  5. 👍 클릭 → `feedback_label` emit (같은 세션 두 번째 동일 라벨 → 409 + "이미 평가했어요")
  6. CTA 클릭 → `curation_item_click` (cta_url payload) + 외부 링크 새 탭

### S2 — DART API 장애 시나리오

- **누가**: APScheduler 04:00 KST job
- **무엇을**: DART 응답 timeout / 429 / schema 변경 발생 시 워커 보호
- **왜**: streak 측정의 정확성 + 워커 죽음 방지
- **흐름**:
  1. timeout: `httpx.AsyncClient(timeout=10)` + `asyncio.wait_for(timeout=15)` 둘 중 하나가 fail → log.exception + `success=false` published 이벤트
  2. items_count==0 (정상 응답 but 5 type 미해당): `curation_fetch_empty` 별도 이벤트 + log warning
  3. 429: per-call try/except, success=false, catch-up 시 `success=true` 만 신뢰

### S3 — 운영자 빌드 검증

- **누가**: 운영자 (개발자 본인)
- **무엇을**: `docker compose build api worker` 후 surface 점검
- **왜**: 트래픽 도입 직전 보안 surface 축소 + 권한 제한 박혔는지 확인
- **흐름**:
  1. `docker run api ls /srv/tests` → No such file (tests/ 미포함)
  2. `docker run api id -u` → 1000 (non-root `appuser`)
  3. runtime image 사이즈 < builder 의 1/2 수준 (multi-stage 효과)

---

## 3. 기능 요구사항 (FR)

- **FR-1 (Dockerfile multi-stage)**: `Dockerfile.python` 을 builder/runtime 2-stage 로 분리한다. runtime 은 `python:3.12-slim` 베이스에 `appuser` (UID 1000) 로 동작하고, `app/`, `alembic/`, `seeds/` 만 포함하며 `tests/` 는 미포함이다. 별도 `Dockerfile.test` 는 runtime stage 위에 `tests/` 를 추가해 pytest 실행용으로 사용한다.

- **FR-2 (DART API 키 관리)**: `DART_API_KEY` 는 환경변수로만 주입한다. `.env` 는 `.gitignore` 에 명시되며, `.env.example` 에는 placeholder (`DART_API_KEY=`) 만 들어간다. 키 미설정 시 DartAdapter 는 silent skip 하고 log.warning 만 남긴다.

- **FR-3 (DART 5-type 화이트리스트)**: `app/sources/dart_adapter.py` 의 `DartAdapter(SourceAdapter)` 는 fetch 결과에서 `자사주_매입`, `배당`, `무상증자`, `합병`, `신사업` 5 type 만 NormalizedItem 으로 변환한다. 그 외 type 은 skip.

- **FR-4 (DART 호출 timeout 이중 가드)**: DART API 호출은 `httpx.AsyncClient(timeout=10.0)` + `asyncio.wait_for(timeout=15)` 의 이중 timeout 가드를 둔다. 둘 중 하나라도 발화되면 ERROR 로깅 후 빈 list 반환.

- **FR-5 (scheduler success 페이로드)**: `CurationItemPublishedPayload` 에 `success: bool = True` 필드를 추가한다. catch-up `_published_today_kst` 는 `success=true` 인 행만 카운트한다 (실패 누적이 streak 을 잘못 채우지 않도록).

- **FR-6 (curation_fetch_empty 이벤트)**: `scheduler.run_daily_jobs` 가 per-adapter try/except 로 감싸지고, items_count==0 시 `curation_fetch_empty` event_type 을 별도로 1회 emit 한다. payload 는 `source_id` 1 필드. `EventIn` Union 5-type 으로 확장.

- **FR-7 (ko.ts 카피 모듈)**: `web/src/copy/ko.ts` 를 신규 생성하고 9 키 (`HEADER_TITLE`, `HEADER_SUBTITLE`, `EMPTY_STATE_BODY`, `ERROR_BODY`, `ERROR_RETRY`, `CTA_FALLBACK`, `LABEL_USEFUL`, `LABEL_USELESS`, `LABEL_KNOWN`, `IMPACT_PLACEHOLDER`) + `CATEGORY` dict 를 export 한다. 모든 React 컴포넌트는 키 참조만 하고 문자열 리터럴 직접 사용을 금한다.

- **FR-8 (카피 갱신)**: 헤더 = "오늘, 돈이 되는 정보", 빈상태 = "아직 오늘의 인사이트가 없어요 — 워커가 수집 중이에요.", 에러 = "연결에 문제가 생겼어요. 잠시 후 다시 시도해주세요." (HTTP 코드 노출 X), seed CTA = "지금 신청하기 →".

- **FR-9 (copy-guide.md)**: `docs/copy-guide.md` 1 page 를 작성한다. 어휘(능동/친근/데이터 중심) + 톤(격려/비난 없음) + 형식(D-day/숫자 표기) + 이모지 1-rule (라벨 영역 3곳만).

- **FR-10 (Cloudflare Tunnel 배포)**: `Makefile` 에 `tunnel` 타깃 (`cloudflared tunnel --url http://localhost:5173`) 을 추가한다. `README.md` 에 배포 가이드 섹션 (make up → make tunnel → ALLOWED_ORIGINS 갱신 → 5명 베타 초대).

- **FR-11 (CORS + rate-limit)**: FastAPI 에 `CORSMiddleware` 화이트리스트 origin (env `ALLOWED_ORIGINS` 콤마 구분) + `slowapi.Limiter` 로 `POST /api/events` 60req/min/IP rate-limit.

- **FR-12 (upsert bulk SELECT)**: `app/curation/upsert.py upsert_items` 가 source_id 별 1회의 `SELECT canonical_hash WHERE source_id=:s AND canonical_hash IN (:hashes)` 로 기존 set 조회 후 차집합만 bulk add 한다. 단일 commit. (현재 N+1 차단)

---

## 4. 비기능 요구사항 (NFR)

| 영역 | 기준 |
|------|------|
| **성능** | DART fetch + upsert 100건 < 5s (로컬 docker). INSERT p95 < 50ms 유지 (cycle 1 부터). |
| **보안** | (a) `.env` gitignore + non-root container + DART 키 env-only — 코드/로그/이미지 어디에도 키 노출 X. (b) CORS 화이트리스트 + events POST 60req/min rate-limit. |
| **접근성** | ko.ts 카피로 화면 일관성. cycle 2 의 `aria-pressed` / `role="group"` 라벨 그룹 마크업 유지. |
| **관측** | request_id middleware (cycle 1) 유지. DART 호출별 log line. `curation_fetch_empty` 별도 이벤트로 빈 응답 가시화. |
| **회귀** | cycle 1 acceptance 13개 + cycle 2 acceptance 11개 = 24 테스트가 모두 코드 호환 (manual 실행). |

---

## 5. 범위 밖 (Out of Scope)

대화 중 / spec 동결 시 명시적으로 cycle 4+ 로 미룬 항목들:

- **LLM 요약 / A/B 플래그** — cycle 4 (LLM 도입 후 GPM 측정과 함께)
- **3-레이어 분리 (DartClient/Filter/Normalizer)** — 현재 1번 사용, 3번 룰 미충족. cycle 4 RSS 합류 시 재검토
- **MAX_ITEMS_PER_RUN 비용 가드** — LLM 부재 시 비용 폭주 X
- **신규 방문자 온보딩 CTA / 익명 미리보기 분기** — 5명 환경 noise. cycle 5+ anonymous 데이터 충분 후
- **정부24 / KOSIS / OAuth 어댑터** — cycle 5+
- **`impact_unit` / `canonical_hash` NOT NULL 제약** — cycle 4 alembic
- **`published_streak` SQL view + 헤더 노출** — stretch. cycle 3 종료 시점 streak < 3 이라 표시 미발화. cycle 4 합류 시 의미 (FR 에서도 제외)
- **alembic 0002 downgrade 실행 검증 / worker 단독 실행 분리 / env.py 우선순위** — cycle 4 인프라 정리
- **Toast 큐 (multi-card race) / 320px↓ footer flex-wrap / httpx 벤치마크 / 네트워크 격리 자동 테스트** — stretch, 본 사이클에서 발화 안 하면 cycle 4+ 이월
- **e2e 헤드리스 시나리오 (카드→라벨→CTA→events)** — cycle 4+ STOP 조건 도달 직전

---

## 6. 수용 기준 (Acceptance Criteria)

> spec.md 의 AC-3.1 ~ AC-3.13 과 1:1 대응. 모두 Yes/No 로 답할 수 있게 측정 가능.

- **AC-3.1** `Dockerfile.python` 이 builder/runtime multi-stage 로 분리되어 있고, runtime image 에 `tests/` 가 미포함이며 `id -u` = 1000 (`appuser`) 이다.
- **AC-3.2** `DART_API_KEY` 미설정 시 DartAdapter 가 silent skip 하고 log.warning 만 남긴다. `.gitignore` 에 `.env` 명시. `.env.example` 에 placeholder 만.
- **AC-3.3** `app/sources/dart_adapter.py` 의 `DartAdapter(SourceAdapter)` 가 fetch() 에서 5 type 화이트리스트(자사주_매입/배당/무상증자/합병/신사업) 만 NormalizedItem 으로 변환한다.
- **AC-3.4** DART API 호출이 `httpx.AsyncClient(timeout=10.0)` + `asyncio.wait_for(timeout=15)` 이중 가드를 통과한다. timeout 발생 시 ERROR 로깅 + 빈 list 반환.
- **AC-3.5** `scheduler.run_daily_jobs` 가 per-adapter try/except 로 감싸지고, items_count==0 시 `curation_fetch_empty` event_type 1회 emit (payload: source_id).
- **AC-3.6** `CurationItemPublishedPayload.success: bool` 필드가 존재하고, catch-up `_published_today_kst` 가 `success=true` 인 행만 카운트한다.
- **AC-3.7** `web/src/copy/ko.ts` 가 9 키를 export 하고, 모든 컴포넌트가 키 참조만 한다 (문자열 리터럴 직접 사용 0건).
- **AC-3.8** 헤더 "오늘, 돈이 되는 정보" / 빈상태 "아직 오늘의 인사이트가 없어요 — 워커가 수집 중이에요." / 에러 "연결에 문제가 생겼어요. 잠시 후 다시 시도해주세요." / seed CTA "지금 신청하기 →" 로 모두 갱신되어 있다.
- **AC-3.9** `docs/copy-guide.md` 가 1 page 분량으로 어휘/톤/형식/이모지 1-rule 을 포함한다.
- **AC-3.10** `Makefile` 에 `tunnel` 타깃이 있고, `README.md` 에 배포 가이드 섹션이 있다.
- **AC-3.11** FastAPI 에 `CORSMiddleware` 가 env `ALLOWED_ORIGINS` 콤마 구분으로 적용되고, `POST /api/events` 가 60req/min/IP 로 rate-limit 되며 초과 시 429 응답한다.
- **AC-3.12** `app/curation/upsert.py upsert_items` 가 source_id 별 1회 `SELECT ... IN (...)` 후 차집합 bulk add 로 동작하고, 100건 처리 시간 < 5s (로컬 docker).
- **AC-3.13** `tests/test_acceptance.py` (cycle 1) + `tests/test_cycle2_acceptance.py` (cycle 2) 가 코드 호환으로 회귀 통과한다.

---

## 변경이력
<!-- change-history skill auto-appends entries here, oldest first -->

### [2026-05-09 18:50] [요구사항-수정]
- **id**: CH-20260509-001
- **이유**: 신규 피처 brainstorming 결과 — ralph-loop cycle 3 spec 을 js-super PRD 형식으로 재정리
- **무엇이**: cycle3-requirements.md 전체 (배경/목적, S1~S3 사용자 스토리, FR-1~FR-12, NFR 5영역, 범위 밖 9항목, AC-3.1~AC-3.13)
- **영향범위**: 없음 (최초 생성)
