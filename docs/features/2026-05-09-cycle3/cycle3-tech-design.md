# 개발방향: cycle3

> **For agentic workers:** This document is the technical spec (architecture, components, data, interfaces, decisions, risks, test strategy). It is anchored to `cycle3-requirements.md` (the PRD) and consumed by `cycle3-implementation-plan.md` (step-by-step plan). NEXT STEP: invoke `writing-plans` skill (or run `/write-plan`) to produce `cycle3-implementation-plan.md` from this design. Do NOT include step-by-step implementation tasks here — those belong in the plan.

> **Note:** 입력은 ralph-loop 자율 사이클의 cycle 3 frozen spec(`.claude/state/cycles/3/spec.md`) 을 PRD 형식으로 재정리한 `cycle3-requirements.md`. cycle 1+2 의 측정 인프라 위에 6 서브시스템(보안 surface / DART 어댑터 / 카피 모듈 / 배포 진입로 / 트래픽 보호 / upsert 성능) 을 얹는 것이 본 사이클의 기술 약속이다.

---

## 1. 아키텍처 개요

### 1.1 다이어그램 (cycle 3 추가 후)

```
┌────────────────────────────────────────────────────────────────────────┐
│ Cloudflare Tunnel  ──►  http://localhost:5173 (Vite dev / nginx)       │
│                                  │                                       │
│                                  ▼                                       │
│                    ┌──────────────────────────┐                          │
│                    │ Web (React + ko.ts copy) │                          │
│                    └─────────────┬────────────┘                          │
│                                  │ fetch                                  │
│                                  ▼                                       │
│  CORSMiddleware (ALLOWED_ORIGINS) + slowapi Limiter (60/min on events)  │
│                                  │                                       │
│                    ┌──────────────────────────┐                          │
│                    │  FastAPI (app/main.py)   │                          │
│                    │  /api/feed /api/events   │                          │
│                    └────┬──────────────┬──────┘                          │
│                         │              │                                 │
│                         ▼              ▼                                 │
│              ┌──────────────┐  ┌──────────────┐                          │
│              │ curation/    │  │ events_writer│                          │
│              │  upsert.py   │  │  + middleware│                          │
│              │ (bulk SELECT)│  └──────────────┘                          │
│              └──────┬───────┘                                            │
│                     │                                                    │
│                     ▼                                                    │
│              ┌──────────────┐                                            │
│              │  Postgres    │  events / curation_items / labels         │
│              └──────────────┘                                            │
│                     ▲                                                    │
│                     │                                                    │
│              ┌──────────────┐                                            │
│              │ APScheduler  │  04:00 KST daily                          │
│              │ scheduler.py │                                            │
│              └──────┬───────┘                                            │
│                     │  per-adapter try/except                            │
│                     ├──► seed_adapter (cycle 1)                          │
│                     └──► dart_adapter  (cycle 3, key 있을 때만)         │
│                            │                                             │
│                            ▼ httpx + asyncio.wait_for 이중 timeout      │
│                       DART OpenAPI                                       │
│                                                                          │
│  Container surface — multi-stage Dockerfile.python:                     │
│   builder (uv install) → runtime (slim + appuser UID 1000 + tests/ X)   │
└────────────────────────────────────────────────────────────────────────┘
```

### 1.2 사이클의 본질

cycle 3 = **기존 측정 인프라 보존하면서 4축(외부 소스 다양화 + 보안 surface + 카피 일관성 + 트래픽 진입로) 동시 강화**. 모든 변경이 cycle 1+2 acceptance(24 테스트) 회귀 차단을 전제로 한다.

---

## 2. 영향 받는 컴포넌트 / 파일

