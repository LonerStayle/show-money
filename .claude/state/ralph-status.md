# ralph status

cycle: 4
phase: CHECKLIST
last_council: 2026-05-09T17:50:00Z PASS 3/3 (cycle 4, 메인 합성 — pm 전략+측정/dev 아키텍처/marketer 그로스 모두 PASS, 🟡 14 cycle 5+ 이월)
last_gate_verify: 2026-05-09T18:00:00Z GAP→CHECKLIST PASS (cycle 4, critical gap 0, AC-4.9/4.10 사용자 환경 의존, STOP 6 중 4 PASS / 1 INFRA / 1 FAIL 카테고리)
last_qa: 2026-05-09T17:40:00Z PASS (2차 재검수, AC PASS 8/UNKNOWN 2/FAIL 0)
last_cycle_done: 2026-05-09T14:00:00Z cycle 3 closed CONTINUE → cycle 4 RESEARCH
last_stop_check: 2026-05-09T14:00:00Z CONTINUE (cost 3/12, value cap 2/6 PASS — CHECKLIST+보안 / 1 INFRA / 3 FAIL — 카드/어댑터/e2e cycle 4 본질) cycle 4 진입
last_stop_check: 2026-05-09T07:54:00Z CONTINUE (cost 2/12)
last_stop_check: 2026-05-09T07:30:00Z CONTINUE (cost 1/12, value cap 0/4, no /ralph-stop)
last_qa: 2026-05-09T12:35:00Z PASS (2차 재검수, H1/H2 fix 검증 + AC 재채점)
last_council: none
fail_streak: 0

---

## phase 값 정의 (ralph-tick 가 이 순서로 자동 전진)

```
NOT_STARTED
   → RESEARCH
   → IDEATION
   → SPEC
   → IMPLEMENT_PENDING_FREEZE   ← 사람만 통과시킬 수 있음 (spec-frozen.flag)
   → IMPLEMENT
   → QA_REVIEW       ↔ FIXING_QA
   → REVIEW_COUNCIL  ↔ FIXING_COUNCIL
   → GAP_ANALYSIS    ↔ FIXING_GAP
   → CHECKLIST       ↔ FIXING_CHECK
   → CYCLE_DONE
   → (project-stop-check) → PROJECT_DONE  또는  NOT_STARTED (다음 사이클)
```

**STUCK_<phase>** — 같은 phase 에서 gate-verify FAIL 5회 연속 시 자동 진입. 다음 tick 부터 noop. 사람이 deficit.md 보고 개입 후 fail_streak 리셋.

**PROJECT_DONE** — project-stop-check STOP 또는 `/ralph-stop` 명시 호출 시. ralph-loop 도 종료 권고.

게이트 우회는 이 파일 직접 편집으로만 가능. 그 사실은 `ralph-history.md` 에 기록될 것.
