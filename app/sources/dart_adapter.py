"""DartAdapter — DART OpenAPI 공시 → NormalizedItem 변환.

cycle 3 — fetch + 5 type 화이트리스트 + 인라인 template 변환. cycle 4 RSS 합류
시 3 레이어 (Client/Filter/Normalizer) 분리 검토 (council ideas A1 보류).

화이트리스트 5 type (research §1.2): 자사주 매입 / 배당 / 무상증자 / 합병 / 신사업 진출.
DART 공시 type ID (`pblntfTy`) 별 매핑 — DART 문서 https://opendart.fss.or.kr/intro/main.do
참조해 cycle 4 에서 정확 ID 확정 (현재 placeholder).

QA 가드 (council ideas Q1-Q3):
- Q1 timeout: httpx 10s + asyncio.wait_for 15s 이중
- Q2 schema 변경 silent drop 방어 — 필수 필드 누락 시 skip + ERROR 로깅
- Q3 rate limit / API 키 미설정 시 silent skip
"""
import asyncio
import logging
import re
from dataclasses import dataclass
from datetime import datetime, timezone
from typing import Any
from urllib.parse import quote

from app.sources._client import http_get_json
from app.sources._filter import whitelist_filter
from app.sources.base import NormalizedItem, SourceAdapter

log = logging.getLogger("dart_adapter")

DART_LIST_URL = "https://opendart.fss.or.kr/api/list.json"
DART_DOC_URL = "https://dart.fss.or.kr/dsaf001/main.do"

HTTP_TIMEOUT_SECONDS = 10.0
TOTAL_TIMEOUT_SECONDS = 15.0
MAX_ITEMS_PER_RUN = 30


@dataclass(frozen=True)
class _DartType:
    """공시 type 화이트리스트 항목.

    `pblntf_detail_ty` 는 DART API 의 공시상세유형 코드 (cycle 4 정확화).
    `template` 은 raw 공시 dict → 카드 title/body 변환 ko 템플릿.
    """

    code: str
    label: str
    title_template: str
    body_template: str


DART_WHITELIST: tuple[_DartType, ...] = (
    _DartType(
        code="A001",  # 주요사항보고서 — 자기주식 취득
        label="자사주 매입",
        title_template="{corp_name} 자사주 매입 결정",
        body_template="자사주 매입 = 주가 부양 신호. 공시 원문 확인 권장.",
    ),
    _DartType(
        code="A002",  # 주요사항보고서 — 배당 결정
        label="배당",
        title_template="{corp_name} 배당 결정",
        body_template="배당금 지급 결정 공시. 배당 기준일/지급일 원문 참조.",
    ),
    _DartType(
        code="A003",  # 주요사항보고서 — 무상증자
        label="무상증자",
        title_template="{corp_name} 무상증자 결정",
        body_template="무상증자 = 주식 수 증가 + 주가 조정. 권리락 확인 필요.",
    ),
    _DartType(
        code="A004",  # 합병 결정
        label="합병",
        title_template="{corp_name} 합병 관련 공시",
        body_template="합병 결정/계약 공시. 합병 비율 + 기준일 원문 확인.",
    ),
    _DartType(
        code="A005",  # 신규사업 / 사업양수도
        label="신사업 진출",
        title_template="{corp_name} 신사업 관련 공시",
        body_template="사업 영역 확장 공시. 사업 내용 + 투자 규모 원문 참조.",
    ),
)
_WHITELIST_CODES = {t.code: t for t in DART_WHITELIST}


# DART rcept_no 는 14자리 숫자 (DART 공시 문서 ID 규격). 그 외 형식은 응답 오염
# 가능성 — cycle 3 council C2: cta_url 에 path/query injection 차단을 위해
# 정규식 검증 + URL 인코딩 이중 가드.
_RCEPT_NO_RE = re.compile(r"^\d{14}$")


def _doc_url(rcept_no: str) -> str | None:
    if not _RCEPT_NO_RE.fullmatch(rcept_no):
        return None
    return f"{DART_DOC_URL}?rcpNo={quote(rcept_no, safe='')}"


def _parse_published_at(raw: dict[str, Any]) -> datetime:
    """`rcept_dt` 필드는 'YYYYMMDD' 문자열 — UTC midnight 으로 정규화."""
    raw_date = str(raw.get("rcept_dt", ""))
    if len(raw_date) == 8 and raw_date.isdigit():
        return datetime(
            int(raw_date[:4]),
            int(raw_date[4:6]),
            int(raw_date[6:8]),
            tzinfo=timezone.utc,
        )
    return datetime.now(tz=timezone.utc)


