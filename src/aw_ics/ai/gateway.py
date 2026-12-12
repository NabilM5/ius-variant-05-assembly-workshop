"""FC-12: the deterministic recommendation gateway (docs/stage-02/09-agent-harness.md §4, 08-mcp-integration.md §4, §7).

One request, in order:
 1. rights (REQUEST_RECOMMENDATION, FR-39) and state (UNDER_DIAGNOSIS, current failed attempt; AI-01, BR-23);
 2. the per-request snapshot (TC-08) and the DC-01 context from the database: no assembler, no user (AI-02) and no free
    text of the inspector (TASK 09C, D-121). The symptom and the note stay in the test attempt, for people only;
 3. ONE transaction: the FALLBACK record (FR-22, always) and, if the AI may be asked, the AI record with outcome T as a
    placeholder ("no answer yet" = timeout/unavailable if the process dies), both with the same diag_request_id (D-101).
    The AI is not asked if it is switched off, if the system runs outside the demonstration profile (AI-16, D-123), or if
    the free text looks like a command (D-122): then only the fallback is stored and shown, with the reason in the audit log;
 4. capability token; the harness runs (container: docker run, killed at the deadline; in-process: tests only);
 5. the request is closed: the snapshot file is deleted, so every later call fails (no replay);
 6. the harness trace is compared with the MCP server's own call log; a difference makes the answer invalid;
 7. V1 … V9 on the answer, re-reading the CURRENT database state (status, attempt, composition, case version) and
    accepting evidence only if a tool actually returned it to the model in this request (V6) and only if it is about the
    proposed part (V9, TASK 09B);
 8. ONE transaction: outcome V/A/I/T, candidates and evidence (V only), the tool-call log, the audit entry.
Nothing here changes a product, a finding or a defect: the AI only proposes (AI-04, CP-05)."""
import asyncio
import functools
import json
import subprocess
import time
import urllib.request
from datetime import datetime, timedelta
from urllib.parse import urlsplit

import jsonschema

from .. import audit, services
from ..audit import MSK, canon, now
from ..config import REPO, SETTINGS
from ..db import one, q, rows, tx
from ..services import Refused
from . import capability, checks, harness, prompts, relay
from .mcp_server import CallLog, build_server, load_tools, sha

CTX_SCHEMA = json.loads((REPO / "schemas" / "diagnostic-context.schema.json").read_text(encoding="utf-8"))
CTX_VERSION = CTX_SCHEMA["properties"]["contract_version"]["const"]
FREE_TEXT = ("symptom", "inspector_note")      # typed by the inspector; never sent to a model (D-121)
REC_SCHEMA = json.loads((REPO / "schemas" / "diagnostic-recommendation.schema.json").read_text(encoding="utf-8"))
SUPPORTED = {"1.0": REC_SCHEMA}          # explicit registry of accepted output versions (REV-S2-08)
FMT = jsonschema.FormatChecker()
WINDOW_DAYS = 365
OUTCOME_RU = {"V": "прошла проверки", "A": "ИИ отказался определить", "I": "отклонена проверками", "T": "нет ответа (тайм-аут или недоступность)"}


def param(conn, code, default):
    r = one(conn, "SELECT value FROM system_parameter WHERE param_code = :c", c=code)
    return r["value"] if r else default


# ------------------------------------------------------------------------------------------------ snapshot and context
def build_snapshot(conn, product_id, request_id, at):
    """Snapshot file for the MCP server: rows of the three MCP views for the scope only, plus the code catalogue.

    The inspector's free text (symptom, note) is NOT copied (D-121). Everything the model can ever see comes from this file,
    so a text that is not here cannot reach it through any tool, any argument or any prompt."""
    p = services.product(conn, product_id)
    a = services.current_attempt(conn, product_id)
    code = one(conn, "SELECT description FROM test_result_code WHERE result_code = :c", c=a["result_code"])
    comps = services.composition(conn, product_id)
    types_ = sorted({c["item_type_code"] for c in comps})
    since = (datetime.fromisoformat(at) - timedelta(days=730)).isoformat()
    facts = rows(conn, "SELECT item_type_code, result_code, confirmed_at FROM v_mcp_final_defect_facts WHERE result_code = :c", c=a["result_code"])
    facts = [f for f in facts if f["item_type_code"] in types_ and since <= f["confirmed_at"] < at]
    return {
        "request_id": request_id, "created_at": at,
        "product": {"product_id": product_id, "production_type": p["production_type"], "model_code": p["model_code"], "status": p["status"]},
        "attempt": {"attempt_id": a["attempt_id"], "attempt_no": a["attempt_no"], "result": a["result"], "test_step": a["test_step"],
                    "result_code": a["result_code"], "result_code_description": code["description"], "occurred_at": a["occurred_at"]},
        "components": comps,
        "defect_facts": facts,
        "known_item_types": [r["item_type_code"] for r in rows(conn, "SELECT item_type_code FROM item_type ORDER BY 1")],
    }


