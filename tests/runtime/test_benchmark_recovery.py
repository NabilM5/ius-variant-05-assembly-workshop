"""TASK 09C §4: an interrupted benchmark neither loses nor repeats a completed measurement.

The real runner (`benchmark_task09.py finish`) is started as a separate process against a scripted server that is dropped,
silenced or outlived. In-process AI mode, `design` cases, one repeat: the recovery is tested here, not a model."""
import json
import os
import re
import signal
import subprocess
import sys
import threading
import time
from argparse import Namespace
from http.server import BaseHTTPRequestHandler, ThreadingHTTPServer
from pathlib import Path

import pytest

ROOT = Path(__file__).resolve().parents[2]
SCRIPT = ROOT / "validation" / "scripts" / "benchmark_task09.py"
sys.path.insert(0, str(SCRIPT.parent))
import benchmark_task09 as bench  # noqa: E402

MODEL = "qwen3:0.6b"
ABSTAINS = '{"abstain":"Неясно, какая деталь неисправна"}'


class Server(ThreadingHTTPServer):
    """script: what happens to the n-th measured answer: text | "DROP" (cut the connection) | ("DOWN", s) (cut it and stay
    silent for s seconds). After the script every answer is an abstention."""
    daemon_threads = True

    def __init__(self, script=(), delay=0.0):
        self.script, self.delay, self.down_until, self.asked = list(script), delay, 0.0, 0
        self.loaded = []                                         # names of the models in the memory of the server
        super().__init__(("127.0.0.1", 0), Handler)
        self.url = f"http://127.0.0.1:{self.server_address[1]}"
        threading.Thread(target=self.serve_forever, kwargs={"poll_interval": 0.05}, daemon=True).start()


class Handler(BaseHTTPRequestHandler):
    def log_message(self, *a):
        pass

    def _send(self, obj):
        data = json.dumps(obj).encode()
        self.send_response(200)
        self.send_header("Content-Length", str(len(data)))
        self.end_headers()
        self.wfile.write(data)

    def _down(self):
        self.close_connection = time.monotonic() < self.server.down_until
        return self.close_connection

    def do_GET(self):
        if not self._down():
            m = {"name": MODEL, "digest": "a" * 64, "size": 1, "size_vram": 1, "details": {}}
            self._send({"/api/version": {"version": "test"}, "/api/ps": {"models": [dict(m, name=x) for x in self.server.loaded]}}.get(self.path, {"models": [m]}))

    def do_POST(self):
        s, body = self.server, json.loads(self.rfile.read(int(self.headers["Content-Length"])))
        if self._down():
            return
        text = "ok"
        if self.path == "/api/generate" and body.get("keep_alive") == 0:
            s.loaded = [x for x in s.loaded if x != body["model"]]
        if self.path == "/api/chat" and body["options"]["num_predict"] > 1 and re.match(r"E-[A-Z]+-\d\d ", body["messages"][-1]["content"]):
            s.asked += 1
            text = s.script.pop(0) if s.script else ABSTAINS
            time.sleep(s.delay)
        if text == "DROP" or isinstance(text, tuple):
            s.down_until = time.monotonic() + (text[1] if isinstance(text, tuple) else 0)
            self.close_connection = True
            return
        self._send({"model": MODEL, "message": {"role": "assistant", "content": text}, "done": True, "done_reason": "stop", "prompt_eval_count": 1,
                    "eval_count": 1, "prompt_eval_duration": 1, "eval_duration": 1, "load_duration": 0})


def command(out, *extra):
    return [sys.executable, "-u", str(SCRIPT), "finish", "--set", "design", "--ai-mode", "inprocess", "--models", MODEL, "--repeats", "1", "--name", "t", "--pause", "0",
            "--out", str(out), *extra]


def env(server, tmp_path):
    return {**os.environ, "PYTHONPATH": str(ROOT / "src"), "AW_OLLAMA_URL": server.url, "AW_VAR": str(tmp_path / "var")}


def run(server, tmp_path, *extra):
    out = tmp_path / "out"
    out.mkdir(exist_ok=True)
    r = subprocess.run(command(out, *extra), env=env(server, tmp_path), cwd=ROOT, capture_output=True, text=True, timeout=170)
    return out, r


def warm(out):
    return [r for r in bench.load_rows(out, "design") if r["phase"] == "warm"]


