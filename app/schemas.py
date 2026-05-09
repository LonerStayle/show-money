from datetime import datetime
from decimal import Decimal
from typing import Literal

from pydantic import BaseModel, ConfigDict, PositiveInt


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


class CurationItemClickPayload(BaseModel):
    model_config = ConfigDict(extra="forbid")

    item_id: PositiveInt
    session_id: str | None = None


class EventIn(BaseModel):
    model_config = ConfigDict(extra="forbid")

    event_type: Literal["curation_item_click"]
    payload: CurationItemClickPayload
    user_id: str | None = None
