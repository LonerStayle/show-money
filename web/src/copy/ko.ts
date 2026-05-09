/**
 * Cycle 3 카피 톤 가이드 (docs/copy-guide.md) 준수.
 * - 어휘: 능동·친근·데이터 중심
 * - 톤: 격려 / 비난 없음 / 사용자 권한 인정
 * - 이모지 1-rule: 라벨 영역 3곳 (LABEL_*) 만, 나머지 텍스트 전용.
 *
 * 컴포넌트는 문자열 리터럴 직접 사용 금지 — 이 모듈의 키만 참조한다.
 * cycle 5 i18n 진입 시 키 이름 보존, 값만 교체.
 */

export const COPY = {
  HEADER_TITLE: "show-money",
  HEADER_SUBTITLE: "오늘, 돈이 되는 정보",
  EMPTY_STATE_BODY: "아직 오늘의 인사이트가 없어요 — 워커가 수집 중이에요.",
  ERROR_BODY: "연결에 문제가 생겼어요. 잠시 후 다시 시도해주세요.",
  ERROR_RETRY: "다시 시도",
  CTA_FALLBACK: "지금 신청하기 →",
  LABEL_USEFUL: "👍 도움 됐어요",
  LABEL_USELESS: "👎 별로",
  LABEL_KNOWN: "✓ 이미 알아요",
  IMPACT_PLACEHOLDER: "금액 효과는 개인 상황에 따라 달라요",
  TOAST_DUPLICATE_LABEL: "이미 평가했어요",
  TOAST_LABEL_FAILED: "평가 저장에 실패했어요. 잠시 후 다시 시도해주세요.",
  EMPTY_REFRESH_BUTTON: "새로고침",
  MAIN_ARIA_LABEL: "오늘의 돈 되는 카드 피드",
} as const;

export const CATEGORY: Record<
  "government_grant" | "side_income" | "tax" | "investment",
  string
> = {
  government_grant: "정부 지원금",
  side_income: "부업",
  tax: "절세",
  investment: "투자",
};
