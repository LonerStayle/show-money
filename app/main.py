from fastapi import FastAPI, HTTPException, Request, Response, status
from fastapi.middleware.cors import CORSMiddleware
from slowapi import Limiter, _rate_limit_exceeded_handler
from slowapi.errors import RateLimitExceeded
from slowapi.util import get_remote_address
from sqlalchemy import func, select, text

from app import metrics
from app.config import Settings
from app.db import SessionLocal
from app.events_writer import EventDuplicateError, EventValidationError, write_event
from app.middleware import RequestIdMiddleware, configure_logging
from app.models import CurationItem
from app.schemas import CurationItemOut, StatsResponse
from app.stats import collect_stats

configure_logging()
settings = Settings()

app = FastAPI(title="show-money", version="0.1.0")
app.add_middleware(RequestIdMiddleware)
app.add_middleware(
    CORSMiddleware,
    allow_origins=settings.allowed_origins_list,
    allow_credentials=True,
    allow_methods=["GET", "POST", "OPTIONS"],
    allow_headers=["*"],
)

limiter = Limiter(key_func=get_remote_address)
app.state.limiter = limiter
app.add_exception_handler(RateLimitExceeded, _rate_limit_exceeded_handler)


@app.get("/health")
async def health(response: Response) -> dict[str, str]:
    try:
        async with SessionLocal() as session:
            await session.execute(text("SELECT 1"))
        return {"db": "ok"}
    except Exception:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"db": "down"}


@app.get("/ready")
async def ready(response: Response) -> dict[str, object]:
    try:
        async with SessionLocal() as session:
            version = (
                await session.execute(text("SELECT version_num FROM alembic_version"))
            ).scalar_one_or_none()
            if version is None:
                response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
                return {"alembic": "missing"}
            count = (
                await session.execute(select(func.count()).select_from(CurationItem))
            ).scalar_one()
            if count == 0:
                response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
                return {
                    "alembic": version,
                    "curation_items": 0,
                    "reason": "seed_not_loaded",
                }
            return {"alembic": version, "curation_items": count}
    except Exception as exc:
        response.status_code = status.HTTP_503_SERVICE_UNAVAILABLE
        return {"alembic": "error", "detail": str(exc)}


@app.get("/metrics")
async def get_metrics() -> dict[str, int]:
    return metrics.snapshot()


@app.get("/api/feed", response_model=list[CurationItemOut])
async def feed() -> list[CurationItem]:
    async with SessionLocal() as session:
        result = await session.execute(
            select(CurationItem).order_by(CurationItem.published_at.desc()).limit(10)
        )
        return list(result.scalars().all())


@app.get("/api/stats", response_model=StatsResponse)
@limiter.limit("60/minute")
async def get_stats(request: Request) -> StatsResponse:
    """Cycle 4 V4 (AC-4.7) — 6 지표 SQL 집계 (DAU / 유용함 / cta_click /
    streak / dart_success / gov24_success). DB 미가용 시 모든 값 0 폴백."""
    data = await collect_stats()
    return StatsResponse(**data)


@app.post("/api/events", status_code=status.HTTP_201_CREATED)
@limiter.limit("60/minute")
async def post_event(request: Request, raw: dict) -> dict[str, int]:
    try:
        event_id = await write_event(
            event_type=raw.get("event_type", ""),
            payload=raw.get("payload", {}),
            user_id=raw.get("user_id"),
        )
    except EventValidationError as exc:
        raise HTTPException(status_code=422, detail=str(exc)) from exc
    except EventDuplicateError as exc:
        raise HTTPException(status_code=409, detail=str(exc)) from exc
    return {"id": event_id}
