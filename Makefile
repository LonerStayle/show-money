## show-money — 개발 / 운영 / 검증 명령 모음
##
## `make` 또는 `make help` 입력 시 사용 가능 명령 목록 출력.
## 그룹: ① 기동 / ② 검증 / ③ 운영 / ④ 디버그.
##
## 호스트 포트 (cycle 6+):
##   web (frontend) → http://localhost:6993
##   api (backend)  → http://localhost:8982

.DEFAULT_GOAL := help

.PHONY: help \
        up down restart logs ps \
        test test-build test-local test-cycle smoke verify \
        feed stats health ready seed-reset run-jobs \
        tunnel fmt clean


## ───────── help ─────────

help:  ## 이 도움말 출력
	@printf "\n\033[1mshow-money\033[0m — 명령 모음\n\n"
	@printf "  사용: \033[36mmake <target>\033[0m\n\n"
	@awk 'BEGIN {FS = ":.*?## "} \
	     /^## ─/ {printf "\n\033[33m%s\033[0m\n", $$0; next} \
	     /^[a-zA-Z0-9_-]+:.*?## / {printf "  \033[36m%-15s\033[0m %s\n", $$1, $$2}' \
	     $(MAKEFILE_LIST)
	@printf "\n"


## ───────── ① 기동 (Lifecycle) ─────────

up:  ## 풀 스택 기동 (api+worker+db+web, 백그라운드)
	docker compose up -d --build

down:  ## 컨테이너 + 볼륨 정리 (DB 데이터 삭제됨)
	docker compose down -v

restart:  ## 컨테이너만 재시작 (이미지/볼륨 보존)
	docker compose restart

logs:  ## 로그 tail 추적 (최근 200줄)
	docker compose logs -f --tail=200

ps:  ## 컨테이너 상태 (healthy/unhealthy)
	docker compose ps


## ───────── ② 검증 (Tests / Smoke) ─────────

test-build:  ## test 이미지 빌드 (Dockerfile.test)
	docker build -f Dockerfile.test -t show-money-test .

test: test-build  ## 백엔드 회귀 (cycle 1~6 누적 86 tests, docker)
	docker run --rm --network show-money_default \
	  -e API_BASE=http://api:8000 show-money-test pytest -q tests/

test-local:  ## 로컬 pytest (docker 외부, 컨테이너 healthy 가정)
	API_BASE=http://localhost:8982 pytest -q tests/

test-cycle:  ## 특정 cycle 만 (예: make test-cycle CYCLE=6)
	docker run --rm --network show-money_default \
	  -e API_BASE=http://api:8000 show-money-test \
	  pytest -q tests/test_cycle$(CYCLE)_acceptance.py

smoke:  ## smoke-test.sh — multi-stage surface + CORS + alembic
	bash .claude/scripts/smoke-test.sh

verify: test smoke  ## 회귀 + smoke 한꺼번에


## ───────── ③ 운영 (Inspection / Manual jobs) ─────────

feed:  ## /api/feed 응답 (카드 목록 JSON)
	@curl -s http://localhost:8982/api/feed | python3 -m json.tool

stats:  ## /api/stats 6 지표 (DAU/유용함/cta/streak/dart/gov24)
	@curl -s http://localhost:8982/api/stats | python3 -m json.tool

health:  ## /health (DB 연결)
	@curl -s http://localhost:8982/health | python3 -m json.tool

ready:  ## /ready (alembic + curation_items count)
	@curl -s http://localhost:8982/ready | python3 -m json.tool

run-jobs:  ## scheduler.run_daily_jobs 1회 수동 발화 (STOP §3 증명)
	docker compose exec api python -c "import asyncio; from app.scheduler import run_daily_jobs; print('inserted:', asyncio.run(run_daily_jobs()))"

seed-reset:  ## seed 카드 삭제 + worker 재시작 (재시드)
	docker compose exec db psql -U show -d showmoney -c \
	  "DELETE FROM curation_items WHERE source_id='seed';"
	docker compose restart worker


## ───────── ④ 배포 / 외부 노출 ─────────

# Cloudflare Tunnel for 5명 베타 초대 링크 (cycle 3 council A2 + M1).
# 설치: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/
tunnel:  ## Cloudflare Tunnel 임시 URL 발급 (cloudflared 설치 필요)
	@command -v cloudflared >/dev/null 2>&1 || \
	  { echo "❌ cloudflared 미설치 — brew install cloudflared 또는 설치 가이드 링크 참조"; exit 1; }
	cloudflared tunnel --url http://localhost:6993


## ───────── ⑤ 디버그 / 코드 ─────────

fmt:  ## ruff format + check --fix
	ruff format app tests
	ruff check --fix app tests

clean:  ## __pycache__ / .pytest_cache 정리
	find . -type d -name __pycache__ -exec rm -rf {} + 2>/dev/null || true
	rm -rf .pytest_cache .ruff_cache
