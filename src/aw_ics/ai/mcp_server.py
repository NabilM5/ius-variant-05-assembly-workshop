"""FC-14 / TC-05: the read-only MCP diagnostic data server (docs/stage-02/08-mcp-integration.md, D-102 … D-104).

* Official MCP Python SDK, low-level `mcp.server.lowlevel.Server` (D-102): the tools are listed with the input and output
  schemas of schemas/mcp/diagnostic-data-server.manifest.json, and the server validates the RAW arguments itself.
* Exactly three read-only tools. No SQL, shell, file-system, network or write tool exists.
* No database connection. Data come only from the per-request snapshot file named by the verified token, read-only.
* No free text of the inspector (D-121): the snapshot does not hold it, and the output schema has no field for it, so a
  result that carried it would be refused as a broken contract.
* Order of checks on every call (doc 08 §4): token signature → expiry → budget (atomic, server-side, every attempt
  counts, including refused ones) → tool allow-list → argument schema → snapshot → scope → tool rules.
* Every call is written to an append-only call log (JSONL per request) that the core compares with the harness trace.
Runs in the container (Streamable HTTP on the internal network) or in-process for tests (NOT a sandbox)."""
import argparse
import hashlib
import json
import os
import sqlite3
import time
from datetime import datetime, timedelta
from pathlib import Path

import anyio
import jsonschema
import mcp_types as types
from mcp.server.lowlevel import Server

from . import capability

ALLOWED = ("get_test_result", "get_product_components", "get_component_failure_statistics")
DENIED_CODES = {"TOKEN_INVALID", "TOKEN_EXPIRED", "CALL_LIMIT_REACHED", "TOOL_NOT_ALLOWED", "INVALID_ARGUMENTS", "SCOPE_VIOLATION"}
UNVERIFIED = "UNVERIFIED"


def manifest_path():
    here = Path(__file__).with_name("manifest.json")              # inside the container image
    if here.exists():
        return here
    return Path(__file__).resolve().parents[3] / "schemas" / "mcp" / "diagnostic-data-server.manifest.json"


def load_tools():
    m = json.loads(manifest_path().read_text(encoding="utf-8"))
    tools = {t["name"]: t for t in m["servers"][0]["tools"]}
    assert tuple(sorted(tools)) == tuple(sorted(ALLOWED)), "manifest must list exactly the three read-only tools"
    return m["servers"][0], tools


def canon(obj):
    return json.dumps(obj, sort_keys=True, separators=(",", ":"), ensure_ascii=False)


def sha(obj):
    return hashlib.sha256(canon(obj).encode("utf-8")).hexdigest()


class Budget:
    """Server-side call budget per request_id. SQLite opened only by this server; BEGIN IMMEDIATE makes the
    read-check-increment atomic across concurrent calls (each call runs in its own worker thread)."""

    def __init__(self, path):
        self.path = str(path)
        c = self._con()
        c.execute("CREATE TABLE IF NOT EXISTS budget (request_id TEXT PRIMARY KEY, nonce TEXT NOT NULL, calls INTEGER NOT NULL, "
                  "closed INTEGER NOT NULL DEFAULT 0)")
        c.close()

    def _con(self):
        c = sqlite3.connect(self.path, timeout=10, isolation_level=None)
        c.execute("PRAGMA journal_mode=DELETE")
        return c

    def consume(self, request_id, nonce, max_calls, refuse=None):
        """Count this attempt. Return (seq, code): code None = within budget; otherwise the refusal code."""
        c = self._con()
        try:
            c.execute("BEGIN IMMEDIATE")
            row = c.execute("SELECT nonce, calls, closed FROM budget WHERE request_id = ?", (request_id,)).fetchone()
            if row is None:
                c.execute("INSERT INTO budget (request_id, nonce, calls) VALUES (?, ?, 0)", (request_id, nonce))
                row = (nonce, 0, 0)
            seq = row[1] + 1
            c.execute("UPDATE budget SET calls = ? WHERE request_id = ?", (seq, request_id))
            code = refuse
            if code is None:
                if row[0] != nonce:
                    code = "TOKEN_INVALID"          # a second token for the same request: replay or re-issue, refused
                elif row[2]:
                    code = "SNAPSHOT_UNAVAILABLE"   # the request is closed
                elif row[1] >= max_calls:
                    code = "CALL_LIMIT_REACHED"
            c.execute("COMMIT")
            return seq, code
        except Exception:
            c.execute("ROLLBACK")
            raise
        finally:
            c.close()

    def close(self, request_id):
        c = self._con()
        try:
            c.execute("UPDATE budget SET closed = 1 WHERE request_id = ?", (request_id,))
        finally:
            c.close()


