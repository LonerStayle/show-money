# Cycle 3 — SPEC (DRAFT)

생성일: 2026-05-09T08:00:00Z
입력: ideas.md (cycle 3, real persona dispatch)
auto-freeze: ✅ (`.claude/config/spec-auto-freeze.flag` 존재)

---

## 0. 사이클 3 핵심 약속

> **cycle 2 측정 인프라 위에 (DART OpenAPI 어댑터 + Dockerfile multi-stage 보안 + ko.ts 카피 모듈 + Cloudflare Tunnel 배포) 4 축을 얹어 5명 베타 트래픽 누적을 시작 가능하게 한다.**

cycle 3 본질 = **실사용자 트래픽 입구 + 콘텐츠 다양화**. cycle 4+ 는 LLM 요약 / 라벨 모수 누적 / STOP 도달.

---

## 1. 채택 (★★★ 합의 + ★★ 핵심)

| ID | 항목 | 출처 | 채택 사유 |
|----|------|------|-----------|
| A2+A3 | Dockerfile multi-stage (builder/runtime 분리, non-root `appuser` UID 1000, tests/ 제외) + DART_API_KEY env-only + .gitignore 가드 | ideas R3 #1 | 사용자 트래픽 직전 보안/성능 surface 정리 필수 |
| M3+A1+Q1+Q2+Q3 | DartAdapter (5 type 화이트리스트, 단일 클래스 + 메서드 분할, timeout 이중 가드, items_count==0 시 fetch_empty 이벤트, success: bool 페이로드) | ideas R3 #2 | cycle 3 핵심 — published streak 측정 시작 |
| B1-B5+D1 | `web/src/copy/ko.ts` 9 키 + 컴포넌트 키 참조 + 헤더 / CTA / 빈상태 / 에러 / seed 카피 갱신 + `docs/copy-guide.md` | ideas R3 #3 | 사용자 노출 카피 단일화 + 톤 일관 |
| M1+P2 | Cloudflare Tunnel `make tunnel` + README 배포 가이드 | ideas R3 #4 | 5명 베타 트래픽 진입로 |
| A4 | CORS 화이트리스트 (고정 origin) + slowapi rate-limit (events POST 60req/min) | ideas R3 #5 | 트래픽 도입 보안 layer |
| Q5 | `upsert_items` bulk SELECT canonical_hash IN (...) 1회 + bulk insert | ideas R3 #6 | DART 100+ 건 N+1 차단 |

## 1-S. Stretch

| ID | 항목 |
|----|------|
| M5+D3 | `published_streak` SQL view + 헤더 노출 (streak ≥ 3 가드) |
| T2 | 성능 측정 httpx 벤치마크 스크립트 |
| F14 | 좁은 화면(320px↓) footer flex-wrap |
| H5 | Toast 큐 (multi-card race) |
| T3 | 네트워크 격리 자동 테스트 |
| T4-2 | 0002 alembic downgrade 실행 검증 |

## 2. Drop / 보류 (cycle 4+)

| 항목 | 이유 |
|------|------|
| M2 신규 방문자 온보딩 CTA | 5명 환경 noise — 자연스러운 카드 클릭 유도가 적정 |
| M4 LLM A/B 플래그 | LLM 도입은 cycle 4 GPM |
| A1 3 레이어 분리 (DartClient/Filter/Normalizer) | 1번 사용 — 3번 룰 미충족, cycle 4 RSS 합류 시 |
| A5 LLM 요약 | cycle 4 |
| Q4 MAX_ITEMS_PER_RUN | LLM 부재 시 비용 폭주 X |
| H6/H7/H8/H9 | cycle 4 인프라 정리 |
| F15 (이미 본 사이클 A2 로 흡수) | — |
| F16 worker 단독 실행 의존 분리 | cycle 4 CI 합류 시 |
| F17 alembic env.py 우선순위 | cycle 4+ |
| impact_unit / canonical_hash NOT NULL | cycle 4 |
| 정부24 / KOSIS / OAuth | cycle 5+ |
| A4 분기 온보딩 / D3 익명 미리보기 | cycle 5+, anonymous 데이터 충분 후 |

---

## 3. 사용자 시나리오

### S1 — 새 베타 사용자 (Cloudflare Tunnel URL 진입)
- 트리거: 친구가 보낸 `https://<random>.trycloudflare.com` 링크 클릭
- 흐름:
  1. localStorage `anon_<32hex>` 발급 + `session_open` 1회 emit
  2. 헤더 "오늘, 돈이 되는 정보" 표시
  3. 카드 1+ 건 표시 — seed 1건 + DART 5 type 중 오늘 발행된 카드들
  4. 카드별 카테고리 배지 (헤더) + 임팩트 + 제목 + 라벨 3 버튼 + Primary CTA
  5. 👍 클릭 → `feedback_label` 이벤트, 같은 세션 두 번째 동일 라벨 → 409 + "이미 평가했어요"
  6. CTA 클릭 → `curation_item_click` (cta_url payload) + 외부 링크 새 탭
