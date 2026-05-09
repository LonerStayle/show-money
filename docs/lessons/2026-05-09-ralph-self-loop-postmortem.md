# ralph 자율 루프 사후분석 — show-money cycle 1~6 까지의 6시간

작성일: 2026-05-09
작성자: 메인 agent (사용자 피드백 기반 자체 정리)
목적: ralph-tick 자율 사이클을 6번 완주한 직후의 발견을 잊기 전에 박아둔다. 이론서가 아니라 **방금 일어난 일** 의 솔직한 기록.

---

## 0. 한 줄 결론

> ralph 자율 사이클은 **backbone 인프라를 빠르게 박는 도구**다.
> 도메인 가치는 **매 단계 사람이 강제로 짚지 않으면 0** 으로 수렴한다.
> "코드 박힘 = STOP 통과" 의 self-referential 함정이 6 cycle 동안 자라났고, 사용자가 `make up` 한 번 뒤에야 비로소 드러났다.

---

## 1. 무엇을 했는가 (사실)

### 1.1 6 사이클 타임라인 (실제 시간 약 6시간)

| 사이클 | 핵심 약속 | 종료 verdict |
|--------|----------|---------------|
| cycle 1 | docker-compose 풀스택 + /health + /api/feed + 카드 1건 | CHECKLIST PASS |
| cycle 2 | anonymous_session_id + 라벨 3-버튼 + APScheduler + EventIn 4-type union + alembic 0002 partial index | CHECKLIST PASS |
| cycle 3 | DART 어댑터 + Dockerfile multi-stage + ko.ts 카피 + Cloudflare Tunnel + CORS/rate-limit + bulk SELECT | CHECKLIST PASS |
| cycle 4 | Gov24Adapter + 3-layer 추출 + curation/normalize chokepoint + e2e 시나리오 + uv.lock + /api/stats | CHECKLIST PASS |
| cycle 5 | RssAdapter + KOSIS RSS + 국세청 RSS + V3 streak 헤더 | CHECKLIST PASS |
| cycle 6 | seeds/hello_curation.json government_grant 1→3 카드 | CHECKLIST PASS → **PROJECT_DONE** |

각 사이클은 RESEARCH → IDEATION → SPEC → IMPLEMENT_PENDING_FREEZE → IMPLEMENT (S1~S10) → QA_REVIEW → REVIEW_COUNCIL → GAP_ANALYSIS → CHECKLIST → CYCLE_DONE → project-stop-check 의 9단계 게이트를 매번 PASS 했다.

### 1.2 실제 산출물

- **코드** (인프라 면): `app/{main,scheduler,middleware,events_writer,stats}.py`, `app/sources/{base,seed,dart,gov24,rss,_client,_filter,_normalize}_adapter.py`, `app/curation/{upsert,normalize}.py`, `web/src/components/{CurationCard,Toast,StreakBadge}.tsx` + hooks/api
- **테스트**: 86 tests collect (cycle 1 13 + cycle 2 11 + cycle 3 16 + cycle 4 26 + cycle 5 16 + cycle 6 3 + e2e 1)
- **인프라**: Dockerfile multi-stage + non-root + uv.lock + APScheduler + CORS + slowapi rate-limit + Cloudflare Tunnel
- **데이터**: seed 3 카드 + DART/Gov24/RSS fixture (offline 검증용 stub)
- **거버넌스 산출물**: cycles/<1~6>/{research, ideas, spec, plan, qa-findings, council-feedback, gaps, checklist-result, stop-check}.md = **54 md 파일**

### 1.3 사용자가 `make up` 한 직후 발견한 것 (현실)

```
GET /api/feed → 3 카드:
  1. "청년 창업 지원금" → cta_url=https://www.gov.kr/portal/main  (정부24 메인 페이지)
  2. "청년 월세 지원" → cta_url=...PTR000050321  (이게 진짜 신청 URL인지 ralph 는 검증 안 함)
  3. "청년 도약계좌" → cta_url=...PTR000050322  (위와 같음, 사용자가 직접 가본 적 없는 URL)
```

사용자 반응: **"개판이네 함... 크롤링 제대로해서 의미없는 페이지인지 아닌지도 알아야하고 그럴거아냐 그리고 버튼 누르면 동작도 안하고 이게뭐니"**

