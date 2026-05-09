"""APScheduler-driven daily curation job.

Single in-process scheduler running inside the worker. Job:
1. For each registered SourceAdapter: fetch + upsert
2. Emit `curation_item_published` event per adapter (items_count payload)

Catch-up: on startup, if no `curation_item_published` row exists for today (KST),
run the job immediately so cycle-2 STOP-condition "7-day publish streak" can
start measuring without waiting until 04:00 KST tomorrow.

NOTE (qa-regression cycle 2 surface): single in-process scheduler — multi-instance
scaling needs an external store (cycle 3+, swap to pg_cron or external worker).
"""
import logging
from datetime import datetime, timedelta, timezone

from apscheduler.schedulers.asyncio import AsyncIOScheduler
from apscheduler.triggers.cron import CronTrigger
from sqlalchemy import func, select

from app.config import settings
from app.curation.upsert import upsert_items
from app.db import SessionLocal
from app.events_writer import write_event
from app.models import Event
from app.sources.base import SourceAdapter
from app.sources.dart_adapter import DartAdapter
from app.sources.gov24_adapter import Gov24Adapter
from app.sources.rss_adapter import RssAdapter, parse_rss_feeds
from app.sources.seed_adapter import SeedAdapter

log = logging.getLogger("scheduler")

KST = timezone(timedelta(hours=9))


def _build_default_adapters() -> list[SourceAdapter]:
    adapters: list[SourceAdapter] = [SeedAdapter()]
    if settings.dart_api_key:
        adapters.append(DartAdapter(api_key=settings.dart_api_key))
    if settings.gov24_api_key:
        adapters.append(Gov24Adapter(api_key=settings.gov24_api_key))
    rss_feeds = parse_rss_feeds(settings.rss_feeds)
    if rss_feeds:
        adapters.append(RssAdapter(feeds=rss_feeds))
    return adapters


DEFAULT_ADAPTERS: list[SourceAdapter] = _build_default_adapters()


async def run_daily_jobs(adapters: list[SourceAdapter] | None = None) -> int:
    """Run every adapter once. Returns total inserted rows across adapters.

    Cycle 3 (council ideas Q2/Q3):
    - 어댑터 실패 시 `curation_item_published` 의 `success=False` 로 emit
      (catch-up 가드가 success=true 만 신뢰하므로 streak 가 위조되지 않음).
    - items_count==0 시 `curation_fetch_empty` 별도 이벤트 emit (모니터링 alert).
    """
    adapters = adapters or DEFAULT_ADAPTERS
    total_inserted = 0
    for adapter in adapters:
        try:
            items = await adapter.fetch()
            inserted = await upsert_items(items)
            total_inserted += inserted
            # H2 fix (cycle 3 QA): published(success=true) 를 먼저 emit — catch-up 가드가 의존하는 핵심 이벤트.
            # fetch_empty 는 모니터링 alert 용 보조 이벤트라 published 보장 후 best-effort 로 emit.
            await write_event(
                "curation_item_published",
                {
                    "source_id": adapter.source_id,
                    "items_count": len(items),
                    "success": True,
                },
            )
            if len(items) == 0:
                try:
                    await write_event(
                        "curation_fetch_empty",
                        {"source_id": adapter.source_id, "reason": "no items returned"},
                    )
                except Exception:
                    log.exception(
                        "failed to emit curation_fetch_empty for source=%s "
                        "(published already recorded — catch-up safe)",
                        adapter.source_id,
                    )
            log.info(
                "daily job: source=%s fetched=%d inserted=%d",
                adapter.source_id,
                len(items),
                inserted,
            )
        except Exception:
            log.exception("daily job failed for source=%s", adapter.source_id)
            try:
                await write_event(
                    "curation_item_published",
                    {
                        "source_id": adapter.source_id,
                        "items_count": 0,
                        "success": False,
                    },
                )
            except Exception:
                log.exception(
                    "failed to emit curation_item_published(success=False) for source=%s",
                    adapter.source_id,
                )
    return total_inserted


async def _published_today_kst() -> bool:
    """오늘 (KST) success=true 인 published 이벤트가 있는가.

    success=False (어댑터 실패) 행은 무시 — catch-up 시 다시 시도하기 위함.
    """
    today_kst = datetime.now(tz=KST).date()
    start = datetime.combine(today_kst, datetime.min.time(), tzinfo=KST)
    async with SessionLocal() as session:
        count = (
            await session.execute(
                select(func.count(Event.id)).where(
                    Event.event_type == "curation_item_published",
                    Event.payload["success"].astext == "true",
                    Event.occurred_at >= start.astimezone(timezone.utc),
                )
            )
        ).scalar_one()
    return count > 0


def build_scheduler(adapters: list[SourceAdapter] | None = None) -> AsyncIOScheduler:
    scheduler = AsyncIOScheduler(timezone=KST)
    adapters = adapters or DEFAULT_ADAPTERS

    async def _job() -> None:
        await run_daily_jobs(adapters)

    scheduler.add_job(
        _job,
        trigger=CronTrigger(hour=4, minute=0, timezone=KST),
        id="daily_curation",
        misfire_grace_time=3600,
        coalesce=True,
        replace_existing=True,
    )
    return scheduler


async def start_scheduler(scheduler: AsyncIOScheduler) -> None:
    """Run catch-up first (if today not yet published), then start scheduler."""
    if not await _published_today_kst():
        log.info("catch-up: no published event for today — running daily jobs now")
        await run_daily_jobs()
    scheduler.start()
    log.info("scheduler started (next: 04:00 KST)")
