"""Common whitelist filter helper for source adapters (cycle 4 A1 2/3).

DartAdapter 의 `pblntf_detail_ty in {A001~A005}` whitelist 패턴 일반화.
Gov24Adapter, 향후 RSS 등도 동일 헬퍼로 카테고리/타입 필터를 표현할 수 있게 한다.

설계:
- pure function (DB 의존 X, 호출자가 raw list 와 정책을 모두 주입)
- key_fn 으로 raw 의 어느 필드를 기준으로 매칭할지 호출자가 결정
"""
from collections.abc import Callable, Iterable
from typing import Any, TypeVar

T = TypeVar("T")


def whitelist_filter(
    raw_list: Iterable[dict[str, Any]],
    *,
    key_fn: Callable[[dict[str, Any]], str | None],
    allowed_codes: set[str] | frozenset[str] | dict[str, T],
    max_items: int | None = None,
) -> list[tuple[dict[str, Any], str]]:
    """Filter raw_list to entries whose key_fn(raw) is in allowed_codes.

    Returns list of (raw, matched_code) tuples — caller can lookup metadata
    in `allowed_codes` (when it's a dict) by the second element.

    Skips entries with falsy key, missing code, or beyond max_items cap.
    """
    out: list[tuple[dict[str, Any], str]] = []
    for raw in raw_list:
        if max_items is not None and len(out) >= max_items:
            break
        code = key_fn(raw)
        if not code:
            continue
        if code in allowed_codes:
            out.append((raw, code))
    return out
