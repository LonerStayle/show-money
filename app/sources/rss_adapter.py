"""RSS adapter (cycle 5 G5, AC-5.1~5.3).

Generic RSS-to-NormalizedItem adapter. Multi-source 지원 — `RssFeed` 리스트로
URL + category + source_id suffix 를 받아 단일 어댑터 인스턴스가 모든 RSS
카탈로그를 fetch.

설계:
- DartAdapter / Gov24Adapter 와 동일한 SourceAdapter 인터페이스
- HTTP fetch 는 feedparser.parse() — XML/RSS 파싱 표준화
- feedparser 는 sync 라 asyncio.to_thread() 로 wrap (timeout 가드도 함께)
- normalize chokepoint (`app/curation/normalize.py`) 통과 — cta_url + summary + category
"""
import asyncio
import logging
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any

import feedparser

from app.curation.normalize import (
    normalize_category,
    normalize_cta_url,
    normalize_summary,
)
from app.sources._normalize import to_normalized_item
from app.sources.base import NormalizedItem, SourceAdapter

log = logging.getLogger("sources.rss")

TOTAL_TIMEOUT_SECONDS = 15.0
MAX_ITEMS_PER_FEED = 30


@dataclass(frozen=True)
class RssFeed:
    url: str
    category: str
    source_id_suffix: str


def parse_rss_feeds(raw: str) -> list[RssFeed]:
    """`url|category|suffix,url|category|suffix` → list[RssFeed].

    빈 문자열 / 형식 불일치 토큰은 skip + log.warning.
    """
    out: list[RssFeed] = []
    if not raw:
        return out
    for token in raw.split(","):
        parts = [p.strip() for p in token.split("|")]
        if len(parts) != 3 or not all(parts):
            log.warning("RSS_FEEDS token skipped (format url|category|suffix): %r", token)
            continue
        url, category, suffix = parts
        out.append(RssFeed(url=url, category=category, source_id_suffix=suffix))
    return out


class RssAdapter(SourceAdapter):
    source_id: str = "rss"  # top-level. 개별 entry 는 source_id="rss_<suffix>" 로 분리.

    def __init__(self, feeds: list[RssFeed]) -> None:
        self.feeds = feeds

    async def fetch(self) -> list[NormalizedItem]:
        if not self.feeds:
            log.warning("RSS_FEEDS 미설정 — RssAdapter skip")
            return []

        out: list[NormalizedItem] = []
        for feed in self.feeds:
            try:
                entries = await asyncio.wait_for(
                    asyncio.to_thread(_fetch_entries, feed.url),
                    timeout=TOTAL_TIMEOUT_SECONDS,
                )
            except asyncio.TimeoutError:
                log.exception("RSS feed timeout: %s", feed.url)
                continue
            except Exception:
                log.exception("RSS feed fetch failed: %s", feed.url)
                continue

            for raw in entries[:MAX_ITEMS_PER_FEED]:
                item = _to_item(raw, feed)
                if item is not None:
                    out.append(item)

        log.info("RSS fetch: feeds=%d items=%d", len(self.feeds), len(out))
        return out


def _fetch_entries(url: str) -> list[Any]:
    """feedparser.parse 동기 호출 — entries list 만 반환."""
    parsed = feedparser.parse(url)
    if parsed.bozo:
        log.warning("RSS bozo flag set for %s: %s", url, getattr(parsed, "bozo_exception", None))
    return list(parsed.entries or [])


def _to_item(entry: Any, feed: RssFeed) -> NormalizedItem | None:
    title = (getattr(entry, "title", "") or "").strip()
    link = getattr(entry, "link", "") or ""
    raw_summary = getattr(entry, "summary", "") or getattr(entry, "description", "") or ""
    body = normalize_summary(raw_summary, max_chars=120)

    cta_url = normalize_cta_url(link)
    if not title or cta_url is None:
        log.error("RSS entry rejected: title=%r link=%r feed=%s", title, link, feed.source_id_suffix)
        return None

    return to_normalized_item(
        source_id=f"rss_{feed.source_id_suffix}",
        title=title,
        body=body or "RSS 원문 확인.",
        category=normalize_category(feed.category),
        cta_label="원문 보기",
        cta_url=cta_url,
        published_at=_parse_pubdate(entry),
    )


def _parse_pubdate(entry: Any) -> datetime:
    """feedparser entry 의 published_parsed (struct_time) → UTC datetime."""
    pp = getattr(entry, "published_parsed", None) or getattr(entry, "updated_parsed", None)
    if pp is None:
        return datetime.now(tz=timezone.utc)
    try:
        return datetime(*pp[:6], tzinfo=timezone.utc)
    except (TypeError, ValueError):
        return datetime.now(tz=timezone.utc)