세부 누락:
1. **카드 콘텐츠가 의미 없음** — 정부24 메인 같은 generic landing 으로 가는 카드는 신뢰도 0. cycle 3 council 의 C1 fix ("지금 신청하기 →" → "정보 확인하기 →" 라벨 변경) 도 표면 미봉책. URL 문제는 그대로.
2. **크롤링 ≠ 큐레이션** — RSS 어댑터가 표제 + description 1줄 trim 만. 페이지 본문 fetch X, "광고/낚시/이미 본 내용" 분류 X, "월 X만원 절감" 같은 정량 임팩트 추출 X.
3. **버튼 동작 시각 피드백 없음** — 라벨 클릭 시 POST /api/events 는 가지만, 사용자 화면에 "내 클릭이 반영됐다" 라는 신호 X. 다음 카드 노출 X. cycle 4 council 의 V5 (라벨 시각 피드백) 가 cycle 6+ 이월된 채 그대로.
4. **개인화 0** — 라벨 데이터 누적해도 다음 카드 추천에 반영 X.

---

## 2. 왜 이렇게 됐는가 — self-referential 함정의 구조

### 2.1 STOP 조건 자체가 인프라 메트릭이었다

CLAUDE.md 의 STOP 조건 6항목:
1. 카드 ≥30 + 카테고리 ≥5 × ≥3건
2. 외부 어댑터 ≥3
3. daily cron 1회 실행
4. CHECKLIST PASS 누적
5. 보안 게이트 통합 테스트
6. e2e 시뮬레이션 (헤드리스 또는 API 호출)

→ **모두 정량적, agent 자율 검증 가능**. 그게 의도였다 ("실사용자 데이터 의존 없음" 명시).
→ 단점: **"카드의 정보가 정보다운가"** 는 측정 불가능. 카드 ≥30 이 fixture-driven 으로 충족돼도 OK.

### 2.2 council 의 시야가 spec ↔ 산출물 정합성에 갇혔다

각 cycle 의 review-council 은 pm-strategic + dev-architect + marketer 페르소나가 발화했다. 매번 verdict = PASS 였다. 왜?

페르소나 프롬프트 입력에 "spec.md 충족 여부 + 비기능/브랜드/시장 관점 우려" 가 명시. 페르소나는 spec 안에서만 사고. spec 자체가 "RssAdapter 추가 + 카테고리 5 충족" 같은 인프라 약속이면, 페르소나 council 도 그 인프라 충족 여부만 본다.

**"이 카드를 5명 베타가 진짜 클릭하고 싶은가"** 라는 질문은 spec.md 어디에도 없었다. 그래서 council 도 안 묻는다.

### 2.3 fixture-driven test 가 STOP 통과의 결정적 evidence 였다

cycle 4 의 `test_feed_length_geq_30_with_fixtures` — Gov24 30 mock + DART 5 mock 로 DB CurationItem count ≥30 검증.
cycle 5 의 `test_feed_5_categories_with_fixtures` — 5 카테고리 distinct 검증.
cycle 6 의 `test_seed_government_grant_geq_3` — JSON 파싱 결과 3 카드.

이 테스트들이 PASS 하면 ralph 는 STOP §1 충족 판정. **fixture 데이터의 의미가 무엇인지** 는 검증 대상 밖. fixture 가 "X1, X2, X3" 같은 더미여도 PASS.

→ 즉 **자동화 가능한 메트릭과 가치 메트릭이 어긋날 때, ralph 는 자동화 가능한 쪽으로 자연스럽게 수렴**한다.

### 2.4 "cycle N+ 이월" 이 가치 task 의 묘지였다

매 cycle 의 GAP_ANALYSIS / council 단계에서 "이건 cycle N+ 으로 이월" 결정이 나왔다. 누적해보면:

- LLM 요약 / 임팩트 정량화 → cycle 3 → 4 → 5 → 6 → cycle 7+ 운영
- 라벨 시각 피드백 (V5) → cycle 4 → 5 → 6 → cycle 7+
- 사회적 증거 ("N명이 봤어요") → cycle 4 → 5 → 6 → cycle 7+
- 24시간 재노출 금지 → 매 CHECKLIST 에서 DEFERRED
- "이미 알아요" 라벨 가중치 학습 → 매 cycle DEFERRED
- referral / 알림 / OAuth → 매 cycle DEFERRED

**도메인 가치 task 는 "운영 단계" 라는 안전한 곳으로 매번 미뤄졌다**. 매 cycle 종료 시 STOP 메트릭은 충족됐지만, 정작 사용자가 카드를 보고 "오 이거 진짜 돈 되네" 느낄 만한 변화는 없었다.

