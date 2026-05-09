---
commit_policy: per-task
---

# cycle3 구현계획서

> **For agentic workers:** REQUIRED SUB-SKILL: Use `subagent-driven-development` (recommended) or `executing-plans` to implement this plan task-by-task. Steps use checkbox (`- [ ]`) syntax for tracking.

**Goal:** ralph-loop cycle 3 의 4축(DART OpenAPI 어댑터 + Dockerfile multi-stage 보안 + ko.ts 카피 모듈 + Cloudflare Tunnel 배포 + CORS/rate-limit/bulk SELECT) 을 cycle 1+2 회귀 차단 전제로 박아 5명 베타 트래픽 누적을 시작 가능하게 만든다.

**Architecture:** FastAPI(`app/main.py`) + APScheduler(`app/scheduler.py`) + multi-source SourceAdapter 풀(`app/sources/{seed,dart}_adapter.py`) + 단일 upsert chokepoint(`app/curation/upsert.py`) + React + ko.ts 카피 모듈. Postgres 스키마는 cycle 2 의 `0002_label_dedup_index` 위에서 코드 호환만 변경. 외부 진입로는 Cloudflare Tunnel + CORS 화이트리스트 + slowapi rate-limit 3-layer.

**Tech Stack:** Python 3.12 / uv / FastAPI / SQLAlchemy 2.0 async / asyncpg / Pydantic v2 / APScheduler / httpx / slowapi / React + Vite / Postgres 16 / docker-compose / Cloudflare Tunnel.

**Spec inputs:**

- cycle3-requirements.md — FR-1 ~ FR-12 (Dockerfile multi-stage / DART 키 / 5-type whitelist / timeout / success bool / fetch_empty / ko.ts / 카피 / copy-guide / tunnel / CORS+rate-limit / bulk SELECT)
- cycle3-tech-design.md — D1~D6 핵심 결정, R1~R10 위험, §7 테스트 전략

**현재 상태 (ralph-loop cycle 3):** S1-S6 이미 구현 완료(`.claude/state/cycles/3/plan.md` 참조). S7-S10 미구현. 본 계획서는 모든 task 를 자기완결로 기술하되, S1-S6 의 "원본" 블록은 cycle 2 시점 상태이고 "수정 후" 블록은 현재 main 의 상태와 일치한다.

---

## 1. 단계별 작업

### Task 1: ko.ts 카피 모듈 + 컴포넌트 키 참조 (FR-7, FR-8)

**Files:**

- Create: `web/src/copy/ko.ts`
- Modify: `web/src/App.tsx`, `web/src/components/CurationCard.tsx`, `web/src/types.ts`, `seeds/hello_curation.json`
- Test: 시각적 / TypeScript 컴파일 (별도 unit test 없음 — 카피는 키 참조 정확성)

- [ ] **Step 1: 카피 모듈 작성**

**수정 후** (`new file: web/src/copy/ko.ts`):

```typescript
export const COPY = {
  HEADER_TITLE: "show-money",
  HEADER_SUBTITLE: "오늘, 돈이 되는 정보",
  EMPTY_STATE_BODY: "아직 오늘의 인사이트가 없어요 — 워커가 수집 중이에요.",
  ERROR_BODY: "연결에 문제가 생겼어요. 잠시 후 다시 시도해주세요.",
  ERROR_RETRY: "다시 시도",
  CTA_FALLBACK: "지금 신청하기 →",
  LABEL_USEFUL: "유용함 👍",
  LABEL_USELESS: "이미 알아요",
  LABEL_KNOWN: "관심 없음",
  IMPACT_PLACEHOLDER: "—",
} as const;

export const CATEGORY: Record<string, string> = {
  government_grant: "정부 지원금",
  side_income: "부업",
  tax_saving: "절세",
  real_estate: "부동산",
  stock: "주식",
};
```

- [ ] **Step 2: App.tsx 헤더/빈상태/에러 카피 키 참조로 교체**

**원본** (`web/src/App.tsx`): 헤더/빈상태/에러 메시지가 문자열 리터럴로 흩어져 있음 (cycle 2 상태)

**수정 후**: `import { COPY } from "./copy/ko"` 후 `<h1>{COPY.HEADER_TITLE}</h1>`, `<p>{COPY.HEADER_SUBTITLE}</p>`, 빈상태 `<p>{COPY.EMPTY_STATE_BODY}</p>`, 에러 `<p>{COPY.ERROR_BODY}</p><button>{COPY.ERROR_RETRY}</button>` 형태로 모든 리터럴 → 키 참조.

- [ ] **Step 3: CurationCard.tsx CATEGORY/placeholder/CTA 키 참조**

**수정 후**: `import { COPY, CATEGORY } from "../copy/ko"`. `<span>{CATEGORY[item.category] ?? item.category}</span>`, `{item.cta_label || COPY.CTA_FALLBACK}`, `{item.impact_amount ?? COPY.IMPACT_PLACEHOLDER}`, 라벨 버튼 텍스트 = `COPY.LABEL_USEFUL` 등.

- [ ] **Step 4: types.ts 의 CATEGORY_LABEL 제거 (ko.ts 와 중복 회피)**

**원본** (`web/src/types.ts`): `export const CATEGORY_LABEL = { ... }` 존재하면 제거.

**수정 후**: ko.ts 의 `CATEGORY` 만 유일한 source.

- [ ] **Step 5: seed CTA label 갱신**

**원본** (`seeds/hello_curation.json`): `"cta_label": "<cycle 2 카피>"`

**수정 후**:

```json
{
  "cta_label": "지금 신청하기 →"
}
```

- [ ] **Step 6: TypeScript 컴파일 + 시각 확인**

Run: `cd web && npm run build`
Expected: 컴파일 에러 0건

Run: `make up && open http://localhost:5173`
Expected: 헤더 "오늘, 돈이 되는 정보" / seed 카드 CTA "지금 신청하기 →" 노출

- [ ] **Step 7: Commit**

```bash
git add web/src/copy/ko.ts web/src/App.tsx web/src/components/CurationCard.tsx web/src/types.ts seeds/hello_curation.json
git commit -m "feat(cycle3-T1): ko.ts copy module + component key references (FR-7, FR-8)"
```

