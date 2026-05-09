import type { CurationItem } from "./types";

export async function recordClick(item: CurationItem): Promise<void> {
  const body = JSON.stringify({
    event_type: "curation_item_click",
    payload: { item_id: item.id },
  });

  // Safari does not honor `keepalive: true` for POST + JSON; sendBeacon survives navigation.
  if (typeof navigator !== "undefined" && typeof navigator.sendBeacon === "function") {
    try {
      const blob = new Blob([body], { type: "application/json" });
      if (navigator.sendBeacon("/api/events", blob)) return;
    } catch {
      // fall through to fetch
    }
  }

  try {
    await fetch("/api/events", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body,
      keepalive: true,
    });
  } catch {
    // best-effort; do not block external navigation on logging failure
  }
}
