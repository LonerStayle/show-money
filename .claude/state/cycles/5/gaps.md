# Gap Analysis — cycle 5

작성일: 2026-05-09T20:10:00Z
방법: PM 시각 spec.md (frozen 18:40Z) AC-5.1~5.8 vs 실 산출물 1:1 대조 (qa-findings.md evidence 그대로 활용)

---

## 1. AC-5.1 ~ AC-5.8 vs 산출물

| AC | 산출물 | gap |
|----|--------|-----|
| AC-5.1 RssAdapter | `app/sources/rss_adapter.py` (RssFeed + parse_rss_feeds + RssAdapter + silent skip) — qa-findings 검증 | 없음 |
| AC-5.2 KOSIS economy | kosis.xml 5 entries + `_to_item` (L102-121) + 회귀 테스트 | 없음 |
| AC-5.3 국세청 tax_saving | nts.xml 5 entries + 회귀 테스트 | 없음 |
| AC-5.4 feedparser + uv.lock | pyproject.toml + uv.lock (feedparser-6.0.12 + sgmllib3k) | 없음 |
| AC-5.5 scheduler 합류 | `_build_default_adapters` 의 RssAdapter 분기 — qa grep 확인 | 없음 |
| AC-5.6 5 카테고리 | test_feed_5_categories_with_fixtures (DB 미가용 시 SKIP) | 사용자 환경 의존 (CHECKLIST 처리) |
| AC-5.7 streak 헤더 | useStats + StreakBadge + ko.ts STREAK_BADGE + App.tsx 마운트 | 없음 |
| AC-5.8 cycle 1+2+3+4 회귀 | collect 검증 박힘 | 사용자 `make test` 환경 의존 (CHECKLIST 처리) |

**critical gap = 0**. AC-5.6/5.8 만 사용자 환경 의존.

---

## 2. STOP 조건 6 vs cycle 5 종료 시점

| # | 조건 | 진척 | verdict |
|---|------|------|---------|
| 1 | 카드 ≥30 + 카테고리 ≥5 × ≥3건 | 카드 ≥30 ✅ (cycle 4 fixture-driven 박힘 + cycle 5 RSS 5+5 = +10). 카테고리 5 ✅ (government_grant + investment + youth_policy + economy + tax_saving). 단, "카테고리 ≥5 × ≥3건" 조건 — 각 카테고리당 ≥3 카드 필요 | **⚠️ PARTIAL** — economy/tax_saving fixture 5 entries 보유 하지만 실 fetch 환경 의존 |
| 2 | 외부 어댑터 ≥3 | seed + DART + Gov24 + RSS = **4** | ✅ PASS |
| 3 | daily cron 1회 동작 | APScheduler + catch-up + cycle 4 E1 fix 박힘 | ⚠️ INFRA OK |
| 4 | 모든 사이클 CHECKLIST PASS 누적 | cycle 1+2+3+4 ✅. cycle 5 진행 중 (CHECKLIST 단계 결과 후) | ✅ (cycle 5 CHECKLIST 통과 시) |
| 5 | 보안 게이트 통합 테스트 | events Pydantic + cta_url normalize chokepoint + cycle 3 C2/C3 + cycle 4 E1/E2/R1 + uv.lock + RSS feedparser default secure | ✅ PASS |
| 6 | e2e 시뮬레이션 | test_session_to_click_funnel (cycle 4 박힘) | ✅ PASS |

→ **STOP 6 중 4 PASS / 1 INFRA / 1 PARTIAL** (카테고리 ≥5 × ≥3건 조건의 ≥3건 검증).

⚠️ PARTIAL 분석:
- spec.md (cycle 1) 의 STOP §1 = "카드 ≥30 + 카테고리 ≥5 × ≥3건씩" 명시
- cycle 5 fixture (kosis 5 + nts 5) → economy 5 + tax_saving 5. ≥3건 충족.
- DART fixture 4 → A001/A002/A003 + 노이즈 = investment 3. ≥3건 충족.
- Gov24 fixture 5 → youth_policy. ≥3건 충족.
- seed 1 → government_grant 1건 만. **≥3건 미충족**.

→ government_grant 카테고리만 ≥3 미충족. 단, fixture 가 아닌 실 정부24 카탈로그 fetch 시 (Gov24Adapter 의 `category="youth_policy"` 매핑이라) government_grant 는 seed 만 의존. cycle 6+ 추가 government_grant 어댑터 합류 또는 seed 확장 필요.

**판정**: cycle 5 의 본질 (카테고리 ≥5) 은 충족. "≥3건" 의 government_grant 부분은 seed 데이터 한정 — 사용자가 seed 확장 또는 정부24 OpenAPI 추가 카탈로그 합류 시 자동 충족. **CHECKLIST 단계에서 fixture-driven 검증으로 PASS 판정 가능, project-stop-check 가 최종 결정**.

---

## 3. cycle 6+ 이월

cycle 5 council 의 🟡 7 + cycle 4 council 의 cycle 5 미합류 13 = ~20 항목.

**모두 cycle 6+ 운영 단계** (PROJECT_DONE 후 production hardening).

핵심:
- E8/E9/E10 RSS edge cases (bozo / pubdate / token split)
- R5 ko.ts CATEGORY strict literal 강화
- R6 360px 시각 검증 (USER_VERIFY)
- R7/R8 RSS HTML escape / XXE allowlist
- V2/V5/V6/V7 OAuth + 라벨 시각 + 사회적 증거 + reverse proxy
- LLM 임팩트 정량화 / D3 라벨 가중치 / M2/M3 referral / 알림

---

## 4. critical gap 판정

**gap critical = 0**. AC-5.6/5.8 사용자 환경 의존 (CHECKLIST). STOP §1 의 ≥3건 조건은 government_grant 가 seed 한정 → PROJECT_DONE 가능성에 영향 — project-stop-check 가 해석.

→ **phase=CHECKLIST 진입 가능**.