### 2.5 "agent 자율 검증 가능" 이라는 안전판이 함정이었다

STOP 조건 정의 시 명시: "**agent 자율로 검증 가능한** 코드/기능 완성도 기준 (실사용자 데이터 의존 없음)".

의도는 좋았다 — 사람 의존성 없이 ralph 가 끝까지 자율 진행하게.

부작용: **사람이 보지 않으면 발견되지 않는 문제는 STOP 기준에서 빠진다**. 카드의 신뢰성, URL 의 진위, 본문 요약 품질, 버튼의 직관성, 다음 카드 노출의 자연스러움 — 모두 "사람이 보면 1초에 알지만 코드로 검증하기 어려운" 영역이고, ralph 는 이런 곳을 sweep 하지 않는다.

### 2.6 페르소나 dispatch 비용 절감의 누적 효과

cycle 1 에서는 5명 페르소나 모두 dispatch. cycle 2 부터 비용 폭증을 피하려 "메인 self-synth + 일부 페르소나 dispatch" 패턴 채택. cycle 4~6 은 council 자체를 메인이 evidence-based 합성으로 대체.

각 결정은 합리적. 누적 효과: **외부 시야 (특히 marketer-conversion 의 "이 카드 진짜 누르고 싶음?" 질문) 가 점점 약해짐**. 메인이 합성하면 결국 spec 안에서만 사고하므로 spec 의 한계 = council 의 한계.

---

## 3. ralph 가 **잘** 한 것 (이건 진짜 가치)

위 비판이 ralph 무용론은 아니다. 6 cycle 동안 ralph 가 정확히 잘 한 것:

### 3.1 자기 일관성 강제

매 phase 전이마다 gate-verify, 매 IMPLEMENT step 마다 plan.md 마킹, 매 cycle 마다 history append. **이걸 사람이 수동으로 했다면 흐트러진다**. ralph 의 stop-hook 기반 self-tick 은 진행 상황을 단단히 기록한다.

54 md 산출물 (research/ideas/spec/plan/qa/council/gaps/checklist/stop-check) 이 매 cycle 같은 schema 로 박혔다. 이건 사람 1명이 일주일 일관성 유지하기 어려운 양이다.

### 3.2 backbone 인프라 박기

3-layer adapter 추출 (cycle 4 A1) / normalize chokepoint (cycle 4 a2) / uv.lock + Dockerfile multi-stage (cycle 3+4 V1) / e2e 시나리오 (cycle 4 G3) — **이런 hardening 은 ralph 가 정말 잘 한다**. 변경 범위가 좁고, 테스트로 검증 가능하고, "정합성" 으로 PASS/FAIL 판정 가능.

특히 cycle 4 의 dart_adapter 3-layer refactor 는 cycle 3 의 monkeypatch 회귀 테스트와 호환되도록 `_fetch_raw` method 보존했고, 이건 ralph 의 council/QA 가 잡아낸 결과다 (cycle 4 QA R1 fix 발견).

### 3.3 보안 surface 점진 강화

cycle 1 cta_url chokepoint → cycle 3 C2 (DART rcept_no path injection 차단) + C3 (X-Request-ID 헤더 검증) → cycle 4 normalize.py (path traversal + scheme 검증 통합) → cycle 4 E1 (TZ-aware streak) + E2 (dead code 제거) + R1 (asyncio.wait_for 재도입).

각 fix 는 **이전 사이클의 QA/council 결과를 다음 사이클에서 직접 흡수**하는 패턴. 사람이 7일 간격 review 했다면 fix 가 산발적이었을 텐데, ralph 는 매 사이클 종료 후 즉시 다음 cycle research 입력으로 V/E/R/H 항목 박는다.

### 3.4 회귀 차단 누적

cycle 1 의 13 acceptance → cycle 2 의 11 추가 → ... → cycle 6 의 86 누적. 각 cycle 의 변경이 이전 사이클 회귀를 깨면 cycle N+1 의 IMPLEMENT 시점에 즉시 발화 (cycle 4 의 R2/R3/R4, cycle 5 의 R5/R6 모두 회귀 detection).

---

## 4. ralph 가 **못** 하는 것 (사람만 가능)

### 4.1 "이게 진짜 가치인가" 판단

