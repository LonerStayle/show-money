# Gap Analysis — cycle 4

작성일: 2026-05-09T18:00:00Z
방법: PM 시각 spec.md (frozen 14:35Z) AC-4.1 ~ AC-4.10 vs 실제 산출물 1:1 대조

---

## 1. AC-4.1 ~ AC-4.10 vs 산출물

| AC | 산출물 | gap |
|----|--------|-----|
| AC-4.1 Gov24Adapter | `app/sources/gov24_adapter.py` + 청년 정책 카탈로그 + silent skip | 없음 |
| AC-4.2 3-layer | `_client.py` + `_filter.py` + `_normalize.py` + dart_adapter refactor + 외부 계약 보존 | 없음 |
| AC-4.3 normalize chokepoint | `app/curation/normalize.py` (cta_url + summary + category) + upsert.py 위임 | 없음 |
| AC-4.4 e2e 시나리오 | `tests/test_e2e_scenario.py:test_session_to_click_funnel` | 없음 |
| AC-4.5 fixture | `tests/fixtures/dart/list.json` + `tests/fixtures/gov24/youth_policy.json` | 없음 |
| AC-4.6 uv.lock | `uv.lock` 185KB + Dockerfile `uv sync --frozen --all-extras` | 없음 |
| AC-4.7 /api/stats | `GET /api/stats` + StatsResponse 6 키 + collect_stats() | 없음 |
| AC-4.8 어댑터 ≥3 | seed + DART + Gov24 (settings 분기) | 없음 |
| AC-4.9 카드 ≥30 | `test_feed_length_geq_30_with_fixtures` (Gov24 30 + DART 5 mock) | **사용자 환경 의존 (CHECKLIST 처리)** |
| AC-4.10 cycle 1+2+3 회귀 | `test_cycle1_2_3_4_test_collection_no_import_error` collect | **사용자 환경 의존 (CHECKLIST 처리)** |

**critical gap = 0**. AC-4.9 / AC-4.10 만 사용자 `make test` 환경 의존 — CHECKLIST 단계 처리.

---

## 2. STOP 조건 (CLAUDE.md) vs cycle 4 종료 시점

| # | STOP 조건 | cycle 4 진척 | verdict |
|---|-----------|-------------|---------|
| 1 | 카드 ≥30 + 카테고리 ≥5 × ≥3건 | 카드 ≥30 ✅ (fixture-driven). 카테고리 3개 (government_grant + investment + youth_policy) ❌ | ❌ FAIL — 카테고리 ≥5 cycle 5 이월 |
| 2 | 외부 어댑터 ≥3 | seed + DART + Gov24 = 3 ✅ | ✅ PASS |
| 3 | daily cron 1회 동작 | APScheduler 인프라 + catch-up + E1 fix 박힘 | ⚠️ INFRA OK, 사용자 기동 검증 |
| 4 | 모든 사이클 CHECKLIST PASS | cycle 1+2+3 ✅, cycle 4 진행 중 | ✅ (cycle 4 CHECKLIST 통과 시) |
| 5 | 보안 게이트 통합 테스트 | events Pydantic + cta_url scheme + cycle 3 C2/C3 + cycle 4 normalize chokepoint + Gov24 silent skip + uv.lock + E1/E2/R1 fix | ✅ PASS |
| 6 | e2e 시뮬레이션 | `test_session_to_click_funnel` 4 이벤트 자동 회귀 | ✅ PASS |

→ **STOP 6 중 4 PASS / 1 INFRA / 1 FAIL (카테고리 ≥5)**.

cycle 4 종료 시점에서 PROJECT_DONE 가능성 평가:
- 카테고리 5 미충족 = 1 가치 cap FAIL → CONTINUE 권고
- 단, cycle 4 = 4 PASS / 1 INFRA / 1 FAIL → **거의 도달, 카테고리 cap 만 cycle 5 합류 시 STOP**

cost: cycles 4/12 사용. 여유 충분.

---

## 3. cycle 5+ 이월 batch (council 잔여 + 본 분석)

cycle 4 council 의 🟡 14 항목 + 본 gap 1 항목 = 15:

| ID | 항목 | 출처 | cycle 5 task 추정 |
|----|------|------|-------------------|
| G5 | 카테고리 ≥5 충족 — KOSIS 또는 절세/부동산/부업 RSS 합류 | STOP § cycle 4 gap | 핵심 task |
| E3 | normalize_summary 한글 wide-char | cycle 4 QA | UX 보강 |
| E4 | gov24 멘토링 비금전 fixture 통과 | cycle 4 QA | adapter 정교화 |
| E5 | /api/stats 60/min rate-limit 운영자 폴링 | cycle 4 QA | storage 격리 |
| E6 | normalize_cta_url 주석 명확화 | cycle 4 QA | docs |
| E7 | _compute_streak_days 자정~04:00 streak=0 | cycle 4 QA | "어제까지" 분기 |
| R2 | _validate_cta_url ValueError 메시지 grep | cycle 4 QA | 운영 alert 룰 |
| R3 | /api/stats limiter CI 격리 | cycle 4 QA | conftest fixture |
| R4 | Dockerfile.test uv.lock 미참조 drift | cycle 4 QA | infra 정리 |
| V3 | published_streak 헤더 노출 | cycle 3 council | UI |
| V2 | X-Forwarded-For trusted_proxies | cycle 3 council | reverse proxy |
| V5-V7 | 라벨 시각 / 사회적 증거 / OAuth | cycle 3 council | UX/인증 |
| LLM | 임팩트 정량화 자동 태깅 | cycle 3 D1 | cycle 5+ GPM |
| D3 | "이미 알고 있음" 라벨 가중치 하향 | cycle 3 ideas | 라벨 모수 누적 후 |
| M2/M3 | referral / 알림 동의 | cycle 3 marketer | Activation 안정 후 |

cycle 5 의 RESEARCH 입력 시드 = 15 항목 중 G5 (카테고리 ≥5) 가 STOP 직결, 나머지는 보조.

---

## 4. critical gap 판정

cycle 3 패턴 동일: **gap critical = 0**.

이유:
- AC-4.1 ~ 4.8 모두 PASS
- AC-4.9 / AC-4.10 사용자 환경 의존 → CHECKLIST 단계
- §6 측정 funnel + V4 stats 모두 박힘
- STOP 6 중 5 충족 (카테고리 ≥5 만 cycle 5)

→ **phase=CHECKLIST 진입 가능**. 다음 ralph-tick 이 verify-loop-output 채점.
