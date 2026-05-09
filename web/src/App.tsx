import { useCallback, useEffect, useState } from "react";
import { recordClick, recordLabel, recordSessionOpen } from "./api";
import { COPY } from "./copy/ko";
import { CardSkeleton } from "./components/CardSkeleton";
import type { LabelKind } from "./components/CurationCard";
import { CurationCard } from "./components/CurationCard";
import styles from "./components/CurationCard.module.css";
import { StreakBadge } from "./components/StreakBadge";
import { Toast } from "./components/Toast";
import type { CurationItem } from "./types";

const SESSION_OPEN_EMITTED_KEY = "show-money-session-open-emitted";

type FeedState =
  | { status: "loading" }
  | { status: "ready"; items: CurationItem[] }
  | { status: "error"; reason: string };

export function App() {
  const [feed, setFeed] = useState<FeedState>({ status: "loading" });
  const [reloadKey, setReloadKey] = useState(0);
  const [toastMessage, setToastMessage] = useState<string | null>(null);

  useEffect(() => {
    if (typeof sessionStorage === "undefined") {
      void recordSessionOpen();
      return;
    }
    if (sessionStorage.getItem(SESSION_OPEN_EMITTED_KEY) === "1") return;
    sessionStorage.setItem(SESSION_OPEN_EMITTED_KEY, "1");
    void recordSessionOpen();
  }, []);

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

  const handleLabel = useCallback(
    async (item: CurationItem, label: LabelKind) => {
      const result = await recordLabel(item, label);
      if (result.status === 409) {
        setToastMessage(COPY.TOAST_DUPLICATE_LABEL);
      } else if (result.status !== 0 && !result.ok) {
        setToastMessage(COPY.TOAST_LABEL_FAILED);
      }
    },
    [],
  );

  return (
    <main
      aria-label={COPY.MAIN_ARIA_LABEL}
      style={{
        padding: 24,
        fontFamily: "system-ui, sans-serif",
        background: "#0e0f12",
        minHeight: "100vh",
        color: "#f5f6fa",
      }}
    >
      <header style={{ marginBottom: 24 }}>
        <h1 style={{ fontSize: 22, margin: 0, fontWeight: 700, display: "flex", alignItems: "baseline" }}>
          <span>{COPY.HEADER_TITLE}</span>
          <StreakBadge />
        </h1>
        <p style={{ fontSize: 14, margin: "4px 0 0", color: "#cbd2dc" }}>
          {COPY.HEADER_SUBTITLE}
        </p>
      </header>
      {feed.status === "loading" && <CardSkeleton />}
      {feed.status === "error" && (
        <div className={styles.empty} role="alert">
          <p>{COPY.ERROR_BODY}</p>
          <button
            type="button"
            className={styles.cta}
            onClick={retry}
            data-testid="retry-button"
            style={{ marginTop: 12 }}
          >
            {COPY.ERROR_RETRY}
          </button>
        </div>
      )}
      {feed.status === "ready" && feed.items.length === 0 && (
        <div className={styles.empty}>
          <p>{COPY.EMPTY_STATE_BODY}</p>
          <button
            type="button"
            className={styles.cta}
            onClick={retry}
            style={{ marginTop: 12 }}
          >
            {COPY.EMPTY_REFRESH_BUTTON}
          </button>
        </div>
      )}
      {feed.status === "ready" &&
        feed.items.map((item) => (
          <CurationCard
            key={item.id}
            item={item}
            onCtaClick={recordClick}
            onLabel={handleLabel}
          />
        ))}
      {toastMessage !== null && (
        <Toast message={toastMessage} onDismiss={() => setToastMessage(null)} />
      )}
    </main>
  );
}