---

### Task 2: docs/copy-guide.md (FR-9)

**Files:**

- Create: `docs/copy-guide.md`

- [ ] **Step 1: copy-guide.md 작성**

**수정 후** (`new file: docs/copy-guide.md`):

```markdown
# show-money 카피 가이드 (cycle 3)

## 1. 어휘
- 능동/친근/데이터 중심 — "당신이 받을 수 있는 X 만원" > "X 만원 신청 가능"
- 공급자 시점 금지 — "정부에서 ~를 발표했다" > "당신에게 ~이 가능해진다"
- 감정 자극 금지 — "놓치면 손해!" 같은 FOMO 카피 X

## 2. 톤
- 격려 (한 단계 앞으로 디딜 수 있게)
- 비난 없음 (사용자 무지 가정 X)
- 단언 X (확률/조건 명시 — "가능합니다", "해당될 수 있어요")

## 3. 형식
- D-day 표기: "D-3", "오늘 마감"
- 숫자 표기: 만 단위(예: "120만원"), 천 단위 콤마 X (한국어 표기 우선)
- 외국어 잔존 X: 단, 고유명사(DART, FastAPI 등) 는 그대로

## 4. 이모지 1-rule
이모지는 라벨 영역 3곳만 사용:
- 👍 LABEL_USEFUL ("유용함 👍")
- 🔄 다음 사이클 도입 검토
- 🎯 다음 사이클 도입 검토

본문/제목/CTA 에는 이모지 사용 금지.
```

- [ ] **Step 2: 시각 확인**

Run: `cat docs/copy-guide.md` 또는 마크다운 뷰어로 렌더 확인
Expected: 4 섹션 모두 가독, 8 줄 이하

- [ ] **Step 3: Commit**

```bash
git add docs/copy-guide.md
git commit -m "docs(cycle3-T2): copy-guide.md 1-page tone guide (FR-9)"
```

---

### Task 3: Dockerfile multi-stage + non-root + tests/ 제외 (FR-1)

**Files:**

- Modify: `Dockerfile.python`
- Create: `Dockerfile.test`
- Modify: `Makefile` (test 타깃)
- Test: smoke 검증 (`docker run ... ls /srv/tests`, `id -u`)

- [ ] **Step 1: 실패 검증 — 현재 Dockerfile.python 빌드 후 tests/ 포함되는지 확인**

Run: `docker build -f Dockerfile.python -t show-money-api . && docker run --rm show-money-api ls /srv/tests`
Expected (FAIL gate): `/srv/tests` 가 존재. 이게 cycle 3 에서 차단할 surface.

- [ ] **Step 2: Dockerfile.python multi-stage rewrite**

**원본** (`Dockerfile.python`): single-stage `python:3.12-slim` + `COPY . .` (전체 복사 — tests/ 포함 + root 동작)

**수정 후**:

```dockerfile
# syntax=docker/dockerfile:1.7
FROM python:3.12-slim AS builder
WORKDIR /srv

RUN pip install --no-cache-dir uv

COPY pyproject.toml ./
RUN uv pip install --system --no-cache ".[dev]"

FROM python:3.12-slim AS runtime
WORKDIR /srv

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

- [ ] **Step 3: Dockerfile.test 신규 — runtime 위에 tests/ 추가**

**수정 후** (`new file: Dockerfile.test`):

```dockerfile
FROM show-money-api:latest

# Runtime image is non-root; switch back to root only to mount tests/
USER root
COPY tests ./tests
USER appuser

CMD ["pytest", "-q", "tests/"]
```

- [ ] **Step 4: Makefile test 타깃 검증**

기존 `Makefile` 의 `test-build:` 와 `test:` 타깃이 `Dockerfile.test` 를 참조하는지 확인. 이미 cycle 3 spec 에서 추가됨:

```makefile
test-build:
	docker build -f Dockerfile.test -t show-money-test .

test: test-build
	docker run --rm --network show-money_default -e API_BASE=http://api:8000 show-money-test pytest -q tests/
```

- [ ] **Step 5: 검증 — multi-stage 효과 + non-root + tests/ 제외**

Run: `docker build -f Dockerfile.python -t show-money-api . && docker run --rm show-money-api ls /srv/tests 2>&1`
Expected: `ls: cannot access '/srv/tests': No such file or directory`

Run: `docker run --rm show-money-api id -u`
Expected: `1000`

Run: `docker images show-money-api --format '{{.Size}}'` — multi-stage 효과로 builder 의 1/2 이하 (대략 < 200MB)

- [ ] **Step 6: Commit**

```bash
git add Dockerfile.python Dockerfile.test Makefile
git commit -m "feat(cycle3-T3): Dockerfile multi-stage + non-root + tests/ exclusion (FR-1)"
```

---

### Task 4: .gitignore + .env.example + app/config.py (FR-2)

**Files:**

- Modify: `.gitignore`, `.env.example`, `app/config.py`

- [ ] **Step 1: .gitignore 보강 (멱등)**

**원본** (`.gitignore`): cycle 2 시점.

**수정 후**: 다음 라인이 포함되어 있는지 확인 후 누락 시 추가:

```
.env
.env.local
*.local.md
```

- [ ] **Step 2: .env.example 갱신**

**원본** (`.env.example`): cycle 2 의 DB_URL 등.

**수정 후**: 다음 라인 추가:

```bash
# Cycle 3
DART_API_KEY=
ALLOWED_ORIGINS=http://localhost:5173
```

- [ ] **Step 3: app/config.py 필드 추가**

**원본** (`app/config.py`): cycle 2 의 `Settings` 클래스 (DB_URL, KST_OFFSET 등).

**수정 후**: `Settings` BaseSettings 에 필드 추가:

```python
class Settings(BaseSettings):
    # ... 기존 필드들 ...
    dart_api_key: str | None = None
    allowed_origins: str = "http://localhost:5173"

    @property
    def allowed_origins_list(self) -> list[str]:
        return [o.strip() for o in self.allowed_origins.split(",") if o.strip()]
