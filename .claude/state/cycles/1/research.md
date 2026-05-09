# Cycle 1 — Research

생성일: 2026-05-09
참여 페르소나: marketer-growth, pm-strategic, pm-metrics-driven
직전 사이클: 없음 (첫 사이클이므로 gaps.md 검토 N/A)

---

## 0. 조사 차원

1. 사용자 페르소나
2. 경쟁 / 대체재
3. 정보 소스 가용성
4. 시장 트렌드
5. 수익화 / 리텐션 메커니즘

---

## 1. 사용자 페르소나

### F1.1 — 핵심 타깃은 "정보는 많은데 정제가 안 돼서 지치는" 30대 직장인-부업러
- 한국 금융 정보 소비의 실질적 중심축은 25~34세 (남성 65% 편향), 이미 유튜브 재테크 채널 + 오픈카톡 정보방 + 네이버 프리미엄콘텐츠 다채널 소비 중. 문제는 소비량이 아닌 **정제 비용**.
- 출처: SimilarWeb toss.im 트래픽 분석 (월 1,080만 방문, 25~34세 최대 비중) — https://www.similarweb.com/website/toss.im/
- 페르소나: marketer-growth
- 함의: 가입 전 익명 피드 1건 미리보기로 TTV 5분 이내. 온보딩 분기 = 직장인 vs 자영업자.

### F1.2 — "소상공인/자영업자" 세그먼트는 정보 갈증이 크나 기존 서비스 공백
- 국내 소상공인 약 570만 명 (소상공인시장진흥공단, 2023). 정부 지원금 + 절세 + 업종별 트렌드를 한 번에 보여주는 서비스는 사실상 비어있음.
- 출처: TODO 검증 — semas.or.kr 연도별 사업체 통계
- 페르소나: marketer-growth
- 함의: 직장인-부업 vs 자영업자 두 페르소나로 1차 사이클 한정.

### F1.3 — 한국 N잡러 약 600만, 2030 세대 절반이 부업 경험
- 출처: TODO 검증 — 통계청 「경제활동인구조사」 부업 항목 + 잡코리아/사람인 2024 N잡러 설문
- 페르소나: pm-strategic
- 함의: TAM 충분, 차별화는 정보량이 아니라 **개인화 필터**.

### F1.4 — 페르소나 분리 측정 없으면 전환률 신호 희석됨
- 페르소나 미분리 시 "어느 콘텐츠가 누구를 전환시켰는가" 역추적 불가. 최소 3 버킷 (직장인 부업 / 소규모 사업자 절세 / 투자 입문자 시장추적) 코호트 필요.
- 근거/벤치마크: 뉴스레터 업계 일반 CTR 2~5%, 금융 버티컬 1~3% 추정 (Campaign Monitor 2024)
- 페르소나: pm-metrics-driven
- 함의: `curation_item_click` 이벤트에 `persona_tag`, `item_category` 컬럼 필수.

---

## 2. 경쟁 / 대체재

### F2.1 — 토스 피드의 그로스 루프는 "거래 → 사후 추천", show-money 빈틈은 "정보 → 사전 행동 유도"
- 토스는 거래 데이터 없으면 개인화 못 함, 우리는 사용자 프로필 태그만으로 개인화해 빈 슬롯 점유 가능.
- 출처: SimilarWeb toss.im — 바운스율 50.59%, 평균 체류 3분 32초 (콘텐츠 깊이 한계 확인)
- 페르소나: marketer-growth
- 함의: "오늘의 액션 1건" 푸시로 데일리 습관 루프 형성.

### F2.2 — 카카오뷰 2023.09 종료 — "공급자 중심 큐레이션" 은 리텐션 0
- 큐레이터 발행 동기 부재 + 수신자 입장에서 "왜 이게 나한테 맞는지" 근거 없음.
- 출처: TODO 검증 — kakao.com/view 종료 공지 아카이브 또는 모비인사이드/블로터 기사
- 페르소나: marketer-growth + pm-strategic 양쪽 동의
- 함의: show-money 는 카드마다 **"왜 나에게 맞는가 + 정량 임팩트 추정"** 명시 필수.

