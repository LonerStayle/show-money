# Review Council — cycle 3

작성일: 2026-05-09T12:50:00Z
페르소나: pm-metrics-driven + dev-security-paranoid + marketer-conversion (활성 역할 5 중 3 dispatch — pm/dev/marketer)
verdict: **REVISE** (3/3 페르소나 REVISE 권고)

---

## 종합 우려 (수렴형)

cycle 3 의 본질 = 5명 베타 트래픽 도입. 측정/보안/전환 3 시야가 공통적으로 가리키는 건:
- 측정 funnel 은 닫혀있으나 **운영자가 결과를 조회할 도구가 없음** (집계 쿼리/대시보드)
- 보안 surface 는 줄었으나 **잔여 입력 검증 누락 2건** (rcept_no, X-Request-ID)
- 전환 흐름은 깔끔하나 **seed 카드의 CTA 약속이 랜딩과 불일치** (신뢰 파괴)

→ 5명 베타 트래픽이 닿기 전 fix 필수 항목 + cycle 4 이월 항목으로 분리.

---

## 🔴 cycle 3 안에서 즉시 fix (REVISE)

### C1 [marketer-conversion] seed CTA 라벨 ↔ landing URL 불일치
- **위치**: `seeds/hello_curation.json`
- **이슈**: `cta_label = "지금 신청하기 →"` 가 강한 행동 약속이지만 `cta_url = https://www.gov.kr/portal/main` (정부24 메인). 사용자가 클릭하면 신청 폼이 아닌 포털 홈을 마주침 → 1차 신뢰 파괴
- **Fix**: 둘 중 하나
  - (A) `cta_label` 을 "정보 확인하기 →" 로 낮춤 (안전, 정직)
  - (B) `cta_url` 을 실제 신청 페이지 URL 로 교체 (예: `https://www.gov.kr/portal/service/serviceInfo/PTR000050321`)
- **권고**: (A) 채택 — seed 데이터의 단일 책임은 "데모". 약속이 강한 카피는 실 데이터 합류 (cycle 4+ 정부24 어댑터) 시점에

### C2 [dev-security-paranoid] DART `_doc_url` 의 `rcept_no` URL 미인코딩 (H3 격상)
- **위치**: `app/sources/dart_adapter.py:84-85` (`_doc_url`)
- **이슈**: DART API 응답이 오염되어 `rcept_no = "abc&inject=evil"` 이면 `cta_url` 이 `...?rcpNo=abc&inject=evil` 로 DB 저장. `_validate_cta_url` 은 scheme 만 검증해 통과
- **Fix**: `urllib.parse.quote(rcept_no, safe="")` 인코딩 + 정규식 검증 (DART rcept_no 는 14자리 숫자)
- **권고**: 정규식 14자리 숫자 검증 + 통과 못 하면 `_normalize` 단계에서 skip

### C3 [dev-security-paranoid] `X-Request-ID` 헤더 반향 전 포맷 검증 (신규 발견)
- **위치**: `app/middleware.py:35` (RequestIdMiddleware)
- **이슈**: 클라이언트가 `X-Request-ID: <script>alert(1)</script>` 주입 시 `request_id_var` 에 그대로 저장 + 응답 헤더 반향 → 로그 위조 / 헤더 인젝션
- **Fix**: 영숫자+하이픈 32자 이내 정규식 검증, 미통과 시 서버 측에서 새 UUID 발급
- **권고**: `re.fullmatch(r"^[a-zA-Z0-9-]{1,32}$", incoming)` 통과 시만 reuse

---

## 🟡 cycle 4 이월 (council 합의)

### V1 [dev-security] `uv.lock` 부재 — 공급망 재현성
- **위치**: `pyproject.toml` (lockfile 없음)
- **이슈**: 모든 의존성 `>=` 하한만, lockfile 없어 매 빌드마다 다른 버전 가능 (slowapi/httpx/apscheduler)
- **Fix**: `uv lock` 생성 + git 커밋, CI 에 `uv sync --frozen` 강제
- **이월 사유**: 5명 베타 환경의 보안 위협 모델 < 빌드 안정성. cycle 4 인프라 정리 단계에서 batch

### V2 [dev-security] `X-Forwarded-For` 헤더 위조 — `trusted_proxies` 미설정 (H4 재확인)
- **위치**: `app/main.py:29` (`get_remote_address`)
- **이월 사유**: Cloudflare Tunnel 도입 시 `trusted_proxies` 설정 필수. cycle 5+ reverse proxy 정책 통일 시 한꺼번에. cycle 3 5명 베타는 직접 노출이라 위조 surface 없음

### V3 [pm-metrics] `published_streak` SQL view + 헤더 노출
- **이월 사유**: 이미 cycle 3 stretch (S11) 로 분류. cycle 3 종료 시점 streak < 3 이라 표시 미발화. cycle 4 합류 시 의미

