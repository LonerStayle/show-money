/**
 * useStats — GET /api/stats polling hook (cycle 5 V3, AC-5.7).
 *
 * 5분 간격 polling 으로 백엔드 6 지표 (DAU / 유용함 비율 / cta_clicks /
 * streak_days / dart_success / gov24_success) 를 가져온다. StreakBadge 가
 * streak_days 만 사용하지만 hook 은 전체 응답을 노출 — 향후 다른 컴포넌트
 * (예: 운영자 대시보드) 에서 재사용 가능.
 */
import { useEffect, useState } from "react";

export interface Stats {
  dau: number;
  useful_ratio: number;
  cta_clicks: number;
  streak_days: number;
  dart_success: number;
  gov24_success: number;
}

const POLL_INTERVAL_MS = 5 * 60 * 1000; // 5 분

export function useStats(): Stats | null {
  const [stats, setStats] = useState<Stats | null>(null);

  useEffect(() => {
    let cancelled = false;

    async function load() {
      try {
        const res = await fetch("/api/stats");
        if (!res.ok) return;
        const data: Stats = await res.json();
        if (!cancelled) setStats(data);
      } catch {
        // silent — STOP 직후 단순 retry policy. 운영자 alert 는 backend 영역.
      }
    }

    void load();
    const interval = setInterval(load, POLL_INTERVAL_MS);
    return () => {
      cancelled = true;
      clearInterval(interval);
    };
  }, []);

  return stats;
}
