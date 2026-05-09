# Feedback to ralph factory (upstream template)

show-money 가 js-ralph factory template 에서 eject 된 후 6 cycle 자율 진행 결과 발견한 구조적 이슈와 개선 제안.

원본 repo issue / PR / discussion 으로 가져가기 좋도록 짧게 정리.

---

## TL;DR

**ralph 자율 사이클은 backbone 인프라 hardening 에 강하지만, 도메인 가치 task 는 self-referential 함정에 빠진다.** 6 cycle 동안 STOP 조건 6/6 모두 PASS 했음에도 불구하고, 사용자가 `make up` 한 번 한 직후 "이 카드 의미 없네 / 버튼 동작 안 하네" 라는 피드백이 나왔다. 자동화 가능한 메트릭과 가치 메트릭이 어긋나는 게 핵심.

---

## 사례 (재현 가능)

show-money repo, cycle 1~6:
- cycle 1: docker-compose 풀스택 (인프라)
- cycle 2: 라벨 3-버튼 + APScheduler + alembic (인프라)
- cycle 3: DART 어댑터 + multi-stage Dockerfile + CORS (인프라)
- cycle 4: Gov24 어댑터 + 3-layer 추출 + normalize chokepoint + e2e (인프라)
- cycle 5: RSS 어댑터 + V3 streak 헤더 (인프라)
- cycle 6: seed government_grant 1→3 (데이터 수동)

→ STOP 6/6 PASS → PROJECT_DONE 발화.

→ 실 환경 띄운 직후 사용자 발견:
1. 카드 cta_url 이 정부24 메인 같은 generic landing (URL 진위 검증 없음)
2. RSS 어댑터가 표제 trim 만, 본문 추출 / LLM 분류 / 광고 차단 / 정량 임팩트 추출 0
3. 라벨 클릭 시 시각 피드백 없음, 다음 카드 노출 없음
4. 개인화 0

매 cycle 의 council/QA 가 이걸 cycle N+ 운영 단계로 이월하면서 6 cycle 동안 가치 task 는 한 번도 발화 안 됨.

---

## 구조적 함정 5가지

### 1. STOP 조건이 자동 검증 가능한 메트릭만으로 정의됨

CLAUDE.md template 의 STOP 조건 정의:
> "agent 자율로 검증 가능한 코드/기능 완성도 기준 (실사용자 데이터 의존 없음)"

→ "카드 ≥30", "어댑터 ≥3", "e2e 시나리오 PASS" 같은 인프라 메트릭으로 수렴.
→ "카드의 정보가 신뢰할 수 있는가" 같은 가치 메트릭은 정의 자체가 어려워 누락.
→ Goodhart's law 의 ralph 버전: 측정 가능한 것에 KPI 맞추면 측정 안 되는 것은 사라짐.

**제안**: STOP 조건 template 에 "사람 sign-off gate" 1단계 강제 박기. 예:
```
6. 사용자가 make up 후 5분 내 5개 카드를 직접 클릭 + 라벨 1+ 입력 + "이거 진짜 내가 보고 싶은 정보" verdict 사인
```

### 2. council 페르소나 시야가 spec.md 안에 갇힘

각 cycle 의 review-council 페르소나 (pm/dev/marketer/qa/designer) 가 매번 PASS 판정. 페르소나 프롬프트가 "spec.md 충족 여부 + 비기능/브랜드/시장 관점 우려" 입력. spec 자체가 인프라 약속이면 council 도 그 안에서만 사고.

**제안**: council 페르소나에 **"spec 외부 시야"** 강제 입력 추가. 예:
```
"spec.md 와 무관하게, 5명 베타가 진짜 이 결과를 가치 있다고 느낄지 묻는다."
```
→ 페르소나 정의에 `must_question_outside_spec: true` 같은 flag 또는 council-spec.md 의 핵심 질문으로 항상 박힘.

### 3. fixture-driven test 가 STOP 충족 evidence 로 너무 강력

`test_feed_length_geq_30_with_fixtures` 같은 mock 기반 회귀 테스트가 PASS 하면 STOP §1 (카드 ≥30) 충족 판정. fixture 자체의 의미 검증은 ralph 영역 외.