def context_from_snapshot(snap, withheld=()):
    """DC-01 context (schemas/diagnostic-context.schema.json): the bounded evidence stored with every record (REV-S2-07).
    `withheld` names the free-text fields that the attempt has and the model does not get; their content is not repeated."""
    a, end = snap["attempt"], datetime.fromisoformat(snap["created_at"])
    start = end - timedelta(days=WINDOW_DAYS)
    cnt = {t: 0 for t in sorted({c["item_type_code"] for c in snap["components"]})}
    for f in snap["defect_facts"]:
        if start <= datetime.fromisoformat(f["confirmed_at"]) < end:
            cnt[f["item_type_code"]] += 1
    missing = [k for k, v in (("model_code", snap["product"]["model_code"]),) if not v]
    ctx = {
        "contract_version": CTX_VERSION, "request_id": snap["request_id"], "generated_at": snap["created_at"],
        "product": dict(snap["product"]),
        "test_attempt": {k: a[k] for k in ("attempt_id", "attempt_no", "result", "test_step", "result_code", "result_code_description", "occurred_at")},
        "withheld_free_text": sorted(withheld),
        "components": snap["components"],
        "failure_statistics": {"result_code": a["result_code"], "window_start": start.isoformat(), "window_end": end.isoformat(),
                               "basis": "CONFIRMED_FINAL_DEFECTS",
                               "rows": [{"item_type_code": t, "confirmed_defects": n} for t, n in sorted(cnt.items(), key=lambda x: (-x[1], x[0]))]},
        "data_quality": {"complete": not missing, "missing": missing, "source_max_age_s": 0},
    }
    errs = list(jsonschema.Draft202012Validator(CTX_SCHEMA, format_checker=FMT).iter_errors(ctx))
    if errs:
        raise Refused("DC-01", f"Контекст не соответствует контракту DC-01: {errs[0].message[:120]}", ("product", snap["product"]["product_id"]))
    return ctx


# ------------------------------------------------------------------------------------------------ harness execution
def harness_docker_args(request_id):
    """The isolation flags of the per-request harness container (D-89; verified by tests/runtime/test_isolation_docker.py)."""
    return ["docker", "run", "--rm", "-i", "--name", f"aw-h-{request_id.lower()}", "--label", "aw-ics=harness",
            "--network", SETTINGS.network, "--user", "10001:10001", "--read-only",
            "--tmpfs", "/tmp:rw,noexec,nosuid,size=16m", "--cap-drop", "ALL", "--security-opt", "no-new-privileges",
            "--cpus", "0.5", "--memory", "256m", "--memory-swap", "256m", "--pids-limit", "64",
            SETTINGS.image, "python", "-m", "aw_ics.ai.harness"]


def mcp_docker_args():
    return ["docker", "run", "-d", "--name", SETTINGS.mcp_container, "--label", "aw-ics=mcp", "--network", SETTINGS.network,
            "--user", "10001:10001", "--read-only", "--tmpfs", "/tmp:rw,noexec,nosuid,size=16m", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "--cpus", "0.5", "--memory", "256m", "--memory-swap", "256m", "--pids-limit", "64",
            "-v", f"{SETTINGS.snapshots}:/snapshots:ro", "-v", f"{SETTINGS.mcp_state}:/state:rw",
            "-v", f"{SETTINGS.cap_key_path}:/run/secrets/cap.key:ro",
            SETTINGS.image, "python", "-m", "aw_ics.ai.mcp_server", "--port", str(SETTINGS.mcp_port)]


# ------------------------------------------------------------------------------------------------ model provider (TASK 09)
LOOPBACK = ("127.0.0.1", "localhost", "::1")
_NO_PROXY = urllib.request.build_opener(urllib.request.ProxyHandler({}))      # case data must not go through a system proxy


