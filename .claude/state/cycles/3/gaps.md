# Gap Analysis — cycle 3

작성일: 2026-05-09T13:50:00Z
방법: PM 시각 spec.md (frozen 08:01Z) vs 실제 산출물 1:1 대조 (메인 종합)

---

## 1. AC-3.1 ~ AC-3.13 vs 산출물

| AC | 산출물 | gap |
|----|--------|-----|
| AC-3.1 Dockerfile multi-stage | `Dockerfile.python` builder/runtime + appuser UID 1000 + tests/ 제외 (S3) | 없음 |
| AC-3.2 DART_API_KEY silent skip | `dart_adapter.py:fetch` `if not self.api_key` early return + log.warning | 없음 |
| AC-3.3 5-type whitelist | `DART_TYPE_TEMPLATES` 5종 + `_normalize` 필터 | 없음 |
| AC-3.4 timeout 이중 가드 | `httpx.AsyncClient(timeout=10.0)` + `asyncio.wait_for(timeout=15)` | 없음 |
| AC-3.5 curation_fetch_empty 이벤트 | `scheduler.run_daily_jobs` per-adapter try/except + emit (H2 fix 후 published 우선 + fetch_empty best-effort) | 없음 |
| AC-3.6 success bool + catch-up 가드 | `CurationItemPublishedPayload.success: bool` + `_published_today_kst` `success=true` 가드 | 없음 |
| AC-3.7 ko.ts 9 키 | `web/src/copy/ko.ts` 9 키 + CATEGORY 모두 export, 컴포넌트 키 참조 | 없음 |
| AC-3.8 카피 갱신 | 헤더/빈상태/에러 갱신 + seed CTA "정보 확인하기 →" (C1 fix 후 약속 정렬) | 없음 |
| AC-3.9 copy-guide.md | 4 섹션 (어휘/톤/형식/이모지 1-rule) | 없음 |
| AC-3.10 Makefile tunnel + README | `Makefile:tunnel` + `README.md` 5명 베타 4-step 가이드 | 없음 |
| AC-3.11 CORS + slowapi 60/min | `CORSMiddleware allowed_origins_list` + `Limiter 60/minute` on POST /api/events | 없음 |
| AC-3.12 upsert bulk SELECT | source_id 별 1회 SELECT IN (...) + batch dedup (H1 fix) | 없음 |
| AC-3.13 cycle 1+2 회귀 | 23 tests collect (import 깨짐 X). 실 실행은 사용자 `make test` 환경 의존 | **사용자 검증 필요 (CHECKLIST 처리)** |

→ **AC critical gap: 0** (AC-3.13 은 CHECKLIST 단계 사용자 환경 의존)

---

## 2. spec §6 측정 지표 vs 운영자 조회 가능성

| 지표 | 코드 박힘 | 조회 도구 | gap |
|------|----------|-----------|-----|
| DAU (`session_open` distinct user_id) | ✅ `session.ts` localStorage + write_event | 없음 (운영자 docker exec SQL) | V4 (cycle 4 이월) |
| 유용함 비율 (`feedback_label`) | ✅ EventIn union + 24h dedup | 없음 (SQL) | V4 (cycle 4 이월) |
| cta_click 누적 (`curation_item_click`) | ✅ EventIn + payload | 없음 (SQL) | V4 (cycle 4 이월) |
| 7일 streak (`curation_item_published.success=true`) | ✅ catch-up 가드 + H2 fix 로 atomic emit | 헤더 노출 X (S11 stretch SKIPPED) | V3 (cycle 4 이월) |
| DART API 성공률 | ✅ success: bool 페이로드 | SQL/대시보드 X | V4 (cycle 4 이월) |

→ **funnel 코드는 닫혀있고 5개 지표 모두 수집 중**. 운영자 조회 도구 부재는 cycle 3 의 1주차 한정 docker exec SQL 로 해결 가능 — cycle 4 batch 로 `/api/stats` 또는 README SQL 4줄 추가 합의.

---