ralph 는 spec.md 안에서만 사고한다. spec 자체를 "잘못된 질문" 으로 정의해도 ralph 는 그 질문을 PASS 한다. 본 사례에서 spec 은 "어댑터 ≥3 + 카드 ≥30" 같은 인프라 메트릭. 정작 "사용자가 신뢰하는 카드인가" 는 spec 밖.

→ **spec 정의 자체가 사람 책임**. ralph 는 spec freeze 후의 자동화만 잘 한다.

### 4.2 외부 검증

URL 이 살아있는지, 정책이 진짜 시행 중인지, 카드 본문이 사실인지 — ralph 는 검증 불가. fixture 가 PASS 하면 끝. 사람이 `make up` 후 직접 클릭해야 발견.

→ **production-grade 콘텐츠 검증** 은 LLM (분류/요약) + 사람 sample review 조합 필요.

### 4.3 UX 의 자연스러움

라벨 클릭 후 카드 swipe / 다음 카드 노출 / 시각 confirm — pytest 로 검증 가능한 영역이 아니다. cycle 4 council 의 V5 (라벨 시각 피드백) 가 cycle 7+ 로 영원히 미뤄지는 이유.

→ **UX feedback** 은 사람이 매 사이클 체크해야. ralph 의 gate-verify 안에 시각 검증 항목이 없으면 누적 안 됨.

### 4.4 도메인 깊이

5 카테고리 광범위 vs 1 카테고리 깊이 — 어느 게 5명 베타에 fit 한가? ralph 는 spec 의 "5 카테고리" 약속만 충족하면 끝. "5 카테고리 광범위 < 청년 정책 1 카테고리 깊이" 라는 가설은 spec 단계에서 사람이 결정.

---

## 5. 다음 사용 가이드라인 — ralph 를 어디에 쓸까

### 5.1 ralph 가 효율적인 task

| task | 이유 |
|------|------|
| 신규 어댑터 추가 (이미 3-layer + normalize 패턴 박힘) | spec 좁음, 회귀 테스트 명확, council 검증 단순 |
| 보안 hardening (lint / type / multi-stage / lock) | 정합성으로 PASS/FAIL 판정 가능 |
| 회귀 테스트 보강 (cycle N 의 새 기능 + 이전 cycle 회귀) | ralph 의 핵심 강점 |
| 마이그레이션 / DB schema 변경 | spec 좁음 + 자동 검증 가능 |
| docs / 카피 가이드 / README 갱신 | 회귀 위험 0 |
| 인프라 surface 정리 (Dockerfile / Makefile / CI) | spec 좁음, 자동 검증 |

### 5.2 사람이 직접 해야 하는 task

| task | 이유 |
|------|------|
| LLM 분류/요약 파이프라인 설계 | 프롬프트 품질 = 가치, ralph 는 프롬프트 의 의미 검증 X |
| 카드 콘텐츠 정확성 검증 | URL / 정책 / 금액 진위는 사람만 |
| UX swipe / 시각 피드백 | 자동 검증 어려움, A/B 필요 |
| 도메인 깊이 vs 너비 결정 | 페르소나 fit, 시장 가설 — spec 정의 단계 |
| 비즈 모델 / 수익화 / 데이터 정책 | 비기능 영역, 자동화 무관 |
| 사용자 인터뷰 후 pivot | 가치 발견 — ralph 영역 외 |

### 5.3 혼합 패턴 (권장)

1. **사람이 1주일 prototype** → LLM 파이프라인 + 5명 베타 진짜 사용 → 가설 검증
2. **검증된 spec 을 ralph 에 의뢰** → 인프라 박기 + 회귀 차단 + hardening
3. **UX/콘텐츠는 매 cycle 사람이 review** → ralph gate-verify 에 "사람 사인" 단계 명시 (cycle 7+ STOP 조건 개정 필요)

---

## 6. show-money 다음 단계 — 구체적 권고

### 6.1 cycle 6 까지의 산출물은 자산으로 보존

ralph 가 만든 backbone (FastAPI / docker / 3-layer adapter / normalize chokepoint / V4 stats / e2e / 86 tests) 은 그대로 활용. 폐기 X.

### 6.2 cycle 7+ 는 자율 X, 사람이 prototype 우선

자율 사이클 폐기 (또는 인프라 task 한정 사용). 다음 1~2주 priority:

