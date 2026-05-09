export type CurationItem = {
  id: number;
  title: string;
  body: string;
  category: "government_grant" | "side_income" | "tax" | "investment";
  impact_amount: string | null;
  impact_unit: string;
  cta_label: string;
  cta_url: string;
  published_at: string;
};

export const CATEGORY_LABEL: Record<CurationItem["category"], string> = {
  government_grant: "정부 지원금",
  side_income: "부업",
  tax: "절세",
  investment: "투자",
};