class CallLog:
    """Append-only JSONL log, one file per request (the core reads it after the harness has stopped)."""

    def __init__(self, state_dir):
        self.dir = Path(state_dir)

    def path(self, request_id):
        return self.dir / f"calls-{request_id}.jsonl"

    def append(self, entry):
        with open(self.path(entry["request_id"]), "a", encoding="utf-8") as f:
            f.write(canon(entry) + "\n")
            f.flush()
            os.fsync(f.fileno())

    def read(self, request_id):
        p = self.path(request_id)
        if not p.exists():
            return []
        return [json.loads(line) for line in p.read_text(encoding="utf-8").splitlines() if line.strip()]


class Refusal(Exception):
    def __init__(self, code, message):
        super().__init__(message)
        self.code = code


def _dt(s):
    return datetime.fromisoformat(s)


class DiagnosticData:
    """The three tools over one snapshot. Pure functions of (scope, snapshot, arguments)."""

    def __init__(self, tools):
        self.tools = tools
        fc = jsonschema.FormatChecker()
        self.inp = {n: jsonschema.Draft202012Validator(t["inputSchema"], format_checker=fc) for n, t in tools.items()}
        self.out = {n: jsonschema.Draft202012Validator(t["outputSchema"], format_checker=fc) for n, t in tools.items()}

    def check_args(self, name, args):
        if not isinstance(args, dict):
            raise Refusal("INVALID_ARGUMENTS", "arguments must be an object")
        errs = sorted(self.inp[name].iter_errors(args), key=lambda e: list(e.path))
        if errs:
            e = errs[0]
            raise Refusal("INVALID_ARGUMENTS", f"{'/'.join(map(str, e.path)) or '(root)'}: {e.message}"[:200])

    def run(self, name, scope, snap, args):
        if name == "get_test_result":
            if args["product_id"] != scope["product_id"] or args["attempt_id"] != scope["attempt_id"]:
                raise Refusal("SCOPE_VIOLATION", "product or attempt outside the token scope")
            a = snap["attempt"]
            if a["attempt_id"] != args["attempt_id"]:
                raise Refusal("NOT_FOUND", "attempt not in the snapshot")
            if a["result"] != "FAILED":
                raise Refusal("NOT_A_FAILED_ATTEMPT", "the attempt is not a failed attempt")
            out = {k: a[k] for k in ("attempt_id", "attempt_no", "result", "test_step", "result_code", "result_code_description", "occurred_at")}
        elif name == "get_product_components":
            if args["product_id"] != scope["product_id"]:
                raise Refusal("SCOPE_VIOLATION", "product outside the token scope")
            if snap["product"]["status"] != "UNDER_DIAGNOSIS":
                raise Refusal("WRONG_STATUS", "the product is not under diagnosis")
            if not snap["components"]:
                raise Refusal("EMPTY_COMPOSITION", "no installed components")
            out = {"product_id": args["product_id"], "components": snap["components"]}
        else:
            if args["result_code"] != snap["attempt"]["result_code"]:
                raise Refusal("SCOPE_VIOLATION", "result code differs from the code of the scoped attempt")
            known, mine = set(snap["known_item_types"]), {c["item_type_code"] for c in snap["components"]}
            unknown = [t for t in args["item_type_codes"] if t not in known]
            if unknown:
                raise Refusal("UNKNOWN_ITEM_TYPE", f"unknown item type(s): {unknown[:5]}")
            if not set(args["item_type_codes"]) <= mine:
                raise Refusal("SCOPE_VIOLATION", "item types outside the composition of the scoped product")
            end = _dt(snap["created_at"])
            start = end - timedelta(days=args.get("window_days", 365))
            cnt = {t: 0 for t in args["item_type_codes"]}
            for f in snap["defect_facts"]:
                if f["item_type_code"] in cnt and f["result_code"] == args["result_code"] and start <= _dt(f["confirmed_at"]) < end:
                    cnt[f["item_type_code"]] += 1
            out = {"result_code": args["result_code"], "window_start": start.isoformat(), "window_end": end.isoformat(),
                   "basis": "CONFIRMED_FINAL_DEFECTS",
                   "rows": [{"item_type_code": t, "confirmed_defects": n} for t, n in sorted(cnt.items(), key=lambda x: (-x[1], x[0]))]}
        bad = list(self.out[name].iter_errors(out))
        if bad:   # never hand out data that break the published contract
            raise Refusal("NOT_FOUND", f"output contract violated: {bad[0].message[:100]}")
        return out