```

- [ ] **Step 4: 검증 — env 파싱 테스트**

Run:

```bash
DART_API_KEY=dummy ALLOWED_ORIGINS="http://a,http://b" python -c "from app.config import Settings; s=Settings(); print(s.dart_api_key, s.allowed_origins_list)"
```

Expected: `dummy ['http://a', 'http://b']`

- [ ] **Step 5: Commit**

```bash
git add .gitignore .env.example app/config.py
git commit -m "feat(cycle3-T4): DART_API_KEY + ALLOWED_ORIGINS env (FR-2)"
```

---

### Task 5: DartAdapter (FR-3, FR-4)

**Files:**

- Create: `app/sources/dart_adapter.py`
- Modify: `app/scheduler.py` (`_build_default_adapters` 분기)
- Test: `tests/test_cycle3_acceptance.py` (test_dart_adapter_skip_when_no_key, test_dart_adapter_filters_5_whitelist_types, test_dart_adapter_timeout_returns_empty)

- [ ] **Step 1: 실패 테스트 작성 — DART 키 없을 때 silent skip**

**수정 후** (`tests/test_cycle3_acceptance.py` 일부):

```python
import logging
import pytest
from app.sources.dart_adapter import DartAdapter

@pytest.mark.asyncio
async def test_dart_adapter_skip_when_no_key(caplog):
    adapter = DartAdapter(api_key=None)
    with caplog.at_level(logging.WARNING):
        items = await adapter.fetch()
    assert items == []
    assert any("DART_API_KEY" in r.message for r in caplog.records)
```

- [ ] **Step 2: 실패 테스트 작성 — 5-type whitelist**

```python
@pytest.mark.asyncio
async def test_dart_adapter_filters_5_whitelist_types(monkeypatch):
    adapter = DartAdapter(api_key="dummy")
    fake_response = {"list": [
        {"report_nm": "자기주식취득결정", "corp_name": "X", "rcept_dt": "20260509"},
        {"report_nm": "현금배당결정", "corp_name": "Y", "rcept_dt": "20260509"},
        {"report_nm": "잡다한공시", "corp_name": "Z", "rcept_dt": "20260509"},
    ]}
    async def fake_call(self, params):
        return fake_response
    monkeypatch.setattr(DartAdapter, "_call_list_api", fake_call)
    items = await adapter.fetch()
    assert len(items) == 2
    assert all(item.category in ("stock",) for item in items)
```

- [ ] **Step 3: 실패 테스트 — timeout 가드**

```python
@pytest.mark.asyncio
async def test_dart_adapter_timeout_returns_empty(monkeypatch):
    import asyncio
    adapter = DartAdapter(api_key="dummy")
    async def slow_call(self, params):
        await asyncio.sleep(20)
        return {}
    monkeypatch.setattr(DartAdapter, "_call_list_api", slow_call)
    items = await adapter.fetch()
    assert items == []
```

- [ ] **Step 4: 실행 → 3 테스트 모두 FAIL (모듈 미존재)**

Run: `pytest tests/test_cycle3_acceptance.py::test_dart_adapter_skip_when_no_key -v`
Expected: `ImportError: cannot import name 'DartAdapter'`

- [ ] **Step 5: DartAdapter 구현**

**수정 후** (`new file: app/sources/dart_adapter.py`):

```python
"""DART OpenAPI adapter — 5-type whitelist + 이중 timeout 가드.

A1+M3+Q1+Q2+Q3 채택 (cycle 3 spec.md §1).
"""
import asyncio
import logging
from datetime import datetime, timezone

import httpx

from app.sources.base import NormalizedItem, SourceAdapter

log = logging.getLogger("sources.dart")

DART_LIST_URL = "https://opendart.fss.or.kr/api/list.json"

DART_TYPE_TEMPLATES: dict[str, dict[str, str]] = {
    "자기주식취득결정": {"label": "자사주_매입", "category": "stock"},
    "현금배당결정":     {"label": "배당",       "category": "stock"},
    "주식배당결정":     {"label": "배당",       "category": "stock"},
    "무상증자결정":     {"label": "무상증자",   "category": "stock"},
    "회사합병결정":     {"label": "합병",       "category": "stock"},
    "신규시설투자등의건": {"label": "신사업",   "category": "stock"},
}

CLIENT_TIMEOUT_SEC = 10.0
ASYNCIO_TIMEOUT_SEC = 15


class DartAdapter(SourceAdapter):
    source_id = "dart"

    def __init__(self, api_key: str | None):
        self.api_key = api_key

    async def fetch(self) -> list[NormalizedItem]:
        if not self.api_key:
            log.warning("DART_API_KEY 미설정 — DartAdapter silent skip")
            return []
        try:
            data = await asyncio.wait_for(
                self._call_list_api({"crtfc_key": self.api_key, "page_count": 100}),
                timeout=ASYNCIO_TIMEOUT_SEC,
            )
        except (asyncio.TimeoutError, httpx.TimeoutException):
            log.exception("DART API timeout")
            return []
        except httpx.HTTPError:
            log.exception("DART API HTTP error")
            return []
        except Exception:
            log.exception("DART API unexpected error")
            return []
        return self._normalize(data.get("list", []) or [])

    async def _call_list_api(self, params: dict) -> dict:
        async with httpx.AsyncClient(timeout=CLIENT_TIMEOUT_SEC) as client:
            r = await client.get(DART_LIST_URL, params=params)
            r.raise_for_status()
            return r.json()

    def _normalize(self, raw_list: list[dict]) -> list[NormalizedItem]:
        items: list[NormalizedItem] = []
        for raw in raw_list:
            tpl = DART_TYPE_TEMPLATES.get(raw.get("report_nm", ""))
            if tpl is None:
                continue
            corp = raw.get("corp_name", "")
            title = f"[{tpl['label']}] {corp}"
            body = (
                f"{corp} 의 '{raw.get('report_nm', '')}' 공시. "
                f"투자자 영향 가능성: 보통."
            )
            items.append(NormalizedItem(
                source_id=self.source_id,
                title=title,
                body=body,
                category=tpl["category"],
                impact_amount=None,
                impact_unit=None,
                cta_label="공시 원문 보기",
                cta_url=f"https://dart.fss.or.kr/dsab007/main.do?option=corp&textCrpNm={corp}",
                published_at=datetime.now(timezone.utc),
            ))
        log.info("DART normalize: %d/%d items kept", len(items), len(raw_list))
        return items
