"""In-memory counter for the API process.

NOTE: cycle 1 deliberately runs uvicorn with the default single worker.
asyncio is single-threaded per loop, so plain dict updates are atomic enough
for `inc` / `snapshot` without a lock. If we ever scale to `--workers N`,
we MUST migrate to a shared store (Redis, prometheus client_python, or
events table) — see qa-findings.md F3 + tracker for cycle 2.
"""
from collections import defaultdict

_counters: dict[str, int] = defaultdict(int)


def inc(name: str, by: int = 1) -> None:
    _counters[name] += by


def snapshot() -> dict[str, int]:
    return dict(_counters)