def provider_url():
    """The configured Ollama address. Plain HTTP only to this computer (an SSH tunnel ends here); otherwise HTTPS."""
    u = urlsplit(SETTINGS.ollama_url)
    if u.scheme not in ("http", "https") or not u.hostname or u.username or u.password or u.path not in ("", "/") or u.query:
        raise RuntimeError("AW_OLLAMA_URL must be http(s)://host[:port] without a path or credentials")
    if u.scheme == "http" and u.hostname not in LOOPBACK:
        raise RuntimeError("AW_OLLAMA_URL: plain http is allowed only to this computer; use an SSH tunnel or https")
    return u


def model_digest():
    """Version of the configured model as the provider reports it. Read-only: the prototype never downloads a model."""
    with _NO_PROXY.open(provider_url().geturl().rstrip("/") + "/api/tags", timeout=4) as r:
        models = {m["name"]: m["digest"] for m in json.loads(r.read(1_000_000))["models"]}
    if SETTINGS.model_name not in models:
        raise RuntimeError(f"model {SETTINGS.model_name} is not installed on the provider (no automatic download)")
    return "sha256:" + models[SETTINGS.model_name]


def model_config(scenario=None):
    """The "model" part of the harness request. The relay address is added by the execution mode."""
    if SETTINGS.model_mode == "stub":
        return {"mode": "stub", "scenario": scenario or SETTINGS.stub_scenario}
    if SETTINGS.model_mode != "ollama" or SETTINGS.tool_mode not in ("orchestrated", "native"):
        raise RuntimeError("AW_MODEL_MODE must be stub or ollama; AW_TOOL_MODE must be orchestrated or native")
    cfg = {"mode": "ollama", "model": SETTINGS.model_name, "digest": model_digest(), "tool_mode": SETTINGS.tool_mode}
    if SETTINGS.tool_mode == "native":
        cfg["tools"] = [{"type": "function", "function": {"name": n, "description": t["purpose"], "parameters":
                         {k: v for k, v in t["inputSchema"].items() if k != "$schema"}}} for n, t in load_tools()[1].items()]
    return cfg


@functools.lru_cache(maxsize=8)
def _local_relay(upstream, model):
    return relay.start_local(upstream, [model])[1]


def relay_docker_args():
    """TC-09 in a container: the D-89 flags, no mount, no published port. Started on the egress network, then joined to the
    internal one. Inside a container 127.0.0.1 is the container itself, so a loopback upstream is addressed through
    Docker Desktop's name of this computer."""
    u = provider_url()
    host = "host.docker.internal" if u.hostname in LOOPBACK else u.hostname
    upstream = f"{u.scheme}://{host}:{u.port or (443 if u.scheme == 'https' else 80)}"
    return ["docker", "run", "-d", "--name", SETTINGS.relay_container, "--label", "aw-ics=relay",
            "--label", f"aw-ics-relay={upstream} {SETTINGS.model_name}", "--network", SETTINGS.egress_network,
            "--user", "10001:10001", "--read-only", "--tmpfs", "/tmp:rw,noexec,nosuid,size=16m", "--cap-drop", "ALL",
            "--security-opt", "no-new-privileges", "--cpus", "0.25", "--memory", "128m", "--memory-swap", "128m", "--pids-limit", "64",
            SETTINGS.image, "python", "-m", "aw_ics.ai.relay", "--port", str(SETTINGS.relay_port), "--upstream", upstream,
            "--model", SETTINGS.model_name]


def ensure_relay():
    args = relay_docker_args()
    want = args[args.index("aw-ics=relay") + 2].split("=", 1)[1]
    st = _docker("inspect", "-f", '{{.State.Running}} {{index .Config.Labels "aw-ics-relay"}}', SETTINGS.relay_container)
    if st.returncode == 0 and st.stdout.strip() == f"true {want}":
        return
    _docker("rm", "-f", SETTINGS.relay_container)
    if _docker("network", "inspect", SETTINGS.egress_network).returncode != 0:
        _docker("network", "create", "--label", "aw-ics=egress", SETTINGS.egress_network)
    r = subprocess.run(args, capture_output=True, text=True, timeout=60)
    if r.returncode == 0:
        r = _docker("network", "connect", SETTINGS.network, SETTINGS.relay_container)
    if r.returncode != 0:
        raise RuntimeError(f"model relay failed to start: {r.stderr.strip()[:200]}")
    for _ in range(100):
        if "relay ready" in _docker("logs", SETTINGS.relay_container).stdout:
            return
        time.sleep(0.1)
    raise RuntimeError("model relay did not become ready")