def events(out):
    return [x["event"] for x in bench.read_jsonl(out / "journal-design.jsonl")]


def completed(out):
    return sorted(r["case"] for r in warm(out) if bench.row_state(r) == bench.COMPLETED)


CASES = sorted(c["id"] for c in json.loads(bench.SCEN.read_text(encoding="utf-8"))["design"])


def test_a_killed_run_continues_without_loss_or_repetition(tmp_path):
    s = Server(delay=0.4)
    out = tmp_path / "out"
    out.mkdir()
    p = subprocess.Popen(command(out), env=env(s, tmp_path), cwd=ROOT, stdout=subprocess.DEVNULL, stderr=subprocess.DEVNULL, start_new_session=True)
    end = time.monotonic() + 60
    while time.monotonic() < end and len(warm(out)) < 3:
        time.sleep(0.05)
    os.killpg(p.pid, signal.SIGKILL)                        # no clean-up code of the runner is executed
    p.wait()
    first = {f.name: f.read_bytes() for f in out.glob("raw-*.jsonl")}
    n = len(completed(out))
    assert 3 <= n < len(CASES)
    _, r = run(s, tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert completed(out) == CASES                          # every request once: none lost, none measured twice
    assert all((out / name).read_bytes() == data for name, data in first.items())
    assert json.loads((out / "progress-design.json").read_text(encoding="utf-8"))["states"] == {"COMPLETED": len(CASES)}
    before = len(warm(out))
    _, r = run(s, tmp_path)                                 # a third start finds nothing to do
    assert r.returncode == 0 and len(warm(out)) == before


def test_a_connection_lost_during_a_request_is_interrupted_and_asked_again(tmp_path):
    s = Server([ABSTAINS, ABSTAINS, ("DOWN", 2)])            # the first answer belongs to the priming request
    out, r = run(s, tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    cut = [x for x in warm(out) if bench.row_state(x) == bench.INTERRUPTED]
    assert len(cut) == 1 and cut[0]["outcome"] == "T" and cut[0]["candidates"] == []
    again = [x for x in warm(out) if x["key"] == cut[0]["key"]]
    assert [(x["attempt"], x["state"]) for x in again] == [(1, "INTERRUPTED"), (2, "COMPLETED")]        # the first record stays
    assert completed(out) == CASES
    ev = events(out)
    assert {"REQUEST_INTERRUPTED", "SERVER_DOWN", "SERVER_BACK", "FINISH_COMPLETE"} <= set(ev)
    p = json.loads((out / "progress-design.json").read_text(encoding="utf-8"))
    assert p["connection"]["attempts_interrupted"] == 1 and p["connection"]["requests_that_needed_more_than_one_attempt"] == 1


def test_bad_answers_are_results_and_are_not_asked_again(tmp_path):
    s = Server([ABSTAINS, "Наверное, диск.", '{"parts":[{"why":"Придумано","id":"I-999999","by":["SSD-1T"],"sure":"HIGH"}]}'])
    out, r = run(s, tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    rows = warm(out)
    assert len(rows) == len(CASES) and [x["outcome"] for x in rows].count("I") == 2 and {x["attempt"] for x in rows} == {1}


def test_another_model_left_in_memory_is_unloaded_before_measuring(tmp_path):
    """E-93: `finish` measures one model per part, and an earlier part may have left another model in the memory of the server."""
    s = Server()
    s.loaded = ["qwen3:1.7b"]
    out, r = run(s, tmp_path)
    assert r.returncode == 0, r.stdout + r.stderr
    assert s.loaded == [] and completed(out) == CASES


def test_attempts_are_bounded_and_leave_a_partial_summary(tmp_path):
    s = Server([ABSTAINS, ABSTAINS, ABSTAINS] + ["DROP"] * 100)
    out, r = run(s, tmp_path, "--max-attempts", "2", "--wait-hours", "0.01")
    assert r.returncode == 1 and "Not complete" in r.stderr
    p = json.loads((out / "progress-design.json").read_text(encoding="utf-8"))
    assert p["states"]["COMPLETED"] == 2 and p["stopped"] and completed(out) == CASES[:2]
    assert max(x["attempt"] for x in warm(out)) <= 2
    assert "FINISH_STOPPED" in events(out)


def test_nothing_is_measured_while_the_server_is_away(tmp_path):
    s = Server()
    s.down_until = time.monotonic() + 600
    out, r = run(s, tmp_path, "--wait-hours", "0.002")
    assert r.returncode == 1 and not list(out.glob("raw-*")) and set(events(out)) == {"FINISH_STARTED", "SERVER_DOWN", "FINISH_STOPPED"}


# ------------------------------------------------------------------------------------------------ rules without a server
def row(**kw):
    return {"phase": "warm", "condition": "B", "mode": "orchestrated", "repeat": 1, "case": "D-01", "outcome": "V", "validation": "PASS V1-V9", **kw}


@pytest.mark.parametrize("r, state", [
    (row(), "COMPLETED"), (row(outcome="I", validation="FAIL V6"), "COMPLETED"), (row(outcome="A"), "COMPLETED"),
    (row(outcome="T", validation="TIMEOUT: harness killed at 15 s; fallback shown"), "COMPLETED"),
    (row(outcome="T", validation="NO ANSWER (MODEL_TIMEOUT); fallback shown"), "COMPLETED"),
    (row(outcome="T", validation="NO ANSWER (MODEL_UNAVAILABLE); fallback shown"), "INTERRUPTED"),
    (row(outcome="T", validation="UNAVAILABLE: timed out; fallback shown"), "INFRASTRUCTURE_FAILURE"),
    (row(outcome="T", validation="TIMEOUT: harness killed at 15 s; fallback shown", state="INTERRUPTED"), "INTERRUPTED")])
def test_state_of_a_recorded_request(r, state):
    assert bench.row_state(r) == state


def test_a_15_second_timeout_is_kept_and_never_scheduled_again(tmp_path):
    (tmp_path / "raw-design-a.jsonl").write_text(json.dumps(row(outcome="T", validation="TIMEOUT: harness killed at 15 s; fallback shown", case=CASES[0])) + "\n")
    a = Namespace(set="design", models=[MODEL], repeats=1, max_attempts=5, out=tmp_path)
    assert bench.missing(a) == [(MODEL, 1, [c for c in json_order() if c != CASES[0]])]


def json_order():
    return [c["id"] for c in json.loads(bench.SCEN.read_text(encoding="utf-8"))["design"]]


def test_two_completed_results_for_one_request_stop_the_runner(tmp_path):
    (tmp_path / "raw-design-a.jsonl").write_text((json.dumps(row(case=CASES[0])) + "\n") * 2)
    with pytest.raises(SystemExit, match="Duplicate"):
        bench.plan(Namespace(set="design", models=[MODEL], repeats=1, max_attempts=5, out=tmp_path))


def test_a_torn_last_line_is_not_a_result_but_a_damaged_file_stops(tmp_path):
    f = tmp_path / "raw-design-a.jsonl"
    f.write_text(json.dumps(row()) + "\n" + '{"phase": "wa')
    assert len(bench.read_jsonl(f)) == 1
    f.write_text('{"phase": "wa\n' + json.dumps(row()) + "\n")
    with pytest.raises(SystemExit, match="damaged"):
        bench.read_jsonl(f)


@pytest.mark.parametrize("field, value", [("checks_sha256", "x"), ("prompts_sha256", "x"), ("image_id", "x"), ("deadline_s", 30), ("set_sha256", "x"), ("source_sha256", "x")])
def test_runs_of_different_versions_are_not_merged(field, value):
    e = {**{k: "same" for k in bench.COMMON}, "ai_mode": "docker", "source_sha256": "same", "models": {MODEL: {"digest": "d"}}}
    bench.same_configuration([e, dict(e)])
    with pytest.raises(SystemExit, match=field):
        bench.same_configuration([e, {**e, field: value}])


def test_a_changed_model_is_not_merged():
    e = {**{k: "same" for k in bench.COMMON}, "ai_mode": "docker", "models": {MODEL: {"digest": "d"}}}
    with pytest.raises(SystemExit, match="different versions"):
        bench.same_configuration([e, {**e, "models": {MODEL: {"digest": "other"}}}])


def test_the_key_names_configuration_model_mode_case_and_repeat():
    e = {k: "v" for k in bench.COMMON}
    keys = {bench.request_key(bench.config_id(x), m, t, c, r) for x in (e, {**e, "deadline_s": 30}) for m in ("a", "b") for t in ("orchestrated", "native")
            for c in ("E-01", "E-02") for r in (1, 2)}
    assert len(keys) == 32 and bench.config_id(e) == bench.config_id(dict(e))
