import { useCallback, useEffect, useState } from "react";
import { recordClick } from "./api";
import { CardSkeleton } from "./components/CardSkeleton";
import { CurationCard } from "./components/CurationCard";
import styles from "./components/CurationCard.module.css";
import type { CurationItem } from "./types";

type FeedState =
  | { status: "loading" }
  | { status: "ready"; items: CurationItem[] }
  | { status: "error"; reason: string };

export function App() {
  const [feed, setFeed] = useState<FeedState>({ status: "loading" });
  const [reloadKey, setReloadKey] = useState(0);

  useEffect(() => {
    let cancelled = false;
    setFeed({ status: "loading" });
    fetch("/api/feed")
      .then((r) => {
        if (!r.ok) throw new Error(`HTTP ${r.status}`);
        return r.json();
      })
      .then((items: CurationItem[]) => {
        if (!cancelled) setFeed({ status: "ready", items });
      })
      .catch((err: Error) => {
        if (!cancelled) {
          console.error("feed fetch failed", err);
          setFeed({ status: "error", reason: err.message });
        }
      });
    return () => {
      cancelled = true;
    };
  }, [reloadKey]);

  const retry = useCallback(() => setReloadKey((k) => k + 1), []);

  return (
    <main
      aria-label="오늘의 돈 되는 카드 피드"
      style={{
        padding: 24,
        fontFamily: "system-ui, sans-serif",
        background: "#0e0f12",
        minHeight: "100vh",
        color: "#f5f6fa",
      }}
    >
      <h1 style={{ fontSize: 22, marginBottom: 24 }}>show-money — 오늘의 카드</h1>
      {feed.status === "loading" && <CardSkeleton />}
      {feed.status === "error" && (
        <div className={styles.empty} role="alert">
          <p>오늘의 인사이트를 가져오지 못했어요. 잠시 후 다시 시도해주세요.</p>
          <button
            type="button"
            className={styles.cta}
            onClick={retry}
            data-testid="retry-button"
            style={{ marginTop: 12 }}
          >
            다시 시도
          </button>
        </div>
      )}
      {feed.status === "ready" && feed.items.length === 0 && (
        <div className={styles.empty}>
          <p>오늘의 인사이트를 가져오고 있어요 — 곧 보여드릴게요.</p>
          <button
            type="button"
            className={styles.cta}
            onClick={retry}
            style={{ marginTop: 12 }}
          >
            새로고침
          </button>
        </div>
      )}
      {feed.status === "ready" &&
        feed.items.map((item) => (
          <CurationCard key={item.id} item={item} onCtaClick={recordClick} />
        ))}
    </main>
  );
}
