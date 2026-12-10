"""GET /jobs?city=Pune&q=analyst  ->  JSON list, newest first. Stdlib only.

Run locally:  python -m jobfeed.server  (PORT env var, default 8000)
"""
import json, os
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import parse_qs, urlsplit

from jobfeed.feed import load, search

JOBS = load()
FALSY = {"0", "false", "no", "off"}


class JobsHandler(BaseHTTPRequestHandler):
    def _send(self, status, body, extra=None):
        data = json.dumps(body, ensure_ascii=False).encode("utf-8")
        self.send_response(status)
        self.send_header("Content-Type", "application/json; charset=utf-8")
        self.send_header("Content-Length", str(len(data)))
        self.send_header("Access-Control-Allow-Origin", "*")
        for k, v in (extra or {}).items():
            self.send_header(k, v)
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        url = urlsplit(self.path)
        if url.path.rstrip("/") == "":
            return self._send(200, {"usage": "GET /jobs?city=Pune&q=analyst[&fresher_only=false]",
                                    "sorted": "newest first", "total_posts": len(JOBS)})
        if url.path.rstrip("/") not in ("/jobs", "/api/jobs"):
            return self._send(404, {"error": "not found, try GET /jobs?city=Pune&q=analyst"})
        qs = {k: v[-1] for k, v in parse_qs(url.query).items()}
        jobs = search(JOBS, city=qs.get("city"), role_contains=qs.get("q"),
                      fresher_only=qs.get("fresher_only", "true").strip().lower() not in FALSY)
        self._send(200, jobs, {"X-Total-Count": str(len(jobs))})

    def do_POST(self):
        self._send(405, {"error": "method not allowed"}, {"Allow": "GET"})

    do_PUT = do_DELETE = do_PATCH = do_POST


def main():
    port = int(os.environ.get("PORT", "8000"))
    print(f"serving on http://localhost:{port}/jobs")
    ThreadingHTTPServer(("0.0.0.0", port), JobsHandler).serve_forever()


if __name__ == "__main__":
    main()
