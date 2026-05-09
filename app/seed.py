"""Cycle 1 thin wrapper retained for backwards-compat.

Cycle 2 moved seed logic into `app.sources.seed_adapter.SeedAdapter` +
`app.curation.upsert.upsert_items`. This module preserves `run()` so existing
callers (older worker entrypoint, tests) keep working.
"""
import logging

from app.curation.upsert import upsert_items
from app.sources.seed_adapter import SeedAdapter

log = logging.getLogger("seed")


async def run() -> int:
    adapter = SeedAdapter()
    items = await adapter.fetch()
    return await upsert_items(items)
