# Cycle 1 — Last Failures (CHECKLIST FAIL items)

이 파일은 다음 phase-implement tick 의 입력으로 주입된다.

## L1 — smoke-test.sh + deploy.sh TODO 미해소
- file: `.claude/scripts/smoke-test.sh`, `.claude/scripts/deploy.sh`
- 현재: 두 스크립트 모두 TODO 주석 + `exit 1`.
- 영향: CLAUDE.md "신규 시작 체크리스트" 의 `/ralph-deploy 1회 통과 PASS` 미달성.
- fix:
  - `deploy.sh`: `docker compose down --remove-orphans` + `docker compose up -d --build` + `[deploy] up` 메시지, exit 0
  - `smoke-test.sh`: `curl http://localhost:8000/health | grep db.*ok` + `curl http://localhost:8000/ready` + `curl http://localhost:5173` + `[smoke] PASS`, exit 0
- estimated: 5분