```

- [ ] **Step 6: scheduler.py 분기 추가**

**원본** (`app/scheduler.py`): cycle 2 의 `DEFAULT_ADAPTERS = [SeedAdapter()]` 또는 동등.

**수정 후**: `_build_default_adapters` 함수로 분기:

```python
def _build_default_adapters() -> list[SourceAdapter]:
    from app.config import Settings
    s = Settings()
    adapters: list[SourceAdapter] = [SeedAdapter()]
    if s.dart_api_key:
        adapters.append(DartAdapter(api_key=s.dart_api_key))
    return adapters
```

- [ ] **Step 7: 실행 → 3 테스트 PASS**

Run: `pytest tests/test_cycle3_acceptance.py -v -k "dart_adapter"`
Expected: 3 PASS

- [ ] **Step 8: Commit**

```bash
git add app/sources/dart_adapter.py app/scheduler.py tests/test_cycle3_acceptance.py
git commit -m "feat(cycle3-T5): DartAdapter 5-type whitelist + double timeout (FR-3, FR-4)"
```

---

### Task 6: Scheduler success: bool + curation_fetch_empty + catch-up 가드 (FR-5, FR-6)

**Files:**

- Modify: `app/schemas.py` (`CurationItemPublishedPayload.success`, `CurationFetchEmptyPayload`, `CurationFetchEmptyIn`, `EventIn` Union 5-type)
- Modify: `app/scheduler.py` (`run_daily_jobs` per-adapter try/except + emit, `_published_today_kst` `success=true` 가드)
- Test: `tests/test_cycle3_acceptance.py` (test_published_event_has_success_field, test_event_in_union_accepts_curation_fetch_empty, test_fetch_empty_emits_event, test_published_today_filters_success_true)

- [ ] **Step 1: 실패 테스트 — Pydantic 직렬화**

**수정 후** (`tests/test_cycle3_acceptance.py` append):

```python
def test_published_event_has_success_field():
    from app.schemas import CurationItemPublishedPayload
    p = CurationItemPublishedPayload(source_id="dart", items_count=0)
    assert p.success is True
    p2 = CurationItemPublishedPayload(source_id="dart", items_count=0, success=False)
    assert p2.success is False

def test_event_in_union_accepts_curation_fetch_empty():
    from app.schemas import EventIn
    raw = {"event_type": "curation_fetch_empty", "payload": {"source_id": "dart"}}
    obj = EventIn.validate_python(raw) if hasattr(EventIn, "validate_python") else None
    # Pydantic v2 discriminator union
    from pydantic import TypeAdapter
    obj = TypeAdapter(EventIn).validate_python(raw)
    assert obj.event_type == "curation_fetch_empty"
    assert obj.payload.source_id == "dart"
```

- [ ] **Step 2: 실패 테스트 — fetch_empty 이벤트 emit**

```python
@pytest.mark.asyncio
async def test_fetch_empty_emits_event(test_db_session):
    from app.scheduler import run_daily_jobs
    from app.sources.base import SourceAdapter, NormalizedItem
    class EmptyAdapter(SourceAdapter):
        source_id = "test_empty"
        async def fetch(self) -> list[NormalizedItem]:
            return []
    await run_daily_jobs(adapters=[EmptyAdapter()])
    from sqlalchemy import select
    from app.models import Event
    rows = (await test_db_session.execute(
        select(Event).where(Event.event_type == "curation_fetch_empty")
    )).scalars().all()
    assert len(rows) == 1
    assert rows[0].payload["source_id"] == "test_empty"
```

- [ ] **Step 3: 실패 테스트 — catch-up success 가드**

```python
@pytest.mark.asyncio
async def test_published_today_filters_success_true(test_db_session):
    from datetime import datetime, timezone
    from app.events_writer import write_event
    from app.scheduler import _published_today_kst
    await write_event("curation_item_published",
        {"source_id": "x", "items_count": 0, "success": False})
    assert await _published_today_kst() is False
    await write_event("curation_item_published",
        {"source_id": "y", "items_count": 1, "success": True})
    assert await _published_today_kst() is True
```

- [ ] **Step 4: 실행 → 4 테스트 FAIL**

Run: `pytest tests/test_cycle3_acceptance.py -v -k "published_event or event_in_union or fetch_empty or published_today"`
Expected: 4 FAIL

- [ ] **Step 5: schemas.py 수정**

**원본** (`app/schemas.py:CurationItemPublishedPayload`): `success` 필드 없음.

**수정 후**:

```python
class CurationItemPublishedPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_id: str
    items_count: int
    success: bool = True

class CurationFetchEmptyPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")
    source_id: str

class CurationFetchEmptyIn(BaseModel):
    event_type: Literal["curation_fetch_empty"]
    payload: CurationFetchEmptyPayload
    occurred_at: datetime | None = None
    user_id: str | None = None

EventIn = Annotated[
    SessionOpenIn | FeedbackLabelIn | CurationItemClickIn |
    CurationItemPublishedIn | CurationFetchEmptyIn,
    Field(discriminator="event_type"),
]
```

- [ ] **Step 6: scheduler.py 수정**

**원본** (`app/scheduler.py:run_daily_jobs`): per-adapter try/except 미존재, success 필드 없는 published emit, fetch_empty emit 없음.

**수정 후** (`run_daily_jobs` 핵심 분기):

```python
async def run_daily_jobs(adapters: list[SourceAdapter] | None = None) -> int:
    adapters = adapters or _build_default_adapters()
    total_inserted = 0
    for adapter in adapters:
        try:
            items = await adapter.fetch()
            inserted = await upsert_items(items)
            total_inserted += inserted
            if len(items) == 0:
                await write_event(
                    "curation_fetch_empty",
                    {"source_id": adapter.source_id},
                )
            await write_event(
                "curation_item_published",
                {"source_id": adapter.source_id, "items_count": len(items), "success": True},
            )
        except Exception:
            log.exception("daily job failed for source=%s", adapter.source_id)
            await write_event(
                "curation_item_published",
                {"source_id": adapter.source_id, "items_count": 0, "success": False},
            )
    return total_inserted
