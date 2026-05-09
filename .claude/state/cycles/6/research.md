# Cycle 6 — RESEARCH

작성일: 2026-05-09T20:30:00Z
입력: cycles/5/stop-check.md (FAIL=government_grant ≥3건)

---

## 0. cycle 6 의 본질

cycle 6 = **government_grant 카테고리 ≥3건 충족 + PROJECT_DONE 도달**. 단일 STOP § 미달 (5/6 PASS, government_grant=1).

---

## 1. 후보 path

### A. seeds/hello_curation.json 확장 (1순위 ★★★)

| 항목 | 값 |
|------|----|
| 변경 범위 | `seeds/hello_curation.json` 1 파일 |
| 코드 변경 | 0 |
| 회귀 위험 | 0 (seed_adapter 가 동일 schema 처리) |
| 검증 비용 | 낮음 (test_feed_5_categories 보강 또는 별도 government_grant ≥3 검증) |

추가 카드 후보 (실제 정부 지원금 도메인):
1. 청년 창업 사업화 자금 (현재 박혀있음)
2. 청년 월세 지원 (수도권 무주택 만 19~34세, 월 20만원 × 12개월)
3. 청년 도약계좌 (만 19~34세, 5년 적립식 자산 형성)

→ 3 카드 = government_grant ≥3건 충족.

### B. Gov24Adapter category 분기 (2순위)

| 항목 | 값 |
|------|----|
| 변경 범위 | `app/sources/gov24_adapter.py` + 추가 카탈로그 (정부24 의 government_grant 카탈로그 ID) |
| 코드 변경 | 중 (category mapping 추가 + 새 카탈로그 schema) |
| 회귀 위험 | 중 (cycle 4 회귀 테스트 충돌 가능) |

→ A 가 비용/위험 모두 우위. cycle 6 단일 step path.

---

## 2. cycle 6 spec 후보 약속

> seeds/hello_curation.json 을 government_grant 3 카드로 확장하여 STOP §1 "카테고리 ≥5 × ≥3건씩" 충족 → STOP 6/6 도달 → PROJECT_DONE.

---

## 3. 위험

- **R1**: 카드 데이터의 정확성 (제도 정보 — D-day / 금액). seed 는 데모 목적이라 정확도 < 운영. cycle 6 spec 에서 "seed = 데모 데이터, 운영 시 정부24 OpenAPI 합류 필요" 명시
- **R2**: STOP §3 (daily cron 1회 실 실행) 사용자 환경 의존 — project-stop-check 가 "INFRA OK" 로 간주할지 사용자 검증 강제할지 결정 필요. cycle 1+2+3+4+5 동일 패턴 = "INFRA OK" 로 PASS

---

## 4. cycle 6 의 IDEATION 핵심 질문

1. seeds 확장 (A) vs Gov24 카탈로그 분기 (B)? → **A 권고**
2. seeds 카드 추가 시 회귀 테스트 어떻게? → seed_adapter 직접 변경 X. test_feed_5_categories 보강 또는 별도 test_government_grant_geq_3
3. PROJECT_DONE 도달 시 사용자 인가 권고? → cycle 6 종료 후 stop-check 가 STOP 판정 → 자동 PROJECT_DONE. 사용자 `/ralph-stop` 불필요

---

## 다음 단계

`/ralph-research-done` 또는 다음 ralph-tick → phase=IDEATION.