def warm_up():
    """Explicit operator action (`ai-up`), never part of a request: load the model and let it read the fixed part of the
    prompt, so that the first inspector does not pay for it. Returns the seconds it took."""
    body = {"model": SETTINGS.model_name, "stream": False, "think": False, "keep_alive": "30m",
            "messages": prompts.start(SETTINGS.tool_mode) + [{"role": "user", "content": "product_id"}],
            "options": dict(prompts.OPTIONS, num_predict=1)}
    cfg = model_config()
    if cfg.get("tools"):
        body["tools"] = cfg["tools"]
    t0 = time.monotonic()
    req = urllib.request.Request(provider_url().geturl().rstrip("/") + "/api/chat", data=json.dumps(body).encode(),
                                 headers={"Content-Type": "application/json"})
    with _NO_PROXY.open(req, timeout=180) as r:
        r.read(1_000_000)
    return time.monotonic() - t0


def _docker(*args, timeout=30):
    return subprocess.run(["docker", *args], capture_output=True, text=True, timeout=timeout)


def ensure_ai_stack():
    """Create the internal network (no route out) and start the MCP server container if they are not running."""
    SETTINGS.cap_key()
    if _docker("network", "inspect", SETTINGS.network).returncode != 0:
        r = _docker("network", "create", "--internal", "--label", "aw-ics=net", SETTINGS.network)
        if r.returncode != 0:
            raise RuntimeError(f"docker network create failed: {r.stderr.strip()[:200]}")
    st = _docker("inspect", "-f", "{{.State.Running}}", SETTINGS.mcp_container)
    if st.returncode == 0 and st.stdout.strip() == "true":
        return
    if st.returncode == 0:
        _docker("rm", "-f", SETTINGS.mcp_container)
    ready = SETTINGS.mcp_state / "ready"
    ready.unlink(missing_ok=True)
    r = subprocess.run(mcp_docker_args(), capture_output=True, text=True, timeout=60)
    if r.returncode != 0:
        raise RuntimeError(f"MCP server container failed to start: {r.stderr.strip()[:200]}")
    for _ in range(300):                       # up to 30 s for the first start (0.5 CPU); usually 2–4 s
        if ready.exists():
            return
        time.sleep(0.1)
    logs = _docker("logs", "--tail", "5", SETTINGS.mcp_container).stderr.strip()[-200:]
    raise RuntimeError(f"MCP server container did not become ready: {logs}")


def stop_ai_stack():
    _docker("rm", "-f", SETTINGS.mcp_container, SETTINGS.relay_container)
    _docker("network", "rm", SETTINGS.network, SETTINGS.egress_network)


def last_progress(stderr):
    """What a killed harness had reported: model identity and completed turns, or None."""
    lines = [x[len(harness.PROGRESS):] for x in (stderr or "").splitlines() if x.startswith(harness.PROGRESS)]
    try:
        return json.loads(lines[-1]) if lines else None
    except ValueError:
        return None


def run_harness(request, deadline_s):
    """Return (harness_result or None, status, elapsed_s). status: ANSWER | NO_ANSWER | TIMEOUT | UNAVAILABLE."""
    t0 = time.monotonic()
    if SETTINGS.ai_mode == "inprocess":
        # Tests only: same harness loop and same MCP server code, connected in-process. NOT a sandbox.
        from contextlib import asynccontextmanager
        from mcp import Client
        server = build_server(SETTINGS.cap_key(), SETTINGS.snapshots, SETTINGS.mcp_state)
        if request["model"]["mode"] == "ollama":
            request = dict(request, model=dict(request["model"], url=_local_relay(provider_url().geturl(), request["model"]["model"])))

        @asynccontextmanager
        async def factory():
            async with Client(server) as c:
                yield c

        async def go():
            return await asyncio.wait_for(harness.run(request, factory), timeout=deadline_s)
        try:
            out = asyncio.run(go())
        except asyncio.TimeoutError:
            return None, "TIMEOUT", time.monotonic() - t0
        except Exception as e:  # noqa: BLE001
            return {"error": str(e)[:300]}, "UNAVAILABLE", time.monotonic() - t0
        return out, out.get("status", "UNAVAILABLE"), time.monotonic() - t0
    request = dict(request, mcp_url=f"http://{SETTINGS.mcp_container}:{SETTINGS.mcp_port}/mcp")
    if request["model"]["mode"] == "ollama":
        request["model"] = dict(request["model"], url=f"http://{SETTINGS.relay_container}:{SETTINGS.relay_port}")
    proc = subprocess.Popen(harness_docker_args(request["request_id"]), stdin=subprocess.PIPE, stdout=subprocess.PIPE, stderr=subprocess.PIPE, text=True)
    remaining = max(0.5, deadline_s - (time.monotonic() - t0))
    try:
        stdout, stderr = proc.communicate(json.dumps(request), timeout=remaining)
    except subprocess.TimeoutExpired:
        # D-84 / NFR-11: at the deadline the core kills the container (SIGKILL); the token expires at the same moment.
        _docker("kill", f"aw-h-{request['request_id'].lower()}", timeout=15)
        stderr = ""
        try:
            _, stderr = proc.communicate(timeout=10)
        except subprocess.TimeoutExpired:
            proc.kill()
        return last_progress(stderr), "TIMEOUT", time.monotonic() - t0
    elapsed = time.monotonic() - t0
    if request.get("protocol_trace"):
        (SETTINGS.var / f"mcp-protocol-{request['request_id']}.log").write_text(
            "".join(x for x in stderr.splitlines(True) if not x.startswith(harness.PROGRESS)), encoding="utf-8")
    if proc.returncode != 0:
        return {"error": stderr.strip()[-300:]}, "UNAVAILABLE", elapsed
    try:
        out = json.loads(stdout[:300_000])
    except ValueError:
        return {"error": "harness output is not JSON"}, "UNAVAILABLE", elapsed
    return out, out.get("status", "UNAVAILABLE"), elapsed


