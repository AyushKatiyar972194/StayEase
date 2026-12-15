/**
 * Lightweight zero-dependency sliding-window in-memory rate limiter middleware.
 */
function createRateLimiter({ windowMs = 15 * 60 * 1000, max = 60, message = "Too many requests. Please try again later." } = {}) {
  const hits = new Map();

  // Periodic cleanup of expired entries to prevent unbounded memory growth
  const cleanupTimer = setInterval(() => {
    const now = Date.now();
    for (const [key, entry] of hits.entries()) {
      if (entry.resetAt <= now) {
        hits.delete(key);
      }
    }
  }, Math.min(windowMs, 5 * 60 * 1000));
  if (typeof cleanupTimer.unref === "function") {
    cleanupTimer.unref();
  }

  return function rateLimiter(req, res, next) {
    const key = req.ip || req.socket?.remoteAddress || "unknown";
    const now = Date.now();
    let entry = hits.get(key);

    if (!entry || entry.resetAt <= now) {
      entry = { count: 1, resetAt: now + windowMs };
      hits.set(key, entry);
      return next();
    }

    entry.count += 1;
    if (entry.count > max) {
      const retryAfterSec = Math.max(1, Math.ceil((entry.resetAt - now) / 1000));
      res.set("Retry-After", String(retryAfterSec));

      if (req.xhr || req.headers?.accept?.includes("application/json") || req.originalUrl?.startsWith("/api/")) {
        return res.status(429).json({
          success: false,
          error: message,
          message,
        });
      }
      if (typeof req.flash === "function") {
        req.flash("error", message);
        return res.redirect("back");
      }
      return res.status(429).send(message);
    }

    return next();
  };
}

module.exports = { createRateLimiter };
