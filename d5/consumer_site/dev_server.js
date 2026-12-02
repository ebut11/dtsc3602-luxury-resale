// Local stand-in for Vercel, used only for testing: serves frontend/ as static files and runs
// frontend/api/*.js the way Vercel's Node runtime does (req.body parsed, res.status().json()).
// Usage: MODAL_API_URL=http://127.0.0.1:8000 node dev_server.js 3000
const http = require("http");
const fs = require("fs");
const path = require("path");

const ROOT = path.join(__dirname, "frontend");
const PORT = Number(process.argv[2] || 3000);
const DELAY = Number(process.env.FAKE_DELAY_MS || 0);   // to see the loading state

function vercelRes(res) {
  res.status = code => { res.statusCode = code; return res; };
  res.json = obj => { if (!res.getHeader("Content-Type")) res.setHeader("Content-Type", "application/json; charset=utf-8"); res.end(JSON.stringify(obj)); return res; };
  return res;
}

http.createServer(async (req, res) => {
  const url = new URL(req.url, "http://x");
  if (url.pathname.startsWith("/api/")) {
    const file = path.join(ROOT, "api", path.basename(url.pathname) + ".js");
    if (!fs.existsSync(file)) { res.statusCode = 404; return res.end("not found"); }
    let raw = ""; for await (const c of req) raw += c;
    try { req.body = raw && (req.headers["content-type"] || "").includes("json") ? JSON.parse(raw) : raw; }
    catch { req.body = raw; }
    if (DELAY) await new Promise(r => setTimeout(r, DELAY));
    delete require.cache[require.resolve(file)];
    return require(file)(req, vercelRes(res));
  }
  const p = path.join(ROOT, url.pathname === "/" ? "index.html" : url.pathname);
  if (!p.startsWith(ROOT) || !fs.existsSync(p)) { res.statusCode = 404; return res.end("not found"); }
  res.setHeader("Content-Type", p.endsWith(".html") ? "text/html; charset=utf-8" : "application/octet-stream");
  fs.createReadStream(p).pipe(res);
}).listen(PORT, () => console.log(`dev server on http://127.0.0.1:${PORT}`));
