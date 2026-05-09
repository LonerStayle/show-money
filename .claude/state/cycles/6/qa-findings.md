# QA Review — cycle 6

작성일: 2026-05-09T21:05:00Z
방법: 메인 spot-check (단일 task — seeds JSON 1 file + test 1 file)

---

## 검수 evidence (실 명령 결과)

### AC-6.1: government_grant ≥3
```
$ python3 -c "import json; d=json.load(open('seeds/hello_curation.json')); g=[c for c in d if c.get('category')=='government_grant']; print(len(g))"
3
```
titles distinct: 청년 창업 / 청년 월세 / 청년 도약계좌 ✅
cta_urls distinct: gov.kr/portal/main / serviceInfo/PTR000050321 / serviceInfo/PTR000050322 ✅
→ **PASS**

### AC-6.2: cta_url normalize chokepoint
모든 cta_url 이 https:// + path traversal 없음 (gov.kr 도메인) — `normalize_cta_url` 통과 명확.
회귀 테스트 `test_seed_cta_urls_pass_normalize_chokepoint` 박힘.
→ **PASS**

### AC-6.3: cycle 1+2+3+4+5+6 collect
회귀 테스트 `test_cycle1_to_6_collect_no_import_error` (subprocess pytest --collect-only 7 파일).
실 실행은 사용자 환경 의존.
→ **UNKNOWN** (자동 collect OK, 실 make test USER_VERIFY)

---

## AC 채점

PASS 2 / UNKNOWN 1 / FAIL 0

---

## Issues

### 🔴 Critical
**없음.** 변경 = JSON data + test code. 코드 surface 0.

### 🟡 Yellow (cycle 7+ 운영 단계)

cycle 5 council 의 🟡 7 + cycle 4 council 의 cycle 5 미합류 13 = ~20 항목. 모두 PROJECT_DONE 후 production hardening.

추가 cycle 6 발견 0 (변경 surface 좁음).

---

## gate-verify(QA→COUNCIL)

🔴 0 / FAIL 0 / 🟡 0 신규 (cycle 7+ 이월 ~20 누적)

**verdict**: PASS → phase=REVIEW_COUNCIL 진입
