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

// CATEGORY_LABEL is now in `./copy/ko` as `CATEGORY` (cycle 3 ko.ts module).
// Re-export for legacy callers.
export { CATEGORY as CATEGORY_LABEL } from "./copy/ko";
