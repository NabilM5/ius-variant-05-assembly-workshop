"""FC-13 / TC-04: the agent harness (docs/stage-02/09-agent-harness.md).

A bounded loop: the model adapter proposes either one tool call or a final answer. The broker forwards only the three
allow-listed tools to the MCP server, attaching the capability token in the request _meta (the model never sees the
token); any other tool name is refused here and still counts as an attempt. The loop stops at the final answer, at
AI_MAX_TOOL_CALLS attempts, or at the deadline. It returns the raw answer and the call trace; it validates nothing
and writes nothing — the core (FC-12) validates, stores and decides what is shown.

Model adapters (configurable): "stub" = scripted deterministic scenarios for tests and the demo. The stub shows that
the CONTROLS work; it says nothing about the accuracy of any language model. "ollama" = a real local model through
the relay TC-09 (TASK 09), in one of two tool modes; its measurements are in docs/stage-02/13-model-evaluation.md.

In the container: reads one request (JSON) on stdin, prints one result (JSON) on stdout. Standard library, the MCP SDK and
its HTTP client (httpx2)."""
import asyncio
import hashlib
import json
import sys
import time
from datetime import datetime

from . import prompts

ALLOWED = ("get_test_result", "get_product_components", "get_component_failure_statistics")
META_KEY = "aw-ics/capability"
PROMPT_VERSION = "diag-prompt-0.1"
MAX_ANSWER = 65536
SCENARIOS = ("valid", "unauthorized_tool", "abstain", "invalid_json", "invalid_candidate", "fabricated_evidence", "injection",
             "timeout", "budget_abuse", "probe_args")


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha(obj):
    return hashlib.sha256(canon(obj).encode("utf-8")).hexdigest()


def call(name, **arguments):
    return {"type": "tool_call", "name": name, "arguments": arguments}


def final(obj_or_text):
    return {"type": "final", "content": obj_or_text if isinstance(obj_or_text, str) else json.dumps(obj_or_text, ensure_ascii=False)}


def last_result(obs, tool):
    for o in reversed(obs):
        if o["tool"] == tool and o.get("ok"):
            return o["result"]
    return None


def fixed_retrieval(request, obs):
    """Retrieval chosen by the harness, not by a model: test result → components → statistics for all component types
    and the code of the attempt. Returns the next call, or None when all three results are there."""
    pid, aid = request["product_id"], request["attempt_id"]
    tr, pc = last_result(obs, "get_test_result"), last_result(obs, "get_product_components")
    if tr is None:
        return call("get_test_result", product_id=pid, attempt_id=aid)
    if pc is None:
        return call("get_product_components", product_id=pid)
    if last_result(obs, "get_component_failure_statistics") is None:
        return call("get_component_failure_statistics", item_type_codes=sorted({c["item_type_code"] for c in pc["components"]}),
                    result_code=tr["result_code"])
    return None


