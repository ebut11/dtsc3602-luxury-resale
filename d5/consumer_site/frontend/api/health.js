// Vercel serverless function: GET /api/health -> Modal API GET /health
// Same reason as predict.js: the browser can't call the Modal API directly (no CORS).

const MODAL_API_URL = (process.env.MODAL_API_URL ||
  "https://jaiamcgee--luxury-resale-d4-web.us-east.modal.run").replace(/\/+$/, "");
const TIMEOUT_MS = 45000;

module.exports = async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");
  if (req.method !== "GET") {
    res.setHeader("Allow", "GET");
    return res.status(405).json({ detail: "Use GET." });
  }
  const started = Date.now();
  try {
    const upstream = await fetch(`${MODAL_API_URL}/health`, { signal: AbortSignal.timeout(TIMEOUT_MS) });
    const data = await upstream.json().catch(() => ({}));
    return res.status(upstream.status).json({
      ...data,
      api: MODAL_API_URL,
      response_ms: Date.now() - started,
    });
  } catch (err) {
    const timedOut = err && (err.name === "TimeoutError" || err.name === "AbortError");
    return res.status(timedOut ? 504 : 502).json({
      status: "unreachable",
      detail: timedOut ? "The model API took too long to answer." : "Could not reach the model API.",
      api: MODAL_API_URL,
    });
  }
};