| FR | 영향 컴포넌트 / 파일 | 변경 종류 |
|----|----------------------|-----------|
| FR-1 (Dockerfile multi-stage) | `Dockerfile.python` (rewrite), `Dockerfile.test` (신규), `Makefile` (test/up 타깃 보강) | 보안/빌드 surface |
| FR-2 (DART 키 관리) | `.gitignore`, `.env.example`, `app/config.py` (`dart_api_key: str \| None = None`) | env 도입 |
| FR-3 (DART 5-type 화이트리스트) | `app/sources/dart_adapter.py` (신규: `DartAdapter(SourceAdapter)`), `app/sources/__init__.py` | 신규 어댑터 |
| FR-4 (DART timeout 이중 가드) | `app/sources/dart_adapter.py` (`fetch()` 내부 httpx + `asyncio.wait_for`) | 어댑터 내부 |
| FR-5 (success: bool 필드) | `app/schemas.py` (`CurationItemPublishedPayload.success`), `app/scheduler.py` (`_published_today_kst` 가드) | 스키마 + 쿼리 |
| FR-6 (curation_fetch_empty 이벤트) | `app/schemas.py` (`CurationFetchEmptyPayload`, `CurationFetchEmptyIn`, `EventIn` Union 확장 5-type), `app/scheduler.py` (`run_daily_jobs` per-adapter try/except + emit) | 이벤트 type 추가 |
| FR-7 (ko.ts 카피 모듈) | `web/src/copy/ko.ts` (신규), `web/src/types.ts` (`CATEGORY_LABEL` 제거 또는 이동) | 카피 단일화 |
| FR-8 (카피 텍스트 갱신) | `web/src/App.tsx`, `web/src/components/CurationCard.tsx`, `seeds/hello_curation.json` | 텍스트 교체 |
| FR-9 (copy-guide.md) | `docs/copy-guide.md` (신규) | 문서 |
| FR-10 (Cloudflare Tunnel) | `Makefile` (`tunnel` 타깃), `README.md` (배포 가이드 섹션) | 운영 |
| FR-11 (CORS + rate-limit) | `app/main.py` (`CORSMiddleware`, `slowapi.Limiter`), `pyproject.toml` (`slowapi>=0.1.9`), `app/middleware.py` 또는 `app/main.py` 직접 | 트래픽 보호 |
| FR-12 (upsert bulk SELECT) | `app/curation/upsert.py` (`upsert_items` 본문) | 성능 |

---

## 3. 데이터 모델 / 스키마 변경

### 3.1 DB 마이그레이션

**없음.** cycle 3 는 cycle 2 의 `0002_label_dedup_index` 위에서 코드 호환만 변경한다. Postgres 스키마는 그대로.

### 3.2 Pydantic 스키마 변경 (`app/schemas.py`)

```python
# 기존 (cycle 2)
class CurationItemPublishedPayload(BaseModel):
    source_id: str
    items_count: int

# cycle 3
class CurationItemPublishedPayload(BaseModel):
    source_id: str
    items_count: int
    success: bool = True            # ◄ 신규 (default True 로 cycle 2 호환)

# 신규
class CurationFetchEmptyPayload(BaseModel):
    source_id: str

class CurationFetchEmptyIn(BaseModel):
    event_type: Literal["curation_fetch_empty"]
    payload: CurationFetchEmptyPayload
    occurred_at: datetime | None = None
    user_id: str | None = None

# EventIn Union 확장 (4-type → 5-type)
EventIn = Annotated[
    SessionOpenIn | FeedbackLabelIn | CurationItemClickIn |
    CurationItemPublishedIn | CurationFetchEmptyIn,        # ◄ 신규
    Field(discriminator="event_type"),
]
```

### 3.3 SQLAlchemy 쿼리 변경 (`app/scheduler.py`)

`_published_today_kst` 의 catch-up SELECT 에 `success=true` 가드 추가:

```python
.where(
    Event.event_type == "curation_item_published",
    Event.payload["success"].astext == "true",   # ◄ 신규 (JSONB ->> 텍스트 비교)
    Event.occurred_at >= start.astimezone(timezone.utc),
)
```

> default 값이 `True` 이라 cycle 2 에서 emit 된 행 (success 필드 없음) 은 `payload["success"].astext` 가 `NULL` → 가드 통과 X. **cycle 2 데이터 마이그레이션 필요 X** — cycle 3 종료일부터 streak 측정 시작이라 의도적 설계.

---

## 4. 외부 인터페이스

### 4.1 신규 외부 호출 — DART OpenAPI