### F2.3 — 어피티(19만 무료), 뉴닉(50만+ 무료), 오딘리포트(₩9,900~19,800 유료) — 무료=획득, 유료=종목/액션
- 처음부터 유료 SaaS 면 CAC 폭증. 무료 진입 필수.
- 출처: 어피티 https://uppity.co.kr, 오딘리포트 https://odinreport.com (유료 전환율 5~10% 가설)
- 페르소나: pm-strategic
- 함의: MVP 는 무료 + 자기 보고 행동 전환 추적, 유료화는 사이클 5+ 이후.

### F2.4 — 어피티/뉴닉은 인간 에디터 작성 → 개인화 불가, show-money 차별점은 AI 요약 + 프로필 매칭
- 경쟁자가 따라하려면 ML 파이프라인 + 피드백 루프 재구축 필요 → 6개월 선행 가능. 단 LLM 범용화로 해자 깊이는 얕음.
- 출처: 가설 — TODO 검증: 어피티 콘텐츠 100건 샘플링해 개인화 시그널 유무 확인
- 페르소나: pm-strategic
- 함의: 사용자 피드백 데이터 (`feedback_label`) 가 진짜 해자.

### F2.5 — 큐레이션 KPI 표준은 이메일 기준 (오픈률 27%, CTR 3.5%), 웹 피드는 별도 정의 필요
- 항목당 CTR 대신 **engaged session rate** = 세션당 최소 1 클릭 유저 비율을 primary funnel KPI 로.
- 출처: Mailchimp 2024 Finance/Investment 카테고리. 웹 피드 벤치마크 부재 — TODO 검증
- 페르소나: pm-metrics-driven
- 함의: `engaged_session = session_start + curation_item_click ≥ 1` 정의, 일별 비율 집계.

---

## 3. 정보 소스 가용성

### F3.1 — DART OpenAPI 무료/합법, 6개 카테고리 공시 데이터 + RSS 제공
- 인증키 발급 즉시 사용 가능. 상업적 활용 가능 (출처 명시 의무). 호출 제한 일 10만 건 추정.
- 출처: https://opendart.fss.or.kr/guide/main.do
- 페르소나: marketer-growth
- 함의: Day 1 부터 실제 공시 기반 카드 노출 가능 → 신뢰도 확보 빠름. 워커 캐싱 필수. 호출 제한 조항 재확인 (TODO 검증).

### F3.2 — 공공데이터포털, KOSIS, 정부24 보조금 모두 무료 Open API
- 공급 비용 ≈ 0. 차별화는 수집이 아닌 **편집·매칭 알고리즘**. 진입장벽 낮음 = 위협이기도.
- 출처: data.go.kr, opendart.fss.or.kr, kosis.kr/openapi
- 페르소나: pm-strategic
- 함의: 1차 사이클 소스 = DART RSS + 공공데이터포털 + 정부24 보조금. 커뮤니티/X는 미루기.

### F3.3 — 커뮤니티 스크래핑 (클리앙/펨코/보배드림) 은 ToS 위반 리스크, X API 유료 ($100+/월)
- 1차에서는 공개 RSS + Open API 만, 커뮤니티는 사용자 제보 크라우드소싱으로 우회.
- 출처: https://developer.x.com/en/products/x-api 가격 페이지. 커뮤니티 ToS 별도 확인 — TODO 검증
- 페르소나: marketer-growth + pm-strategic 양쪽 동의
- 함의: 1차 사이클 스크래핑 코드 작성 금지. 위반 리스크 우선.

