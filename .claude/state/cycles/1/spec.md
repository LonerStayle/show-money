# Cycle 1 — SPEC (DRAFT, 사람 인가 대기)

생성일: 2026-05-09
입력: ideas.md (라운드 3 합의 + 두 PM 랭킹)
동결 여부: ❌ (사람이 `/ralph-spec-done` 호출 시 spec-frozen.flag 생성)

---

## 0. 사이클 1 핵심 약속 (Acceptance 한 줄 요약)

> **docker-compose 한 번으로 backend(FastAPI) + web(React) + db(Postgres) + worker 가 뜨고, 외부 네트워크가 끊겨도 "오늘의 돈 되는 정보 카드" 1건이 화면에 정량 임팩트 숫자와 Primary CTA 와 함께 보인다.**

이 한 줄을 만족시키는 데 필요한 최소 골격 + 사이클 2 진입 비용을 줄이는 구조 결정만 채택. 그 외는 모두 사이클 2 로 미룬다.

---

## 1. 채택 (ideas.md 의 ★★★ 또는 두 랭커 합의)

| ID | 항목 | 채택 이유 | 출처 |
|----|------|-----------|------|
| C4 | `seeds/hello_curation.json` 정적 픽스처 | acceptance 단일 진실원본. 외부 API 장애 면역. 양 랭커 ★★+ | strategic ★★★ / metrics ★★ |
| B5 | `/health` (DB ping 포함) + `/ready` 분리 | acceptance "/health 통과" 직접 충족. 배포 게이트와 정렬 | strategic ★★★ |
| D1 | 액션 정량 카드 (수치 상단 / Primary CTA) | "돈 되는 정보" 제품 약속의 UI 가시화 | 합의 ★★+ |
| A5 | 카드 스키마에 정량 임팩트 숫자 필드 | "유용함 ≥ 60%" STOP 의 leading 컨텐츠 결정자 | 합의 ★★+ |
| B4 | worker / API 별도 entry process | "능동 수집" 정체성. 사이클 2 에 RSS/API 어댑터 붙일 자리 | strategic ★★★ |
| B2-mit | `events(event_type, payload JSONB, occurred_at, user_id?)` + Pydantic 화이트리스트 | 데이터 파이프라인 신뢰 측정 가능. 보안 mitigation 강제 | metrics ★★★ + security 조건부 |

## 1-S. Stretch (★★ — 시간 남으면)

| ID | 항목 | 사유 |
|----|------|------|
| B1 | Source 어댑터 추상화 (`Source.fetch() -> RawItem`) | hello seed 도 어댑터 한 구현으로 통일 시 사이클 2 부채 ↓ |
| C2 | 중복 판정 복합키 (canonical_hash) 컬럼만 미리 | 컬럼만 박고 로직은 사이클 2 |

## 2. Drop (sourced from ideas — 명시 사유)

| ID | 항목 | drop reason |
|----|------|-------------|
| A1 | 매칭 뱃지 | hello 1건은 매칭 로직 불필요 (dev-pragmatist) |
| A2 | 1일 1건 푸시 | push 인프라 acceptance 밖 (dev-pragmatist) |
| A3 | 자기 보고 버튼 | 외부 링크 30초 비복귀 자동 판정으로 대체 (designer-contrarian). 1차에 자동판정도 미구현 — 사이클 3 |
| A4 / E4 | 분기 온보딩 (직장인/자영업) | 1차는 hello 1건만, 분기 의미 없음 (strategic 보류) |
| B3 | external_link_target 1:N 정규화 | hello seed 단일 URL 충분, 정규화 너무 일러 |
| C1 | 외부 API 장애 시나리오 인지 | C4 (정적 seed) 채택으로 1사이클에서는 미발화 |
| C3 | STOP 평가 INSUFFICIENT_DATA 가드 | 운영 로직, ralph-tick / verify 스킬 내부에서 처리 (제품 spec 밖) |
| D2 | "이미 했어요" 작게 | A3 drop 으로 함께 무력화 |
| D3 | 익명 미리보기 | anonymous_session_id 인프라 필요, 사이클 2 |
| D4-Z | 카카오 공유 Z패턴 | 1차 트래픽 0, XSS mitigation 비용. URL 복사도 사이클 2 |
| D5 | 페르소나 칩 헤더 | 온보딩 없으니 표시할 페르소나 없음 |
| E1 | "이 정보 본 N명" 사회적 증거 | 모수 부족 + 봇 위조 리스크 (security + contrarian) |
| E2 | "왜 나에게?" CTA 라벨 | 페르소나 매칭 데이터 없음, 사이클 2 |
| E3 | 사회적 증거 역환류 | 데이터 없음 + 위조 (security + pragmatist) |
| E5 | 카카오 공유 이탈 회복 모달 | 카카오 공유 자체 사이클 2 로 |

> **ideation drop 추적 합계**: ★★★ 6/6 모두 채택 (drop 0). ★★ 중 일부만 stretch. ★ 보류는 위 표로 사유 명시.

---

## 3. 사용자 시나리오

