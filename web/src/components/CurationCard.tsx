import type { CurationItem } from "../types";
import { CATEGORY_LABEL } from "../types";
import styles from "./CurationCard.module.css";

type Props = {
  item: CurationItem;
  onCtaClick?: (item: CurationItem) => void;
};

function formatImpact(amount: string | null, unit: string): string | null {
  if (amount == null) return null;
  const num = Number(amount);
  if (!Number.isFinite(num) || num <= 0) return null;
  if (unit === "KRW") return `최대 ₩${num.toLocaleString("ko-KR")}`;
  return `${num.toLocaleString("ko-KR")} ${unit}`;
}

export function CurationCard({ item, onCtaClick }: Props) {
  const impact = formatImpact(item.impact_amount, item.impact_unit);
  return (
    <article className={styles.card} data-testid="curation-card">
      {impact ? (
        <div className={styles.impact}>{impact}</div>
      ) : (
        <div className={styles.impactPlaceholder}>
          금액 효과는 개인 상황에 따라 달라요
        </div>
      )}
      <h2 className={styles.title}>{item.title}</h2>
      <p className={styles.body}>{item.body}</p>
      <div className={styles.footer}>
        <span className={styles.badge}>{CATEGORY_LABEL[item.category]}</span>
        <a
          className={styles.cta}
          href={item.cta_url}
          target="_blank"
          rel="noopener noreferrer"
          aria-label={`${item.cta_label} (새 탭에서 열림)`}
          data-testid="card-cta"
          onClick={() => onCtaClick?.(item)}
        >
          {item.cta_label}
        </a>
      </div>
    </article>
  );
}