| 항목 | 값 |
|------|-----|
| 엔드포인트 | `https://opendart.fss.or.kr/api/list.json` |
| 인증 | `crtfc_key` 쿼리 파라미터 (env `DART_API_KEY`) |
| 호출 빈도 | APScheduler 04:00 KST × 1 회/일 |
| 클라이언트 | `httpx.AsyncClient(timeout=10.0)` + `asyncio.wait_for(timeout=15)` 이중 가드 |
| 응답 핸들링 | 5 type 화이트리스트(자사주_매입/배당/무상증자/합병/신사업) → `NormalizedItem` 변환. 그 외 skip. |
| 실패 핸들링 | timeout/429/parse error → ERROR log + 빈 list 반환 → scheduler 가 `success=False` published emit |

### 4.2 내부 HTTP API — 변경

| 엔드포인트 | 변경 |
|------------|------|
| `POST /api/events` | `slowapi.Limiter` 60/min/IP 데코레이터 추가. 초과 시 429 응답. EventIn Union 5-type 으로 확장(curation_fetch_empty 추가) |
| 모든 endpoint | `CORSMiddleware` 적용 (env `ALLOWED_ORIGINS` 콤마 구분 화이트리스트) |

### 4.3 내부 이벤트 type — 5-type union

| event_type | payload | 발생 시점 |
|------------|---------|-----------|
| session_open | `{}` (cycle 2) | 첫 세션 진입 |
| feedback_label | `{item_id, label}` (cycle 2) | 라벨 클릭 |
| curation_item_click | `{item_id, cta_url}` (cycle 1) | CTA 클릭 |
| curation_item_published | `{source_id, items_count, success: bool}` (cycle 3 success 추가) | scheduler per-adapter 종료 |
| **curation_fetch_empty** (신규) | `{source_id}` | items_count==0 시 |

---

## 5. 핵심 결정 + 대안 비교

### D1. DART 응답 빈 결과를 어떻게 표현할 것인가

**결정**: 별도 `curation_fetch_empty` 이벤트 type 추가
**대안 A**: 기존 `curation_item_published` 의 `items_count: 0 + success: True` 로만 표현
**대안 B**: 별도 이벤트 type 신규 (채택)

| 비교축 | A (재사용) | B (신규 type) |
|--------|-----------|--------------|
| 스키마 단순도 | ✅ 우위 | ➖ Union +1 |
| SQL 쿼리 | empty 와 timeout 실패 구분이 `items_count==0 && success=True` 복합 조건 | ✅ event_type 단일 필터 |
| 분석 노이즈 | empty 와 published 가 같은 행 group | ✅ 명확 분리 |

→ **B 채택 사유**: cycle 4+ 에서 dashboard SQL 작성 시 `WHERE event_type='curation_fetch_empty'` 한 줄로 빈 fetch 빈도 추적 가능. Union +1 은 1회 비용, SQL 단순화는 영구 가치.

### D2. DART 어댑터 클래스 분리 단계

**결정**: 단일 `DartAdapter(SourceAdapter)` 클래스 + 메서드 분할
**대안 A**: 3-layer 분리 (DartClient / DartFilter / DartNormalizer)
**대안 B**: 단일 클래스 (채택)

→ **B 채택 사유**: 현재 1번 사용. js-super 룰 = "3번 사용 시 추출". 어댑터 ≥ 3 (정부24/KOSIS 합류) 시 cycle 4 에서 RSS 와 함께 추출.

### D3. CORS 화이트리스트 vs 와일드카드

**결정**: env `ALLOWED_ORIGINS` 콤마 구분 화이트리스트
**대안 A**: `*` 와일드카드 + credentials 비활성
**대안 B**: 화이트리스트 (채택)

→ **B 채택 사유**: Cloudflare Tunnel URL 은 매번 변경되므로 운영자가 `.env` 갱신 필요. anonymous_session_id 쿠키/localStorage 정책 상 `credentials` 가 필요해질 수 있어 와일드카드 회피.

### D4. rate-limit 키 — IP vs anonymous_session_id

**결정**: IP (slowapi 기본)
**대안 A**: `X-Anonymous-Session-Id` 헤더 키
**대안 B**: IP (채택)

→ **B 채택 사유**: anonymous_session_id 는 클라이언트 위조 가능 → 효과 없음. IP 단위 60/min 이 5명 베타 환경에서 충분한 noise floor. cycle 5+ 인증 도입 시 user_id 키로 전환 검토.

