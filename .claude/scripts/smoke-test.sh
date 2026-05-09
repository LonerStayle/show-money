#!/usr/bin/env bash
# show-money smoke — deploy.sh 후 최소 동작 확인.
# 통과 시 사이클 진입 허용.

set -euo pipefail

# TODO 1: backend 헬스 — curl -fsS http://localhost:8000/health | grep ok
# TODO 2: web 응답 — curl -fsS -o /dev/null http://localhost:5173
# TODO 3: db 연결 — docker exec ... psql -c 'SELECT 1'
# TODO 4: 아래 주석 해제

# curl -fsS http://localhost:8000/health | grep -q '"status":"ok"' || { echo "[smoke] backend health FAIL"; exit 1; }
# curl -fsS -o /dev/null http://localhost:5173 || { echo "[smoke] web FAIL"; exit 1; }
# echo "[smoke] PASS"

echo "[smoke] TODO: backend /health, web 응답, db 연결 검증을 채워라."
exit 1
