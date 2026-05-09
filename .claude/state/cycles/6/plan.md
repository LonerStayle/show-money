# Cycle 6 — Implementation Plan

생성일: 2026-05-09T20:45:00Z
입력: spec.md (frozen 20:42Z, AC-6.1~6.3)

---

## S1 [ ] — seeds/hello_curation.json 확장 (G6, AC-6.1)

- 수정: `seeds/hello_curation.json` — 기존 청년 창업 1건 + 청년 월세 1건 + 청년 도약계좌 1건 = 3 카드. 모두 `category="government_grant"` + 각각 distinct title/cta_url/impact_amount.
- 검증: cycle 1 의 seed_adapter 가 동일 schema (NormalizedItem) 처리. 코드 변경 0.
- 의존: 없음

## S2 [ ] — tests/test_cycle6_acceptance.py 신규 (AC-6.2 + AC-6.3)

- 생성: `tests/test_cycle6_acceptance.py`:
  - `test_seed_government_grant_geq_3` — JSON 파싱 후 `category=government_grant` 카드 ≥3 검증
  - `test_seed_cta_urls_pass_normalize_chokepoint` — 각 cta_url 이 `normalize_cta_url` 통과 (cycle 4 chokepoint 회귀)
  - `test_cycle1_to_6_collect_no_import_error` — subprocess pytest --collect-only 7 파일
- 검증: AC-6.2, AC-6.3
- 의존: S1

---

## Step → AC 매트릭스

| AC | step |
|----|------|
| AC-6.1 | S1 |
| AC-6.2 | S2 |
| AC-6.3 | S2 |
