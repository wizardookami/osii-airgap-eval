// osii-lan-proxy.mjs - lets other machines reach the OSII dashboard without
// changing OSII. OSII binds every service to 127.0.0.1; the dashboard (Vite on
// 5173) already forwards /api, /artifact and /chat-api to the backend, so
// exposing 5173 is enough.
//
// A plain port forward is not enough: Vite (7.3.5) answers 403 "Blocked
// request" to any host name other than localhost or an IP address. This proxy
// rewrites Host (and a same-site Origin) to 127.0.0.1:5173, so OSII sees the
// same requests it gets from a local browser, whatever name users type.
// WebSocket upgrades are passed through, so Vite's live connection keeps
// working.
//
// Uses only Node's standard library (the Node in the bundle). Run it inside
// the container, which must use --network host:
//   node /media/osii-bundle/premade/osii-lan-proxy.mjs                  # 0.0.0.0:8090 -> 127.0.0.1:5173
//   LISTEN_HOST=10.1.2.3 LISTEN_PORT=8090 node /media/osii-bundle/premade/osii-lan-proxy.mjs
//
// OSII has no user login (/api/runtime reports user_authentication: false).
// Anyone who can reach LISTEN_HOST:LISTEN_PORT gets full use of OSII. Bind to
// one interface and limit access with the host firewall.
import http from "node:http";
import net from "node:net";

const LISTEN_HOST = process.env.LISTEN_HOST ?? "0.0.0.0";
const LISTEN_PORT = Number(process.env.LISTEN_PORT ?? 8090);
const TARGET_HOST = "127.0.0.1";
const TARGET_PORT = Number(process.env.OSII_DASHBOARD_PORT ?? 5173);
const TARGET = `${TARGET_HOST}:${TARGET_PORT}`;

function rewrite(headers) {
  const out = { ...headers };
  const browserHost = headers.host;
  out.host = TARGET;
  if (browserHost && headers.origin) {
    try {
      if (new URL(headers.origin).host === browserHost) out.origin = `http://${TARGET}`;
    } catch {}
  }
  if (browserHost && headers.referer) {
    try {
      const r = new URL(headers.referer);
      if (r.host === browserHost) { r.protocol = "http:"; r.host = TARGET; out.referer = r.href; }
    } catch {}
  }
  return out;
}

function log(...a) { console.log(new Date().toISOString(), ...a); }

const server = http.createServer((req, res) => {
  const upstream = http.request(
    { host: TARGET_HOST, port: TARGET_PORT, method: req.method, path: req.url, headers: rewrite(req.headers) },
    (up) => {
      // Redirects that point at 127.0.0.1:5173 would send the browser to itself.
      const headers = { ...up.headers };
      if (headers.location && req.headers.host) {
        headers.location = headers.location.replace(`http://${TARGET}`, `http://${req.headers.host}`);
      }
      res.writeHead(up.statusCode, up.statusMessage, headers);
      up.pipe(res);
    },
  );
  upstream.on("error", (e) => {
    log("upstream error", req.method, req.url, e.code);
    if (!res.headersSent) res.writeHead(502, { "content-type": "text/plain" });
    res.end("OSII dashboard is not reachable on " + TARGET + " (is make dev running?)\n");
  });
  req.pipe(upstream);
});

// WebSocket and other upgrades: send the rewritten request line and headers,
// then join the two sockets.
server.on("upgrade", (req, client, head) => {
  const up = net.connect(TARGET_PORT, TARGET_HOST, () => {
    const h = rewrite(req.headers);
    let raw = `${req.method} ${req.url} HTTP/${req.httpVersion}\r\n`;
    for (const [k, v] of Object.entries(h)) for (const one of [].concat(v)) raw += `${k}: ${one}\r\n`;
    up.write(raw + "\r\n");
    if (head && head.length) up.write(head);
    up.pipe(client);
    client.pipe(up);
  });
  up.on("error", () => client.destroy());
  client.on("error", () => up.destroy());
});

server.listen(LISTEN_PORT, LISTEN_HOST, () => {
  log(`OSII LAN proxy: http://${LISTEN_HOST}:${LISTEN_PORT} -> http://${TARGET}`);
});
for (const s of ["SIGINT", "SIGTERM"]) process.on(s, () => server.close(() => process.exit(0)));