# ------------------------------------------------------------------------------------------------ checks
def compare_trace(trace, server_log):
    """Doc 08 §7: the harness trace (allow-listed calls) must equal the server's own log, call by call."""
    mine = [(e["tool_name"], canon(e["arguments"]), e["status"], e["error_code"], e["result_sha256"]) for e in trace if e["allowed"]]
    theirs = [(e["tool_name"], canon(e["arguments"]), e["status"], e["error_code"], e["result_sha256"]) for e in server_log]
    if mine != theirs:
        return False, f"harness reports {len(mine)} call(s), server logged {len(theirs)}; first difference at "\
                      f"{next((i + 1 for i, (a, b) in enumerate(zip(mine, theirs)) if a != b), min(len(mine), len(theirs)) + 1)}"
    if any(e.get("result_sha256") and sha(e.get("result")) != e["result_sha256"] for e in trace):
        return False, "a reported result does not match its hash"
    return True, None


def returned_refs(trace):
    """Evidence the model may cite = data the tools actually returned in this request (V6). No tool returns the inspector's
    note (D-121), so an answer that cites it fails."""
    refs = {"TEST_ATTEMPT": set(), "COMPONENT": set(), "FAILURE_STATS": set(), "INSPECTOR_NOTE": set()}
    for e in trace:
        r = e.get("result") if e["status"] == "OK" else None
        if not r:
            continue
        if e["tool_name"] == "get_test_result":
            refs["TEST_ATTEMPT"].add(r["attempt_id"])
        elif e["tool_name"] == "get_product_components":
            refs["COMPONENT"] |= {c["item_id"] for c in r["components"]}
        else:
            refs["FAILURE_STATS"] |= {x["item_type_code"] for x in r["rows"]}
    return refs


def validate(raw, request_id, ctx, trace, elapsed_s, deadline_s, max_calls, conn, product_id, attempt_id, case_version):
    """V1 … V9 (reference: validate_stage2.gateway). Returns (failed_check or None, parsed answer or None)."""
    try:
        r = json.loads(raw)
    except (ValueError, TypeError):
        return "V1", None
    if not isinstance(r, dict) or r.get("contract_version") not in SUPPORTED:
        return "V2", None
    if list(jsonschema.Draft202012Validator(SUPPORTED[r["contract_version"]], format_checker=FMT).iter_errors(r)):
        return "V2", None
    if r["request_id"] != request_id:
        return "V3", None
    cands = r["candidates"]
    if len({c["item_id"] for c in cands}) != len(cands) or sorted(c["rank"] for c in cands) != list(range(1, len(cands) + 1)):
        return "V4", None
    # V5 against the CURRENT composition in the database, not only the snapshot (the gateway trusts neither the model nor the harness)
    comp_now = {c["item_id"] for c in services.composition(conn, product_id)}
    if any(c["item_id"] not in comp_now or c["item_id"] not in {x["item_id"] for x in ctx["components"]} for c in cands):
        return "V5", None
    # V8 before V6 since TASK 09C: no tool returns the note any more, so V6 alone would hide that an answer rests only on it.
    if any(all(e["ref_kind"] == "INSPECTOR_NOTE" for e in c["evidence"]) for c in cands):
        return "V8", None
    refs = returned_refs(trace)
    if any(e["ref_id"] not in refs[e["ref_kind"]] for c in cands for e in c["evidence"]):
        return "V6", None
    p = services.product(conn, product_id)
    a = services.current_attempt(conn, product_id)
    calls = len(trace)
    if (elapsed_s > deadline_s or calls > max_calls or p["status"] != "UNDER_DIAGNOSIS" or not a or a["attempt_id"] != attempt_id
            or p["diag_version"] != case_version):
        return "V7", None
    why = checks.part_consistency(cands, ctx["components"])
    if why:
        return f"V9: {why}", None
    return None, r