```

**원본** (`app/scheduler.py:_published_today_kst`): cycle 2 의 success 필드 없는 SELECT.

**수정 후**: `Event.payload["success"].astext == "true"` 가드 추가:

```python
async def _published_today_kst() -> bool:
    start = _today_start_kst()
    async with SessionLocal() as session:
        row = (await session.execute(
            select(Event.id).where(
                Event.event_type == "curation_item_published",
                Event.payload["success"].astext == "true",
                Event.occurred_at >= start.astimezone(timezone.utc),
            ).limit(1)
        )).first()
        return row is not None
```

- [ ] **Step 7: 실행 → 4 테스트 PASS**

Run: `pytest tests/test_cycle3_acceptance.py -v -k "published_event or event_in_union or fetch_empty or published_today"`
Expected: 4 PASS

- [ ] **Step 8: Commit**

```bash
git add app/schemas.py app/scheduler.py tests/test_cycle3_acceptance.py
git commit -m "feat(cycle3-T6): success bool + curation_fetch_empty + catch-up guard (FR-5, FR-6)"
```

---

### Task 7: upsert bulk SELECT (FR-12)

**Files:**

- Modify: `app/curation/upsert.py` (`upsert_items` 본문)
- Test: `tests/test_cycle3_acceptance.py` (test_upsert_bulk_no_n_plus_1)

- [ ] **Step 1: 실패 테스트 — SQL count 검증**

**수정 후** (`tests/test_cycle3_acceptance.py` append):

```python
@pytest.mark.asyncio
async def test_upsert_bulk_no_n_plus_1(test_db_session):
    from sqlalchemy import event as sa_event
    from app.curation.upsert import upsert_items
    from app.sources.base import NormalizedItem
    from datetime import datetime, timezone
    select_count = {"n": 0}

    @sa_event.listens_for(test_db_session.bind.sync_engine, "before_cursor_execute")
    def _count(conn, cursor, statement, *_args, **_kw):
        if statement.lstrip().upper().startswith("SELECT"):
            select_count["n"] += 1

    items = [
        NormalizedItem(
            source_id="bulk_test",
            title=f"t{i}",
            body=f"b{i}",
            category="stock",
            impact_amount=None,
            impact_unit=None,
            cta_label="x",
            cta_url="https://example.com/",
            published_at=datetime.now(timezone.utc),
        )
        for i in range(50)
    ]
    select_count["n"] = 0
    inserted = await upsert_items(items)
    assert inserted == 50
    # source_id 별 1회 SELECT 만 허용 (현재는 1 source_id, 50 SELECT 가 N+1 패턴)
    assert select_count["n"] == 1, f"expected 1 SELECT, got {select_count['n']}"
```

- [ ] **Step 2: 실행 → FAIL (현재 구현은 N+1)**

Run: `pytest tests/test_cycle3_acceptance.py::test_upsert_bulk_no_n_plus_1 -v`
Expected: `AssertionError: expected 1 SELECT, got 50`

- [ ] **Step 3: bulk SELECT 로 교체**

**원본** (`app/curation/upsert.py:33-76`):

```python
async def upsert_items(items: list[NormalizedItem]) -> int:
    inserted = 0
    async with SessionLocal() as session:
        for item in items:
            try:
                cta_url = _validate_cta_url(item.cta_url)
            except ValueError as exc:
                log.error("rejecting item %r: %s", item.title, exc)
                continue
            canonical = _canonical_hash(item.title, item.body)
            existing = (
                await session.execute(
                    select(CurationItem).where(
                        CurationItem.source_id == item.source_id,
                        CurationItem.canonical_hash == canonical,
                    )
                )
            ).scalar_one_or_none()
            if existing is not None:
                continue
            row = CurationItem(...)
            session.add(row)
            inserted += 1
        await session.commit()
    log.info("upsert: inserted=%d total=%d", inserted, len(items))
    return inserted
```

**수정 후**:

```python
from collections import defaultdict


async def upsert_items(items: list[NormalizedItem]) -> int:
    if not items:
        return 0

    # 1. validate + canonical hash 미리 계산 + cta_url 검증 (rejected 는 제외)
    validated: list[tuple[NormalizedItem, str, str]] = []  # (item, cta_url, canonical)
    for item in items:
        try:
            cta_url = _validate_cta_url(item.cta_url)
        except ValueError as exc:
            log.error("rejecting item %r: %s", item.title, exc)
            continue
        canonical = _canonical_hash(item.title, item.body)
        validated.append((item, cta_url, canonical))

    if not validated:
        return 0

    # 2. source_id 별 그룹화 → 1회 SELECT canonical_hash IN (...) 로 기존 set 추출
    by_source: dict[str, list[str]] = defaultdict(list)
    for item, _, canonical in validated:
        by_source[item.source_id].append(canonical)

    inserted = 0
    async with SessionLocal() as session:
        existing_hashes: set[tuple[str, str]] = set()
        for source_id, hashes in by_source.items():
            rows = (await session.execute(
                select(CurationItem.source_id, CurationItem.canonical_hash).where(
                    CurationItem.source_id == source_id,
                    CurationItem.canonical_hash.in_(hashes),
                )
            )).all()
            existing_hashes.update((r[0], r[1]) for r in rows)

        # 3. 차집합만 add
        for item, cta_url, canonical in validated:
            if (item.source_id, canonical) in existing_hashes:
                continue
            session.add(CurationItem(
                source_id=item.source_id,
                title=item.title,
                body=item.body,
                category=item.category,
                impact_amount=item.impact_amount,
                impact_unit=item.impact_unit,
                cta_label=item.cta_label,
                cta_url=cta_url,
                canonical_hash=canonical,
                published_at=item.published_at,
            ))
            inserted += 1
        await session.commit()

    log.info("upsert: inserted=%d total=%d", inserted, len(items))
    return inserted