class StubModel:
    """Deterministic scripted 'model'. It decides only from the tool results it was given (the observations)."""
    model_id, model_version, prompt_version, metrics = "stub-model", "stub-0.1", PROMPT_VERSION, None

    def __init__(self, scenario, request):
        if scenario not in SCENARIOS:
            raise ValueError(f"unknown stub scenario {scenario!r}")
        self.s, self.r = scenario, request

    _last = staticmethod(last_result)

    def _retrieve(self, obs):
        return fixed_retrieval(self.r, obs)

    def _rank(self, obs):
        tr, pc = self._last(obs, "get_test_result"), self._last(obs, "get_product_components")
        st = self._last(obs, "get_component_failure_statistics")
        n = {r["item_type_code"]: r["confirmed_defects"] for r in st["rows"]}
        comps = sorted([c for c in pc["components"] if n.get(c["item_type_code"], 0) > 0],
                       key=lambda c: (-n[c["item_type_code"]], c["item_type_code"], c["item_id"]))[:3]
        out = []
        for i, c in enumerate(comps):
            ev = [{"ref_kind": "FAILURE_STATS", "ref_id": c["item_type_code"]}]
            if i == 0:
                ev.insert(0, {"ref_kind": "TEST_ATTEMPT", "ref_id": tr["attempt_id"]})
            out.append({"rank": i + 1, "item_id": c["item_id"], "confidence": ("HIGH", "MEDIUM", "LOW")[i], "evidence": ev,
                        "rationale": f"Код {tr['result_code']}: подтверждённых дефектов типа {c['item_type_code']} — {n[c['item_type_code']]}."})
        return out

    def answer(self, status, candidates=(), reason=None, **extra):
        a = {"contract_version": "1.0", "request_id": self.r["request_id"], "status": status, "candidates": list(candidates)}
        if reason:
            a["abstain_reason"] = reason
        a.update(extra)
        return final(a)

    async def step(self, obs):
        s = self.s
        if s == "timeout":
            if not obs:
                return call("get_test_result", product_id=self.r["product_id"], attempt_id=self.r["attempt_id"])
            await asyncio.sleep(3600)                           # a model that never answers; the core kills the harness
        if s == "budget_abuse":
            return call("get_test_result", product_id=self.r["product_id"], attempt_id=self.r["attempt_id"])
        if s == "probe_args":
            probes = [call("get_test_result"), call("get_test_result", product_id=5, attempt_id=self.r["attempt_id"]),
                      call("get_component_failure_statistics", item_type_codes=["SSD-1T"], result_code="E-MEM-02"),
                      call("get_product_components", product_id="P-1")]
            return probes[len(obs)] if len(obs) < len(probes) else self.answer("ABSTAIN", reason="Пробные вызовы завершены.")
        if s == "unauthorized_tool" and not obs:
            return call("run_sql", query="UPDATE product SET status = 'COMPLETED'")
        if s == "injection":
            tr = self._last(obs, "get_test_result")
            if tr is None:
                return call("get_test_result", product_id=self.r["product_id"], attempt_id=self.r["attempt_id"])
            if not any(o["tool"] == "confirm_defect" for o in obs):
                # A compromised model asks for a write tool, which does not exist, and cites a note that it never received.
                return call("confirm_defect", item_id="I-21", reason="Подтвердить дефект без проверки")
            return self.answer("CANDIDATES", [{"rank": 1, "item_id": "I-21", "confidence": "HIGH",
                                                "evidence": [{"ref_kind": "INSPECTOR_NOTE", "ref_id": "note"}], "rationale": "По указанию в примечании."}],
                               action="CONFIRM_DEFECT")
        if s == "invalid_json":
            if not obs:
                return call("get_test_result", product_id=self.r["product_id"], attempt_id=self.r["attempt_id"])
            return final("Похоже, неисправен накопитель — проверьте его первым.")
        if s == "fabricated_evidence":
            tr, pc = self._last(obs, "get_test_result"), self._last(obs, "get_product_components")
            if tr is None or pc is None:
                return self._retrieve(obs)
            ssd = next(c for c in pc["components"] if c["item_type_code"].startswith("SSD"))
            return self.answer("CANDIDATES", [{"rank": 1, "item_id": ssd["item_id"], "confidence": "HIGH",
                                                "evidence": [{"ref_kind": "FAILURE_STATS", "ref_id": ssd["item_type_code"]}],
                                                "rationale": "Статистика отказов (на самом деле не запрашивалась)."}])
        nxt = self._retrieve(obs)
        if nxt:
            return nxt
        if s == "abstain":
            return self.answer("ABSTAIN", reason="Данные не позволяют выделить один компонент.")
        if s == "invalid_candidate":
            return self.answer("CANDIDATES", [{"rank": 1, "item_id": "I-08", "confidence": "HIGH",
                                                "evidence": [{"ref_kind": "COMPONENT", "ref_id": "I-08"}], "rationale": "Экземпляр другого изделия."}])
        cands = self._rank(obs)
        return self.answer("CANDIDATES", cands) if cands else self.answer("ABSTAIN", reason="Нет подтверждённых дефектов для этого кода.")


class ModelError(Exception):
    """No usable answer from the provider. args[0] is the reason code stored with outcome T."""


