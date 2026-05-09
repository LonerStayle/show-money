import re
from datetime import datetime
from decimal import Decimal
from typing import Annotated, Literal, Union

from pydantic import BaseModel, ConfigDict, Field, PositiveInt, field_validator

ANON_USER_ID_RE = r"^anon_[0-9a-f]{32}$"


class CurationItemOut(BaseModel):
    model_config = ConfigDict(from_attributes=True)

    id: int
    title: str
    body: str
    category: str
    impact_amount: Decimal | None
    impact_unit: str
    cta_label: str
    cta_url: str
    published_at: datetime


# Cycle 4 V4 (AC-4.7): /api/stats 응답.
class StatsResponse(BaseModel):
    dau: int
    useful_ratio: float  # 0.0 ~ 1.0
    cta_clicks: int
    streak_days: int
    dart_success: float
    gov24_success: float


# --- Event payloads ---


class CurationItemClickPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    item_id: PositiveInt
    cta_url: str | None = None
    session_id: str | None = None


class SessionOpenPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")


class FeedbackLabelPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    item_id: PositiveInt
    label: Literal["useful", "useless", "already_known"]


class CurationItemPublishedPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str
    items_count: int = Field(ge=0)
    success: bool = True


class CurationFetchEmptyPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    source_id: str
    reason: str | None = None


# --- Event envelopes (discriminated by event_type) ---


class _EventBase(BaseModel):
    model_config = ConfigDict(extra="forbid")

    user_id: str | None = None

    @field_validator("user_id")
    @classmethod
    def _check_user_id(cls, v: str | None) -> str | None:
        if v is None:
            return v
        if not re.fullmatch(ANON_USER_ID_RE, v):
            raise ValueError(f"user_id must match {ANON_USER_ID_RE!r}, got: {v!r}")
        return v


class CurationItemClickIn(_EventBase):
    event_type: Literal["curation_item_click"]
    payload: CurationItemClickPayload


class SessionOpenIn(_EventBase):
    event_type: Literal["session_open"]
    payload: SessionOpenPayload = Field(default_factory=SessionOpenPayload)


class FeedbackLabelIn(_EventBase):
    event_type: Literal["feedback_label"]
    payload: FeedbackLabelPayload


class CurationItemPublishedIn(_EventBase):
    event_type: Literal["curation_item_published"]
    payload: CurationItemPublishedPayload


class CurationFetchEmptyIn(_EventBase):
    event_type: Literal["curation_fetch_empty"]
    payload: CurationFetchEmptyPayload


EventIn = Annotated[
    Union[
        CurationItemClickIn,
        SessionOpenIn,
        FeedbackLabelIn,
        CurationItemPublishedIn,
        CurationFetchEmptyIn,
    ],
    Field(discriminator="event_type"),
]