### D5. upsert bulk SELECT 의 source_id grouping

**결정**: source_id 별 `WHERE source_id=:s AND canonical_hash IN (:hashes)` 단일 쿼리
**대안 A**: 전체 `WHERE canonical_hash IN (:hashes)` (source_id 무시)
**대안 B**: source_id 별 그룹화 (채택)

→ **B 채택 사유**: 동일 hash 가 다른 source 에서 발생할 수 있음(현재는 1 source = 1 hash 가정이지만 cycle 4+ RSS 합류 시 위험). source_id 별 grouping 으로 cycle 4 비용 0.

### D6. multi-stage Dockerfile — runtime 베이스

**결정**: `python:3.12-slim`
**대안 A**: `python:3.12-alpine` (작은 사이즈)
**대안 B**: `python:3.12-slim` (채택)

→ **B 채택 사유**: alpine 의 musl libc 가 일부 Python 휠과 호환성 문제(특히 httpx/cryptography 의 c-ext). slim 은 glibc + 충분히 작음. 사이즈 차이는 cold start 가 아닌 트래픽 환경에서 무시 가능.

---

## 6. 위험 / 사이드이펙트 (preliminary)

| 위험 | 카테고리 | 시나리오 | 완화 |
|------|----------|----------|------|
| R1. `_published_today_kst` 의 `payload["success"].astext == "true"` 가드 추가가 cycle 2 의 published 이벤트(success 필드 없음) 를 streak 카운트에서 제외 | breaking | cycle 2 종료~cycle 3 배포 사이의 published 이벤트가 streak 에서 빠짐 | 의도적 설계 (streak 측정 시작점 = cycle 3). 단, 운영자가 인지하도록 README/PRD 에 명시. |
| R2. EventIn Union 5-type 확장이 cycle 2 client 의 4-type 직렬화와 호환 안 될 가능성 | breaking | discriminator union 은 type 추가가 backward-compatible — cycle 2 client 의 기존 4-type payload 는 그대로 통과 | unit test (`test_event_in_union_accepts_curation_fetch_empty`) + 회귀 테스트로 cycle 2 4-type 모두 통과 검증 |
| R3. CORS 화이트리스트 misconfigure 시 5명 베타 모두 `Network Error` | side-effect | `.env.example` 의 placeholder 그대로 두고 production 띄울 가능성 | README 배포 가이드에 ALLOWED_ORIGINS 갱신 step 명시 + smoke-test.sh 에 `OPTIONS` preflight 검증 |
| R4. slowapi `60/min/IP` 가 동일 NAT 뒤 5명 사용자에게는 너무 빠르게 발화 | side-effect | 카페/사무실 NAT 1개 IP, 5명 동시 라벨 클릭 → 60req/min 도달 | 5명 환경에서는 unrealistic (분당 60건은 모든 사용자가 1초당 1클릭). 단, 사용량 증가 시 cycle 4 에서 user_id 키 전환 |
| R5. DART API 키 노출 — 로그에 query string 노출 | side-effect | `httpx` default 가 URL 전체 로깅 가능 | `httpx` 호출 시 `params=` dict 전달 + log.exception 시 url path 만 수동 추출. 코드 리뷰 시 grep `dart_api_key` 로 노출 차단 |
| R6. multi-stage 빌드 시 alembic 마이그레이션 누락 | breaking | runtime stage 가 `alembic/` 미복사 → migration 실행 X | Dockerfile 에 `COPY alembic ./alembic` 명시 + smoke-test.sh 에 `alembic upgrade head` 검증 |
| R7. `docker run api` 가 non-root `appuser` 로 동작 시 `/srv/data` 등 볼륨 마운트 권한 X | side-effect | postgres 볼륨이나 로컬 마운트가 root 소유면 read/write 실패 | 컨테이너 안 데이터 디렉터리는 `chown appuser:appuser` 또는 `mkdir -p && chown` 단계 추가 |
| R8. upsert bulk SELECT 의 `IN (:hashes)` 가 hashes 가 0 건일 때 SQLAlchemy InvalidRequestError | breaking | scheduler 에서 빈 items 가 upsert_items 호출되면 `IN ()` SQL syntax error | upsert_items 가 빈 list early return |
| R9. ko.ts 키 누락 시 React 가 `undefined` 렌더 (빈 문자열) | side-effect | 새 컴포넌트가 키 추가 잊고 기존 키만 사용 | TS strict mode + `as const` 로 키 컴파일 타임 검증. 추가로 ESLint custom rule 은 cycle 4+ |
| R10. cloudflared CLI 미설치 시 `make tunnel` 실패 | side-effect | 운영자(개발자) 가 brew install 안 한 상태로 실행 | README 가이드 step 0 에 `brew install cloudflared` 명시. Makefile 타깃 첫 줄에 `command -v cloudflared` 체크 추가 가능 |

