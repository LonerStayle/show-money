import { getOrCreateSessionId } from "./session";
import type { CurationItem } from "./types";

type EventBody = {
  event_type: string;
  payload: Record<string, unknown>;
  user_id?: string | null;
};

async function send(body: EventBody): Promise<Response | null> {
  const json = JSON.stringify(body);
  if (typeof navigator !== "undefined" && typeof navigator.sendBeacon === "function") {
    try {
      const blob = new Blob([json], { type: "application/json" });
      if (navigator.sendBeacon("/api/events", blob)) return null;
    } catch {
      // fall through to fetch
    }
  }
  try {
    return await fetch("/api/events", {
      method: "POST",
      headers: { "Content-Type": "application/json" },
      body: json,
      keepalive: true,
    });
  } catch {
    return null;
  }
}

export async function recordSessionOpen(): Promise<void> {
  await send({
    event_type: "session_open",
    payload: {},
    user_id: getOrCreateSessionId(),
  });
}

export async function recordClick(item: CurationItem): Promise<void> {
  await send({
    event_type: "curation_item_click",
    payload: { item_id: item.id, cta_url: item.cta_url },
    user_id: getOrCreateSessionId(),
  });
}

export async function recordLabel(
  item: CurationItem,
  label: "useful" | "useless" | "already_known",
): Promise<{ ok: boolean; status: number }> {
  const res = await send({
    event_type: "feedback_label",
    payload: { item_id: item.id, label },
    user_id: getOrCreateSessionId(),
  });
  if (res === null) return { ok: true, status: 0 }; // sendBeacon — assume success
  return { ok: res.ok, status: res.status };
}
