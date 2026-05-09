/**
 * StreakBadge — streak_days >= 3 시 헤더 우측에 "{n}일 연속 발행" 노출.
 * cycle 5 V3 (AC-5.7).
 *
 * 데이터 소스: useStats hook (GET /api/stats.streak_days, V4 재활용).
 * 시각: 작은 회색 텍스트 (디자인 결정은 cycle 6 stretch).
 */
import { COPY } from "../copy/ko";
import { useStats } from "../hooks/useStats";
import styles from "./StreakBadge.module.css";

const MIN_STREAK_TO_SHOW = 3;

export function StreakBadge() {
  const stats = useStats();
  if (!stats || stats.streak_days < MIN_STREAK_TO_SHOW) return null;

  const text = COPY.STREAK_BADGE.replace("{n}", String(stats.streak_days));
  return (
    <span className={styles.badge} aria-label={text}>
      {text}
    </span>
  );
}
