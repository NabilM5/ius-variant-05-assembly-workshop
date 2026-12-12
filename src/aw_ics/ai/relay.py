"""TC-09: the restricted model relay (docs/stage-02/06-technical-architecture.md §2, D-89, D-109).

The harness sits on an internal network with no route out. This forwarder is its only way to the model. It accepts
exactly one operation, POST /api/chat, for an allow-listed model, and sends it to one upstream fixed at start-up:

* the caller cannot choose the upstream, the path, another model, streaming, or model management (pull, delete, show …);
* the body may contain only the listed keys; generation length and context size are capped; `keep_alive` is set here;
* request size, response size and total time are limited;
* if the caller disconnects (the harness was killed at the deadline), the upstream connection is closed at once, so
  Ollama stops a generation nobody is waiting for.

It keeps no data and logs one line per request without any content. Standard library only. In the container it is the
only component with an egress network; in process mode it runs as a loopback thread of the app (NOT a sandbox)."""
import argparse
import http.client
import json
import select
import sys
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from urllib.parse import urlsplit

PATH = "/api/chat"
BODY_KEYS = {"model", "messages", "tools", "format", "options", "stream", "think"}
OPTION_KEYS = {"temperature", "seed", "num_predict", "num_ctx"}
MAX_PREDICT, MAX_CTX = 512, 4096
MAX_REQUEST, MAX_RESPONSE = 65_536, 131_072


def check_body(raw, models):
    """Return (body, None) or (None, reason). Pure function, tested without a network."""
    try:
        b = json.loads(raw)
    except (ValueError, UnicodeDecodeError):
        return None, "BODY_NOT_JSON"
    if not isinstance(b, dict) or set(b) - BODY_KEYS:
        return None, "BODY_KEYS_NOT_ALLOWED"
    if b.get("model") not in models:
        return None, "MODEL_NOT_ALLOWED"
    if b.get("stream") is not False:
        return None, "STREAM_NOT_ALLOWED"
    if not isinstance(b.get("messages"), list) or not b["messages"]:
        return None, "MESSAGES_REQUIRED"
    o = b.get("options") or {}
    if not isinstance(o, dict) or set(o) - OPTION_KEYS:
        return None, "OPTIONS_NOT_ALLOWED"
    for key, cap in (("num_predict", MAX_PREDICT), ("num_ctx", MAX_CTX)):
        v = o.get(key)
        if not isinstance(v, int) or isinstance(v, bool) or not 1 <= v <= cap:      # -1 = "unlimited" in Ollama
            return None, f"{key.upper()}_OUT_OF_RANGE"
    return b, None


class Relay(ThreadingHTTPServer):
    daemon_threads = True

    def __init__(self, address, upstream, models, max_seconds=15.0, keep_alive="30m", log=None):
        u = urlsplit(upstream)
        if u.scheme not in ("http", "https") or not u.hostname or u.path not in ("", "/") or u.query or u.username:
            raise ValueError("upstream must be http(s)://host[:port] without a path or credentials")
        self.up, self.models, self.max_seconds, self.keep_alive = u, frozenset(models), float(max_seconds), keep_alive
        self.log = log
        super().__init__(address, Handler)

    def connect(self, timeout):
        cls = http.client.HTTPSConnection if self.up.scheme == "https" else http.client.HTTPConnection
        c = cls(self.up.hostname, self.up.port, timeout=timeout)
        c.connect()
        return c


class Handler(BaseHTTPRequestHandler):
    protocol_version, server_version, sys_version = "HTTP/1.1", "aw-ics-relay", ""
    timeout = 20

    def log_message(self, *a):
        pass

    def _reply(self, code, body, note):
        data = body if isinstance(body, bytes) else json.dumps({"error": body}).encode()
        if self.server.log:
            print(f"relay {self.command} {code} {note}", file=self.server.log, flush=True)
        self.close_connection = True
        try:
            self.send_response(code)
            self.send_header("Content-Type", "application/json")
            self.send_header("Content-Length", str(len(data)))
            self.send_header("Connection", "close")
            self.end_headers()
            self.wfile.write(data)
        except OSError:
            pass

    def _refuse(self):
        self._reply(405 if self.path == PATH else 404, "NOT_ALLOWED", "refused")

    do_GET = do_PUT = do_DELETE = do_PATCH = do_HEAD = do_OPTIONS = _refuse

    def do_POST(self):
        t0 = time.monotonic()
        if self.path != PATH:
            return self._refuse()
        try:
            n = int(self.headers.get("Content-Length", ""))
        except ValueError:
            return self._reply(411, "LENGTH_REQUIRED", "refused")
        if not 0 < n <= MAX_REQUEST:
            return self._reply(413, "REQUEST_TOO_LARGE", "refused")
        try:
            raw = self.rfile.read(n)
        except OSError:
            return None
        body, why = check_body(raw, self.server.models)
        if why:
            return self._reply(403, why, "refused")
        body["keep_alive"] = self.server.keep_alive
        end = t0 + self.server.max_seconds
        conn = None
        try:
            conn = self.server.connect(timeout=min(5.0, self.server.max_seconds))
            conn.request("POST", PATH, json.dumps(body).encode(), {"Content-Type": "application/json", "Connection": "close"})
            while True:                                  # wait for the upstream, watching the caller at the same time
                left = end - time.monotonic()
                if left <= 0:
                    return self._reply(504, "MODEL_TIMEOUT", f"timeout {self.server.max_seconds:.0f}s")
                ready, _, _ = select.select([conn.sock, self.connection], [], [], min(left, 1.0))
                if conn.sock in ready:
                    break
                if self.connection in ready:             # the caller closed (or sent unexpected bytes): stop the generation
                    self.close_connection = True
                    if self.server.log:
                        print("relay POST caller-gone; upstream closed", file=self.server.log, flush=True)
                    return None
            conn.sock.settimeout(max(0.1, end - time.monotonic()))
            r = conn.getresponse()
            data = r.read(MAX_RESPONSE + 1)
            if len(data) > MAX_RESPONSE:
                return self._reply(502, "RESPONSE_TOO_LARGE", "upstream")
            if r.status != 200:                          # upstream details are not passed on
                return self._reply(502, f"MODEL_HTTP_{r.status}", "upstream")
            return self._reply(200, data, f"ok {time.monotonic() - t0:.1f}s")
        except TimeoutError:
            return self._reply(504, "MODEL_TIMEOUT", "timeout")
        except (OSError, http.client.HTTPException):
            return self._reply(502, "MODEL_UNAVAILABLE", "upstream")
        finally:
            if conn:
                conn.close()


def start_local(upstream, models, **kw):
    """Process mode and tests: the same relay on a free loopback port. Returns (server, base_url)."""
    s = Relay(("127.0.0.1", 0), upstream, models, **kw)
    threading.Thread(target=s.serve_forever, kwargs={"poll_interval": 0.1}, daemon=True).start()
    return s, f"http://127.0.0.1:{s.server_address[1]}"


def main():
    ap = argparse.ArgumentParser(description="AW ICS restricted model relay (TC-09)")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8090)
    ap.add_argument("--upstream", required=True)
    ap.add_argument("--model", action="append", required=True, help="allow-listed model name; may be repeated")
    ap.add_argument("--max-seconds", type=float, default=15.0)
    a = ap.parse_args()
    s = Relay((a.host, a.port), a.upstream, a.model, max_seconds=a.max_seconds, log=sys.stdout)
    print("relay ready", flush=True)
    s.serve_forever()


if __name__ == "__main__":
    main()
