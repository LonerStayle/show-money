# Cycle 4 — IDEATION (발산형)

작성일: 2026-05-09T14:25:00Z
페르소나: pm-strategic + dev-architect + marketer-growth (3 dispatch) + 메인 합성
입력: cycles/4/research.md + cycles/3/gaps.md V/G

---

## 0. 4 핵심 질문 답변 (research.md §7)

| Q | 답 | 페르소나 | 강도 |
|---|----|---------|------|
| Q1. 정부24 카탈로그 | **청년 정책 (주거/금융/창업/취업 분산)** | pm-strategic ★★★ | 합의 (단 응답 카테고리 정확도 IDEATION 후 검증) |
| Q2. e2e 도구 | **pytest + httpx** | pm-strategic ★★★ + dev-architect 동의 | 합의 |
| Q3. V3 streak / V4 stats 합류 | **V4 stats 본 사이클, V3 streak cycle 5 이월** | pm-strategic ★★ + marketer-growth 동조 | 분할 |
| Q4. STOP 카테고리 ≥5 완화 | **유지 (해자)** — cycle 5 까지 연장 | pm-strategic ★★ | 합의 |

---

## 1. 채택 (★★★ 합의 + ★★ 핵심) — cycle 4 spec 후보

| ID | 항목 | 출처 | 채택 사유 |
|----|------|------|----------|
| **G1** | Gov24Adapter (청년 정책 카탈로그) — `app/sources/gov24_adapter.py` 신규 | research §1 + pm-strategic Q1 | STOP 어댑터 ≥3 직결 + 청년 페르소나 정합 + 카테고리 분산 |
| **A1** | 3-layer 추출 — `BaseSourceAdapter` 인터페이스 유지하면서 내부 (Client/Filter/Normalizer) 분리 | dev-architect | 2 어댑터 동시 동일 패턴 → 추상화 정당. cycle 5 RSS 합류 직전 부채 차단 |
| **a2** | `app/curation/normalize.py` 공통 모듈 — cta_url scheme + 요약 trim + category 매핑 단일 chokepoint | dev-architect | C2 fix(rcept_no) 이후 cta_url 검증 강화 → 단일 지점 보안 게이트 |
| **G3** | e2e 시나리오 — `tests/test_e2e_scenario.py` (pytest+httpx, session→feedback→click 4 이벤트 검증) | research §3 + pm + dev | STOP e2e 직결 + 기존 acceptance 패턴 정합 |
| **a3** | Fixture-based 외부 API 격리 — `tests/fixtures/{dart,gov24}/*.json` snapshot | dev-architect | e2e 결정성 + offline CI + DART_API_KEY 미설정 환경에서도 G2 카드 30 검증 가능 |
| **V1** | `uv.lock` + CI `uv sync --frozen` | research §4.1 + cycle 3 council | 5명 베타 트래픽 본격화 직전 빌드 안정성 |
| **V4** | `/api/stats` GET 엔드포인트 (DAU/유용함/cta_click/streak/dart_success_rate 5 지표 SQL 집계) | research §4.1 + marketer-growth Activation 측정 | 측정 인프라 — funnel drop 가시화. retention 분석 baseline |

## 1-S. Stretch (cycle 4 안에서 합류 옵션)

| ID | 항목 | 출처 | 가치/비용 |
|----|------|------|-----------|
| A2 | ADAPTER_REGISTRY dict + `enabled_adapters` settings 플래그 | dev-architect | 가치 中 / 비용 낮음. cycle 5 RSS 합류 시 의미 — pull-in 검토 |
| a1 | AdapterHealth 메트릭 (events 재사용, last_run/success_rate/item_count) | dev-architect | 가치 中 (V4 stats 와 동조) / 비용 낮음 |
| D4 | 출처 신뢰도 배지 (정부 공식 vs 커뮤니티) | pm-strategic | 가치 中 / 비용 낮음. 신뢰 자산 누적 |
| M1 | "오늘 카드 유효기간 D-day 카운트다운" (`expires_at` 필드 + 프론트 뱃지) | marketer-growth | 가치 高 / 비용 낮음 — Activation+Referral 동시. spec 추가 필요 |
| G2-stretch | DART_API_KEY 미설정 환경에서 카드 30 충족 — Gov24 단독 카탈로그 페이지네이션 검증 | research §2 | STOP 충족 보장 |

## 2. Drop / 보류 (cycle 5+)

