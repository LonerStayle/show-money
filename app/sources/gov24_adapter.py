"""Gov24 (공공데이터포털) 청년 정책 카탈로그 adapter (cycle 4 G1, AC-4.1).

청년 정책 카탈로그 — 창업 / 주거 / 금융 / 취업 / 멘토링 등 sub_category 분산.
DART 어댑터와 동일한 3-layer 구조 (_client.http_get_json + _filter.whitelist_filter
+ _normalize.to_normalized_item) + curation.normalize chokepoint 활용.

GOV24_API_KEY 미설정 시 silent skip — DART 어댑터 패턴 동일.
"""
import logging
from datetime import datetime, timezone
from decimal import Decimal
from typing import Any

from app.curation.normalize import (
    normalize_category,
    normalize_cta_url,
    normalize_summary,
)
from app.sources._client import http_get_json
from app.sources._filter import whitelist_filter
from app.sources._normalize import to_normalized_item
from app.sources.base import NormalizedItem, SourceAdapter

log = logging.getLogger("sources.gov24")

GOV24_LIST_URL = "https://api.odcloud.kr/api/youth_policy/v1/list"
HTTP_TIMEOUT_SECONDS = 10.0
TOTAL_TIMEOUT_SECONDS = 15.0
MAX_ITEMS_PER_RUN = 30

# 청년 정책 sub_category 화이트리스트 (cycle 4 IDEATION 합의 = 청년 페르소나 정합).
SUB_CATEGORY_WHITELIST: frozenset[str] = frozenset({
    "창업", "주거", "금융", "취업",
})


class Gov24Adapter(SourceAdapter):
    source_id: str = "gov24"

    def __init__(self, api_key: str | None) -> None:
        self.api_key = api_key

    async def fetch(self) -> list[NormalizedItem]:
        if not self.api_key:
            log.warning("GOV24_API_KEY 미설정 — adapter skip")
            return []

        try:
            raw_items = await self._fetch_raw()
        except Exception:
            log.exception("Gov24 fetch failed (raw)")
            return []

        # sub_category 가 화이트리스트 안일 때만 통과 (멘토링 등 비금전 정책 제외 옵션).
        matches = whitelist_filter(
            raw_items,
            key_fn=lambda r: str(r.get("sub_category") or "") or None,
            allowed_codes=SUB_CATEGORY_WHITELIST,
            max_items=MAX_ITEMS_PER_RUN,
        )

        out: list[NormalizedItem] = []
        for raw, _code in matches:
            item = self._to_item(raw)
            if item is not None:
                out.append(item)
        log.info("Gov24 fetch: total=%d whitelisted=%d", len(raw_items), len(out))
        return out

    async def _fetch_raw(self) -> list[dict[str, Any]]:
        """청년 정책 카탈로그 호출. cycle 4 fixture (tests/fixtures/gov24/youth_policy.json) 와 schema 정합."""
        data = await http_get_json(
            GOV24_LIST_URL,
            params={
                "serviceKey": self.api_key,
                "page": "1",
                "perPage": str(MAX_ITEMS_PER_RUN),
            },
            source_id=self.source_id,
            client_timeout=HTTP_TIMEOUT_SECONDS,
            total_timeout=TOTAL_TIMEOUT_SECONDS,
        )
        items = data.get("data") or []
        if not isinstance(items, list):
            log.error("Gov24 response 'data' field is not a list: %r", type(items))
            return []
        return items

    def _to_item(self, raw: dict[str, Any]) -> NormalizedItem | None:
        policy_name = raw.get("policy_name")
        apply_url = normalize_cta_url(raw.get("apply_url"))
        if not policy_name or apply_url is None:
            log.error("Gov24 item rejected: name=%r apply_url=%r", policy_name, raw.get("apply_url"))
            return None

        title = f"[청년 정책] {policy_name}"
        summary = raw.get("summary", "")
        body = normalize_summary(summary, max_chars=120) or "지원 대상/조건 원문 확인."
        amount = raw.get("support_amount_krw")
        impact_amount: Decimal | None = None
        if isinstance(amount, (int, float)) and amount > 0:
            impact_amount = Decimal(str(amount))

        return to_normalized_item(
            source_id=self.source_id,
            title=title,
            body=body,
            category=normalize_category("youth_policy"),
            cta_label="신청 안내 보기",
            cta_url=apply_url,
            published_at=_parse_deadline(raw.get("deadline")),
            impact_amount=impact_amount,
            impact_unit="KRW",
        )


def _parse_deadline(deadline: object) -> datetime:
    """deadline 'YYYY-MM-DD' → UTC midnight. 없으면 now."""
    if isinstance(deadline, str) and len(deadline) == 10:
        try:
            return datetime.fromisoformat(deadline).replace(tzinfo=timezone.utc)
        except ValueError:
            pass
    return datetime.now(tz=timezone.utc)