### S1 — 첫 방문자 윤지 (31세, 직장인 부업 탐색)
- **트리거**: 친구가 보낸 데모 URL 클릭 또는 로컬 호스트 진입
- **흐름**:
  1. `/` 진입 → 헤더 "show-money — 오늘의 카드" + 카드 1건
  2. 카드 상단 큰 숫자 (예: "최대 ₩390,000") → 시선 즉시 멈춤
  3. 카드 본문 1줄 ("청년 창업 지원금 — 만 39세 이하 정부24 신청")
  4. 카드 하단 카테고리 배지 ("정부 지원금") + Primary CTA ("신청 페이지로 이동")
  5. CTA 탭 → 외부 링크 (정부24 등) 새 탭으로 열림
- **기대 결과**: 윤지가 카드를 읽고 외부 링크를 1번 클릭한다. (이번 사이클에서는 측정만 — 자동 판정은 사이클 3)

### S2 — 운영자 / dev-architect 검증 시나리오
- **트리거**: `docker-compose up`
- **흐름**:
  1. 모든 컨테이너 healthy
  2. `curl :8000/health` → 200 (DB ping 포함, JSON `{"db":"ok","worker":"seen"}`)
  3. `curl :8000/ready` → 200 (DB 마이그레이션 완료 + seed 적재됨 확인)
  4. worker 프로세스가 시작 시 `seeds/hello_curation.json` 을 idempotent upsert
  5. `curl :8000/api/feed` → `[{... 1건 ...}]`
- **기대 결과**: 외부 인터넷 차단 (`docker network disconnect`) 상태에서도 위 4개 엔드포인트 모두 200 응답.

---

## 4. Acceptance Criteria

테스트 가능한 형태로. 사이클 종료 게이트 (CHECKLIST) 가 이 목록을 채점한다.

- [ ] **AC-1** `docker compose up -d` 단일 명령으로 4 컨테이너 (api, worker, web, db) 모두 healthy 상태에 도달.
- [ ] **AC-2** `GET /health` → HTTP 200, body 에 `{"db":"ok"}` 포함. DB 연결 실패 시 503.
- [ ] **AC-3** `GET /ready` → HTTP 200, Alembic head + seed 적재 확인. 미완료 시 503.
- [ ] **AC-4** `GET /api/feed` → 200, JSON 배열 길이 ≥ 1, 각 element 필드 = `{id, title, body, category, impact_amount, impact_unit, cta_label, cta_url, published_at}`.
- [ ] **AC-5** `GET /` (web) → 카드 1건 렌더, DOM 에 임팩트 숫자 (예: `₩390,000`) + Primary CTA 버튼 존재 (data-testid: `card-cta`).
- [ ] **AC-6** worker entry (`app/worker.py`) 가 시작 시 hello seed 를 upsert. 두 번 실행해도 행 수 1 유지 (idempotent).
- [ ] **AC-7** `events` 테이블 Alembic 마이그레이션 존재, Pydantic 검증 미통과 페이로드는 `INSERT` 차단되고 `schema_validation_errors_total` 카운터 +1.
- [ ] **AC-8** 네트워크 격리 상태 (`docker network disconnect bridge api worker`) 에서 AC-2 ~ AC-5 모두 통과.
- [ ] **AC-9** `/api/feed` 의 카드 클릭 시 `events` 에 `{event_type:"curation_item_click", payload:{item_id,...}}` 1행 insert.

---

## 5. 비기능 요구

| 영역 | 기준 |
|------|------|
| 성능 | 로컬 docker 환경에서 `/health`, `/ready`, `/api/feed` p95 < 200ms |
| 보안 | events insert 는 Pydantic schema 통과 필수. CORS 는 dev origin 만. 외부 링크 (`cta_url`) 는 서버사이드 화이트리스트 prefix (`https://`) 검증 |
| 접근성 | 카드는 WCAG 2.1 AA 색대비, Primary CTA 키보드 포커스 + 엔터 활성화 |
| i18n | 1차는 한국어 단일 (`lang="ko"`), 단 카드 텍스트는 모두 DB 컬럼이라 i18n 확장 가능 |
| 관측 | 모든 HTTP 요청에 request_id 발급, 로그에 포함 |

---

## 6. 측정 지표 가설

> **참고**: 1차 사이클은 사용자 0~1 명 기준. 측정 인프라가 들어가는지 자체가 검증 목표.

| 지표 | baseline | 기대 변화 | 측정 방법 |
|------|----------|-----------|-----------|
| `/health` 200 응답률 (uptime proxy) | n/a | ≥ 99% (24h 측정 시) | docker healthcheck 로그 |
| `curation_item_published` 일별 카운트 | 0 | ≥ 1/일 (seed) | events 테이블 쿼리 |
| `curation_item_click` 카운트 | 0 | ≥ 1 누적 (개발자 본인) | events 테이블 |
| `schema_validation_errors_total` | 무한대 (Pydantic 미적용 시) | 0/일 | counter |
| Weekly Useful Actions (North-star, F4.4) | 0 | n/a (1차는 인프라만, baseline 측정 불가) | future cycle |

---

## 7. UI Spec (designer-ux-first 가이드 채택)