- 기대 결과: session + label + click 이벤트 누적 → DAU/유용함/행동전환 측정 시작

### S2 — DART API 장애 시나리오
- 트리거: APScheduler 04:00 KST job 발화 시 DART 응답 timeout / 429 / schema 변경
- 흐름:
  1. timeout: `httpx.AsyncClient(timeout=10)` + `asyncio.wait_for(timeout=15)` 둘 중 하나가 fail → log.exception + `success=false` published 이벤트 emit
  2. items_count==0: `curation_fetch_empty` 별도 이벤트 + log warning
  3. 429: per-call try/except, success=false, catch-up 시 마지막 success=true 만 신뢰
- 기대 결과: 워커 죽지 않음, streak 측정 정확성 (failure 누적 포함 여부 명확)

### S3 — 운영자 빌드 검증
- 트리거: `docker compose build api worker`
- 흐름:
  1. `Dockerfile.python` builder stage = uv install
  2. runtime stage = slim + non-root `appuser` + app/alembic/seeds + tests/ 미포함
  3. `docker run api ls /srv/tests` → No such file
  4. `docker run api id -u` → 1000 (non-root)
- 기대 결과: 프로덕션 surface 축소 + 권한 제한

---

## 4. Acceptance Criteria

- [ ] **AC-3.1** `Dockerfile.python` multi-stage. runtime image 에 `tests/` 디렉토리 미포함. `id -u` = 1000 (`appuser`).
- [ ] **AC-3.2** `DART_API_KEY` 미설정 시 DartAdapter silent skip + log.warning. `.gitignore` 에 `.env` 명시. `.env.example` 에 placeholder 만.
- [ ] **AC-3.3** `app/sources/dart_adapter.py` `DartAdapter(SourceAdapter)`. fetch() 가 5 type 화이트리스트 (자사주_매입 / 배당 / 무상증자 / 합병 / 신사업) 만 NormalizedItem 으로 변환. 그 외 type skip.
- [ ] **AC-3.4** DART API 호출 시 `httpx.AsyncClient(timeout=10.0)` + `asyncio.wait_for(timeout=15)` 이중 가드. timeout 발생 시 ERROR 로깅 + 빈 list 반환.
- [ ] **AC-3.5** `scheduler.run_daily_jobs` per-adapter try/except. items_count==0 시 `curation_fetch_empty` event_type 1회 emit (payload: source_id).
- [ ] **AC-3.6** `CurationItemPublishedPayload` 에 `success: bool` 필드 추가. catch-up `_published_today_kst` 가 `success=true` 인 행만 카운트.
- [ ] **AC-3.7** `web/src/copy/ko.ts` 9 키 (`HEADER_TITLE`, `EMPTY_STATE_BODY`, `ERROR_BODY`, `ERROR_RETRY`, `CTA_FALLBACK`, `LABEL_USEFUL`, `LABEL_USELESS`, `LABEL_KNOWN`, `IMPACT_PLACEHOLDER`). 모든 컴포넌트가 키 참조 (문자열 리터럴 직접 사용 금지).
- [ ] **AC-3.8** 헤더 "오늘, 돈이 되는 정보" / 빈상태 "아직 오늘의 인사이트가 없어요 — 워커가 수집 중이에요." / 에러 "연결에 문제가 생겼어요. 잠시 후 다시 시도해주세요." / seed CTA "지금 신청하기 →" 갱신.
- [ ] **AC-3.9** `docs/copy-guide.md` 1 page 작성 — 어휘 / 톤 / 형식 / 이모지 1-rule.
- [ ] **AC-3.10** `Makefile` `tunnel` 타깃 (cloudflared 명령) + `README.md` 배포 가이드 섹션.
- [ ] **AC-3.11** FastAPI `CORSMiddleware` 화이트리스트 origin (env `ALLOWED_ORIGINS` 콤마 구분) + `slowapi` rate-limit `POST /api/events` 60req/min/IP.
- [ ] **AC-3.12** `app/curation/upsert.py` 가 source_id 별 한 번의 `SELECT canonical_hash IN (...)` 으로 기존 set 조회 후 차집합만 bulk add. 100+ 건 처리 시간 < 5s 로컬 docker.
- [ ] **AC-3.13** cycle 1+2 acceptance (`tests/test_acceptance.py` + `tests/test_cycle2_acceptance.py`) 모두 회귀 통과 (코드 호환).

---

## 5. 비기능 요구

