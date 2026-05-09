# show-money — ralph harness

이 하네스는 js-ralph factory 의 template 에서 eject 되었다.
이 파일은 자가완결이다 — 부모 저장소를 참조하지 않는다.

---

## 도메인

- **무엇을 자동화하는가**: 사용자에게 **돈이 되는 정보**(투자 기회, 시장 트렌드, 부업/사이드 인컴 소스, 절세/정부 지원금, 마케팅·창업 인사이트)를 외부 소스에서 능동적으로 수집·큐레이션·요약해 매일 보여주는 정보 흡수 플랫폼. 단순 가계부(과거 기록)를 넘어 "다음에 어떻게 돈을 벌고/아낄 것인가" 의 액션 가이드가 본질.
- **입력**:
  - 사용자 프로필 — 관심사 태그, 소득 구조, 리스크 성향, 보유 자산 카테고리
  - 외부 정보 소스 — 뉴스/공시 RSS, 커뮤니티(예: 디스코드/X/레딧 큐레이션), 정부 지원금 API, 부동산/주식/환율 시세 API
  - 사용자 피드백 — 큐레이션된 항목에 대한 "유용/무용/이미 알고 있음" 라벨
- **산출물**:
  - 일일/주간 개인 맞춤 큐레이션 피드 (각 항목: 요약 1줄 + 정량 임팩트 추정 + 액션 아이템 + 출처)
  - 카테고리별 트렌드 대시보드 (지표 변화·소스 분포)
  - 사용자 행동 로그 → 다음 큐레이션 정확도 개선 (피드백 루프)
- **사이클 종료 조건** (한 사이클 spec acceptance — 매 사이클 spec.md 에 다시 정의):
  - 1차 사이클 예시: docker-compose 로 backend+web+db 가 뜨고 /health 통과 + hello 큐레이션 1건 표시
- **프로젝트 종료 조건 (STOP)** — 충족 시 ralph 가 새 사이클 진입 차단:
  - 비용 cap: cycles ≤ 12 (3개월치 가정)
  - 가치 cap (모두 충족 시 STOP):
    - 7일 연속 큐레이션 발행이 cron 자동 작업으로 끊김 없이 동작
    - DAU ≥ 1 이 7일 연속 (자발 방문 텔레메트리)
    - "유용함" 라벨 비율 ≥ 60% (전체 라벨 중, 최근 30일)
    - 큐레이션 → 실제 행동 전환 ≥ 5건 누적 (자기 보고 또는 외부 링크 클릭)
  - 예외 cap: 사용자가 `/ralph-stop` 명시 호출

## 기술 스택 (이 하네스에서 채택)

- Backend: Python + uv + FastAPI + SQLAlchemy
- Web Frontend: React (Vite)
- Database: Postgres
- 정보 수집 워커: Python (별도 worker process, FastAPI 와 같은 코드베이스)
- 배포: 일단 docker-compose 단일 호스트 → 안정화 후 클라우드 이전 검토

---

## 운영 가정 — ralph-loop 자율 구동

이 하네스는 **`ralph-loop` 플러그인이 반복 invoke 한다는 가정**으로 설계됐다. 사람이 매 게이트마다 슬래시 커맨드를 치는 manual 모델이 아니다.

- **메인 entry**: `/ralph-tick` (= ralph-tick 스킬). ralph-loop 가 매 iteration 마다 호출. tick 1회 = 현재 phase 1 step + gate-verify + status 갱신 후 exit. 다음 tick 이 다음 step.
- **수동 override**: `/ralph-research-done`, `/ralph-ideation-done`, `/ralph-spec-done`, `/ralph-done` 등은 사람이 자율 진행을 일시 끊고 들어올 때만 사용.
- **사람 강제 인가 지점**: SPEC 동결. agent 가 spec.md 를 작성해도 `state/cycles/<N>/spec-frozen.flag` 가 없으면 IMPLEMENT 로 진입하지 않는다 (`IMPLEMENT_PENDING_FREEZE` phase 에서 멈춤). 사람이 검토 후 `/ralph-spec-done`.
- **정지**: `project-stop-check` STOP 판정 → `phase=PROJECT_DONE` → tick 이 noop 으로 종료, ralph-loop 도 cancel 권고. 명시 정지: `/ralph-stop` 또는 `ralph-loop:cancel-ralph`.

---

## 사용자 동기

이 하네스의 운전자는 **개발자**다. 기획/디자인/마케팅/QA 시야를 시스템이 강제로 끌어들여야 한 쪽으로 기울지 않는다.
→ `.claude/agents/{pm,dev,qa,designer,marketer}/` 의 페르소나 풀이 사이클의 각 단계에서 자동 활성된다. 비활성 역할 폴더도 비워두지 않고 페르소나를 채워둔다.

---

## 기본 기술 스택 (factory 디폴트)

이 하네스가 다음 중 하나에 해당되면, 명시적 다른 지시 없는 한 이 조합으로 진행한다.

| 영역 | 기본 스택 |
|------|-----------|
| Backend | Python + uv + FastAPI + SQLAlchemy |
| Web Frontend | React |
| Mobile App | Android (Kotlin, Android Studio). **iOS / Flutter 는 의도적으로 포기.** |
| Database | Postgres |
| 그 외 (인프라/CI/캐시 등) | 합리적 기본값 알아서 결정 |

