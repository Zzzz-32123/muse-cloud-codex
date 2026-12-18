#!/usr/bin/env python3
"""Local proxy: Codex -> localhost -> third-party Responses API.

Why: some providers only speak the Responses API (wire_api="responses",
streaming only), and their gateway may reject requests without a browser
User-Agent. This proxy listens on 127.0.0.1, injects the API key from an
environment variable plus a browser UA, and streams SSE through.

The key never lands in Codex config files. Never logs credentials/headers.

Usage:
  PROVIDER_API_KEY=... PROVIDER_UPSTREAM=https://example.com \
      python3 provider-proxy.py
"""
import os
import sys
import urllib.request
import urllib.error
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

UPSTREAM = os.environ.get("PROVIDER_UPSTREAM", "https://example.com")
API_KEY = os.environ.get("PROVIDER_API_KEY", "")
PORT = int(os.environ.get("PROVIDER_PROXY_PORT", "18787"))
UA = ("Mozilla/5.0 (Windows NT 10.0; Win64; x64) AppleWebKit/537.36 "
      "(KHTML, like Gecko) Chrome/131.0 Safari/537.36")
HOP = {"host", "connection", "content-length", "authorization",
       "transfer-encoding", "keep-alive", "proxy-authorization", "te",
       "trailer", "upgrade"}


class Handler(BaseHTTPRequestHandler):
    protocol_version = "HTTP/1.1"

    def log_message(self, fmt, *args):
        sys.stderr.write("%s %s\n" % (self.command, self.path.split("?")[0]))

    def _handle(self):
        length = int(self.headers.get("Content-Length") or 0)
        body = self.rfile.read(length) if length else None
        req = urllib.request.Request(UPSTREAM + self.path, data=body,
                                     method=self.command)
        for k, v in self.headers.items():
            if k.lower() not in HOP:
                req.add_header(k, v)
        req.add_header("User-Agent", UA)
        if API_KEY:
            req.add_header("Authorization", "Bearer " + API_KEY)
        try:
            resp = urllib.request.urlopen(req, timeout=600)
            status, headers, stream = resp.status, resp.headers, resp
        except urllib.error.HTTPError as e:
            status, headers, stream = e.code, e.headers, e
        except Exception as e:
            self._send_error(502, f"upstream error: {type(e).__name__}")
            return
        self.send_response(status)
        for k, v in headers.items():
            if k.lower() not in HOP:
                self.send_header(k, v)
        self.send_header("Transfer-Encoding", "chunked")
        self.end_headers()
        while True:
            chunk = stream.read(8192)
            if not chunk:
                break
            self.wfile.write(b"%X\r\n%s\r\n" % (len(chunk), chunk))
        self.wfile.write(b"0\r\n\r\n")

    def _send_error(self, code, msg):
        data = msg.encode()
        self.send_response(code)
        self.send_header("Content-Type", "text/plain")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    do_GET = _handle
    do_POST = _handle


if __name__ == "__main__":
    ThreadingHTTPServer(("127.0.0.1", PORT), Handler).serve_forever()
