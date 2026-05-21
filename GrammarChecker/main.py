"""
main.py — Web Server for Grammar Checker (Dependency Parsing NLP)
=================================================================
This file:
  - Starts a simple HTTP server using Python's built-in http.server
  - Serves the frontend HTML page (index.html)
  - Exposes a /analyze API endpoint that calls checker.py
  - Returns JSON results to the browser
"""

import json
import urllib.parse
from http.server import BaseHTTPRequestHandler, HTTPServer

# Import NLP logic from checker.py
from checker import analyze

# Server configuration
HOST = "localhost"
PORT = 5000


class GrammarCheckerHandler(BaseHTTPRequestHandler):
    """
    Custom HTTP request handler.
    Handles two routes:
      GET  /          → Serve the frontend HTML page
      POST /analyze   → Run NLP pipeline and return JSON
    """

    def log_message(self, format, *args):
        """Suppress default server log clutter; print cleaner messages."""
        print(f"[REQUEST] {self.address_string()} — {args[0]} {args[1]}")

    # ─────────────────────────────────────────────────────────────────────
    # Handle GET requests
    # ─────────────────────────────────────────────────────────────────────
    def do_GET(self):
        if self.path == "/" or self.path == "/index.html":
            self._serve_file("index.html", "text/html")
        else:
            self._send_error(404, "Not Found")

    # ─────────────────────────────────────────────────────────────────────
    # Handle POST requests
    # ─────────────────────────────────────────────────────────────────────
    def do_POST(self):
        if self.path == "/analyze":
            try:
                # Read the request body
                content_length = int(self.headers.get("Content-Length", 0))
                raw_body = self.rfile.read(content_length).decode("utf-8")

                # Parse JSON body: { "sentence": "She go to school" }
                body = json.loads(raw_body)
                sentence = body.get("sentence", "").strip()

                if not sentence:
                    self._send_json({"error": "Please enter a sentence."}, status=400)
                    return

                # Run the full NLP analysis
                result = analyze(sentence)

                # Send back the result as JSON
                self._send_json(result)

            except json.JSONDecodeError:
                self._send_json({"error": "Invalid JSON in request."}, status=400)
            except Exception as e:
                print(f"[ERROR] {e}")
                self._send_json({"error": str(e)}, status=500)
        else:
            self._send_error(404, "Endpoint not found")

    # ─────────────────────────────────────────────────────────────────────
    # Helper: Serve a static file
    # ─────────────────────────────────────────────────────────────────────
    def _serve_file(self, filename: str, content_type: str):
        try:
            with open(filename, "rb") as f:
                content = f.read()
            self.send_response(200)
            self.send_header("Content-Type", content_type)
            self.send_header("Content-Length", len(content))
            self.end_headers()
            self.wfile.write(content)
        except FileNotFoundError:
            self._send_error(404, f"File '{filename}' not found.")

    # ─────────────────────────────────────────────────────────────────────
    # Helper: Send a JSON response
    # ─────────────────────────────────────────────────────────────────────
    def _send_json(self, data: dict, status: int = 200):
        payload = json.dumps(data, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", len(payload))
        self.send_header("Access-Control-Allow-Origin", "*")
        self.end_headers()
        self.wfile.write(payload)

    # ─────────────────────────────────────────────────────────────────────
    # Helper: Send a plain error
    # ─────────────────────────────────────────────────────────────────────
    def _send_error(self, code: int, message: str):
        self.send_response(code)
        self.send_header("Content-Type", "text/plain")
        self.end_headers()
        self.wfile.write(message.encode())


# ─────────────────────────────────────────────────────────────────────────────
# Entry point
# ─────────────────────────────────────────────────────────────────────────────
if __name__ == "__main__":
    server = HTTPServer((HOST, PORT), GrammarCheckerHandler)
    print("=" * 60)
    print("  Grammar Checker — NLP Dependency Parsing")
    print("=" * 60)
    print(f"  Server running at: http://{HOST}:{PORT}")
    print("  Press Ctrl+C to stop.")
    print("=" * 60)
    try:
        server.serve_forever()
    except KeyboardInterrupt:
        print("\n[INFO] Server stopped.")
        server.server_close()
