# Cycle 3 — Implementation Plan

생성일: 2026-05-09T08:02:00Z
입력: spec.md (frozen 08:01Z)
원칙: 한 step = 한 tick = 한 PR. cycle 1+2 회귀 차단.

---

## 진행 마커: `[ ]` 미완료 / `[~]` 진행중 / `[x]` 완료 / `[!]` 실패 (재시도)

---

## S1 [x] — `web/src/copy/ko.ts` 9키 + 컴포넌트 키 참조 + 헤더/빈상태/에러/seed 카피 갱신

- 생성: `web/src/copy/ko.ts` — `HEADER_TITLE`, `HEADER_SUBTITLE`, `EMPTY_STATE_BODY`, `ERROR_BODY`, `ERROR_RETRY`, `CTA_FALLBACK`, `LABEL_USEFUL`, `LABEL_USELESS`, `LABEL_KNOWN`, `IMPACT_PLACEHOLDER` + `CATEGORY` dict (4 종)
- 수정: `web/src/App.tsx` — 헤더 / 빈상태 / 에러 카피 키 참조
- 수정: `web/src/components/CurationCard.tsx` — placeholder + CATEGORY dict 참조
- 수정: `web/src/types.ts` — `CATEGORY_LABEL` 제거 또는 ko.ts 로 이동
- 수정: `seeds/hello_curation.json` — `cta_label: "지금 신청하기 →"` 갱신
- 검증: AC-3.7, AC-3.8.
- 의존: 없음

## S2 [x] — `docs/copy-guide.md` 1 page 톤 가이드

- 생성: `docs/copy-guide.md` — 어휘 (능동 / 친근 / 데이터 중심), 톤 (격려 / 비난 없음), 형식 (D-day, 숫자 표기), 이모지 1-rule (라벨 영역 3곳만)
- 검증: AC-3.9.
- 의존: 없음

## S3 [x] — Dockerfile.python multi-stage rewrite + non-root + tests/ 제외

- 수정: `Dockerfile.python` —
  ```
  FROM python:3.12-slim AS builder
  ... uv pip install --system ".[dev]"
  
  FROM python:3.12-slim AS runtime
  RUN useradd -u 1000 -m appuser
  COPY --from=builder /usr/local/lib/python3.12 /usr/local/lib/python3.12
  COPY --from=builder /usr/local/bin /usr/local/bin
  COPY app ./app
  COPY alembic ./alembic
  COPY alembic.ini ./alembic.ini
  COPY seeds ./seeds
  USER appuser
  EXPOSE 8000
  CMD ["uvicorn", "app.main:app", "--host", "0.0.0.0", "--port", "8000"]
  ```
- 별도: `Dockerfile.test` — runtime stage 위에 `COPY tests ./tests` 추가 (pytest 실행용)
- 수정: `Makefile` `test` 타깃 — `Dockerfile.test` 사용 또는 docker compose run override
- 검증: AC-3.1. `docker run api ls /srv/tests` → No such file or directory
- 의존: 없음

## S4 [x] — `.gitignore` 보강 + `.env.example` DART_API_KEY placeholder + ALLOWED_ORIGINS

- 수정: `.gitignore` — `.env` 명시 추가 (이미 있을 가능성, 멱등)
- 수정: `.env.example` — `DART_API_KEY=`, `ALLOWED_ORIGINS=http://localhost:5173,https://your-tunnel.trycloudflare.com`
- 수정: `app/config.py` — `dart_api_key: str | None = None` + `allowed_origins: str = "http://localhost:5173"`
- 검증: AC-3.2.
- 의존: 없음

## S5 [x] — `app/sources/dart_adapter.py` (5 type 화이트리스트 + timeout 가드 + items 변환)

- 생성: `app/sources/dart_adapter.py` —
  - `DART_TYPE_TEMPLATES: dict[str, str]` — 5 type 별 카드 변환 ko 템플릿
  - `class DartAdapter(SourceAdapter)`:
    - `source_id = "dart"`
    - `__init__(api_key)`; key 없으면 fetch 시 즉시 빈 list 반환 + warning
    - `async def fetch()`: `httpx.AsyncClient(timeout=10.0)` + `asyncio.wait_for(timeout=15)` 이중 가드, DART list.json 호출, 5 type 필터, NormalizedItem 변환
    - per-call try/except → 실패 시 ERROR 로깅 + skip