### 7.1 페이지: `/` (메인 피드)

```
┌──────────────────────────────────────────┐
│ show-money — 오늘의 카드                 │  ← 헤더 (h1)
├──────────────────────────────────────────┤
│  ┌────────────────────────────────────┐  │
│  │   최대 ₩390,000                    │  │  ← 임팩트 숫자 (32px, 굵음, F색)
│  │                                    │  │
│  │   청년 창업 지원금 (만 39세 이하)   │  │  ← 제목 (18px)
│  │   정부24 신청 — 마감 D-30           │  │  ← 본문 1줄 (14px)
│  │                                    │  │
│  │   [정부 지원금]   [신청 페이지로]   │  │  ← 카테고리 배지(왼) + Primary CTA(오)
│  └────────────────────────────────────┘  │
└──────────────────────────────────────────┘
```

### 7.2 컴포넌트 / 상태 / 인터랙션

- **CurationCard** (data-testid: `curation-card`)
  - props: `{title, body, category, impact_amount, impact_unit, cta_label, cta_url}`
  - 상태: `default` / `loading` / `empty`
    - `loading`: 카드 자리에 스켈레톤 (3줄 회색 박스)
    - `empty`: "오늘의 카드 준비 중" 메시지 (404 아님, 200 빈 배열일 때)
  - 인터랙션: CTA 버튼 클릭 → `POST /api/events` (event_type=`curation_item_click`, payload 포함) → 외부 링크 새 탭으로 (`target=_blank rel="noopener noreferrer"`)
- **EmptyState**: 빈 배열일 때만. CTA 없음.

### 7.3 디자인 토큰 (1차 최소)

- Color: `--bg-default: #0e0f12` / `--text-strong: #f5f6fa` / `--accent: #4ade80` (임팩트 숫자)
- Type: 시스템 sans-serif. 32 / 18 / 14
- Spacing: 4 / 8 / 16 / 24 (배수)
- 카드 radius: 12, 그림자 없음 (1차 미니멀)

### 7.4 디자이너 보류 항목 (사이클 2 트래커)

- 다크/라이트 토글 — 보류
- 카드 멀티 (스와이프) — 보류
- 페르소나 칩 — drop (D5)

---

## 8. 데이터 모델 (B2-mit + B4 + C4 충족 최소)

```sql
-- Alembic head: 0001_init

curation_items (
  id          SERIAL PRIMARY KEY,
  source_id   TEXT NOT NULL,   -- 'seed' or future 'dart' 등
  title       TEXT NOT NULL,
  body        TEXT NOT NULL,
  category    TEXT NOT NULL CHECK (category IN ('government_grant','side_income','tax','investment')),
  impact_amount NUMERIC,       -- nullable: 추정 불가 항목 대비
  impact_unit   TEXT DEFAULT 'KRW',
  cta_label   TEXT NOT NULL,
  cta_url     TEXT NOT NULL,
  canonical_hash TEXT,         -- C2 stretch: 컬럼만 미리 (로직은 사이클 2)
  published_at TIMESTAMPTZ NOT NULL,
  created_at   TIMESTAMPTZ DEFAULT now()
);

events (
  id          BIGSERIAL PRIMARY KEY,
  event_type  TEXT NOT NULL,
  payload     JSONB NOT NULL,
  user_id     TEXT,            -- nullable, 1차는 anonymous (NULL)
  occurred_at TIMESTAMPTZ DEFAULT now()
);

CREATE INDEX events_type_time_idx ON events (event_type, occurred_at DESC);
```

Pydantic schema (white-list):
```python
class CurationItemClickPayload(BaseModel):
    item_id: int
    session_id: str | None = None
    # 추가 필드는 model_config = ConfigDict(extra="forbid")
```

---

## 9. 컴포넌트 경계 (B4 골격)

```
[ docker-compose ]
├─ api      (uvicorn FastAPI; /health /ready /api/feed /api/events)
├─ worker   (python app/worker.py; startup hook: load seed, idempotent upsert)
├─ web      (vite dev server or built static; 1 page /)
└─ db       (postgres 16, alembic head)

코드 공유: app/  (models.py, schemas.py, db.py)
Alembic owner: api 서비스 (worker 는 마이그레이션 실행 X, 적용된 head 만 사용)
```

---

## 10. 사람 인가 체크리스트 (`/ralph-spec-done` 전)

- [ ] 위 acceptance 9개가 검증 가능한 형태인가
- [ ] drop 사유가 모두 납득 가능한가 (특히 A4 분기 온보딩 보류 — 사이클 2 에서 다시 우선순위 평가)
- [ ] 데이터 모델이 사이클 2 (RSS/API 어댑터, 사용자 인증) 진입 시 깨지지 않는가
- [ ] 보안 mitigation 가 spec 안에 박혀 있는가 (Pydantic / cta_url prefix 검증)

> **이 spec 은 자동 동결되지 않는다.** 사람이 검토 후 `/ralph-spec-done` 호출 → `state/cycles/1/spec-frozen.flag` 생성 → ralph-tick 이 IMPLEMENT 진입.
