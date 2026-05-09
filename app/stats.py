"""Stats SQL aggregations for GET /api/stats (cycle 4 V4, AC-4.7).

DAU / 유용함 비율 / cta_click / 7일 streak / DART success / Gov24 success
6 지표를 단일 응답 dict 으로 반환. 단일 트랜잭션 안에서 6 SQL 실행.

성능 가이드: spec.md §5 비기능 — 응답 < 200ms (5명 베타 환경 기준).
"""
import logging
from datetime import datetime, timedelta, timezone

from sqlalchemy import func, select

from app.db import SessionLocal
from app.models import Event

log = logging.getLogger("stats")

KST = timezone(timedelta(hours=9))


def _today_start_kst_utc() -> datetime:
    today_kst = datetime.now(tz=KST).date()
    start = datetime.combine(today_kst, datetime.min.time(), tzinfo=KST)
    return start.astimezone(timezone.utc)


def _streak_window_start_utc(days: int = 14) -> datetime:
    """streak 계산용 lookback window — 최근 N일 (KST 자정 기준)."""
    today_kst = datetime.now(tz=KST).date()
    start_kst = datetime.combine(today_kst - timedelta(days=days - 1), datetime.min.time(), tzinfo=KST)
    return start_kst.astimezone(timezone.utc)


async def collect_stats() -> dict:
    """6 지표 단일 dict 반환. DB 미가용 시 모든 값 0 반환 (silent fallback)."""
    try:
        async with SessionLocal() as s:
            today_utc = _today_start_kst_utc()

            # 1. DAU: 오늘 (KST) session_open distinct user_id
            dau = (await s.execute(
                select(func.count(func.distinct(Event.user_id)))
                .where(
                    Event.event_type == "session_open",
                    Event.occurred_at >= today_utc,
                )
            )).scalar_one() or 0

            # 2. useful_ratio: 전체 feedback_label 중 useful 비율
            label_total = (await s.execute(
                select(func.count(Event.id))
                .where(Event.event_type == "feedback_label")
            )).scalar_one() or 0
            label_useful = (await s.execute(
                select(func.count(Event.id))
                .where(
                    Event.event_type == "feedback_label",
                    Event.payload["label"].astext == "useful",
                )
            )).scalar_one() or 0
            useful_ratio = (label_useful / label_total) if label_total > 0 else 0.0

            # 3. cta_clicks 누적
            cta_clicks = (await s.execute(
                select(func.count(Event.id))
                .where(Event.event_type == "curation_item_click")
            )).scalar_one() or 0

            # 4. 7일 streak — 최근 14일 lookback 안에서 success=true published 가
            #    오늘부터 거꾸로 연속된 일수 카운트.
            streak_days = await _compute_streak_days(s)

            # 5. DART success rate — published(source=dart) 의 success=true 비율
            dart_success = await _adapter_success_rate(s, "dart")

            # 6. Gov24 success rate
            gov24_success = await _adapter_success_rate(s, "gov24")

            return {
                "dau": int(dau),
                "useful_ratio": round(float(useful_ratio), 4),
                "cta_clicks": int(cta_clicks),
                "streak_days": int(streak_days),
                "dart_success": round(float(dart_success), 4),
                "gov24_success": round(float(gov24_success), 4),
            }
    except Exception:
        log.exception("collect_stats failed — returning zero fallback")
        return {
            "dau": 0,
            "useful_ratio": 0.0,
            "cta_clicks": 0,
            "streak_days": 0,
            "dart_success": 0.0,
            "gov24_success": 0.0,
        }


async def _compute_streak_days(session) -> int:
    """오늘부터 역으로 연속 success=true published 가 있는 일수.

    Implementation: 14일 lookback 으로 모든 published(success=true) 행의
    occurred_at::date 를 set 으로 모은 후, 오늘부터 거꾸로 set 멤버십 검사.
    """
    window_start = _streak_window_start_utc(days=14)
    rows = (await session.execute(
        select(Event.occurred_at).where(
            Event.event_type == "curation_item_published",
            Event.payload["success"].astext == "true",
            Event.occurred_at >= window_start,
        )
    )).all()
    if not rows:
        return 0

    days_with_publish: set = set()
    for (occurred,) in rows:
        # cycle 4 QA E1 fix: SQLAlchemy 가 'TIMESTAMP WITHOUT TIME ZONE' 컬럼에서 naive
        # datetime 반환 시 astimezone() 가 시스템 TZ 를 UTC 로 잘못 해석. 컨테이너 TZ
        # 비-UTC 환경에서 streak ±9시간 오류 발생 — naive 값은 UTC 로 명시적 가정.
        if occurred.tzinfo is None:
            occurred = occurred.replace(tzinfo=timezone.utc)
        occurred_kst = occurred.astimezone(KST).date()
        days_with_publish.add(occurred_kst)

    today_kst = datetime.now(tz=KST).date()
    streak = 0
    cursor = today_kst
    while cursor in days_with_publish:
        streak += 1
        cursor = cursor - timedelta(days=1)
    return streak


async def _adapter_success_rate(session, source_id: str) -> float:
    """published(source_id=X) 의 success=true / total."""
    total = (await session.execute(
        select(func.count(Event.id)).where(
            Event.event_type == "curation_item_published",
            Event.payload["source_id"].astext == source_id,
        )
    )).scalar_one() or 0
    if total == 0:
        return 0.0
    success = (await session.execute(
        select(func.count(Event.id)).where(
            Event.event_type == "curation_item_published",
            Event.payload["source_id"].astext == source_id,
            Event.payload["success"].astext == "true",
        )
    )).scalar_one() or 0
    return success / total