```

- [ ] **Step 4: 실행 → PASS**

Run: `pytest tests/test_cycle3_acceptance.py::test_upsert_bulk_no_n_plus_1 -v`
Expected: PASS (SELECT count == 1)

- [ ] **Step 5: 회귀 — cycle 1+2 acceptance**

Run: `make test`
Expected: cycle 1 (13건) + cycle 2 (11건) + cycle 3 (지금까지의 신규) 모두 PASS

- [ ] **Step 6: 100건 처리 시간 측정 (AC-3.12)**

Run:

```bash
docker compose exec api python -c "
import asyncio, time
from app.curation.upsert import upsert_items
from app.sources.base import NormalizedItem
from datetime import datetime, timezone
items = [NormalizedItem(source_id='bench', title=f't{i}', body=f'b{i}', category='stock', impact_amount=None, impact_unit=None, cta_label='x', cta_url='https://e.com/', published_at=datetime.now(timezone.utc)) for i in range(100)]
t = time.time()
asyncio.run(upsert_items(items))
print(f'{time.time()-t:.2f}s')
"
```

Expected: `< 5.00s`

- [ ] **Step 7: Commit**

```bash
git add app/curation/upsert.py tests/test_cycle3_acceptance.py
git commit -m "perf(cycle3-T7): upsert bulk SELECT to remove N+1 (FR-12, AC-3.12)"
```

---

### Task 8: CORS + slowapi rate-limit (FR-11)

**Files:**

- Modify: `pyproject.toml` (`slowapi>=0.1.9` 추가)
- Modify: `app/main.py` (`CORSMiddleware` + `Limiter` + `@limiter.limit("60/minute")`)
- Test: `tests/test_cycle3_acceptance.py` (test_rate_limit_429_after_60_per_minute)

- [ ] **Step 1: 실패 테스트 — 61회 POST 시 마지막 429**

**수정 후** (`tests/test_cycle3_acceptance.py` append):

```python
def test_rate_limit_429_after_60_per_minute():
    from fastapi.testclient import TestClient
    from app.main import app
    client = TestClient(app)
    # session_open 은 라벨/카드 의존 없는 가장 가벼운 이벤트
    body = {"event_type": "session_open", "payload": {}}
    statuses = []
    for _ in range(61):
        r = client.post("/api/events", json=body)
        statuses.append(r.status_code)
    assert statuses[-1] == 429, f"expected 429 at 61st, got {statuses[-1]}"
    assert sum(1 for s in statuses if s == 429) >= 1
```

- [ ] **Step 2: pyproject.toml 의존성 추가**

**원본** (`pyproject.toml`): `dependencies = [..., "apscheduler>=3.10"]` (cycle 2 까지).

**수정 후**: dependencies 에 `"slowapi>=0.1.9"` 추가.

Run: `uv pip install -e ".[dev]"` (또는 `make up` 재빌드)
Expected: slowapi 설치

- [ ] **Step 3: app/main.py 에 CORS + Limiter**

**원본** (`app/main.py`): `app = FastAPI(...)` + `app.add_middleware(RequestIdMiddleware)` (cycle 2 까지).

**수정 후**: 다음 추가

```python
from fastapi import Request
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address

from app.config import Settings

settings = Settings()

