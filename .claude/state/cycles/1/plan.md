# Cycle 1 — Implementation Plan

생성일: 2026-05-09
입력: spec.md (frozen 2026-05-09T06:55Z)
플래너: dev-architect + dev-pragmatist 합의 (메인 합성)
원칙: 한 step = 한 tick = 한 PR 분량. 의존 그래프 선형.

---

## 진행 마커 규약

각 step 헤더 옆에 상태 마커:
- `[ ]` 미완료
- `[~]` 진행 중 (현재 tick)
- `[x]` 완료
- `[!]` 실패 (다음 tick 재시도)

ralph-tick 이 매번 첫 `[ ]` 또는 `[!]` step 을 골라 1개만 실행.

---

## S1 [x] — 모노레포 골격 + Docker Compose 빈 컨테이너 4종 부팅

- 생성:
  - `pyproject.toml`, `uv.lock` (api/worker 공통, 패키지: fastapi, sqlalchemy[asyncio], asyncpg, alembic, pydantic-settings, uvicorn)
  - `app/__init__.py`, `app/main.py` (FastAPI 인스턴스만, `/health` stub `200 {"status":"booting"}`)
  - `app/worker.py` (idle 루프, 30s sleep 만)
  - `web/` (Vite + React + TS scaffold, 빈 `App.tsx`)
  - `docker-compose.yml` — 서비스 4개: db (postgres:16), api, worker, web
  - `Dockerfile.python`, `Dockerfile.web`
  - `.dockerignore`, `.env.example`
- 검증: `docker compose up -d` → 4 컨테이너 healthy. `curl :8000/health` 200. AC-1 partial.
- 의존: 없음

## S2 [x] — Postgres + Alembic 초기화 + curation_items / events 마이그레이션

- 생성:
  - `app/db.py` (async engine, AsyncSession factory, 환경변수 DSN)
  - `app/models.py` (CurationItem, Event)
  - `alembic/`, `alembic.ini`, `alembic/env.py`
  - `alembic/versions/0001_init.py` (spec.md §8 SQL 그대로)
- 수정:
  - `docker-compose.yml`: api 시작 전 `alembic upgrade head` 실행
- 검증: `docker compose exec api alembic current` → `0001 (head)`. `curation_items`, `events` 테이블 존재. AC-1 만족.
- 의존: S1

## S3 [x] — `/health` (DB ping) + `/ready` (마이그레이션 + seed 적재 확인)

- 수정:
  - `app/main.py`: `/health` → DB ping 결과 포함 `{"db":"ok"}`. `/ready` → alembic head + curation_items 테이블 row ≥ 0 확인 후 200, 미완료 시 503.
- 검증: AC-2, AC-3.
- 의존: S2

## S4 [x] — `seeds/hello_curation.json` + worker 의 idempotent upsert

- 생성:
  - `seeds/hello_curation.json` (1건: 정부 지원금 카테고리, impact_amount, cta_url 포함)
  - `app/seed.py` (load JSON → upsert by (source_id='seed', title))
- 수정:
  - `app/worker.py`: 시작 시 `seed.run()` 1회 호출, 그 후 idle.
- 검증: AC-6. worker 두 번 재시작해도 `SELECT COUNT(*) FROM curation_items WHERE source_id='seed'` = 1.
- 의존: S2

## S5 [x] — `GET /api/feed` 엔드포인트 + Pydantic 응답 스키마

- 수정:
  - `app/schemas.py`: `CurationItemOut` (spec.md §4 AC-4 필드 그대로)
  - `app/main.py`: `GET /api/feed` → curation_items 전체 (1차는 limit 10) 반환
- 검증: AC-4. 외부 인터넷 차단 상태에서도 200 + 1건 반환. AC-8 partial.
- 의존: S4

## S6 [x] — events 테이블 + Pydantic 화이트리스트 + `POST /api/events`

- 생성:
  - `app/schemas.py` 추가: `EventInBase` (model_config extra="forbid"), `CurationItemClickPayload`
  - `app/main.py` 추가: `POST /api/events` → 화이트리스트 검증 통과 시 INSERT, 실패 시 422 + counter `schema_validation_errors_total` +1 (in-memory dict 으로 시작)
- 검증: AC-7, AC-9 (POST 후 events 행 1개 추가).
- 의존: S2

## S7 [x] — Web: `<CurationCard>` + `GET /api/feed` 호출 + 카드 1건 렌더

- 수정:
  - `web/src/App.tsx`: 진입 시 fetch `/api/feed` → 첫 카드 렌더
  - `web/src/components/CurationCard.tsx` (spec.md §7 wire 그대로: 임팩트 숫자 32px / 제목 18px / 카테고리 배지 + Primary CTA, data-testid `curation-card` `card-cta`)
  - `web/src/components/CurationCard.module.css`
  - `web/vite.config.ts`: dev proxy `/api` → `http://api:8000`
- 검증: AC-5. 브라우저로 `/` 진입 → 카드 1건 보임.
- 의존: S5

## S8 [x] — CTA 클릭 시 `POST /api/events` 호출 + 외부 링크 새 탭

- 수정:
  - `web/src/components/CurationCard.tsx`: CTA onClick → `fetch('/api/events', POST)` 후 `window.open(cta_url, '_blank', 'noopener,noreferrer')`
- 검증: AC-9. 클릭 후 events 테이블에 1행 insert.
- 의존: S6, S7

## S9 [x] — `cta_url` https-prefix 화이트리스트 검증 (보안 mitigation)

- 수정:
  - `app/seed.py` (또는 schemas.py 의 CurationItem validator): `cta_url` 이 `https://` 시작 안 하면 raise.
- 검증: AC-7 보안 측면. 잘못된 prefix seed 은 worker 가 거부 + 로그.
- 의존: S4

## S10 [x] — 네트워크 격리 통합 테스트 + `make test` / `pytest`

- 생성:
  - `tests/test_acceptance.py` (httpx 클라이언트로 AC-2~5, 9 검증)
  - `tests/conftest.py` (테스트 DB 픽스처)
  - `Makefile` 또는 `scripts/test.sh`
- 검증: `docker compose exec api pytest -q` 통과. AC-8 (네트워크 격리 후 동일).
- 의존: S5, S6, S7, S8

---

## 컷 (pragmatist 합의로 1차에서 미실행)

- B1 Source 어댑터 추상화 (spec stretch) → 사이클 2. 1차는 `seed.py` 단일 함수로 충분.
- C2 `canonical_hash` 컬럼만 미리 — alembic 0001 에 컬럼 정의 포함하되 NULL 허용, 로직 사이클 2.
- B5 `/ready` 의 worker liveness 체크 — 1차는 DB head + table 존재만. worker liveness 는 사이클 2 에 추가.

---

## Step → AC 매트릭스

| AC | step |
|----|------|
| AC-1 | S1 + S2 |
| AC-2 | S3 |
| AC-3 | S3 |
| AC-4 | S5 |
| AC-5 | S7 |
| AC-6 | S4 |
| AC-7 | S6 + S9 |
| AC-8 | S10 (확인) — 코드는 S2~S7 누적 |
| AC-9 | S6 + S8 |

총 10 step. ralph-tick 1분 간격이면 약 10~20 분 안에 IMPLEMENT 완료 예상 (각 step 의 LLM 비용 + Docker 빌드 시간 별도).

---

## 다음 tick 의 동작

ralph-tick 이 plan.md 에서 첫 `[ ]` step (= S1) 을 잡아 `phase-implement` 스킬로 실행.