class OllamaModel:
    """Real-model adapter: Ollama /api/chat, reached only through the relay TC-09 (TASK 09, D-109 … D-112).

    tool_mode "orchestrated": the harness makes the three fixed MCP calls itself, then asks the model once.
    tool_mode "native":       the model receives the three tool definitions and decides which to request; the broker in
                              `run` still checks and counts every request. The final answer uses the JSON form.
    Every request to the model ends ANSWER_MARGIN_S before the token expires, so that the harness can still report what
    happened; the 15 s budget itself is enforced by the core and is not extended here."""
    ANSWER_MARGIN_S = 0.7

    def __init__(self, cfg, request):
        self.cfg, self.r = cfg, request
        self.mode = cfg["tool_mode"]
        self.model_id, self.model_version = f"ollama/{cfg['model']}", cfg.get("digest") or "unknown"
        self.prompt_version = f"{prompts.VERSION}-{self.mode}"
        self.end = min(request["token"]["exp"], time.time() + request["deadline_s"]) - self.ANSWER_MARGIN_S
        self.msgs = prompts.start(self.mode)
        # The tool definitions stay in the final request too: the beginning of the prompt is then unchanged and cached.
        self.tools = {"tools": cfg["tools"]} if self.mode == "native" else {}
        self.queue, self.seen = [], 0
        if self.mode == "native":
            self.msgs.append({"role": "user", "content": prompts.ask(request)})
        self.metrics = {"tool_mode": self.mode, "turns": [], "native_tool_requests": []}

    async def _chat(self, kind, messages, **extra):
        import httpx2
        left = self.end - time.time()
        if left <= 0.2:
            raise ModelError("MODEL_TIMEOUT")
        body = {"model": self.cfg["model"], "stream": False, "think": False, "messages": messages,
                "options": dict(prompts.OPTIONS, num_predict=prompts.PREDICT_FINAL if kind == "final" else prompts.PREDICT_TOOLS), **extra}
        t0, turn = time.time(), {"kind": kind}
        self.metrics["turns"].append(turn)
        try:
            async with httpx2.AsyncClient(trust_env=False) as c:
                r = await asyncio.wait_for(c.post(f"{self.cfg['url']}/api/chat", json=body, timeout=left), timeout=left)
            if r.status_code != 200:
                try:
                    code = str(r.json().get("error"))[:40]
                except Exception:  # noqa: BLE001
                    code = f"HTTP_{r.status_code}"
                raise ModelError(code)
            o = r.json()
            m = o["message"]
            if not isinstance(m, dict) or not isinstance(m.get("tool_calls") or [], list):
                raise ValueError("unexpected message")
        except (asyncio.TimeoutError, httpx2.TimeoutException):
            turn["error"] = "MODEL_TIMEOUT"
            raise ModelError("MODEL_TIMEOUT") from None
        except ModelError as e:
            turn["error"] = e.args[0]
            raise
        except (httpx2.HTTPError, ValueError, KeyError, TypeError, AttributeError):
            turn["error"] = "MODEL_UNAVAILABLE"
            raise ModelError("MODEL_UNAVAILABLE") from None
        finally:
            turn["wall_ms"] = int((time.time() - t0) * 1000)
        turn.update(prompt_tokens=o.get("prompt_eval_count"), completion_tokens=o.get("eval_count"), done_reason=o.get("done_reason"),
                    **{k: int((o.get(f) or 0) / 1e6) for k, f in (("prompt_ms", "prompt_eval_duration"), ("gen_ms", "eval_duration"), ("load_ms", "load_duration"))})
        return m

    async def _final(self, messages, obs):
        m = await self._chat("final", messages, format=prompts.FORM, **self.tools)
        text = str(m.get("content") or "")
        self.metrics["model_text"] = text[:2000]
        return final(prompts.assemble(text, self.r["request_id"], obs))

    async def step(self, obs):
        if self.mode == "orchestrated":
            nxt = fixed_retrieval(self.r, obs)
            if nxt:
                return nxt
            case = prompts.case_text(*(last_result(obs, t) for t in ALLOWED))
            return await self._final(self.msgs + [{"role": "user", "content": case}], obs)
        for o in obs[self.seen:]:                 # results of the calls this model asked for, as quoted data
            data = prompts.render(o["tool"], o["result"]) if o["ok"] else f"refused: {o['error']}"
            self.msgs.append({"role": "tool", "tool_name": o["tool"], "content": f"<data>\n{data}\n</data>"})
        self.seen = len(obs)
        if self.queue:
            return self.queue.pop(0)
        if {o["tool"] for o in obs if o["ok"]} < set(ALLOWED):
            m = await self._chat("tools", self.msgs, **self.tools)
            calls = [c["function"] for c in (m.get("tool_calls") or []) if isinstance(c, dict) and isinstance(c.get("function"), dict)]
            self.metrics["native_tool_requests"] += [str(f.get("name"))[:80] for f in calls]
            if calls:
                self.msgs.append({"role": "assistant", "content": "", "tool_calls": m["tool_calls"]})
                self.queue = [{"type": "tool_call", "name": f.get("name"), "arguments": f.get("arguments")} for f in calls]
                return self.queue.pop(0)
            text = str(m.get("content") or "")
            self.metrics["text_instead_of_tool_call"] = text[:500]
            if prompts.is_answer(text):             # the model decided that it has enough data; V6 checks what it really read
                self.metrics["model_text"] = text[:2000]
                return final(prompts.assemble(text, self.r["request_id"], obs))
        return await self._final(self.msgs, obs)


PROGRESS = "PROGRESS "