| 항목 | 이유 |
|------|------|
| Playwright 헤드리스 e2e | dev YAGNI — pytest+httpx 충분. 실 브라우저 이슈 발견 후 도입 |
| V3 published_streak 헤더 노출 | marketer — streak 단독 효과 측정 어려움. cycle 5 측정 인프라 안정 후 |
| V2 X-Forwarded-For trusted_proxies | reverse proxy 도입 시점 |
| V5 라벨 버튼 시각 피드백 | UX 보강 — 모수 누적 후 |
| V6 사회적 증거 ("N명이 봤어요") | 데이터 누적 후 |
| V7 OAuth (anon localStorage 오염 해결) | 인증 도입 시점 |
| D1 LLM 임팩트 정량화 자동 태깅 (G4) | LLM 도입 별도 GPM. cycle 5+ |
| D3 "이미 알고 있음" 라벨 → 소스 가중치 하향 | 라벨 모수 누적 후 (cycle 5+) |
| M2 친구 초대 referral 링크 (`?ref=<user_id>`) | Activation 미완 상태 에서 Referral 낭비 — cycle 5+ |
| M3 주간 리포트 알림 동의 + 이메일/카카오 채널 | 인증 + 채널 정책 합의 후 |
| QA 잔여 V8 (R1 cycle 2 backward 명시 / R2 rate-limit CI 격리 / R3 single commit 롤백 / R4 Dockerfile import 체인 / H4 X-Forwarded-For = V2 / H5 KST race) | cycle 4 critical path 외 — cycle 5+ hardening batch |
| 카테고리 ≥ 5 STOP 완화 | pm 해자 보호 — cycle 5 까지 연장 |

---

## 3. 랭킹 (spec 입력)

cycle 4 STOP 직결 + 본질 정합 우선:

1. **G1** Gov24Adapter (청년 정책) — 어댑터 ≥3 + 카드 누적 핵심
2. **A1** 3-layer 추출 — G1 합류 시 부채 차단
3. **a2** normalize.py 공통 chokepoint — 보안 게이트 강화
4. **G3** e2e 시나리오 (pytest+httpx) — STOP e2e 직결
5. **a3** Fixture 격리 — G3 결정성 + offline CI
6. **V1** uv.lock — 5명 베타 빌드 안정성
7. **V4** /api/stats — Activation/Retention funnel 가시화

Stretch (옵션, IDEATION 합의 후 spec freeze 시 결정):
- A2 ADAPTER_REGISTRY (cycle 5 prep)
- a1 AdapterHealth (V4 와 동조)
- D4 신뢰도 배지
- M1 D-day 카운트다운
- G2-stretch Gov24 카탈로그 단독 30건 검증

---

## 4. SPEC freeze 입력 — Acceptance Criteria 후보

**AC-4.1** Gov24Adapter 청년 정책 카탈로그 fetch + 5+ NormalizedItem 변환
**AC-4.2** 3-layer 분리 — `BaseSourceAdapter` 외부 계약 보존, 내부 (Client/Filter/Normalizer) 추출
**AC-4.3** `app/curation/normalize.py` 공통 chokepoint — cta_url + 요약 trim + category 매핑
**AC-4.4** `tests/test_e2e_scenario.py` — session→feedback→click 4 이벤트 자동 검증
**AC-4.5** `tests/fixtures/{dart,gov24}/*.json` snapshot 기반 offline 검증
**AC-4.6** `uv.lock` 커밋 + CI `uv sync --frozen` 검증
**AC-4.7** `GET /api/stats` — DAU / 유용함 비율 / cta_click / streak / dart_success_rate / gov24_success_rate 6 지표 SQL 집계 응답
**AC-4.8** 어댑터 ≥ 3 (seed + DART + Gov24) + STOP 충족 검증
**AC-4.9** 카드 ≥ 30 (Gov24 합류 후) — `/api/feed` 길이 검증
**AC-4.10** cycle 1+2+3 acceptance 모두 회귀 통과 (코드 호환)

---

## 다음 단계

`/ralph-ideation-done` 또는 다음 ralph-tick 이 gate-verify(IDEATION→SPEC) 실행 → `phase-spec` 스킬 발화 → spec.md 동결.

cycle 4 의 spec 핵심 약속: "어댑터 1 → 3 + e2e 시나리오 + 측정 funnel 가시화 = STOP 조건 6 중 5 충족" (카테고리 ≥5 만 cycle 5 이월).