| 영역 | 기준 |
|------|------|
| 성능 | DART fetch + upsert 100건 < 5s. INSERT p95 < 50ms 유지. |
| 보안 | A3 (.env gitignore + non-root + key env-only) + A4 (CORS+rate-limit). DART API 키 절대 코드/로그 노출 X |
| 접근성 | ko.ts 카피로 일관성. cycle 2 aria-pressed/role 유지 |
| 관측 | request_id middleware (cycle 1) + DART 호출별 log + curation_fetch_empty 별도 이벤트 |
| 회귀 | cycle 1+2 acceptance 13+11 = 24 테스트 코드 호환. 실행 manual |

---

## 6. 측정 지표 가설

| 지표 | baseline (cycle 2 종료) | cycle 3 기대 | 측정 |
|------|------------------------|--------------|------|
| DAU | 0 | ≥ 1 일 1회 (개발자 본인 + 친구 1) | session_open distinct user_id |
| 유용함 비율 | 모수 0 | 모수 ≥ 5 (5명 × 1+ 클릭) | feedback_label SQL |
| cta_click 누적 | 0 | ≥ 5 (STOP 조건) | curation_item_click count |
| 7일 발행 streak | 0 | 1 (cycle 3 종료일 시작) | curation_item_published success=true |
| DART API 성공률 | n/a | ≥ 90% | per-day success vs total ratio |

---

## 7. UI Spec

### 7.1 변경

- **헤더**: `<h1>show-money</h1>` 서비스명만 + `<p class="subtitle">오늘, 돈이 되는 정보</p>` 두 줄. 또는 단일 `<h1>` 안에 inline 분리.
- **카드 헤더 카테고리 배지**: cycle 2 그대로. ko.ts 의 `CATEGORY` dict (예: `government_grant: "정부 지원금"`) 참조.
- **빈상태**: "아직 오늘의 인사이트가 없어요 — 워커가 수집 중이에요." + 새로고침 버튼.
- **에러**: "연결에 문제가 생겼어요. 잠시 후 다시 시도해주세요." + 재시도 버튼. (HTTP 코드 노출 X — cycle 1 fix 유지)
- **CTA 라벨**: ko.ts `CTA_FALLBACK = "지금 신청하기 →"`. seed JSON 의 `cta_label` 도 동일하게 갱신.

### 7.2 stretch — published_streak 노출

streak ≥ 3 일 때 헤더 우측 작은 회색 텍스트 `"N일 연속 발행"`. streak < 3 미표시.

### 7.3 컴포넌트 변경

- `App.tsx` 헤더 / 빈상태 / 에러 카피 → `import { COPY } from "./copy/ko"` 키 참조
- `CurationCard.tsx` 라벨 카피 + placeholder + CATEGORY → ko.ts 참조
- 새 `web/src/copy/ko.ts` 모듈

---

## 8. 데이터 모델 변경

신규 alembic migration 없음. 단:
- `schemas.CurationItemPublishedPayload` 에 `success: bool = True` 필드 추가
- `schemas.CurationFetchEmptyPayload` 신규 (source_id) — 또는 기존 published payload 의 `success=False` + `items_count=0` 으로 표현 가능. **결정**: success 필드 만으로 표현 (신규 type 추가 안 함).

`scheduler.py` catch-up:
```python
async def _published_today_kst() -> bool:
    ...
    .where(
        Event.event_type == "curation_item_published",
        Event.payload["success"].astext == "true",  # 신규 가드
        Event.occurred_at >= start.astimezone(timezone.utc),
    )
```

---

## 9. 컴포넌트 경계 (cycle 3 추가)

```
app/
  sources/
    base.py           # cycle 2
    seed_adapter.py   # cycle 2
    dart_adapter.py   # cycle 3 신규 (단일 클래스 + 메서드 분할)
  curation/
    upsert.py         # cycle 3: bulk SELECT 변경
  middleware.py       # cycle 1 + cycle 3: CORS + rate-limit 추가
  schemas.py          # cycle 3: CurationItemPublishedPayload.success
  scheduler.py        # cycle 3: catch-up success 가드 + curation_fetch_empty emit

web/
  src/copy/ko.ts      # cycle 3 신규
docs/
  copy-guide.md       # cycle 3 신규

Dockerfile.python     # cycle 3: multi-stage rewrite
.gitignore            # cycle 3: .env 명시 (이미 존재 시 확인)
.env.example          # cycle 3: DART_API_KEY placeholder + ALLOWED_ORIGINS 추가
Makefile              # cycle 3: tunnel 타깃 추가
README.md             # cycle 3: 배포 가이드 섹션
```

---

## 10. auto-freeze (다음 tick 자동 진입)

`.claude/config/spec-auto-freeze.flag` 존재 → 다음 ralph-tick 이 `cycles/3/spec-frozen.flag` 자동 생성 + IMPLEMENT 진입.

위 spec 의 의문 시 사용자가 수동 개입 (수정 후 phase=SPEC 으로 되돌리기) 권고.