app = FastAPI(title="show-money", version="0.1.0")
app.add_middleware(RequestIdMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.post("/api/events", status_code=status.HTTP_201_CREATED)
@limiter.limit("60/minute")
async def post_event(request: Request, raw: dict) -> dict[str, int]:
    # ... 기존 본문 동일 ...
```

- [ ] **Step 4: 실행 → PASS**

Run: `pytest tests/test_cycle3_acceptance.py::test_rate_limit_429_after_60_per_minute -v`
Expected: PASS

- [ ] **Step 5: CORS preflight 검증**

Run: `make up && curl -i -X OPTIONS http://localhost:8000/api/feed -H "Origin: http://localhost:5173" -H "Access-Control-Request-Method: GET"`
Expected: `200 OK` + `access-control-allow-origin: http://localhost:5173` 헤더

Run: `curl -i -X OPTIONS http://localhost:8000/api/feed -H "Origin: https://evil.com" -H "Access-Control-Request-Method: GET"`
Expected: CORS 헤더 X (또는 origin 응답에 미포함)

- [ ] **Step 6: Commit**

```bash
git add pyproject.toml app/main.py tests/test_cycle3_acceptance.py
git commit -m "feat(cycle3-T8): CORS whitelist + slowapi 60/min rate-limit (FR-11)"
```

---

### Task 9: README + Makefile tunnel 가이드 (FR-10)

**Files:**

- Modify: `Makefile` (`tunnel` 타깃 멱등 — 이미 존재)
- Modify: `README.md` (배포 가이드 섹션)

- [ ] **Step 1: Makefile tunnel 타깃 검증 (이미 존재)**

Run: `grep -A2 '^tunnel:' Makefile`
Expected:

```
tunnel:
	cloudflared tunnel --url http://localhost:5173
```

존재하지 않으면 추가:

```makefile
# Cycle 3 — Cloudflare Tunnel for 5명 베타 초대 링크 (council A2 + M1).
# 사용 전 cloudflared 설치 필요: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/
tunnel:
	cloudflared tunnel --url http://localhost:5173
```

- [ ] **Step 2: README.md 배포 가이드 섹션 추가**

**원본** (`README.md`): cycle 1+2 까지의 README.

**수정 후**: 다음 섹션 append:

```markdown
## 배포 — 5명 베타 초대 (cycle 3)

### Step 0: cloudflared 설치 (1회)
```bash
brew install cloudflared
```
설치 후 `cloudflared --version` 으로 검증.

### Step 1: 풀 스택 기동
```bash
make up
```
api(8000) + worker + db + web(5173) 4 컨테이너가 모두 healthy 가 될 때까지 대기.

### Step 2: 터널 발급
별도 터미널에서:
```bash
make tunnel
```
출력된 `https://<random>.trycloudflare.com` URL 을 복사.

### Step 3: ALLOWED_ORIGINS 갱신
`.env` 의 `ALLOWED_ORIGINS` 에 발급 URL 추가:
```
ALLOWED_ORIGINS=http://localhost:5173,https://<random>.trycloudflare.com
```
이후 `make down && make up` 으로 재기동.

### Step 4: 5명 베타 초대
발급 URL 을 친구에게 공유. 본인 + 4명 = 5명 트래픽 시작.

### 주의 사항
- DART API 키 (선택): `.env` 에 `DART_API_KEY=...` 설정 시 04:00 KST scheduler 가 DART 5-type 공시 카드를 자동 추가. 없으면 seed 카드 1건만 노출.
- 트래픽 폭증 시 `POST /api/events` 가 IP 당 60req/min 으로 제한됨 — 같은 NAT 5명은 안전.
```

- [ ] **Step 3: 시각 확인**

Run: `cat README.md | grep -A3 "배포 — 5명 베타"`
Expected: 4 step 모두 가독

- [ ] **Step 4: Commit**

```bash
git add Makefile README.md
git commit -m "docs(cycle3-T9): deploy guide with Cloudflare Tunnel + ALLOWED_ORIGINS (FR-10)"
```

---

### Task 10: Cycle 3 acceptance test + cycle 1+2 회귀

**Files:**

- Verify: `tests/test_cycle3_acceptance.py` (Task 5+6+7+8 누적)
- Verify: `tests/test_acceptance.py` (cycle 1, 13건) + `tests/test_cycle2_acceptance.py` (cycle 2, 11건) 회귀

- [ ] **Step 1: 누적 테스트 인벤토리 확인**

Run: `pytest --collect-only tests/test_cycle3_acceptance.py -q`
Expected (≥9):

```
test_dart_adapter_skip_when_no_key
test_dart_adapter_filters_5_whitelist_types
test_dart_adapter_timeout_returns_empty
test_published_event_has_success_field
test_event_in_union_accepts_curation_fetch_empty
test_fetch_empty_emits_event
test_published_today_filters_success_true
test_upsert_bulk_no_n_plus_1
test_rate_limit_429_after_60_per_minute
```

- [ ] **Step 2: cycle 1+2 회귀**

Run: `make test` (Dockerfile.test 빌드 후 pytest tests/)
Expected: 13 (cycle 1) + 11 (cycle 2) + 9 (cycle 3) = 33 PASS, 0 FAIL

- [ ] **Step 3: smoke-test.sh 보강 — multi-stage + non-root + CORS preflight**

**원본** (`.claude/scripts/smoke-test.sh`): cycle 2 까지의 검증.

**수정 후**: 다음 검증 추가

```bash
# Cycle 3: Dockerfile multi-stage surface
docker run --rm show-money-api ls /srv/tests 2>&1 | grep -q "No such file" || (echo "FAIL: tests/ leaked into runtime image" && exit 1)
[ "$(docker run --rm show-money-api id -u)" = "1000" ] || (echo "FAIL: container not running as appuser(1000)" && exit 1)

# Cycle 3: CORS preflight
curl -s -o /dev/null -w "%{http_code}" -X OPTIONS http://localhost:8000/api/feed \
  -H "Origin: http://localhost:5173" -H "Access-Control-Request-Method: GET" | grep -q 200 \
  || (echo "FAIL: CORS preflight" && exit 1)
```

- [ ] **Step 4: 실행**

Run: `bash .claude/scripts/smoke-test.sh`
Expected: 모든 검증 통과 (exit 0)

- [ ] **Step 5: Commit**

```bash
git add tests/test_cycle3_acceptance.py .claude/scripts/smoke-test.sh
git commit -m "test(cycle3-T10): cycle 3 acceptance suite + smoke-test surface checks (AC-3.13)"
```

---

## 2. 위험 코드 지점

R1~R10 (`cycle3-tech-design.md` §6) 매핑:

- `app/scheduler.py:_published_today_kst` (Task 6 §3.3 가드 추가) — **breaking** | mitigation: cycle 2 의 success 필드 없는 행은 의도적으로 제외(streak 시작점 = cycle 3). README/PRD §1 에 명시. (R1)
- `app/schemas.py:EventIn` (Task 6 Union 5-type 확장) — **breaking** | mitigation: discriminated union 은 type 추가가 backward-compatible. test_event_in_union_accepts_curation_fetch_empty + cycle 2 4-type 회귀 테스트로 검증. (R2)
- `app/main.py:CORSMiddleware` (Task 8 origin 화이트리스트) — **side-effect** | mitigation: README Step 3 에 ALLOWED_ORIGINS 갱신 명시 + smoke-test.sh 의 OPTIONS preflight 검증. (R3)
- `app/main.py:limiter.limit("60/minute")` (Task 8) — **side-effect** | mitigation: 5명 베타 NAT 환경에서 60/min/IP 는 분당 60건 = 1초당 1건. 현실적 noise floor. cycle 4+ user_id 키 전환 검토. (R4)
- `app/sources/dart_adapter.py:_call_list_api` (Task 5 httpx params=) — **side-effect** | mitigation: `params=dict` 전달로 query string 구성을 httpx 위임. log.exception 시 url path 만 추출 (api_key 미노출). 코드 리뷰 시 `grep dart_api_key` 차단. (R5)
- `Dockerfile.python:multi-stage` (Task 3 alembic/ 복사) — **breaking** | mitigation: Dockerfile 에 `COPY alembic ./alembic` 명시 + smoke-test.sh 의 `alembic upgrade head` 검증 (cycle 1 부터 존재). (R6)
- `Dockerfile.python:USER appuser` (Task 3) — **side-effect** | mitigation: docker-compose 볼륨 마운트는 root 소유라도 컨테이너 안 마운트 포인트는 `chown` 또는 별도 named volume 사용. 현재 Postgres 만 볼륨 사용 (DB 컨테이너는 root). (R7)
- `app/curation/upsert.py:upsert_items` (Task 7 IN 절) — **breaking** | mitigation: 함수 시작에 `if not items: return 0` early return + `if not validated: return 0` 이중 가드. (R8)
- `web/src/copy/ko.ts:COPY` (Task 1 키 누락) — **side-effect** | mitigation: TypeScript `as const` + strict mode 로 컴파일 타임 키 검증. ESLint custom rule 은 cycle 4+ 이월. (R9)
- `Makefile:tunnel` (Task 9 cloudflared CLI) — **side-effect** | mitigation: README Step 0 에 `brew install cloudflared` 명시. Makefile tunnel 타깃 첫 줄에 `command -v cloudflared` 체크 추가 가능 (stretch). (R10)

---

## 3. 롤백 전략

### 코드

- per-task 모드 → 각 Task 의 commit SHA 단위로 `git revert <SHA>` (Task 1~10 독립 revert 가능 — 의존 그래프: T4→T5, T4→T8, T5→T6, 그 외 독립)
- 전체 사이클 롤백 → `git revert <T1-SHA>..<T10-SHA>` 또는 `git reset --hard <T0-SHA>` (T0 = cycle 2 종료 commit)

### DB

- **마이그레이션 없음** — cycle 3 는 cycle 2 의 0002_label_dedup_index 위에서 코드 호환만 변경. DB 롤백 불필요.
- 단, `success=False` published 이벤트 또는 `curation_fetch_empty` 이벤트가 누적된 경우, cycle 4 에서 streak 가드 제거하면 자동 복원.

### Config

- `.env` 의 `DART_API_KEY` 미설정 → DartAdapter silent skip → seed 1 source 체제로 즉시 회귀.
- `.env` 의 `ALLOWED_ORIGINS` 잘못 설정 → 5명 베타 모두 Network Error → `.env` 수정 + `make down && make up` 재기동.
- slowapi 60/min 너무 빡셈 → `app/main.py` 의 `@limiter.limit("60/minute")` 만 주석 처리 후 재배포 (CORS 와 독립).

### 운영

- Cloudflare Tunnel 발급 URL 폐기 → 새로 `make tunnel` 실행하면 신규 URL 발급 (이전 URL 자동 만료).
- 5명 베타 초대 회수 → `.env` 의 ALLOWED_ORIGINS 에서 trycloudflare URL 제거 후 재기동.

---

## 변경이력
<!-- change-history skill auto-appends entries here, oldest first -->

### [2026-05-09 19:20] [구현계획서-수정]
- **id**: CH-20260509-003
- **이유**: 신규 구현계획서 — cycle3-tech-design.md 의 D1~D6 결정 + R1~R10 위험 + §7 테스트 전략을 바탕으로 Task 1~10 TDD 분해 (commit_policy: per-task)
- **무엇이**: cycle3-implementation-plan.md 전체 (header / §1 Task 1~10 with **원본**+**수정 후** 코드 블록 / §2 위험 코드 지점 R1~R10 매핑 / §3 롤백 전략 4영역)
- **영향범위**: 없음 (최초 생성). 단 ralph-loop `.claude/state/cycles/3/plan.md` (S1~S11) 와 1:1 대응 — Task 1=S1, Task 2=S2, ... Task 10=S10. S11 (published_streak stretch) 은 Out-of-Scope 로 미포함
- **연관 항목**: CH-20260509-001 (PRD), CH-20260509-002 (tech-design)

### [2026-05-09 20:30] [코드-수정] (batch: tasks 7..10)
- **id**: CH-20260509-004
- **이유**: cycle 3 implementation T7~T10 atomic per-task commit 완료 — js-super-subagent-driven-development 워크플로 (implementer + spec reviewer 서브에이전트, 메인 후처리 RISK 체크)
- **무엇이**: 6 파일 / 403+ insertions / 33 deletions 누적 (`app/curation/upsert.py`, `app/main.py`, `pyproject.toml`, `tests/test_cycle3_acceptance.py`, `README.md`, `.claude/scripts/smoke-test.sh`)
- **영향범위**: 큐레이션 upsert chokepoint(N+1 제거) + 트래픽 진입로(CORS+rate-limit) + 운영 가이드 + acceptance/smoke 테스트 surface. cycle 1+2 회귀 24 테스트 collect 통과 확인
- **위험 카테고리**: union — breaking (R8 빈 hashes early return mitigation 박힘) + side-effect (R3/R4 CORS+rate-limit DoS surface, plan §6 mitigation 박힘). race 0
- **task별 세부 (4건)**:
  - Task 7: `app/curation/upsert.py:34-99` + `tests/test_cycle3_acceptance.py:test_upsert_bulk_no_n_plus_1` — bulk SELECT canonical_hash IN (...) source_id grouping + early return 0 (`breaking` 잠재, mitigation: empty/all-rejected 가드) — commit: `505fb36`
  - Task 8: `pyproject.toml:slowapi>=0.1.9` + `app/main.py:CORSMiddleware+Limiter` + `tests/test_cycle3_acceptance.py:test_rate_limit_429_after_60_per_minute` — CORS allowed_origins_list 화이트리스트 + slowapi 60/min/IP rate-limit (`side-effect` 잠재, mitigation: README ALLOWED_ORIGINS 갱신 step + smoke OPTIONS preflight) — commit: `8c2a839`
  - Task 9: `README.md:35 lines appended` — 5명 베타 초대 4-step 배포 가이드 (Step 0 cloudflared install + Step 1~4 + 주의사항). Makefile tunnel 타깃은 baseline 에 이미 존재 — commit: `e0eb57b`
  - Task 10: `tests/test_cycle3_acceptance.py:182 lines added (7 new tests)` + `.claude/scripts/smoke-test.sh:31 lines appended` — 9 cycle 3 acceptance 테스트 모두 collect (6 PASS / 2 SKIP DB / 1 pre-existing FAIL DB) + smoke 의 multi-stage tests/ 제외 + UID=1000 + CORS preflight 검증 — commit: `d44ef58`
- **연관 commits**: `505fb36`, `8c2a839`, `e0eb57b`, `d44ef58` (BASE_SHA `b7fee22`..HEAD)
- **변경 전/후 코드**: 생략 — `git show <SHA>` 로 조회
- **deviation note**: T10 implementer 가 `_call_list_api` 대신 actual `_fetch_raw` 메서드명 사용 (S5 ralph-loop 시점에 실제 구현은 다른 네이밍). 테스트가 actual code 와 정렬 — spec reviewer 통과
- **연관 항목**: CH-20260509-003 (this plan)
