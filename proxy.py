#!/usr/bin/env python3
"""
Lokal CORS-proxy for Anthropic API.
Kjør: python3 proxy.py
Åpne deretter srt_translator.html i nettleseren.
"""
from http.server import HTTPServer, BaseHTTPRequestHandler
import urllib.request, json, os

PORT = 8765

class ProxyHandler(BaseHTTPRequestHandler):
    def log_message(self, format, *args):
        print(f"  {args[0]} {args[1]}")

    def do_OPTIONS(self):
        self.send_response(200)
        self._cors()
        self.end_headers()

    def do_POST(self):
        if self.path != "/v1/messages":
            self.send_response(404)
            self.end_headers()
            return
        length = int(self.headers.get("Content-Length", 0))
        body = self.rfile.read(length)
        api_key = self.headers.get("x-api-key", "")
        req = urllib.request.Request(
            "https://api.anthropic.com/v1/messages",
            data=body,
            headers={
                "Content-Type": "application/json",
                "x-api-key": api_key,
                "anthropic-version": "2023-06-01"
            },
            method="POST"
        )
        try:
            with urllib.request.urlopen(req) as resp:
                data = resp.read()
                self.send_response(200)
                self._cors()
                self.send_header("Content-Type", "application/json")
                self.end_headers()
                self.wfile.write(data)
        except urllib.error.HTTPError as e:
            data = e.read()
            self.send_response(e.code)
            self._cors()
            self.send_header("Content-Type", "application/json")
            self.end_headers()
            self.wfile.write(data)

    def _cors(self):
        self.send_header("Access-Control-Allow-Origin", "*")
        self.send_header("Access-Control-Allow-Headers", "Content-Type, x-api-key, anthropic-version")
        self.send_header("Access-Control-Allow-Methods", "POST, OPTIONS")

if __name__ == "__main__":
    server = HTTPServer(("localhost", PORT), ProxyHandler)
    print(f"✓ Proxy kjører på http://localhost:{PORT}")
    print(f"  Åpne srt_translator.html i nettleseren")
    print(f"  Trykk Ctrl+C for å stoppe\n")
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\nStoppet.")
