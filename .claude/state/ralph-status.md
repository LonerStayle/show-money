# ralph status

cycle: 6
phase: IMPLEMENT_PENDING_FREEZE
last_council: 2026-05-09T17:50:00Z PASS 3/3 (cycle 4)
last_gate_verify: 2026-05-09T18:10:00Z CHECKLIST→CYCLE_DONE PASS (cycle 4, PASS 14 / USER_VERIFY 4 / PARTIAL 2 / DEFERRED 4 / FAIL 0)
last_qa: 2026-05-09T17:40:00Z PASS (2차 재검수, AC PASS 8/UNKNOWN 2/FAIL 0)
last_cycle_done: 2026-05-09T18:15:00Z cycle 4 closed CONTINUE → cycle 5 (카테고리 ≥5 만 미충족, value cap 5/6)
last_stop_check: 2026-05-09T18:15:00Z CONTINUE (cost 4/12, value cap 5/6 PASS, FAIL=카테고리≥5 cycle 5 본질) cycle 5 진입
last_stop_check: 2026-05-09T14:00:00Z CONTINUE (cost 3/12, value cap 2/6) cycle 4 진입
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
