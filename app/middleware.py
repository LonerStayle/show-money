"""ASGI middleware: request_id propagation.

Generates a UUID4 per request, exposes it as the `X-Request-ID` response
header, and attaches it to a contextvar so logs in the same request can
include it (spec §5 비기능 / 관측 요구).

C3 fix (cycle 3 Council, dev-security): 클라이언트가 X-Request-ID 헤더에
임의 페이로드 (e.g. <script>alert(1)</script>) 주입 시 그대로 로그/응답
헤더에 반향되는 헤더 인젝션 / 로그 위조 surface. 영숫자+하이픈 1~32자
정규식 통과 시만 reuse, 미통과 시 서버측 새 UUID 발급.
"""
import contextvars
import logging
import re
import uuid
from collections.abc import Awaitable, Callable

from starlette.middleware.base import BaseHTTPMiddleware
from starlette.requests import Request
from starlette.responses import Response

REQUEST_ID_HEADER = "X-Request-ID"

# 영숫자 + 하이픈, 1~32자. uuid4().hex (32 hex) 와 일반 trace ID 형식을 모두 허용.
_REQUEST_ID_RE = re.compile(r"^[A-Za-z0-9-]{1,32}$")

request_id_var: contextvars.ContextVar[str] = contextvars.ContextVar(
    "request_id", default="-"
)


class RequestIdFilter(logging.Filter):
    def filter(self, record: logging.LogRecord) -> bool:
        record.request_id = request_id_var.get()
        return True


class RequestIdMiddleware(BaseHTTPMiddleware):
    async def dispatch(
        self,
        request: Request,
        call_next: Callable[[Request], Awaitable[Response]],
    ) -> Response:
        incoming = request.headers.get(REQUEST_ID_HEADER)
        if incoming and _REQUEST_ID_RE.fullmatch(incoming):
            rid = incoming
        else:
            rid = uuid.uuid4().hex
        token = request_id_var.set(rid)
        try:
            response = await call_next(request)
        finally:
            request_id_var.reset(token)
        response.headers[REQUEST_ID_HEADER] = rid
        return response


def configure_logging() -> None:
    """Wire the request_id filter into the root logger formatter."""
    fmt = "%(asctime)s [%(levelname)s] [%(request_id)s] %(name)s: %(message)s"
    handler = logging.StreamHandler()
    handler.setFormatter(logging.Formatter(fmt))
    handler.addFilter(RequestIdFilter())
    root = logging.getLogger()
    root.handlers = [handler]
    root.setLevel(logging.INFO)