### F3.4 — 신선도(`fetch_lag_minutes`) + 중복률(`is_duplicate`) 은 콘텐츠 품질의 leading indicator
- 측정 안 하면 "오늘 피드가 어제와 같다" 이탈 원인 데이터로 못 잡음.
- 근거: TODO 검증 — Feedly/Flipboard 아티클 수명주기 논문 탐색
- 페르소나: pm-metrics-driven
- 함의: `curation_item_published` 이벤트에 `is_duplicate: bool`, `fetch_lag_minutes: int` 컬럼 필수. 신선도 KPI = 소스별 p50 < 4시간, 중복률 < 10%.

---

## 4. 시장 트렌드

### F4.1 — 한국 1인가구 비율 34.5% (2023) — 외부 큐레이션 의존도 ↑, 결정 속도 빠름
- 출처: TODO 검증 — kosis.kr "1인가구 비율 2023"
- 페르소나: marketer-growth
- 함의: "친구한테 보내고 싶은 카드" 포맷 (카카오 공유 / 링크 복사) Day 1 MVP 포함 → 바이럴 루프.

### F4.2 — 2024 개인투자자 거래대금 2021 대비 ~40% 감소, N잡 검색량 증가
- "투자 정보" 보다 **"절약·부업·지원금"** 비중 높이는 게 윈도우와 부합. 종목추천 SaaS는 역풍.
- 출처: TODO 검증 — krx.co.kr 거래대금 + 네이버 데이터랩 "부업"
- 페르소나: pm-strategic
- 함의: 1차 사이클 큐레이션 카테고리 우선순위 = 지원금 > 부업 > 절세 > 투자.

### F4.3 — LLM 요약 비용 1년새 10배↓ (GPT-4 → 4o-mini) — 지금이 GPM (Golden Period for Margin)
- 2027년엔 LLM 요약 commodity 화 → 차별점 소멸. 그 전에 **피드백 루프 데이터** 쌓아 개인화 모델 만들어야.
- 출처: https://openai.com/api/pricing 변경 이력
- 페르소나: pm-strategic
- 함의: 1차 사이클부터 `feedback_label` 이벤트 정확히 기록. 단순 클릭 ≠ 유용함.

### F4.4 — STOP 조건 "DAU ≥ 1, 7일 연속" 은 vanity metric 위험 — North-star 재정의 필요
- 외부 사용자 없이 solo-use 로 달성 가능. 진짜 North-star = **Weekly Useful Actions** = 이번 주 `action_taken` / 이번 주 활성 유저.
- 근거: 일반 미디어 앱 D1/D7/D30 ≈ 38%/18%/9% (Adjust 2024). 금융 특화는 별도 조사 — TODO 검증
- 페르소나: pm-metrics-driven
- 함의: SPEC 페이즈에서 STOP 조건의 측정 정의를 이벤트 스키마로 박아야 자동 판단 가능.

---

## 5. 수익화 / 리텐션 메커니즘

### F5.1 — 한국 큐레이션 뉴스레터 평균 오픈률 30~40%, 유료 전환 2~5%
- 유료 전환 트리거 = "이 정보 보고 실제 XX 만 원 아꼈다/벌었다" 자기 보고 1~2회 경험.
- 출처: Stibee 블로그 — TODO 검증: stibee.com/blog 2024 리포트, https://on.substack.com/p/substack-public-data
- 페르소나: marketer-growth
- 함의: 온보딩에 자기 보고 기능 포함 (= CLAUDE.md "행동 전환 5건"). 유료 전환 설득 핵심 증거.

### F5.2 — 한국 머니 큐레이션 SaaS 천장 ~50억 (어피티/오딘리포트 추정) — 단일 SaaS 한계
- 6개월 후 옳다고 보려면 부업 매칭 / 지원금 신청 대행 같은 **트랜잭션 수수료 모델** 확장 경로 확보 필수.
- 출처: 가설 — TODO 검증: nicebizinfo.com / 잡플래닛
- 페르소나: pm-strategic
- 함의: 1차 사이클 spec 은 큐레이션만, 단 데이터 모델은 "행동 전환 → 외부 연결" 까지 확장 가능하게 설계.

