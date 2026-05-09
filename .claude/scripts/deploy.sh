#!/usr/bin/env bash
# show-money deploy — 첫 그린 라이트 (원칙 6).
# 스택: Python+FastAPI+SQLAlchemy / React(Vite) / Postgres
# 1차 목표: docker-compose 로 backend + db + web 가 같이 뜨고 /health 통과.

set -euo pipefail
cd "$(dirname "$0")/../.."

# TODO 1: docker-compose.yml (backend / web / postgres 3 서비스)
# TODO 2: backend/Dockerfile + web/Dockerfile
# TODO 3: backend 에 /health 엔드포인트 (FastAPI: GET /health → {"status":"ok"})
# TODO 4: 아래 주석 해제

# docker compose down --remove-orphans
# docker compose up -d --build
# echo "[deploy] containers up — health 체크는 smoke-test.sh 에서"

echo "[deploy] TODO: docker-compose 기반 deploy 명령을 채워라."
echo "[deploy] 채우기 전엔 의도적으로 실패 — /ralph-deploy 가 통과해야 사이클 진입 가능."
exit 1
