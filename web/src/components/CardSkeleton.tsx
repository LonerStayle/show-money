import styles from "./CardSkeleton.module.css";

export function CardSkeleton() {
  return (
    <div
      className={styles.skeleton}
      role="status"
      aria-live="polite"
      aria-label="카드 불러오는 중"
      data-testid="card-skeleton"
    >
      <span className={`${styles.line} ${styles.lineImpact}`} />
      <span className={`${styles.line} ${styles.lineTitle}`} />
      <span className={`${styles.line} ${styles.lineBody}`} />
    </div>
  );
}
