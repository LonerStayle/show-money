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
- **프로젝트 종료 조건 (STOP)** — 충족 시 ralph 가 새 사이클 진입 차단. **agent 자율로 검증 가능한 코드/기능 완성도 기준** (실사용자 데이터 의존 없음):
  - 비용 cap: cycles ≤ 12
  - 가치 cap (모두 충족 시 STOP):
    - **콘텐츠**: `/api/feed` 에 큐레이션 카드 ≥ 30건 적재 + 카테고리 ≥ 5개 (정부지원금/부업/절세/부동산/주식 등) 각각 ≥ 3건
    - **소스 다양성**: 외부 정보 소스 어댑터 ≥ 3개 구현·동작 (RSS / 정부 지원금 API / 시세 API 등 도메인 분산)
    - **자동화**: daily 큐레이션 발행 작업이 컨테이너 cron 으로 1회 이상 실제 실행 성공 (실제 7일 흐름 불필요, 1회 동작 증명이면 OK)
    - **품질**: 모든 사이클의 acceptance criteria 누적 통과율 100% (CHECKLIST PASS 가 마지막 사이클까지 깨끗)
    - **보안 게이트**: events Pydantic 화이트리스트 + 외부 cta_url 검증 + 사용자 데이터 user_id 필터 통합 테스트 통과
    - **e2e 시뮬레이션**: 헤드리스 브라우저 또는 API 호출로 "카드 노출 → 유용함 라벨 → 외부 링크 클릭 → events 기록" 시나리오 통과 (실사용자 대신 자동 테스트가 사용자 역할)
  - 예외 cap: 사용자가 `/ralph-stop` 명시 호출

> **note**: 위 가치 cap 은 build phase 종료 기준이다. 실사용자 메트릭 (DAU, 유용함 비율, 전환) 은 **STOP 이후 별도 운영 단계** 에서 측정. ralph 의 일은 "운영 시작 가능한 상태로 만들기" 까지.

## 기술 스택 (이 하네스에서 채택)

- Backend: Python + uv + FastAPI + SQLAlchemy
- Web Frontend: React (Vite)
- Database: Postgres
- 정보 수집 워커: Python (별도 worker process, FastAPI 와 같은 코드베이스)
- 배포: 일단 docker-compose 단일 호스트 → 안정화 후 클라우드 이전 검토

---

## 운영 가정 — ralph-loop 자율 구동 (Stop-hook 기반)

이 하네스는 **`ralph-loop` 플러그인 (Geoffrey Huntley 의 Ralph Wiggum 기법)** 위에서 돈다. Claude Code 의 Stop hook 이 세션 종료를 가로채서 동일 prompt 를 즉시 재투입 — self-referential 루프.

- **메인 entry**: `/ralph-run` — 내부적으로 `/ralph-loop "<tick prompt>" --completion-promise "PROJECT_DONE" --max-iterations 300` 호출.
- **매 iteration**: ralph-tick 스킬 1회 적용. 종료 시도 → Stop hook 이 같은 prompt 재투입 → 다음 iteration.
- **종료**: `<promise>PROJECT_DONE</promise>` 출력 (실제 PROJECT_DONE 일 때만), 또는 max-iterations 도달, 또는 `/cancel-ralph`.
- **사람 강제 인가 지점**: SPEC 동결 (`spec-auto-freeze.flag` 있으면 자동, 없으면 사람이 `/ralph-spec-done`).
- **수동 override**: `/ralph-tick` 단발, `/ralph-spec-done`, `/ralph-stop`.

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