### F5.3 — 진입 슬롯 = "AI 개인화 + 액션 정량화 + 공공·커뮤니티 하이브리드 소스"
- 6개월 후 검증 지표 = "유용함 ≥ 60% + 행동 전환 5건/월/DAU". 미달 시 큐레이션 모델 폐기, 수수료 매칭으로 피벗.
- 출처: 위 finding 종합
- 페르소나: pm-strategic
- 함의: 사이클 진행 중 미달 시그널 보이면 즉시 피벗 검토 트리거.

### F5.4 — 수익화 모델 미결정 → engagement → 결제 퍼널 설계 불가 (SECOND BLOCKER)
- 구독 / 프리미엄 / 제휴 중 1개 가설 고정해야 측정 시작 가능. 단 1차 사이클은 **무료** 로 한정해도 무방, 단 "행동 전환" 이벤트는 정의해야 함.
- 페르소나: pm-metrics-driven
- 함의: 1차 사이클 spec 에서 수익화는 "out of scope" 명시, 대신 `action_taken` 이벤트 schema 확정.

---

## 6. SPEC 페이즈 Blocker (해소 후 진입)

| 순위 | 항목 | 해소 방법 |
|---|---|---|
| FIRST | "행동 전환" 이벤트 레벨 정의 없음 | SPEC 에서 `action_taken` schema 확정 (외부 링크 30초 비복귀 OR 자기 보고 버튼) |
| SECOND | 수익화 모델 미결정 | 1차는 "out of scope" 로 동결, 단 데이터 모델은 확장 가능하게 |
| THIRD | "유용함 ≥ 60%" 라벨 모수 < 20 일 때 통계 불안정 | 라벨 모수 baseline 기록 + 시간가중 평균 사용 |

---

## 7. 측정 이벤트 최소 목록 (1차 사이클 필수 구현)

```
session_start            { user_id, source, created_at }
curation_item_published  { item_id, source_id, category, is_duplicate, fetch_lag_minutes, published_at }
curation_item_click      { item_id, user_id, persona_tag, item_category, session_id, created_at }
feedback_label           { item_id, user_id, label(useful|useless|already_known), created_at }
action_taken             { item_id, user_id, action_type(external_link|self_report), created_at }
```

위 5개 이벤트 미기록 시 CLAUDE.md STOP 조건 어느 것도 자동 판단 불가.

---

## 8. 1차 사이클 RESEARCH 결론 요약

- **타깃 페르소나**: 30대 직장인-부업러 + 자영업자/소상공인 (2 버킷)
- **차별화 슬롯**: AI 개인화 + 액션 정량화 + 공공 Open API 하이브리드 소스
- **카테고리 우선순위**: 정부 지원금 > 부업 > 절세 > 투자 (시장 트렌드 부합)
- **소스**: DART OpenAPI + 공공데이터포털 + 정부24 + 공개 RSS 한정. 커뮤니티/X 는 1차 제외.
- **North-star 재정의 필요**: DAU 단독 ❌ → "Weekly Useful Actions" 복합 지표
- **수익화**: 1차 사이클 out of scope, 단 `action_taken` 이벤트는 정의 박아야
- **TODO 검증 항목**: 출처 미확인 finding 다수 — IDEATION/SPEC 진행하면서 점진적으로 1차 출처 확보

---

## 9. TODO 검증 항목 인덱스

- F1.2 소상공인 통계
- F1.3 N잡러 600만 추정
- F2.2 카카오뷰 종료 공식 출처
- F2.4 어피티 개인화 시그널 샘플링
- F2.5 한국 웹 피드 engaged session rate
- F3.1 OpenDART 호출 제한 조항
- F3.3 커뮤니티 ToS 조항
- F3.4 RSS 아티클 수명주기 논문
- F4.1 1인가구 비율 출처
- F4.2 KRX 거래대금 + 네이버 트렌드
- F4.4 금융 특화 앱 D1/D7/D30
- F5.1 Stibee 2024 리포트
- F5.2 한국 SaaS 매출 추정
