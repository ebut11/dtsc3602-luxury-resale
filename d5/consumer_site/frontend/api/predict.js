// Vercel serverless function: POST /api/predict -> Modal API POST /predict
//
// Why this exists: the Modal API does not send CORS headers, so a browser on the
// Vercel site is not allowed to call it directly. The browser calls this function
// on the same domain instead, and this function calls Modal from the server.
// The request body and the API's response (status code + JSON) pass through unchanged.

const MODAL_API_URL = (process.env.MODAL_API_URL ||
  "https://jaiamcgee--luxury-resale-d4-web.us-east.modal.run").replace(/\/+$/, "");
const TIMEOUT_MS = 45000; // the first request after a quiet period waits for Modal to start

module.exports = async function handler(req, res) {
  res.setHeader("Cache-Control", "no-store");

  if (req.method !== "POST") {
    res.setHeader("Allow", "POST");
    return res.status(405).json({ detail: "Use POST with a JSON body." });
  }

  let body = req.body;
  if (typeof body === "string") {
    try { body = JSON.parse(body); } catch { return res.status(400).json({ detail: "Body must be valid JSON." }); }
  }
  if (!body || typeof body !== "object" || Array.isArray(body)) {
    return res.status(400).json({ detail: "Body must be a JSON object." });
  }

  const started = Date.now();
  try {
    const upstream = await fetch(`${MODAL_API_URL}/predict`, {
      method: "POST",
      headers: { "Content-Type": "application/json", Accept: "application/json" },
      body: JSON.stringify(body),
      signal: AbortSignal.timeout(TIMEOUT_MS),
    });
    const text = await upstream.text();
    let data;
    try { data = JSON.parse(text); } catch { data = { detail: text.slice(0, 500) || "Empty response from the model API." }; }
    res.setHeader("X-Upstream-Time-Ms", String(Date.now() - started));
    return res.status(upstream.status).json(data);
  } catch (err) {
    const timedOut = err && (err.name === "TimeoutError" || err.name === "AbortError");
    return res.status(timedOut ? 504 : 502).json({
      detail: timedOut
        ? `The model API did not answer within ${TIMEOUT_MS / 1000} seconds.`
        : "Could not reach the model API.",
    });
  }
};