- 수정: `app/scheduler.py` `DEFAULT_ADAPTERS` — `DART_API_KEY` 가 있으면 `DartAdapter` 추가
- 검증: AC-3.3, AC-3.4.
- 의존: S4 (env 키)

## S6 [x] — Scheduler success: bool + curation_fetch_empty + catch-up 가드

- 수정: `app/schemas.py` `CurationItemPublishedPayload` — `success: bool = True` 필드 추가
- 수정: `app/schemas.py` — `CurationFetchEmptyPayload(BaseModel)` (source_id) + `CurationFetchEmptyIn` 추가, `EventIn` Union 확장
- 수정: `app/scheduler.py` `run_daily_jobs`:
  - 어댑터 실패 시 `success=False` 로 published 이벤트 emit
  - items_count==0 시 `curation_fetch_empty` 이벤트 별도 emit
- 수정: `app/scheduler.py` `_published_today_kst`:
  - `Event.payload["success"].astext == "true"` 가드 추가
- 검증: AC-3.5, AC-3.6.
- 의존: S5 (어댑터)

## S7 [x] — `app/curation/upsert.py` bulk SELECT 변경

- 수정: `app/curation/upsert.py` `upsert_items`:
  - source_id 별 그룹화 → `SELECT canonical_hash FROM curation_items WHERE source_id=:s AND canonical_hash IN (:hashes)` 1회
  - 차집합 (set) 으로 신규 건만 bulk add
  - 단일 commit
- 검증: AC-3.12. 100건 처리 < 5s (사용자 환경).
- 의존: 없음 (cycle 2 의 단순 루프 → bulk 로 교체, 결과 동일)

## S8 [x] — CORS + slowapi rate-limit

- 추가: `slowapi>=0.1.9` to `pyproject.toml`
- 수정: `app/main.py` — `CORSMiddleware` 추가 (`settings.allowed_origins.split(",")`) + `Limiter` 인스턴스 + `@limiter.limit("60/minute")` on `POST /api/events`
- 검증: AC-3.11.
- 의존: S4 (allowed_origins env)

## S9 [x] — `Makefile` `tunnel` 타깃 + `README.md` 배포 가이드

- 수정: `Makefile` — `tunnel` 타깃: `cloudflared tunnel --url http://localhost:5173`
- 수정: `README.md` — 배포 가이드 섹션:
  - `make up` (docker compose)
  - `make tunnel` (별도 터미널, 배포 URL 발급)
  - `.env` 에 `ALLOWED_ORIGINS` 에 발급 URL 추가
  - 5명 베타 초대
- 검증: AC-3.10.
- 의존: 없음

## S10 [x] — cycle 3 acceptance 테스트 + cycle 1+2 회귀

- 생성: `tests/test_cycle3_acceptance.py`:
  - test_dart_adapter_skip_when_no_key (AC-3.2)
  - test_dart_adapter_filters_5_whitelist_types (AC-3.3)
  - test_published_event_has_success_field (AC-3.6)
  - test_fetch_empty_emits_event (AC-3.5)
  - test_event_in_union_accepts_curation_fetch_empty (AC-3.6)
  - test_rate_limit_429_after_60_per_minute (AC-3.11)
- 검증: AC-3.13 (cycle 1+2 회귀 모두 통과).
- 의존: S5, S6, S8

## S11 [SKIPPED-stretch] — published_streak SQL view + 헤더 노출 (streak ≥ 3)

- 이월 사유: cycle 3 종료 시점 streak < 3 — 표시 미발화. cycle 4 합류 시 의미.

---

## Step → AC 매트릭스

| AC | step |
|----|------|
| AC-3.1 | S3 |
| AC-3.2 | S4 + S5 |
| AC-3.3 | S5 |
| AC-3.4 | S5 |
| AC-3.5 | S6 |
| AC-3.6 | S6 |
| AC-3.7 | S1 |
| AC-3.8 | S1 |
| AC-3.9 | S2 |
| AC-3.10 | S9 |
| AC-3.11 | S8 |
| AC-3.12 | S7 |
| AC-3.13 | S10 |

---

## 다음 tick

ralph-tick 이 plan.md 첫 `[ ]` step (= S1) 잡아 phase-implement 실행.
