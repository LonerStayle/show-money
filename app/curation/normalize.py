"""Curation normalize chokepoint (cycle 4 a2, AC-4.3).

cta_url + summary + category 의 단일 화이트리스트/검증 지점. 모든 어댑터 +
upsert 경로가 이 모듈을 통과해야 한다 — cycle 3 C2 (rcept_no path injection)
이후 cta_url 검증을 단일 chokepoint 로 강화.

설계 원칙:
- pure function (DB / 네트워크 의존 X)
- 거부는 None 또는 fallback 으로 표현 (예외 던지지 않음 — 어댑터가 skip 결정)
- 단일 진실 원천 (whitelist 변경 시 이 파일만 수정)
"""
import logging
from urllib.parse import urlparse

log = logging.getLogger("curation.normalize")

ALLOWED_URL_SCHEMES = ("https",)
PATH_TRAVERSAL_TOKENS = ("..", "//")  # path 안의 //, .. 모두 차단

CATEGORY_WHITELIST: tuple[str, ...] = (
    "government_grant",
    "investment",
    "youth_policy",
    "economy",
    "tax_saving",
    "side_income",
    "real_estate",
    "stock",
)
DEFAULT_CATEGORY = "investment"


def normalize_cta_url(url: object) -> str | None:
    """Return url if it's https + no path traversal; None otherwise.

    cycle 1 chokepoint(`_validate_cta_url`) 강화 — cycle 3 C2 의 rcept_no
    URL injection 패턴까지 차단:
    - 비문자열 / 빈 값 → None
    - scheme 가 https 아님 → None
    - path 에 '..' 또는 연속 '//' 포함 (host 직후 single '//' 제외) → None
    """
    if not isinstance(url, str) or not url:
        return None

    try:
        parsed = urlparse(url)
    except Exception:
        log.error("normalize_cta_url parse failed: %r", url)
        return None

    if parsed.scheme not in ALLOWED_URL_SCHEMES:
        return None
    if not parsed.netloc:
        return None

    # path traversal 또는 연속 슬래시 차단 (path 만 검사 — query/fragment 제외)
    path = parsed.path or ""
    if ".." in path:
        return None
    # 연속 슬래시 (/foo//bar) 차단 — 정상 https://host/path 는 path 가 /foo
    if "//" in path:
        return None

    return url


def normalize_summary(text: object, max_chars: int = 80) -> str:
    """Trim summary to max_chars + ellipsis. Empty → ''."""
    if not isinstance(text, str) or not text:
        return ""
    cleaned = " ".join(text.split())  # collapse whitespace
    if len(cleaned) <= max_chars:
        return cleaned
    return cleaned[: max_chars - 1].rstrip() + "…"


def normalize_category(raw: object) -> str:
    """Map raw category to whitelist; fallback to DEFAULT_CATEGORY on miss."""
    if not isinstance(raw, str):
        return DEFAULT_CATEGORY
    cleaned = raw.strip().lower()
    if cleaned in CATEGORY_WHITELIST:
        return cleaned
    log.warning("normalize_category unknown=%r → fallback %s", raw, DEFAULT_CATEGORY)
    return DEFAULT_CATEGORY
