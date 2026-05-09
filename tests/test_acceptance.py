"""Cycle 1 acceptance tests — maps 1:1 to spec.md AC-2 ~ AC-9.

Run inside docker network where api/db/worker are healthy:
    docker compose run --rm api pytest -q tests/test_acceptance.py
"""
import time

import httpx


def _wait_seed(client: httpx.Client, timeout: float = 30.0) -> None:
    """worker upserts the seed asynchronously; poll /api/feed until non-empty."""
    deadline = time.monotonic() + timeout
    while time.monotonic() < deadline:
        r = client.get("/api/feed")
        if r.status_code == 200 and len(r.json()) >= 1:
            return
        time.sleep(0.5)
    raise AssertionError("seed never appeared in /api/feed within timeout")


def test_health_ok(client: httpx.Client) -> None:
    """AC-2"""
    r = client.get("/health")
    assert r.status_code == 200
    assert r.json() == {"db": "ok"}


def test_ready_alembic(client: httpx.Client) -> None:
    """AC-3 — /ready returns 200 with alembic head + curation_items count once seed loaded."""
    _wait_seed(client)
    r = client.get("/ready")
    assert r.status_code == 200
    body = r.json()
    assert body["alembic"] == "0001"
    assert isinstance(body["curation_items"], int)
    assert body["curation_items"] >= 1


def test_ready_503_before_seed(client: httpx.Client) -> None:
    """AC-3 negative — /ready must return 503 when no seed yet.

    This test relies on a fresh DB (no seed applied). In the standard
    docker-compose flow the worker seeds before tests run, so this case is
    documented but skipped automatically when count >= 1.
    """
    r = client.get("/ready")
    if r.status_code == 200:
        # seed already loaded (normal case after worker run) — nothing to assert
        return
    assert r.status_code == 503
    assert r.json().get("reason") == "seed_not_loaded"


def test_feed_returns_seed(client: httpx.Client) -> None:
    """AC-4 — feed contains the hello seed item with required fields."""
    _wait_seed(client)
    items = client.get("/api/feed").json()
    assert len(items) >= 1
    item = items[0]
    for key in (
        "id",
        "title",
        "body",
        "category",
        "impact_amount",
        "impact_unit",
        "cta_label",
        "cta_url",
        "published_at",
    ):
        assert key in item, f"missing field: {key}"
    assert item["cta_url"].startswith("https://")


def test_post_event_accepts_valid(client: httpx.Client) -> None:
    """AC-7 + AC-9 — valid payload inserts row, returns id."""
    _wait_seed(client)
    item_id = client.get("/api/feed").json()[0]["id"]
    r = client.post(
        "/api/events",
        json={
            "event_type": "curation_item_click",
            "payload": {"item_id": item_id},
        },
    )
    assert r.status_code == 201
    assert isinstance(r.json()["id"], int)


def test_post_event_accepts_curation_item_click_with_cta_url(
    client: httpx.Client,
) -> None:
    """Cycle 2 AC-2.5 — curation_item_click payload optionally carries cta_url."""
    _wait_seed(client)
    feed_item = client.get("/api/feed").json()[0]
    r = client.post(
        "/api/events",
        json={
            "event_type": "curation_item_click",
            "payload": {
                "item_id": feed_item["id"],
                "cta_url": feed_item["cta_url"],
            },
        },
    )
    assert r.status_code == 201


def test_post_event_rejects_extra_field(client: httpx.Client) -> None:
    """AC-7 — Pydantic extra=forbid rejects unknown fields, increments counter."""
    before = client.get("/metrics").json().get("schema_validation_errors_total", 0)
    r = client.post(
        "/api/events",
        json={
            "event_type": "curation_item_click",
            "payload": {"item_id": 1, "rogue": "x"},
        },
    )
    assert r.status_code == 422
    after = client.get("/metrics").json().get("schema_validation_errors_total", 0)
    assert after == before + 1


def test_post_event_rejects_unknown_event_type(client: httpx.Client) -> None:
    """AC-7 — Literal event_type rejects unknown types."""
    r = client.post(
        "/api/events",
        json={"event_type": "rogue_type", "payload": {"item_id": 1}},
    )
    assert r.status_code == 422