def _to_item(raw: dict[str, Any], dart_type: _DartType) -> NormalizedItem | None:
    """DART raw 공시 → NormalizedItem. 필수 필드 누락 또는 rcept_no 오염 시 None."""
    corp_name = raw.get("corp_name")
    rcept_no = raw.get("rcept_no")
    if not corp_name or not rcept_no:
        log.error("DART item missing required fields: %s", raw)
        return None
    cta_url = _doc_url(str(rcept_no))
    if cta_url is None:
        # C2 fix: rcept_no 14자리 숫자 검증 실패 → path/query injection 의심으로 skip
        log.error("DART item rejected: invalid rcept_no=%r corp=%s", rcept_no, corp_name)
        return None
    return NormalizedItem(
        source_id="dart",
        title=dart_type.title_template.format(corp_name=corp_name),
        body=dart_type.body_template,
        category="investment",
        impact_amount=None,  # 공시 raw 에서 정량 추출은 cycle 4 LLM 에서
        impact_unit="KRW",
        cta_label="공시 원문 보기",
        cta_url=cta_url,
        published_at=_parse_published_at(raw),
    )


class DartAdapter(SourceAdapter):
    source_id: str = "dart"

    def __init__(self, api_key: str | None) -> None:
        self.api_key = api_key

    async def fetch(self) -> list[NormalizedItem]:
        if not self.api_key:
            log.warning("DART_API_KEY 미설정 — adapter skip")
            return []

        # cycle 4 A1: HTTP 호출은 _fetch_raw 위임 (cycle 3 회귀 테스트가 _fetch_raw
        # 를 monkeypatch 하므로 method 보존). 그 외 timeout/error 흡수는
        # _fetch_raw 내부의 http_get_json 이 담당.
        # cycle 4 QA R1 fix: 외부 wait_for 도 유지 — cycle 3 timeout test 가
        # _fetch_raw 를 sleep(100) 으로 monkeypatch + TOTAL_TIMEOUT_SECONDS 패치
        # 하므로 fetch() 단계에서 별도 wait_for 가 필요. http_get_json 내부의
        # wait_for 와 이중 가드 (둘 중 하나라도 발화 시 빈 list).
        try:
            raw_items = await asyncio.wait_for(
                self._fetch_raw(), timeout=TOTAL_TIMEOUT_SECONDS
            )
        except asyncio.TimeoutError:
            log.exception("DART fetch outer timeout (%ds)", TOTAL_TIMEOUT_SECONDS)
            return []
        except Exception:
            log.exception("DART fetch failed (raw)")
            return []

        # cycle 4 A1: pblntf_detail_ty / pblntf_ty 화이트리스트 = _filter.whitelist_filter 위임.
        matches = whitelist_filter(
            raw_items,
            key_fn=lambda r: str(r.get("pblntf_detail_ty") or r.get("pblntf_ty") or "") or None,
            allowed_codes=_WHITELIST_CODES,
            max_items=MAX_ITEMS_PER_RUN,
        )

        out: list[NormalizedItem] = []
        for raw, code in matches:
            dart_type = _WHITELIST_CODES[code]
            item = _to_item(raw, dart_type)
            if item is not None:
                out.append(item)
        log.info("DART fetch: total=%d whitelisted=%d", len(raw_items), len(out))
        return out

    async def _fetch_raw(self) -> list[dict[str, Any]]:
        """cycle 4 A1: HTTP 호출은 _client.http_get_json 위임. method 자체는
        cycle 3 회귀 테스트의 monkeypatch 호환을 위해 유지.
        """
        data = await http_get_json(
            DART_LIST_URL,
            params={
                "crtfc_key": self.api_key,
                "page_count": str(MAX_ITEMS_PER_RUN),
                "sort": "date",
                "sort_mth": "desc",
            },
            source_id=self.source_id,
            client_timeout=HTTP_TIMEOUT_SECONDS,
            total_timeout=TOTAL_TIMEOUT_SECONDS,
        )
        if data.get("status") not in ("000", None):
            log.error("DART API error: status=%s message=%s", data.get("status"), data.get("message"))
            return []
        items = data.get("list") or []
        if not isinstance(items, list):
            log.error("DART response 'list' field is not a list: %r", type(items))
            return []
        return items