---

## 7. 테스트 전략

### 7.1 신규 테스트 (`tests/test_cycle3_acceptance.py`)

| 테스트 | 검증 AC | 종류 |
|--------|---------|------|
| `test_dart_adapter_skip_when_no_key` | AC-3.2 | unit (env 변수 unset → silent skip + log.warning 캡처) |
| `test_dart_adapter_filters_5_whitelist_types` | AC-3.3 | unit (mock httpx → 7 type 응답 → 5 type 만 NormalizedItem) |
| `test_dart_adapter_timeout_returns_empty` | AC-3.4 | unit (httpx mock with sleep > 15s → empty list + ERROR log) |
| `test_published_event_has_success_field` | AC-3.6 | unit (Pydantic 직렬화 검증) |
| `test_fetch_empty_emits_event` | AC-3.5 | integration (scheduler with stub adapter returning [] → DB 에 curation_fetch_empty row 1건) |
| `test_event_in_union_accepts_curation_fetch_empty` | AC-3.6 | unit (5-type discriminator union parse) |
| `test_published_today_filters_success_true` | AC-3.6 | integration (success=False row + success=True row → catch-up 가 True 만 카운트) |
| `test_rate_limit_429_after_60_per_minute` | AC-3.11 | integration (TestClient 61 회 POST /api/events → 마지막 429) |
| `test_upsert_bulk_no_n_plus_1` | AC-3.12 | unit (sqlalchemy event listener 로 SELECT count == 1) |

### 7.2 회귀 테스트

- `tests/test_acceptance.py` (cycle 1, 13건) 코드 호환 통과
- `tests/test_cycle2_acceptance.py` (cycle 2, 11건) 코드 호환 통과
- 회귀 트리거 = `make test` (Dockerfile.test 빌드 후 pytest)

### 7.3 smoke-test.sh 보강

- `make up` 후 `OPTIONS /api/feed` preflight (CORS 검증)
- `docker run api ls /srv/tests` → 미존재 검증 (AC-3.1)
- `docker run api id -u` == 1000 검증 (AC-3.1)

### 7.4 수동 검증 (사용자)

- `make up` → http://localhost:5173 접속 → 카드 헤더/카피/라벨 시각 확인
- `make tunnel` → 발급 URL 다른 디바이스에서 접속 → CORS 통과 확인
- DART 키 설정 후 scheduler 강제 트리거 (`docker compose exec api python -m app.scheduler --once`) → DB events 에 curation_item_published with success=True 확인

---

## 변경이력
<!-- change-history skill auto-appends entries here, oldest first -->

### [2026-05-09 19:00] [개발방향-수정]
- **id**: CH-20260509-002
- **이유**: 신규 기술 설계 — cycle3-requirements.md (FR-1~FR-12) 를 기반으로 아키텍처/컴포넌트 매핑/데이터 모델/외부 IF/D1~D6 결정/R1~R10 위험/테스트 전략 7섹션 작성
- **무엇이**: cycle3-tech-design.md 전체 (§1 아키텍처, §2 영향 컴포넌트 12 FR 매핑, §3 schemas.py + scheduler.py 변경, §4 DART OpenAPI + CORS/rate-limit + 5-type union, §5 D1~D6 핵심 결정, §6 R1~R10 위험 분류, §7 신규 9 테스트 + 회귀 + smoke 보강)
- **영향범위**: 없음 (최초 생성)
- **연관 항목**: CH-20260509-001 (upstream PRD)
