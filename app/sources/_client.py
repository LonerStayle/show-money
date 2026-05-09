"""Common HTTP fetch helper for source adapters (cycle 4 A1 1/3).

DartAdapter 의 `_fetch_raw` 패턴 (httpx 10s + asyncio.wait_for 15s 이중 timeout)
을 일반화. Gov24Adapter 등 신규 adapter 가 동일 안전망 위에서 구현되도록 한다.

설계 원칙:
- 외부 호출 1회 = 1 함수 호출 (재시도 / circuit breaker 는 cycle 5+)
- 두 종류 timeout 합산: client(connect+read) + outer(전체 await). 둘 중 하나 발화
  시 빈 dict 반환 (어댑터가 빈 리스트로 처리하기 쉬움)
- 응답 schema 검증은 adapter 영역. 본 모듈은 dict (or list) 반환만 보장
"""
import asyncio
import logging
from typing import Any

import httpx

log = logging.getLogger("sources._client")

DEFAULT_CLIENT_TIMEOUT = 10.0
DEFAULT_TOTAL_TIMEOUT = 15.0


async def http_get_json(
    url: str,
    params: dict[str, Any] | None = None,
    *,
    headers: dict[str, str] | None = None,
    client_timeout: float = DEFAULT_CLIENT_TIMEOUT,
    total_timeout: float = DEFAULT_TOTAL_TIMEOUT,
    source_id: str = "",
) -> dict[str, Any]:
    """GET JSON with double timeout guard. Returns {} on any failure.

    Failure modes mapped to empty dict (caller decides handling):
    - asyncio.TimeoutError (outer total_timeout)
    - httpx.TimeoutException / TransportError / HTTPStatusError
    - JSON decode error
    - Generic Exception (logged with source_id for grep)
    """

    async def _inner() -> dict[str, Any]:
        async with httpx.AsyncClient(timeout=client_timeout) as client:
            resp = await client.get(url, params=params, headers=headers)
            resp.raise_for_status()
            return resp.json()

    try:
        data = await asyncio.wait_for(_inner(), timeout=total_timeout)
    except asyncio.TimeoutError:
        log.exception("http_get_json outer timeout source=%s url=%s", source_id, url)
        return {}
    except httpx.HTTPError:
        log.exception("http_get_json httpx error source=%s url=%s", source_id, url)
        return {}
    except Exception:
        log.exception("http_get_json unexpected error source=%s url=%s", source_id, url)
        return {}

    if not isinstance(data, dict):
        log.error("http_get_json response not dict source=%s type=%s", source_id, type(data))
        return {}
    return data
