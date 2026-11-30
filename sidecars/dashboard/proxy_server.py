"""Antigravity Aux-Pane Sidecar bridge for Xiaoyu QQ Companion Bot Dashboard.

Proxies all requests to the live bot dashboard at http://127.0.0.1:8081 so hot toggles,
persona hot-reload, live surfing, mood curves, and memories stay 100% in sync.
If the bot service is currently stopped, serves a friendly offline status page.
"""
from __future__ import annotations

import os
import sys
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.error import URLError
from urllib.request import Request, urlopen

UPSTREAM = os.environ.get("XIAOYU_DASHBOARD_UPSTREAM", "http://127.0.0.1:8081").rstrip("/")

OFFLINE_HTML = """<!DOCTYPE html>
<html lang="zh-CN">
<head>
<meta charset="UTF-8" />
<meta name="viewport" content="width=device-width, initial-scale=1.0" />
<title>夕小语控制台 · 等待连接</title>
<style>
  body { margin:0; font-family:"Segoe UI","PingFang SC","Microsoft YaHei",sans-serif;
         background:#0f121a; color:#e6ecf8; display:flex; align-items:center; justify-content:center;
         min-height:100vh; padding:24px; box-sizing:border-box; }
  .box { max-width:360px; background:#181d29; border:1px solid #262e40; border-radius:14px;
         padding:22px; text-align:center; line-height:1.65; }
  h2 { margin:0 0 10px; font-size:17px; }
  p { margin:0 0 16px; font-size:13px; color:#8b97b1; }
  button { background:#7aa2ff; color:#0c101a; border:none; border-radius:8px;
           padding:8px 16px; font-weight:600; cursor:pointer; }
</style>
</head>
<body>
  <div class="box">
    <h2>夕小语当前未运行</h2>
    <p>启动夕小语机器人服务（默认监听 <code>127.0.0.1:8081</code>）后，点击下方按钮或等待自动刷新即可显示完整控制台。</p>
    <button onclick="location.reload()">重新连接</button>
  </div>
  <script>setTimeout(() => location.reload(), 5000);</script>
</body>
</html>"""


class ProxyHandler(BaseHTTPRequestHandler):
    def log_message(self, format: str, *args) -> None:
        return

    def _forward(self) -> None:
        target_url = f"{UPSTREAM}{self.path}"
        content_length = int(self.headers.get("Content-Length", "0") or "0")
        body = self.rfile.read(content_length) if content_length > 0 else None

        headers = {}
        for k in ("Content-Type", "Accept"):
            if self.headers.get(k):
                headers[k] = self.headers[k]

        req = Request(target_url, data=body, headers=headers, method=self.command)
        try:
            with urlopen(req, timeout=20) as resp:
                data = resp.read()
                self.send_response(resp.status)
                for h_key, h_val in resp.getheaders():
                    low = h_key.lower()
                    if low in ("transfer-encoding", "connection", "content-length"):
                        continue
                    self.send_header(h_key, h_val)
                self.send_header("Content-Length", str(len(data)))
                self.end_headers()
                self.wfile.write(data)
        except URLError:
            if self.path.startswith("/api/"):
                err = b'{"error":"xiaoyu bot service offline"}'
                self.send_response(503)
                self.send_header("Content-Type", "application/json; charset=utf-8")
                self.send_header("Content-Length", str(len(err)))
                self.end_headers()
                self.wfile.write(err)
            else:
                html = OFFLINE_HTML.encode("utf-8")
                self.send_response(200)
                self.send_header("Content-Type", "text/html; charset=utf-8")
                self.send_header("Content-Length", str(len(html)))
                self.end_headers()
                self.wfile.write(html)

    def do_GET(self) -> None:
        self._forward()

    def do_POST(self) -> None:
        self._forward()

    def do_PUT(self) -> None:
        self._forward()

    def do_DELETE(self) -> None:
        self._forward()


def main() -> None:
    port_str = (
        os.environ.get("ANTIGRAVITY_SIDECAR_WEB_PORT")
        or os.environ.get("ANTIGRAVITY_SIDECAR_PORT")
        or os.environ.get("PORT")
        or "18081"
    )
    port = int(port_str)
    server = ThreadingHTTPServer(("127.0.0.1", port), ProxyHandler)
    print(f"[xiaoyu-console/dashboard] listening on http://127.0.0.1:{port} -> {UPSTREAM}", flush=True)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        pass
    finally:
        server.server_close()


if __name__ == "__main__":
    main()
