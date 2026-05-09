#!/usr/bin/env bash
# show-money deploy — 첫 그린 라이트 (원칙 6).
# 스택: Python+FastAPI+SQLAlchemy / React(Vite) / Postgres
# 1차 목표: docker-compose 로 backend + db + web + worker 가 같이 뜨고 /health 통과.

set -euo pipefail
cd "$(dirname "$0")/../.."

echo "[deploy] docker compose down --remove-orphans"
docker compose down --remove-orphans

echo "[deploy] docker compose up -d --build"
docker compose up -d --build

echo "[deploy] containers up — health 체크는 smoke-test.sh 에서"
docker compose ps