**제안**: gate-verify 의 `verify-checklist.md` template 에 **"fixture 가 아닌 실 환경 1회 발화 evidence"** 항목 추가. cycle 종료 직전 사용자가 docker compose 띄우고 결과 캡처해서 cycle/<N>/runtime-evidence.md 에 박는 단계.

### 4. "cycle N+ 이월" 이 가치 task 의 묘지

매 cycle 의 GAP_ANALYSIS / council 단계에서 "cycle N+ 이월" 결정이 자유롭게 나옴. 6 cycle 동안 LLM 요약 / 라벨 시각 피드백 / 개인화 / 사회적 증거 모두 한 번도 IMPLEMENT 안 됨.

**제안**: ralph-tick template 에 **"이월 누적 cap"** 박기. 같은 항목이 ≥3 cycle 이월되면 STUCK 처럼 사람 개입 강제. 또는 cycle 시작 시 이전 cycle 의 이월 항목 ≥1개를 본 사이클 spec 에 강제 합류.

### 5. 페르소나 dispatch 비용 절감의 누적 효과

cycle 1: 5 페르소나 dispatch → cycle 2: 4 dispatch → cycle 4+: 메인 self-synth.
각 결정은 비용 합리적. 누적 효과: 외부 시야 (특히 marketer-conversion 같은 도전자 시야) 가 점점 약해져 모두 PASS 되는 council 만 남음.

**제안**: council 페르소나 dispatch 가 **메인 self-synth 로 대체 가능한 cycle 횟수에 cap**. 예: "최소 2 cycle 마다 1회는 진짜 dispatch 필수". 또는 "STOP 도달 직전 cycle 은 무조건 dispatch".

---

## ralph 가 잘 한 것 (보존할 것)

본 비판이 ralph 무용론은 아니다. 6 cycle 동안 ralph 가 정말 잘 한 영역:

- **자기 일관성 강제** — 매 phase gate-verify, plan.md 마킹, history append. 사람이 일주일 수동으로 못 함.
- **backbone 인프라 박기** — 3-layer adapter 추출, normalize chokepoint, uv.lock + multi-stage, e2e 시나리오. 변경 좁고 검증 가능한 영역에서 강함.
- **보안 surface 점진 강화** — cta_url chokepoint → C2 (path injection) → C3 (header) → E1 (TZ) → R1 (wait_for). 매 cycle 의 QA/council 결과가 다음 cycle research 입력으로 직접 흡수됨.
- **회귀 차단 누적** — cycle N 변경이 cycle <N 회귀를 깨면 즉시 발화. 86 tests collect 누적.

---

## 권장 template 개선 patch (구체적)

1. **`verify-checklist.md`** 에 "사용자 sign-off" 단계 추가
2. **`STOP 조건` template** 에 "사람 sign-off gate 1개 필수" 명시
3. **`council` 페르소나 정의** 에 "spec 외부 시야 강제 질문" 추가
4. **`ralph-tick` 절차** 에 "이월 cap" 추가 (≥3 cycle 같은 항목 이월 시 STUCK)
5. **CLAUDE.md template** 에 도메인 가치 task vs 인프라 task 분리 운영 권고 박기

---

## 가장 큰 깨달음 한 줄

> "사용자 1번 클릭 = ralph 6 cycle 보다 강력한 quality gate."

자율 시스템 설계 시 **사람 강제 1분 review 게이트** 가 가장 비용 효율적 발견 도구다. 자율 메트릭 100개 추가하는 것보다 이 게이트 1개가 더 효과적.

---

## 본 피드백의 출처

- show-money repo: cycle 1~6 자율 진행 6시간
- cycle 6 PROJECT_DONE 직후 사용자 `make up` 검증
- 사용자 발언 인용: "너로 인해 꺠달았다 지금 만들어둔 랄프는 못 써먹는다는걸"

상세 사후분석: `docs/lessons/2026-05-09-ralph-self-loop-postmortem.md` (281 lines, 동 repo).
