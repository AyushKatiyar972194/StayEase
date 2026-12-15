/**
 * Shared helpers for safe regex construction, JSON request detection,
 * array/CSV normalization, and Open Redirect prevention.
 */

function escapeRegex(str) {
  if (typeof str !== "string") return "";
  return str.replace(/[.*+?^${}()|[\]\\]/g, "\\$&");
}

function wantsJson(req) {
  if (!req) return false;
  if (req.xhr) return true;
  const accept = req.headers && req.headers.accept;
  if (typeof accept === "string" && accept.includes("application/json")) {
    return true;
  }
  if (typeof req.originalUrl === "string" && req.originalUrl.startsWith("/api/")) {
    return true;
  }
  return false;
}

function normalizeStringList(value) {
  if (!value) return [];
  if (Array.isArray(value)) {
    return value
      .flatMap((item) => (typeof item === "string" ? item.split(",") : []))
      .map((s) => s.trim())
      .filter(Boolean);
  }
  if (typeof value === "string") {
    return value
      .split(",")
      .map((s) => s.trim())
      .filter(Boolean);
  }
  return [];
}

function sanitizeRedirectUrl(url, fallback = "/listings") {
  if (typeof url !== "string") return fallback;
  const trimmed = url.trim();
  if (!trimmed.startsWith("/") || trimmed.startsWith("//") || trimmed.startsWith("/\\")) {
    return fallback;
  }
  return trimmed;
}

module.exports = {
  escapeRegex,
  wantsJson,
  normalizeStringList,
  sanitizeRedirectUrl,
};
