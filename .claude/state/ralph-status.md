# ralph status

cycle: 3
phase: FIXING_QA
last_council: 2026-05-09T07:51:00Z PASS 6/6 (cycle 2)
last_gate_verify: 2026-05-09T12:00:00Z QA→COUNCIL FAIL (cycle 3, 🔴 H1/H2 + UNKNOWN AC-3.5/3.6/3.13)
last_stop_check: 2026-05-09T07:54:00Z CONTINUE (cost 2/12)
last_stop_check: 2026-05-09T07:30:00Z CONTINUE (cost 1/12, value cap 0/4, no /ralph-stop)
last_qa: 2026-05-09T12:00:00Z FAIL — qa-edge-case 5🔴/3🟡 + qa-regression 3🔴/4🟡, cycles/3/qa-findings.md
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