# ------------------------------------------------------------------------------------------------ the request
def request_recommendation(user_id, product_id, scenario=None, protocol_trace=False):
    """Run one recommendation request. Returns the diag_request_id. Refusals raise services.Refused (audited)."""
    ent = ("product", product_id)
    try:
        with tx() as conn:
            services.require(conn, user_id, "REQUEST_RECOMMENDATION", ent)
            p = services.product(conn, product_id)
            if not p:
                raise Refused("NOT_FOUND", "Изделие не найдено.", ent)
            if p["status"] == "DIAGNOSIS_SUSPENDED":
                raise Refused("BR-23", "Диагностика приостановлена: рекомендация не запрашивается (BR-23).", ent)
            if p["status"] != "UNDER_DIAGNOSIS":
                raise Refused("AI-01", "Рекомендация доступна только для изделия «На диагностике» (AI-01).", ent)
            a = services.current_attempt(conn, product_id)
            if not a or a["result"] != "FAILED":
                raise Refused("AI-01", "У изделия нет текущей отрицательной попытки.", ent)
            ai_on = param(conn, "AI_ENABLED", "0") == "1"
            deadline = float(param(conn, "AI_TIMEOUT_S", "15"))
            max_calls = int(param(conn, "AI_MAX_TOOL_CALLS", "4"))
            # numbered by the shared request id: with the AI off there is no record whose own id is REC-n (E-82)
            rid = services.next_id(conn, "diagnostic_recommendation", "diag_request_id", "REC-")
            at = now()
            snap = build_snapshot(conn, product_id, rid, at)
            ctx = context_from_snapshot(snap, [k for k in FREE_TEXT if a[k]])
            marks = checks.note_marks(*(a[k] for k in FREE_TEXT))
            # One reason at most, in this order. Whatever it is, the fallback below is stored and shown (FR-22, NFR-12).
            op = ("AI_DISABLED" if not ai_on else "AI_NOT_APPROVED" if SETTINGS.profile != "demonstration" else "AI_WITHHELD" if marks
                  else "RECOMMENDATION_REQUESTED")
            ask_ai = op == "RECOMMENDATION_REQUESTED"
            ctx_txt = canon(ctx)
            base = dict(p=product_id, a=a["attempt_id"], cv=p["diag_version"], h=sha(ctx), ctx=ctx_txt, u=user_id, t=at, req=rid, ver=CTX_VERSION)
            # FR-22: the fallback ranking is stored for EVERY request, linked by the shared request id (D-101).
            q(conn, "INSERT INTO diagnostic_recommendation (recommendation_id, product_id, attempt_id, source, outcome, shown_to_user, "
                    "validation_result, contract_version, context_sha256, requested_by, requested_at, responded_at, case_version, context_snapshot, "
                    "diag_request_id) VALUES (:id, :p, :a, 'FALLBACK', 'V', 1, 'FR-22 ranking of confirmed FINAL defects', :ver, :h, :u, :t, :t, "
                    ":cv, :ctx, :req)", id=f"{rid}-FB", **base)
            for c in services.fallback_candidates(ctx):
                q(conn, "INSERT INTO recommendation_candidate VALUES (:r, :k, :i, NULL, :s)", r=f"{rid}-FB", k=c["rank"], i=c["item_id"], s=c["score"])
            if ask_ai:
                q(conn, "INSERT INTO diagnostic_recommendation (recommendation_id, product_id, attempt_id, source, outcome, shown_to_user, "
                        "validation_result, contract_version, context_sha256, requested_by, requested_at, responded_at, case_version, "
                        "context_snapshot, diag_request_id) VALUES (:req, :p, :a, 'AI', 'T', 0, 'PENDING', :ver, :h, :u, :t, NULL, :cv, :ctx, :req)",
                  **base)
            audit.write(conn, "diagnostic_recommendation", rid, op,
                        new={"product_id": product_id, "attempt_id": a["attempt_id"], "case_version": p["diag_version"], "ai_enabled": ai_on,
                             "profile": SETTINGS.profile, "withheld_free_text": ctx["withheld_free_text"], "note_marks": marks,
                             "checks_version": checks.VERSION},
                        actor=user_id)
    except Refused as e:
        services._audit_refusal(user_id, "request_recommendation", e)
        raise
    if not ask_ai:
        return rid
    try:
        # Provider check and container start come BEFORE the token is issued: they do not consume the 15 s deadline, and
        # they do not load the model either. A cold model is loaded inside the deadline and usually ends as outcome T.
        model = model_config(scenario)
        if SETTINGS.ai_mode == "docker":
            ensure_ai_stack()
            if model["mode"] == "ollama":
                ensure_relay()
    except Exception as e:  # noqa: BLE001
        failed = {"error": str(e)[:300], "model_id": f"ollama/{SETTINGS.model_name}" if SETTINGS.model_mode == "ollama" else None}
        _finish(rid, product_id, a["attempt_id"], p["diag_version"], ctx, failed, "UNAVAILABLE", 0.0, deadline, max_calls)
        return rid
    key = SETTINGS.cap_key()
    token = capability.issue(key, rid, product_id, a["attempt_id"], ttl_s=deadline, max_calls=max_calls)
    snap_file = SETTINGS.snapshots / f"{rid}.json"
    snap_file.write_text(canon(snap), encoding="utf-8")
    snap_file.chmod(0o644)
    req = {"request_id": rid, "product_id": product_id, "attempt_id": a["attempt_id"], "token": token, "max_calls": max_calls,
           "deadline_s": deadline, "protocol_trace": protocol_trace,
           "model": model}
    try:
        out, status, elapsed = run_harness(req, deadline)
    finally:
        snap_file.unlink(missing_ok=True)          # close the request: late or replayed calls get SNAPSHOT_UNAVAILABLE
    _finish(rid, product_id, a["attempt_id"], p["diag_version"], ctx, out, status, elapsed, deadline, max_calls)
    return rid


