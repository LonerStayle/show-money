# Last Failures — cycle 3 (USER_VERIFY checklist 항목)

작성일: 2026-05-09T13:55:00Z

cycle 3 의 verify-loop-output 채점에서 PASS 받지 못한 항목 중 **사용자 환경 의존** 4건. 각 항목은 ralph 가 자동 실행 불가하나 사용자가 검증 후 cycle 4 진입 전 권고.

---

## 1. `make test` — 백엔드 회귀 + cycle 3 신규 9 테스트

```bash
cd /Users/goldenplanet/jinsup_ralph/show-money
make test
```

기대 결과:
- cycle 1 acceptance 13 PASS
- cycle 2 acceptance 11 PASS
- cycle 3 acceptance 9 (DB 가용 시) — 6 PASS + 2 SKIP_DB + 1 pre-existing FAIL_DB or 9 PASS

총 ≥30 PASS, 0 FAIL.

## 2. `npm run build` — 프론트 TypeScript 컴파일

```bash
cd /Users/goldenplanet/jinsup_ralph/show-money/web
npm install  # (1회)
npm run build
```

기대 결과: 컴파일 에러 0 — `web/src/copy/ko.ts` 의 `as const` 키 unused/missing 검증, `CATEGORY` dict 사용처 정합.

## 3. `bash .claude/scripts/smoke-test.sh` — 통합 surface 검증

```bash
make up               # docker compose 4 서비스 healthy
bash .claude/scripts/smoke-test.sh
```

기대 결과 (T10 에서 추가된 cycle 3 검증 포함):
- `docker run --rm show-money-api ls /srv/tests` → No such file (multi-stage tests/ 제외)
- `docker run --rm show-money-api id -u` → 1000 (non-root)
- `OPTIONS http://localhost:8000/api/feed` (Origin: localhost:5173) → 200 (CORS preflight)

## 4. 모바일 360px 화면 시각 검증

```
http://localhost:5173 (또는 trycloudflare URL) → 모바일 폭 360px DevTools
```

기대 결과:
- 헤더 "오늘, 돈이 되는 정보" 한 줄 깨지지 않음
- 카드 라벨 3-버튼 가로 배치 (또는 wrap)
- CTA "정보 확인하기 →" 잘림 없음
- Toast (cycle 2 추가) 가 카드 위에 정상 표시

320px↓ flex-wrap 은 V8 의 cycle 4 stretch 항목.

---

## 사용자 액션

위 4건 검증 후 결과를 다음 사이클 진입 전 ralph-history.md 에 수동 append 또는 `/ralph-tick` 으로 CYCLE_DONE → project-stop-check 진행.

cycle 3 의 ralph 자율 책임은 여기서 끝. project-stop-check 가 STOP 조건 6항목 평가 후 cycle 4 진입 권고할 예정 (CONTINUE 자연 — 카드 ≥30 / 어댑터 ≥3 / e2e 미충족).
