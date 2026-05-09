import { useState } from "react";

import { CATEGORY, COPY } from "../copy/ko";
import type { CurationItem } from "../types";
import styles from "./CurationCard.module.css";

export type LabelKind = "useful" | "useless" | "already_known";

type Props = {
  item: CurationItem;
  onCtaClick?: (item: CurationItem) => void;
  onLabel?: (item: CurationItem, label: LabelKind) => void | Promise<void>;
};

function formatImpact(amount: string | null, unit: string): string | null {
  if (amount == null) return null;
  const num = Number(amount);
  if (!Number.isFinite(num) || num <= 0) return null;
  if (unit === "KRW") return `최대 ₩${num.toLocaleString("ko-KR")}`;
  return `${num.toLocaleString("ko-KR")} ${unit}`;
}

export function CurationCard({ item, onCtaClick, onLabel }: Props) {
  const impact = formatImpact(item.impact_amount, item.impact_unit);
  const [labeled, setLabeled] = useState<LabelKind | null>(null);

  const handleLabel = async (label: LabelKind) => {
    if (labeled !== null) return;
    setLabeled(label);
    try {
      await onLabel?.(item, label);
    } catch {
      // optimistic — caller surfaces toast/409 separately
    }
  };

  return (
    <article className={styles.card} data-testid="curation-card">
      <div className={styles.header}>
        <span className={styles.badge}>{CATEGORY[item.category]}</span>
      </div>
      {impact ? (
        <div className={styles.impact}>{impact}</div>
      ) : (
        <div className={styles.impactPlaceholder}>{COPY.IMPACT_PLACEHOLDER}</div>
      )}
      <h2 className={styles.title}>{item.title}</h2>
      <p className={styles.body}>{item.body}</p>

      <div className={styles.labelArea}>
        <button
          type="button"
          className={styles.labelPrimary}
          aria-pressed={labeled === "useful"}
          disabled={labeled !== null && labeled !== "useful"}
          onClick={() => handleLabel("useful")}
          data-testid="label-useful"
        >
          {COPY.LABEL_USEFUL}
        </button>
        <div className={styles.labelLinks}>
          <button
            type="button"
            className={styles.labelLink}
            disabled={labeled !== null && labeled !== "useless"}
            onClick={() => handleLabel("useless")}
            data-testid="label-useless"
          >
            {COPY.LABEL_USELESS}
          </button>
          <button
            type="button"
            className={styles.labelLink}
            disabled={labeled !== null && labeled !== "already_known"}
            onClick={() => handleLabel("already_known")}
            data-testid="label-already-known"
          >
            {COPY.LABEL_KNOWN}
          </button>
        </div>
      </div>

      <div className={styles.divider} />

      <div className={styles.footer}>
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