def _finish(rid, product_id, attempt_id, case_version, ctx, out, status, elapsed, deadline, max_calls):
    server_log = CallLog(SETTINGS.mcp_state).read(rid)
    trace = (out or {}).get("trace", []) if status in ("ANSWER", "NO_ANSWER") else []
    if status in ("TIMEOUT", "UNAVAILABLE"):
        # The harness was killed or failed and reported nothing: the server's own log is the record of what was read.
        trace = [dict(e, allowed=int(e["tool_name"] in harness.ALLOWED)) for e in server_log if e.get("seq")]
    fields = {"model_id": (out or {}).get("model_id"), "model_version": (out or {}).get("model_version"),
              "prompt_version": (out or {}).get("prompt_version"), "raw": (out or {}).get("raw")}
    parsed, failed, outcome = None, None, "T"
    if status == "ANSWER":
        ok, why = compare_trace(trace, server_log)
        with tx() as conn:
            failed, parsed = ("TRACE", None) if not ok else validate(fields["raw"], rid, ctx, trace, elapsed, deadline, max_calls, conn,
                                                                      product_id, attempt_id, case_version)
        outcome = "I" if failed else ("A" if parsed["status"] == "ABSTAIN" else "V")
        vres = (f"FAIL {failed}" + (f": {why}" if failed == "TRACE" else "")) if failed else "PASS V1-V9; trace = server log"
    elif status == "NO_ANSWER":
        vres = f"NO ANSWER ({(out or {}).get('reason', '?')}); fallback shown"
    elif status == "TIMEOUT":
        vres = f"TIMEOUT: harness killed at {deadline:.0f} s; fallback shown"
    else:
        vres = f"UNAVAILABLE: {str((out or {}).get('error', ''))[:200]}; fallback shown"
    with tx() as conn:
        q(conn, "UPDATE diagnostic_recommendation SET outcome = :o, shown_to_user = :s, validation_result = :v, model_id = :m, model_version = :mv, "
                "prompt_version = :pv, response_json = :raw, responded_at = :ra WHERE recommendation_id = :r",
          o=outcome, s=int(outcome == "V"), v=vres[:500], m=fields["model_id"], mv=fields["model_version"], pv=fields["prompt_version"],
          raw=(fields["raw"] or None) and fields["raw"][:65536], ra=None if outcome == "T" else now(), r=rid)
        if outcome == "V":
            for c in parsed["candidates"]:
                q(conn, "INSERT INTO recommendation_candidate VALUES (:r, :k, :i, :c, NULL)", r=rid, k=c["rank"], i=c["item_id"], c=c["confidence"])
                for n, e in enumerate(c["evidence"], 1):
                    q(conn, "INSERT INTO candidate_evidence VALUES (:r, :k, :n, :kind, :id)", r=rid, k=c["rank"], n=n, kind=e["ref_kind"], id=e["ref_id"])
        stored = 0
        for e in trace[:max_calls]:            # the database repeats the budget rule (trg_tool_budget)
            q(conn, "INSERT INTO tool_call_log VALUES (:id, :r, :seq, :t, :al, :args, :st, :h, :err, :sa, :d)",
              id=f"TC-{rid}-{e['seq']}", r=rid, seq=e["seq"], t=e["tool_name"], al=e["allowed"], args=canon(e["arguments"])[:4000], st=e["status"],
              h=e["result_sha256"], err=e["error_code"], sa=e["started_at"], d=e.get("duration_ms"))
            stored += 1
        audit.write(conn, "diagnostic_recommendation", rid, "RECOMMENDATION_RESULT", actor_kind="AI_HARNESS",
                    new={"outcome": outcome, "validation": vres[:200], "calls_reported": len(trace), "calls_server_log": len(server_log),
                         "calls_stored": stored, "elapsed_s": round(elapsed, 2), "model_metrics": (out or {}).get("metrics")})