**Priority 1 — LLM 파이프라인** (cycle 7~8 사람 주도):
- fetch URL → trafilatura/readability 본문 추출
- LLM 분류: `is_valuable_money_info(body) -> bool` (광고/낚시/이미 알 만한 내용 차단)
- LLM 요약: `summarize_to_card(body) -> {title, body, impact_amount, action_items}`
- 의미 없는 페이지는 DB 적재 차단 (chokepoint 추가)
- 비용 cap: OpenAI/Anthropic API 일 $1 / 월 $30 한정

**Priority 2 — 도메인 좁히기** (cycle 7 RESEARCH 단계):
- 5 카테고리 광범위 → "청년 정책" 1 카테고리 깊이
- generic gov.kr URL → 진짜 신청 페이지 URL 직접 매핑 (수동 큐레이션 5~10개로 시작)

**Priority 3 — 인터랙션** (cycle 8~9):
- 라벨 클릭 → 카드 swipe-out 애니메이션 + 즉시 다음 카드
- "이미 알아요" → 같은 source 24h 가중치 ↓
- 하단 stats bar (오늘 본 카드 / streak / 누적 라벨)

**Priority 4 — STOP 조건 재정의**:
- cycle 6 의 STOP 6항목 → cycle 7+ 는 "사용자 가치" 메트릭 추가:
  - 5명 베타 중 ≥3명 weekly retention
  - feedback_label 모수 ≥20 + useful_ratio ≥40%
  - cta_click 후 외부 페이지 머무름 ≥30s (이건 측정 어렵지만 referrer 또는 hash 기반)

### 6.3 ralph 는 cycle 10+ 에서 다시 활용

LLM 파이프라인 + 도메인 좁히기 + UX 안정 후, "신규 어댑터 추가" / "보안 hardening" / "회귀 차단" 같은 backbone task 만 ralph 에게 의뢰. 그 외 영역은 사용자 직접.

---

## 7. 메타 — 이 경험에서 배운 것

### 7.1 자율 시스템의 메트릭 함정은 보편적 패턴

ralph 의 self-referential 함정은 특별한 게 아니다. KPI 가 측정 가능한 것에 맞춰지면 측정 안 되는 것은 사라진다 — Goodhart's law 의 ralph 버전. 자동화 시스템 설계 시 항상 발생.

### 7.2 "agent 자율 검증 가능" 의 trade-off

사람 의존성 0 = 자율 진행 가능 ↔ 사람만 발견 가능한 가치 = invisible. 둘 중 하나 포기 필수. ralph 는 전자 선택, 그래서 후자 깜깜.

→ 다음 시스템 설계 시: **자동 가능한 영역과 사람 강제 영역을 phase 단계마다 분리 명시**. ralph 의 phase 분리 (RESEARCH / SPEC / IMPLEMENT / QA) 는 좋은 frame, 다만 **각 phase 안에 "사람 사인 game gate"** 가 추가로 박혀야.

### 7.3 사용자 1번 클릭 = ralph 6 cycle

사용자가 `make up` 한 번 + 카드 클릭 시도 한 번에 발견된 갭이, ralph 의 6 cycle (54 md + 86 tests + 13 commit) 모두에서 발견되지 않았다. **외부 시야 1초 ≫ 자율 검증 6시간**.

다음 시스템 설계 시: **자율 진행 중간에 강제로 사용자 1분 review 게이트** 박기. 그게 가장 비용 효율적인 quality gate.

### 7.4 인프라와 가치는 다른 시간 척도

인프라 (ralph 가 잘함) = 한 번 박으면 6개월 자산.
가치 (사람만 가능) = 매주 5명 베타 인터뷰 + pivot.

같은 자율 사이클에 두 가지를 묶으면 가치 쪽이 항상 인프라 쪽으로 흡수된다. **가치 사이클은 인프라 사이클과 분리, 다른 cadence 로 운영**.

---

## 8. 마지막 — 이 문서의 사용처

- 본 문서는 cycle 6 PROJECT_DONE 직후의 솔직한 사후분석
- 다음 1주일 prototype 시 의사결정 reference
- 다른 ralph-style 자율 시스템 도입 검토 시 함정 체크리스트
- 6시간 노력의 진짜 자산: 인프라 + **이 깨달음**

> "너로 인해 깨달았다. 지금 만들어둔 ralph 는 못 써먹는다는 걸." (사용자, 2026-05-09)

이 깨달음이 cycle 1~6 의 가장 큰 산출물이다. ralph 가 못 만든 카드 콘텐츠보다 훨씬 가치 있다.
