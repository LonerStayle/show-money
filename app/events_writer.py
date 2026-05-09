"""Single entry point for INSERT into the `events` table.

Convention (council-feedback C4): ORM `Event(...)` must NOT be constructed
directly anywhere outside this module. All event writes — from API handlers,
the worker, future cron jobs, and analytics — go through `write_event()` so
that the Pydantic discriminated-union (schemas.EventIn) is enforced uniformly.

Cycle 2 additions:
- `feedback_label` events get a 24h dedup guard against (item_id, user_id, label)
  via the partial index `events_label_lookup_idx`.
"""
from datetime import datetime, timedelta, timezone

from pydantic import TypeAdapter, ValidationError
from sqlalchemy import or_, select
from sqlalchemy.ext.asyncio import AsyncSession

from app import metrics
from app.db import SessionLocal
from app.models import Event
from app.schemas import EventIn

_event_adapter: TypeAdapter = TypeAdapter(EventIn)


class EventValidationError(Exception):
    """Raised when an event payload fails Pydantic discriminated-union validation."""


class EventDuplicateError(Exception):
    """Raised when a feedback_label is a duplicate within the 24h dedup window."""


async def write_event(
    event_type: str,
    payload: dict | None = None,
    user_id: str | None = None,
    *,
    session: AsyncSession | None = None,
) -> int:
    """Validate and persist a single event row.

    Returns the inserted row id. Raises:
    - `EventValidationError` on schema mismatch
    - `EventDuplicateError` for feedback_label within 24h of an identical (item, user, label) triple
    """
    try:
        event = _event_adapter.validate_python(
            {"event_type": event_type, "payload": payload or {}, "user_id": user_id}
        )
    except ValidationError as exc:
        metrics.inc("schema_validation_errors_total")
        raise EventValidationError(str(exc)) from exc

    if session is not None:
        return await _insert(session, event)

    async with SessionLocal() as owned:
        return await _insert(owned, event)


async def _insert(session: AsyncSession, event) -> int:
    if event.event_type == "feedback_label":
        await _ensure_label_dedup(session, event)

    row = Event(
        event_type=event.event_type,
        payload=event.payload.model_dump(),
        user_id=event.user_id,
    )
    session.add(row)
    await session.commit()
    await session.refresh(row)
    return row.id


async def _ensure_label_dedup(session: AsyncSession, event) -> None:
    """Block a duplicate `(item_id, user_id, label)` within a 24h window.

    Compares JSONB payload via the `->>` text accessor (matches the
    `events_label_lookup_idx` partial index from alembic 0002 exactly).
    Treats NULL user_id as 'NULL == NULL' so anonymous-without-id traffic
    cannot bypass dedup by sending user_id=null.
    """
    cutoff = datetime.now(tz=timezone.utc) - timedelta(hours=24)

    if event.user_id is None:
        user_id_clause = Event.user_id.is_(None)
    else:
        user_id_clause = Event.user_id == event.user_id

    stmt = (
        select(Event.id)
        .where(
            Event.event_type == "feedback_label",
            user_id_clause,
            Event.payload["item_id"].astext == str(event.payload.item_id),
            Event.payload["label"].astext == event.payload.label,
            Event.occurred_at > cutoff,
        )
        .limit(1)
    )
    existing = (await session.execute(stmt)).scalar_one_or_none()
    if existing is not None:
        raise EventDuplicateError(
            f"feedback_label dedup: (item_id={event.payload.item_id}, "
            f"user_id={event.user_id}, label={event.payload.label}) within 24h"
        )