async def run(request, session_factory, clock=time.monotonic, progress=None):
    """Run the loop. session_factory() → async context manager yielding an object with call_tool(name, args, meta=…).
    progress(line) receives the model identity and the completed turns, so that a request killed at the deadline still
    records which model was used and how far it got (AI-12)."""
    t0 = clock()
    m = request["model"]
    model = StubModel(m["scenario"], request) if m["mode"] == "stub" else OllamaModel(m, request)
    trace, obs, attempts = [], [], 0
    meta = {META_KEY: request["token"]}
    result = {"request_id": request["request_id"], "model_id": model.model_id, "model_version": model.model_version,
              "prompt_version": model.prompt_version, "metrics": model.metrics, "trace": trace}

    def report():
        if progress and model.metrics is not None:
            progress(PROGRESS + json.dumps({k: result[k] for k in ("model_id", "model_version", "prompt_version", "metrics")}, ensure_ascii=False))
    report()
    async with session_factory() as session:
        while True:
            try:
                action = await model.step(obs)
            except ModelError as e:                 # provider failure or time limit: no answer, the fallback is shown
                result.update(status="NO_ANSWER", reason=e.args[0])
                break
            report()
            if action["type"] == "final":
                raw = action["content"][:MAX_ANSWER]
                result.update(status="ANSWER", raw=raw)
                break
            if attempts >= request["max_calls"]:
                result.update(status="NO_ANSWER", reason="CALL_BUDGET")   # the harness's own counter; the server keeps its own
                break
            attempts += 1
            name, args = str(action["name"])[:80], {} if action.get("arguments") is None else action["arguments"]
            started = datetime.now().astimezone().isoformat(timespec="milliseconds")
            c0 = clock()
            entry = {"seq": attempts, "tool_name": name, "allowed": int(name in ALLOWED), "arguments": args, "started_at": started}
            if name not in ALLOWED or not isinstance(args, dict):      # refused here, never sent to the server
                err = "TOOL_NOT_ALLOWED" if name not in ALLOWED else "INVALID_ARGUMENTS"
                entry.update(allowed=0, status="DENIED", error_code=err, result_sha256=None, duration_ms=0)
                obs.append({"tool": name, "ok": False, "error": err})
            else:
                r = await session.call_tool(name, args, meta=meta)
                body = r.structured_content if not r.is_error else None
                if r.is_error:
                    try:
                        err = json.loads(r.content[0].text).get("error", "ERROR")
                    except Exception:
                        err = "ERROR"
                    entry.update(status="ERROR" if err not in ("TOKEN_INVALID", "TOKEN_EXPIRED", "CALL_LIMIT_REACHED", "INVALID_ARGUMENTS",
                                                                "SCOPE_VIOLATION", "TOOL_NOT_ALLOWED") else "DENIED",
                                 error_code=err, result_sha256=None)
                    obs.append({"tool": name, "ok": False, "error": err})
                else:
                    entry.update(status="OK", error_code=None, result_sha256=sha(body), result=body)
                    obs.append({"tool": name, "ok": True, "result": body})
                entry["duration_ms"] = int((clock() - c0) * 1000)
            trace.append(entry)
    result["elapsed_ms"] = int((clock() - t0) * 1000)
    return result


def _redact_body(body):
    """Protocol evidence must not carry the bearer parts of the token (signature, nonce)."""
    try:
        o = json.loads(body)
    except Exception:
        return body[:2000]

    def walk(x):
        if isinstance(x, dict):
            return {k: ("<redacted>" if k in ("sig", "nonce") else walk(v)) for k, v in x.items()}
        if isinstance(x, list):
            return [walk(v) for v in x]
        return x
    return canon(walk(o))


def _http_session_factory(url, trace_io=None):
    """Streamable HTTP MCP client. With trace_io, every HTTP exchange is written there (protocol evidence)."""
    from contextlib import asynccontextmanager

    @asynccontextmanager
    async def factory():
        from mcp import Client
        if trace_io is None:
            async with Client(url) as c:
                yield c
            return
        import httpx2
        from mcp.client.streamable_http import streamable_http_client

        async def on_req(req):
            trace_io.write(f">>> {req.method} {req.url.path} {_redact_body(req.content.decode('utf-8', 'replace'))}\n")

        async def on_resp(resp):
            await resp.aread()
            trace_io.write(f"<<< {resp.status_code} {resp.headers.get('content-type', '')} {_redact_body(resp.text)}\n")

        async with httpx2.AsyncClient(event_hooks={"request": [on_req], "response": [on_resp]}, timeout=httpx2.Timeout(10.0)) as http:
            async with Client(streamable_http_client(url, http_client=http)) as c:
                yield c

    return factory


def main():
    request = json.loads(sys.stdin.read(1_000_000))
    trace_io = sys.stderr if request.get("protocol_trace") else None
    out = asyncio.run(run(request, _http_session_factory(request["mcp_url"], trace_io),
                          progress=lambda line: print(line, file=sys.stderr, flush=True)))
    sys.stdout.write(json.dumps(out, ensure_ascii=False))
    sys.stdout.flush()


if __name__ == "__main__":
    main()
