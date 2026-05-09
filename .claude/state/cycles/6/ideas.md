# Cycle 6 — IDEATION

작성일: 2026-05-09T20:35:00Z
입력: cycles/6/research.md

---

## 채택 (단일 task)

| ID | 항목 | 채택 사유 |
|----|------|----------|
| **G6** | `seeds/hello_curation.json` 확장 → government_grant 카테고리 ≥3 카드 | research §1 path A — 코드 변경 0, 회귀 0, 단일 step |
| **AC-6.1** | seed list ≥3 government_grant 카드 (각각 distinct title/cta_url) | STOP §1 ≥3건 충족 |
| **AC-6.2** | `tests/test_cycle6_acceptance.py` (test_seed_government_grant_geq_3) | 회귀 차단 |
| **AC-6.3** | cycle 1+2+3+4+5 acceptance 회귀 collect | 누적 검증 |

## Drop (cycle 7+ — PROJECT_DONE 후 운영)

cycle 5 council 의 🟡 7 + cycle 4 council 의 cycle 5 미합류 13 = ~20 항목. 모두 cycle 7+ production hardening.

---

## 카드 데이터 후보 (검증 가능 / 정부24 실 정책 기반)

1. **청년 창업 사업화 자금** (현재 박혀있음)
   - title: "청년 창업 지원금 (만 39세 이하)"
   - impact: 390000 KRW
   - cta: gov.kr/portal/main

2. **청년 월세 지원** (수도권)
   - title: "청년 월세 지원 (월 20만원 × 12개월)"
   - impact: 240000 KRW (월 20만원)
   - cta: gov.kr 또는 LH 청년월세 페이지

3. **청년 도약계좌**
   - title: "청년 도약계좌 (정부 매칭 자산 형성)"
   - impact: 700000 KRW (월 매칭 한도)
   - cta: gov.kr 도약계좌 안내

= government_grant ≥3 충족.

---

## 다음 단계

phase=SPEC → cycles/6/spec.md 동결.