## 3. STOP 조건 (CLAUDE.md) vs cycle 3 종료 시점

| STOP 조건 | 진척 | 충족? |
|-----------|------|-------|
| 카드 ≥30 + 카테고리 ≥5 × ≥3건 | seed 1 + DART (키 설정 시 0~30) | ❌ — cycle 4 정부24/KOSIS 합류 후 |
| 외부 소스 어댑터 ≥3 | 2 (seed + DART) | ❌ — cycle 4 1개 더 |
| daily cron 1회 실행 성공 | APScheduler 인프라 박힘 + catch-up | ⚠️ — 사용자 docker compose 기동 시 자동 충족 (CHECKLIST 검증) |
| 모든 사이클 CHECKLIST PASS 누적 | cycle 1+2 PASS, cycle 3 진행 중 | ⚠️ — CHECKLIST 단계 결정 |
| 보안 게이트 통합 테스트 | events Pydantic 화이트리스트 + cta_url scheme + cycle 3 C2/C3 추가 | ✅ |
| e2e 시뮬레이션 (헤드리스 카드→라벨→CTA→events) | 미구현 | ❌ — cycle 4 |

→ **STOP 조건 6 중 1 ✅ / 2 ⚠️ (CHECKLIST/사용자) / 3 ❌**. project-stop-check 가 **CONTINUE → cycle 4** 판정 자연스러움.

---

## 4. cycle 4 이월 batch (council V1-V8 + 본 분석)

cycle 3 안에서 추가 fix 안 함. cycle 4 의 RESEARCH/IDEATION 입력으로 활용.

| ID | 항목 | 출처 | cycle 4 task 추정 |
|----|------|------|-------------------|
| V1 | `uv.lock` 생성 + CI `uv sync --frozen` | dev-security | 인프라 정리 task |
| V2 | `X-Forwarded-For` `trusted_proxies` 설정 | dev-security | reverse proxy 도입 시 |
| V3 | `published_streak` SQL view + 헤더 노출 | pm-metrics + spec S11 stretch | UI 보강 task |
| V4 | 운영자 집계 쿼리 / `/api/stats` 엔드포인트 | pm-metrics | 운영 도구 task |
| V5 | 라벨 버튼 눌린 상태 시각 피드백 | marketer | UX 보강 task |
| V6 | 사회적 증거 ("N명이 봤어요") | marketer | 카드 30건 누적 후 |
| V7 | anon user_id localStorage 시크릿 탭 오염 | pm-metrics | OAuth 도입 시 (cycle 5+) |
| V8 | QA 잔여 R1 (cycle 2 backward) / R2 (rate-limit CI) / R3 (single commit 롤백) / R4 (Dockerfile import 체인) / H4 (X-Forwarded-For = V2 중복) / H5 (KST race) | qa-edge-case + qa-regression | 잔여 hardening task |
| G1 | 외부 어댑터 ≥3 (정부24 또는 KOSIS) | STOP 조건 | cycle 4 핵심 task |
| G2 | 카드 30건 누적 (DART 적재 검증 + 추가 어댑터) | STOP 조건 | cycle 4 핵심 task |
| G3 | e2e 헤드리스 시나리오 (카드→라벨→CTA→events) | STOP 조건 | cycle 4 task |
| G4 | LLM 요약 / A/B 플래그 (spec §2 cycle 4+ 분류) | spec | cycle 4 ideation |

총 12 항목 → cycle 4 의 RESEARCH 입력 + IDEATION ranking → SPEC 동결.

---

## 5. critical gap 판정

**gap critical = cycle 3 안에서 fix 필요한 spec 미충족** = **0건**.

이유:
- AC-3.1~3.12: PASS (council 검증)
- AC-3.13: 사용자 환경 의존 — CHECKLIST 단계 처리
- §6 측정 funnel: 코드 박힘, 조회 도구만 V4 cycle 4 이월
- STOP 조건: cycle 4 의 본질적 일감

→ **phase=CHECKLIST 진입 가능**. 다음 ralph-tick 이 verify-loop-output 채점.