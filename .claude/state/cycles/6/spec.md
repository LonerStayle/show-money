# Cycle 6 — SPEC (DRAFT)

생성일: 2026-05-09T20:40:00Z
입력: ideas.md (cycle 6)
auto-freeze: ✅

---

## 0. 사이클 6 핵심 약속

> **seeds/hello_curation.json 을 government_grant 카테고리 ≥3 카드로 확장하여 STOP §1 "카테고리 ≥5 × ≥3건씩" 충족 → STOP 6/6 도달 → PROJECT_DONE.**

cycle 6 = **PROJECT_DONE 도달 사이클** (단일 step).

---

## 1. 채택

| ID | 항목 |
|----|------|
| G6 | seeds/hello_curation.json 확장 — 청년 창업 (기존) + 청년 월세 + 청년 도약계좌 = 3 government_grant 카드 |

## 2. Drop (cycle 7+)

cycle 5 council 의 🟡 7 + cycle 4 council 의 cycle 5 미합류 13 = ~20 항목. 모두 production hardening 단계 (PROJECT_DONE 후).

---

## 3. 사용자 시나리오

### S1 — 5명 베타 사용자 (5 카테고리 × ≥3건 카드 노출)
- 트리거: trycloudflare URL 진입
- 흐름: 카드 30+ 건 + 5 카테고리 (정부 지원금 ≥3 + 투자 공시 + 청년 정책 + 거시 경제 + 절세 가이드) 모두 노출
- 기대: STOP §1 충족

---

## 4. Acceptance Criteria

- [ ] **AC-6.1** seeds/hello_curation.json 에 government_grant 카테고리 ≥3 카드 (각각 distinct title + cta_url + impact_amount)
- [ ] **AC-6.2** `tests/test_cycle6_acceptance.py` — `test_seed_government_grant_geq_3` (seed 파일 직접 검증) + `test_normalize_cta_url_passes_all_seed_urls` (cycle 4 chokepoint 회귀)
- [ ] **AC-6.3** cycle 1+2+3+4+5 collect 회귀 (subprocess pytest --collect-only 6 파일 ERROR 0)

---

## 5. 비기능 요구

| 영역 | 기준 |
|------|------|
| 회귀 | 누적 83+ tests + cycle 6 신규 ≥2 = 85+ collect/PASS |
| 데이터 | seed 카드 cta_url 모두 https + normalize_cta_url chokepoint 통과 |

---

## 6. 측정 지표 (cycle 6 종료)

| 지표 | cycle 5 baseline | cycle 6 기대 |
|------|------------------|--------------|
| government_grant 카드 수 | 1 | **≥3** |
| STOP §1 충족 | 미달 | ✅ |
| STOP 6/6 | 5 PASS + 1 FAIL | **6/6** → PROJECT_DONE |

---

## 7. 컴포넌트 경계

```
seeds/hello_curation.json    # cycle 6 G6 — 카드 1 → 3
tests/test_cycle6_acceptance.py  # cycle 6 신규
```

---

## 8. auto-freeze

`.claude/config/spec-auto-freeze.flag` 활성 → 다음 tick 자동 spec-frozen.flag + IMPLEMENT 진입.
