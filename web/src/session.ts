const STORAGE_KEY = "show-money-anon-id";

function randomHex32(): string {
  if (typeof crypto !== "undefined" && typeof crypto.getRandomValues === "function") {
    const buf = new Uint8Array(16);
    crypto.getRandomValues(buf);
    return Array.from(buf, (b) => b.toString(16).padStart(2, "0")).join("");
  }
  // Fallback (Node SSR / very old browsers): not cryptographically strong but acceptable
  // for an anonymous DAU id.
  let out = "";
  for (let i = 0; i < 32; i++) {
    out += Math.floor(Math.random() * 16).toString(16);
  }
  return out;
}

export function getOrCreateSessionId(): string {
  if (typeof localStorage === "undefined") return `anon_${randomHex32()}`;
  const existing = localStorage.getItem(STORAGE_KEY);
  if (existing && /^anon_[0-9a-f]{32}$/.test(existing)) return existing;
  const fresh = `anon_${randomHex32()}`;
  try {
    localStorage.setItem(STORAGE_KEY, fresh);
  } catch {
    // localStorage may be disabled in private mode — id still works for this tab
  }
  return fresh;
}