def build_server(key, snapshots_dir, state_dir, clock=time.time):
    info, tools = load_tools()
    data = DiagnosticData(tools)
    budget = Budget(Path(state_dir) / "budget.sqlite")
    log = CallLog(state_dir)
    snapshots_dir = Path(snapshots_dir)

    async def list_tools(ctx, params):
        return types.ListToolsResult(tools=[types.Tool(
            name=n, title=n, description=t["purpose"], input_schema=t["inputSchema"], output_schema=t["outputSchema"],
            annotations=types.ToolAnnotations(read_only_hint=True, destructive_hint=False, idempotent_hint=True, open_world_hint=False))
            for n, t in tools.items()])

    def _result(payload=None, code=None, message=None):
        if code:
            body = {"error": code, "message": message or code}
            return types.CallToolResult(content=[types.TextContent(type="text", text=canon(body))], is_error=True)
        return types.CallToolResult(content=[types.TextContent(type="text", text=canon(payload))], structured_content=payload, is_error=False)

    async def call_tool(ctx, params):
        t0 = clock()
        started = datetime.now().astimezone().isoformat(timespec="milliseconds")
        name, args = params.name, params.arguments if params.arguments is not None else {}
        token = (params.meta or {}).get(capability.META_KEY) if isinstance(params.meta, dict) else None
        code, scope = capability.verify(key, token, now=clock())
        entry = {"request_id": scope["request_id"] if scope else UNVERIFIED, "tool_name": str(name)[:80], "arguments": args,
                 "started_at": started}
        result = None
        try:
            if code == "TOKEN_INVALID":
                raise Refusal(code, "capability token missing, malformed or with a wrong signature")
            seq, refuse = await anyio.to_thread.run_sync(budget.consume, scope["request_id"], scope["nonce"], scope["max_calls"], code)
            entry["seq"] = seq
            if refuse:
                raise Refusal(refuse, {"TOKEN_EXPIRED": "the request deadline has passed", "CALL_LIMIT_REACHED": "tool-call budget exhausted",
                                       "TOKEN_INVALID": "another token was already used for this request",
                                       "SNAPSHOT_UNAVAILABLE": "the request is closed"}.get(refuse, refuse))
            if name not in ALLOWED:
                raise Refusal("TOOL_NOT_ALLOWED", "only the three read-only diagnostic tools exist")
            data.check_args(name, args)
            snap_file = snapshots_dir / f"{scope['request_id']}.json"
            if not snap_file.exists():
                await anyio.to_thread.run_sync(budget.close, scope["request_id"])
                raise Refusal("SNAPSHOT_UNAVAILABLE", "the request is closed or its snapshot was deleted")
            snap = json.loads(snap_file.read_text(encoding="utf-8"))
            if snap.get("request_id") != scope["request_id"] or snap["product"]["product_id"] != scope["product_id"]:
                raise Refusal("SNAPSHOT_UNAVAILABLE", "snapshot does not match the token")
            result = data.run(name, scope, snap, args)
            entry.update(status="OK", error_code=None, result_sha256=sha(result))
            return _result(result)
        except Refusal as r:
            entry.update(status="DENIED" if r.code in DENIED_CODES else "ERROR", error_code=r.code, result_sha256=None)
            return _result(code=r.code, message=str(r))
        finally:
            entry["duration_ms"] = int((clock() - t0) * 1000)
            entry.setdefault("seq", None)
            log.append(entry)

    server = Server(info["name"], version=info["version"], instructions="Read-only diagnostic data of one product. Three tools only.",
                    on_list_tools=list_tools, on_call_tool=call_tool)
    server.aw_budget, server.aw_log = budget, log
    return server


def main():
    ap = argparse.ArgumentParser(description="AW ICS read-only MCP diagnostic data server (FC-14)")
    ap.add_argument("--host", default="0.0.0.0")
    ap.add_argument("--port", type=int, default=8080)
    ap.add_argument("--snapshots", default="/snapshots")
    ap.add_argument("--state", default="/state")
    ap.add_argument("--key-file", default="/run/secrets/cap.key")
    a = ap.parse_args()
    key = Path(a.key_file).read_bytes()
    server = build_server(key, a.snapshots, a.state)
    app = server.streamable_http_app(json_response=True, stateless_http=True, host=a.host)
    import uvicorn
    userver = uvicorn.Server(uvicorn.Config(app, host=a.host, port=a.port, log_level="warning", access_log=False))

    async def serve():
        async def mark_ready():
            while not userver.started:
                await anyio.sleep(0.05)
            # Readiness marker for the core, which cannot reach the internal network (no published port).
            (Path(a.state) / "ready").write_text(datetime.now().astimezone().isoformat(), encoding="utf-8")
        async with anyio.create_task_group() as tg:
            tg.start_soon(mark_ready)
            await userver.serve()
    anyio.run(serve)


if __name__ == "__main__":
    main()
