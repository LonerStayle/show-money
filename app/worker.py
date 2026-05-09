import asyncio
import logging

from app.seed import run as run_seed

logging.basicConfig(level=logging.INFO, format="%(asctime)s [worker] %(message)s")
log = logging.getLogger("worker")


async def main() -> None:
    log.info("worker starting — seed run")
    inserted = await run_seed()
    log.info("seed done (inserted=%d) — entering idle loop", inserted)
    while True:
        await asyncio.sleep(30)


if __name__ == "__main__":
    asyncio.run(main())
