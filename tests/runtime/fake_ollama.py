"""A scripted stand-in for an Ollama server on the loopback interface (tests and the failure scenarios of the benchmark).
It is NOT a model: it returns exactly what the test tells it to, so that provider failures can be reproduced."""
import json
import threading
import time
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer

MODEL = "fake:1"


class FakeOllama(ThreadingHTTPServer):
    """replies: list of behaviours used one per /api/chat request (the last one repeats). Each is a str (message content),
    a dict (the whole message, e.g. with tool_calls), or ("hang", seconds) | ("status", code) | ("raw", bytes) | ("drop",)."""
    daemon_threads = True

    def __init__(self, replies, models=(MODEL,)):
        self.replies, self.models, self.requests, self.disconnected = list(replies), models, [], threading.Event()
        super().__init__(("127.0.0.1", 0), _Handler)
        self.url = f"http://127.0.0.1:{self.server_address[1]}"
        threading.Thread(target=self.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()

    def __enter__(self):
        return self

    def __exit__(self, *exc):
        self.shutdown()
        self.server_close()


class _Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, code, data):
        self.send_response(code)
        self.send_header("Content-Type", "application/json")
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def do_GET(self):
        self._send(200, json.dumps({"models": [{"name": m, "digest": "f" * 64} for m in self.server.models]}).encode())

    def do_POST(self):
        s = self.server
        s.requests.append((self.path, json.loads(self.rfile.read(int(self.headers["Content-Length"])))))
        r = s.replies.pop(0) if len(s.replies) > 1 else s.replies[0]
        if isinstance(r, tuple):
            if r[0] == "hang":
                end = time.monotonic() + r[1]
                self.connection.settimeout(0.1)
                while time.monotonic() < end:                # notice when the relay closes the connection
                    try:
                        if self.connection.recv(1) == b"":
                            s.disconnected.set()
                            return
                    except TimeoutError:
                        pass
                return
            if r[0] == "status":
                return self._send(r[1], b'{"error":"internal details of the provider"}')
            if r[0] == "raw":
                return self._send(200, r[1])
            self.close_connection = True                     # ("drop",): close without an answer
            return
        msg = {"role": "assistant", "content": r} if isinstance(r, str) else r
        self._send(200, json.dumps({"model": MODEL, "message": msg, "done": True, "done_reason": "stop", "prompt_eval_count": 100,
                                    "eval_count": 20, "prompt_eval_duration": 10**8, "eval_duration": 10**8, "load_duration": 0}).encode())