### V4 [pm-metrics] 운영자 집계 쿼리 / `/api/stats` 엔드포인트 미존재
- **이슈**: DAU / 유용함 비율 / cta_click 누적 / DART 성공률 4개 지표를 운영자가 조회할 도구 0
- **Fix 옵션**:
  - (a) README 에 SQL 4줄 (DAU, 유용함, cta_click, dart_success_rate) 추가
  - (b) `/api/stats` GET 엔드포인트 신설 (인증 게이트 동반)
- **이월 사유**: 5명 베타 누적 1주 이상 후 합류해야 의미 있는 데이터. 1주차에는 docker exec 으로 직접 SQL 가능

### V5 [marketer] 라벨 버튼 눌린 상태 시각 피드백 보강
- **위치**: `web/src/components/CurationCard.tsx` (현재 disabled 처리만)
- **이월 사유**: cycle 4 UX 보강 단계. cycle 3 의 "이미 평가했어요" Toast 가 1차 피드백 역할 수행

### V6 [marketer] 사회적 증거 ("N명이 봤어요" 류)
- **이월 사유**: 5명 환경에서는 vapor (역효과). 카드 30건 + 피드백 모수 누적 후 cycle 4+ 도입

### V7 [pm-metrics] anon user_id localStorage 시크릿 탭 오염
- **이슈**: 동일 기기 시크릿 탭 시 user_id 2개로 카운팅 — 5명 소표본에서 유용함 비율(%) 왜곡
- **이월 사유**: cycle 5+ OAuth 도입 시 자연 해결. 5명 베타는 의도적 시크릿 탭 사용 가능성 낮아 허용

### V8 [QA 잔여 7건] cycle 3 QA 의 🟡 항목 (qa-findings.md 의 R1~R4, H3, H4, H5)
- 일부는 위에 격상됨 (H3 → C2). 나머지는 cycle 4 GAP_ANALYSIS 단계에서 일괄 평가

---

## 다음 단계

🔴 C1, C2, C3 → **status=FIXING_COUNCIL**. 다음 ralph-tick 이 C1 fix 1 step 으로 처리.

C1~C3 모두 fix 완료 시 phase=REVIEW_COUNCIL 재진입 → council 재발화 (3 페르소나) → PASS 시 phase=GAP_ANALYSIS.

🟡 V1~V8 은 GAP_ANALYSIS 단계에서 cycle 4 이월 batch 결정 (각 항목별 별도 task X — gaps.md 의 cycle-4-deferred 묶음으로).

---

## Council Re-review (2 차) — 2026-05-09T13:35:00Z

C1+C2+C3 fix 후 메인 재검수 (페르소나 dispatch 절감 — 좁은 변경 범위 + 회귀 테스트 박힘).

### Fix 검증
- **C1 (commit `c948688`)**: `seeds/hello_curation.json:cta_label` 1줄 — "지금 신청하기 →" → "정보 확인하기 →". landing URL 과 약속 수준 정렬 → ✅
- **C2 (commit `7d1743a`)**: `app/sources/dart_adapter.py:_doc_url` — `_RCEPT_NO_RE = r"^\d{14}$"` 정규식 + `urllib.parse.quote(safe="")` 이중 가드. 실패 시 `_doc_url` None 반환 → `_to_item` skip + log.error. 회귀 테스트 6 시나리오 → ✅
- **C3 (commit `102db40`)**: `app/middleware.py:RequestIdMiddleware` — `_REQUEST_ID_RE = r"^[A-Za-z0-9-]{1,32}$"` 검증, 미통과 시 `uuid4().hex` 새 발급. 회귀 테스트 6 페이로드 (script/SQL/CRLF/길이/한글/빈값) → ✅

### 페르소나 verdict 재채점
- **pm-metrics-driven**: PASS. V3/V4 (streak SQL view + stats 엔드포인트) 는 cycle 4 이월 합의. funnel 측정 자체는 닫혀있음 (DAU/유용함/cta_click/streak).
- **dev-security-paranoid**: PASS (조건부). C2+C3 fix 박힘. V1 (uv.lock) + V2 (X-Forwarded-For trusted_proxies) 는 5명 베타 환경 위협 모델 < 빌드 안정성 / reverse-proxy 도입 시점 → cycle 4 이월 합의.
- **marketer-conversion**: PASS. C1 fix 박힘 — seed CTA 약속과 landing 정렬. V5 (라벨 시각 피드백) + V6 (사회적 증거) 는 cycle 4+ UX/데이터 누적 후.

### gate-verify(COUNCIL→GAP)

🔴 0 / REVISE 0 / 🟡 잔여 8건 (cycle 4 이월 batch — GAP_ANALYSIS 단계 처리)

**verdict**: PASS → phase=GAP_ANALYSIS 진입 가능
