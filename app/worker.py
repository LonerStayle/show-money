import asyncio
import logging

from app.middleware import configure_logging
from app.scheduler import build_scheduler, start_scheduler

configure_logging()
log = logging.getLogger("worker")


async def main() -> None:
    log.info("worker starting — building scheduler")
    scheduler = build_scheduler()
    await start_scheduler(scheduler)
    log.info("worker idle — scheduler running")
    while True:
        await asyncio.sleep(60)


if __name__ == "__main__":
    asyncio.run(main())