dev/* 플래너와 phase-spec 스킬은 위 디폴트를 출발점으로 잡는다. 변경하려면 사용자가 명시해야 한다.

---

## 7대 원칙 (모든 ralph 하네스의 헌법)

원칙은 문서로만 존재하면 안 된다. 아래 매핑된 위치에 코드/설정으로 박혀 강제된다.

| 원칙 | 매핑 위치 | 강제 메커니즘 |
|------|-----------|----------------|
| 1. 자체 검증 | `.claude/skills/verify-loop-output/`, `.claude/skills/gate-verify/`, `.claude/hooks/run-verify.sh`, `.claude/config/verify-checklist.md` | 모든 게이트 + 루프 종료 시 자동 호출 |
| 2. 프롬프트 라우팅 | `.claude/skills/phase-*/`, `.claude/commands/` | 페이즈별 스킬·슬래시 커맨드 분리 |
| 3. 플래너 패턴 | `.claude/agents/dev/dev-architect.md`, `dev-pragmatist.md` | 구현 전 플래너 호출 강제 |
| 4. Ralph 히스토리 | `.claude/hooks/append-history.sh` → `.claude/state/ralph-history.md` | PostToolUse hook 자동 append |
| 5. 모델 라우팅 | 각 agent `model:` + `.claude/config/model-routing.md` | agent 정의에 모델 박힘 |
| 6. 배포 선세팅 | `.claude/scripts/deploy.sh`, `smoke-test.sh`, `/ralph-deploy` | 첫 그린 라이트 통과 전엔 `/ralph-start` 차단 |
| 7. 페르소나 풀 | `.claude/agents/{pm,dev,qa,designer,marketer}/` 각 ≥3 페르소나 | council 단계에서 활성 역할 자동 선택, 역할당 ≥1 페르소나 발화 |

---

## 루프 구조 (2층: 사이클 + 구현)

ralph 는 단일 루프가 아니라 **외부(사이클) + 내부(구현/검증)** 의 2층 루프로 돈다.
모든 페이즈 전이는 게이트이고, **모든 게이트마다 `gate-verify` 스킬이 박혀** 산출물 적합성을 검증한다.

```
[Cycle N]                                              ← 외부 루프
  1. RESEARCH      시장조사 (agents/marketer + pm/metrics)
       ↓ gate-verify(research)   /ralph-research-done
  2. IDEATION      아이디어회의 (전 역할 ≥1 페르소나, 발산형)
       ↓ gate-verify(ideation)   /ralph-ideation-done
  3. SPEC          기획/디자인 (pm + designer if UI)  → spec.md 동결
       ↓ gate-verify(spec)       /ralph-spec-done
  ┌── 4. IMPLEMENT  ─────────────────────────────────┐ ← 내부 루프
  │      ↓ /ralph-done
  │  5. QA-REVIEW            (qa/* ≥2)
  │      ├ 이슈   → state/.../qa-findings.md   → 4
  │      └ clean
  │  6. REVIEW-COUNCIL       (수렴, 활성 역할 ≥1)
  │      ├ 우려   → state/.../council-feedback.md → 4
  │      └ PASS
  │  7. GAP-ANALYSIS         (pm: spec 동결본 vs 실제 산출물)
  │      ├ gaps   → state/.../gaps.md          → 4
  │      └ no gaps
  │  8. CHECKLIST            (verify-loop-output, 객관)
  │      ├ FAIL   → state/.../last-failures.md → 4
  │      └ PASS   → CYCLE_DONE ─► [Cycle N+1] /ralph-cycle-start
```

**모든 게이트의 공통 검증 (`gate-verify`)**
- 직전 페이즈 산출물이 빈약/환각/무관 여부 확인
- 이전 페이즈에서 합의된 항목이 사라지진 않았는지 (drop 추적)
- 다음 페이즈에 필요한 입력이 빠짐없이 갖춰졌는지

상태는 `.claude/state/ralph-status.md` 에 기록 (`cycle=N, phase=...`).
사이클 산출물은 `.claude/state/cycles/<N>/` 에 보존.

---

## 슬래시 커맨드

**메인 (자율)**
```
/ralph-run               # 자율 루프 시작 (내부적으로 /loop /ralph-tick)
/ralph-tick              # 한 번만 1 step 전진 (관찰용)
/ralph-stop              # 프로젝트 강제 종료
```

**수동 override**
```
/ralph-deploy            # 첫 그린 라이트
/ralph-cycle-start       # 새 사이클 수동 시작 → RESEARCH
/ralph-research-done     # RESEARCH → IDEATION
/ralph-ideation-done     # IDEATION → SPEC
/ralph-spec-done         # auto-freeze 안 쓸 때 SPEC 인가
/ralph-start             # 플래너 → 구현 직접 진입
/ralph-done              # QA → council → ... → DONE 게이트
/ralph-verify            # 체크리스트 단독
```

---

## 신규 시작 체크리스트

- [ ] `.claude/scripts/{deploy,smoke-test}.sh` 도메인 명령으로 채움
- [ ] `.claude/config/verify-checklist.md` 도메인 항목 추가
- [ ] 위 "도메인" 섹션의 4 TODO 채움
- [ ] `/ralph-deploy` 1회 통과 (`.claude/state/ralph-history.md` 에 `[deploy] PASS`)
- [ ] 그 후 `/ralph-cycle-start` 로 첫 사이클 진입