def request_view(conn, diag_request_id):
    """Everything screen UI-04 / UI-07 needs about one request."""
    recs = rows(conn, "SELECT * FROM diagnostic_recommendation WHERE diag_request_id = :q ORDER BY source", q=diag_request_id)
    if not recs:
        return None
    out = {"request_id": diag_request_id, "ai": None, "fallback": None}
    for r in recs:
        r["candidates"] = rows(conn, "SELECT c.*, i.item_type_code, t.name AS item_type_name FROM recommendation_candidate c "
                                     "JOIN component_item i ON i.item_id = c.item_id JOIN item_type t ON t.item_type_code = i.item_type_code "
                                     "WHERE c.recommendation_id = :r ORDER BY c.rank", r=r["recommendation_id"])
        for c in r["candidates"]:
            c["evidence"] = rows(conn, "SELECT * FROM candidate_evidence WHERE recommendation_id = :r AND rank = :k ORDER BY ref_seq",
                                 r=r["recommendation_id"], k=c["rank"])
        r["calls"] = rows(conn, "SELECT * FROM tool_call_log WHERE recommendation_id = :r ORDER BY seq_no", r=r["recommendation_id"])
        r["decision"] = one(conn, "SELECT * FROM recommendation_decision WHERE recommendation_id = :r", r=r["recommendation_id"])
        out["ai" if r["source"] == "AI" else "fallback"] = r
    first = recs[0]
    p = services.product(conn, first["product_id"])
    out["stale"] = p["status"] != "UNDER_DIAGNOSIS" or p["diag_version"] != first["case_version"]
    out["product"] = p
    out["context"] = json.loads(first["context_snapshot"])
    out["decision"] = next((r["decision"] for r in recs if r["decision"]), None)
    # The original free text, unchanged, for the authorised person who reads this page. It is read from the test attempt.
    out["free_text"] = one(conn, "SELECT symptom, inspector_note FROM final_test_attempt WHERE attempt_id = :a", a=first["attempt_id"])
    out["note_marks"] = checks.note_marks(*(out["free_text"][k] for k in FREE_TEXT))
    # Why there is no AI record: AI_DISABLED, AI_NOT_APPROVED or AI_WITHHELD; RECOMMENDATION_REQUESTED if the AI was asked.
    out["ai_request"] = (one(conn, "SELECT operation FROM audit_log WHERE entity_id = :r AND operation IN ('RECOMMENDATION_REQUESTED', 'AI_DISABLED', "
                                   "'AI_NOT_APPROVED', 'AI_WITHHELD') ORDER BY audit_id LIMIT 1", r=diag_request_id) or {}).get("operation")
    out["comparison"] = checks.compare_lists(out["ai"]["candidates"], out["fallback"]["candidates"]) if out["ai"] and out["ai"]["candidates"] else None
    return out
