.PHONY: up down logs test test-local test-build fmt seed-reset tunnel

up:
	docker compose up -d --build

down:
	docker compose down -v

logs:
	docker compose logs -f --tail=200

test-build:
	docker build -f Dockerfile.test -t show-money-test .

test: test-build
	docker run --rm --network show-money_default -e API_BASE=http://api:8000 show-money-test pytest -q tests/

test-local:
	API_BASE=http://localhost:8000 pytest -q tests/

fmt:
	ruff format app tests
	ruff check --fix app tests

seed-reset:
	docker compose exec db psql -U show -d showmoney -c "DELETE FROM curation_items WHERE source_id='seed';"
	docker compose restart worker

# Cycle 3 — Cloudflare Tunnel for 5명 베타 초대 링크 (council A2 + M1).
# 사용 전 cloudflared 설치 필요: https://developers.cloudflare.com/cloudflare-one/connections/connect-networks/downloads/
tunnel:
	cloudflared tunnel --url http://localhost:5173
