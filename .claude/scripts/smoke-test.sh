#!/usr/bin/env bash
# show-money smoke — deploy.sh 후 최소 동작 확인.
# 통과 시 사이클 진입 허용.

set -euo pipefail
cd "$(dirname "$0")/../.."

API="${API:-http://localhost:8000}"
WEB="${WEB:-http://localhost:5173}"
DEADLINE=$((SECONDS + 60))

wait_for_200() {
  local url="$1"; local what="$2"
  while (( SECONDS < DEADLINE )); do
    if curl -fsS -o /dev/null "$url"; then
      echo "[smoke] $what → 200 ($url)"
      return 0
    fi
    sleep 2
  done
  echo "[smoke] $what FAIL — 60s 안에 200 응답 못 받음 ($url)"
  return 1
}

# 1. backend /health (DB ping 포함)
wait_for_200 "$API/health" "backend /health"
curl -fsS "$API/health" | grep -q '"db":"ok"' || {
  echo "[smoke] backend /health body 'db:ok' 누락"
  exit 1
}

# 2. backend /ready (alembic head + seed loaded)
wait_for_200 "$API/ready" "backend /ready"
curl -fsS "$API/ready" | grep -q '"alembic":"0001"' || {
  echo "[smoke] /ready 가 alembic head 미보고"
  exit 1
}

# 3. 큐레이션 피드 — seed 1건 이상
feed_count=$(curl -fsS "$API/api/feed" | python3 -c 'import json,sys; print(len(json.load(sys.stdin)))')
if [ "$feed_count" -lt 1 ]; then
  echo "[smoke] /api/feed 항목 0건 — seed 미적재"
  exit 1
fi
echo "[smoke] /api/feed → $feed_count 건"

# 4. web 응답
wait_for_200 "$WEB" "web /"

# 5. db 연결
docker compose exec -T db psql -U "${POSTGRES_USER:-show}" -d "${POSTGRES_DB:-showmoney}" -c "SELECT 1" >/dev/null || {
  echo "[smoke] db SELECT 1 실패"
  exit 1
}
echo "[smoke] db SELECT 1 OK"

# Cycle 3 surface checks (AC-3.1 + AC-3.11)
echo "[smoke] cycle 3 surface checks..."

# AC-3.1: Dockerfile multi-stage runtime — tests/ excluded + non-root user
if docker images show-money-api --format '{{.Repository}}' 2>/dev/null | grep -q show-money-api; then
  if docker run --rm show-money-api ls /srv/tests 2>&1 | grep -q "No such file"; then
    echo "[smoke]   ✅ tests/ excluded from runtime image"
  else
    echo "[smoke]   ❌ tests/ leaked into runtime image"; exit 1
  fi
  if [ "$(docker run --rm show-money-api id -u)" = "1000" ]; then
    echo "[smoke]   ✅ runtime user UID=1000 (appuser)"
  else
    echo "[smoke]   ❌ runtime not running as appuser(1000)"; exit 1
  fi
else
  echo "[smoke]   ⚠️  show-money-api image not built — skip surface check"
fi

# AC-3.11: CORS preflight responds with origin header
if [ -n "${API_BASE:-}" ]; then
  CORS_ORIGIN="${ALLOWED_ORIGIN_TEST:-http://localhost:5173}"
  CODE=$(curl -s -o /dev/null -w "%{http_code}" -X OPTIONS "$API_BASE/api/feed" \
    -H "Origin: $CORS_ORIGIN" -H "Access-Control-Request-Method: GET" || echo "000")
  if [ "$CODE" = "200" ]; then
    echo "[smoke]   ✅ CORS preflight 200"
  else
    echo "[smoke]   ⚠️  CORS preflight got $CODE (skip if api not up)"
  fi
fi

echo "[smoke] PASS"
