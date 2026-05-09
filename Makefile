.PHONY: up down logs test test-local fmt seed-reset

up:
	docker compose up -d --build

down:
	docker compose down -v

logs:
	docker compose logs -f --tail=200

test:
	docker compose run --rm -e API_BASE=http://api:8000 api pytest -q tests/test_acceptance.py

test-local:
	API_BASE=http://localhost:8000 pytest -q tests/test_acceptance.py

fmt:
	ruff format app tests
	ruff check --fix app tests

seed-reset:
	docker compose exec db psql -U show -d showmoney -c "DELETE FROM curation_items WHERE source_id='seed';"
	docker compose restart worker
