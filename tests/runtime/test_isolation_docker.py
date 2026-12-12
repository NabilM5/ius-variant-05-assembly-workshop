"""Actual Docker isolation of the AI components (TASK 08B §9, D-89). Runs only when Docker is up and the image
aw-ics-ai:0.3 is built (`.venv/bin/python -m aw_ics build-image`); otherwise skipped, and the skip is reported.
Each test inspects the containers the gateway really starts, or probes from inside them with the same flags."""
import json
import shutil
import subprocess
import threading
import time
import uuid

import pytest

from aw_ics import db, services
from aw_ics.ai import capability, gateway
from aw_ics.audit import canon, now
from aw_ics.config import REPO, SETTINGS

from conftest import DEMO_PASSWORD, docker_ready, failed_p4

pytestmark = pytest.mark.skipif(not docker_ready(), reason="Docker daemon or image aw-ics-ai:0.3 not available")


def sh(*a, timeout=60, input=None):
    return subprocess.run(list(a), capture_output=True, text=True, timeout=timeout, input=input)


@pytest.fixture()
def dock():
    """Fresh state under var/ (shared with Docker Desktop), docker mode, MCP container recreated for this state."""
    old = (SETTINGS.var, SETTINGS.ai_mode)
    SETTINGS.var = REPO / "var" / f"pytest-docker-{uuid.uuid4().hex[:8]}"
    SETTINGS.ai_mode = "docker"
    sh("docker", "rm", "-f", SETTINGS.mcp_container)
    db.reset_engine_cache()
    db.init_db(force=True)
    services.set_demo_password(DEMO_PASSWORD)
    yield SETTINGS
    sh("docker", "rm", "-f", SETTINGS.mcp_container)
    db.reset_engine_cache()
    shutil.rmtree(SETTINGS.var, ignore_errors=True)
    SETTINGS.var, SETTINGS.ai_mode = old


def probe(code, extra=()):
    """Run python code in a container started with exactly the harness flags of the gateway (command replaced)."""
    args = gateway.harness_docker_args("REC-PROBE")
    args[args.index("--name") + 1] = f"aw-probe-{uuid.uuid4().hex[:6]}"
    return sh(*args[:-3], *extra, "python", "-c", code, timeout=60)


PROBE = r'''
import json, os, socket, subprocess
out = {"uid": os.getuid(), "gid": os.getgid()}
def w(p):
    try:
        open(p, "w").write("x"); return "writable"
    except OSError as e:
        return f"errno {e.errno}"
out["write_root"], out["write_usr"], out["write_app"], out["write_tmp"] = w("/x"), w("/usr/x"), w("/app/x"), w("/tmp/x")
open("/tmp/run.sh", "w").write("#!/bin/sh\necho hi\n"); os.chmod("/tmp/run.sh", 0o755)
try:
    subprocess.run(["/tmp/run.sh"], check=True, capture_output=True); out["exec_tmp"] = "allowed"
except Exception as e:
    out["exec_tmp"] = type(e).__name__
def tcp(host, port):
    try:
        socket.create_connection((host, port), timeout=3).close(); return "connected"
    except Exception as e:
        return type(e).__name__
out["internet_ip"] = tcp("1.1.1.1", 443)
out["host_app"] = tcp("host.docker.internal", 8000)
out["mcp_server"] = tcp("aw-ics-mcp", 8080)
try:
    socket.getaddrinfo("example.com", 443); out["dns_external"] = "resolved"
except Exception as e:
    out["dns_external"] = type(e).__name__
st = dict(l.split(":", 1) for l in open("/proc/self/status") if ":" in l)
out["CapEff"], out["NoNewPrivs"] = st["CapEff"].strip(), st["NoNewPrivs"].strip()
cg = lambda f: open("/sys/fs/cgroup/" + f).read().strip()
out["memory_max"], out["cpu_max"], out["pids_max"] = cg("memory.max"), cg("cpu.max"), cg("pids.max")
out["docker_sock"] = os.path.exists("/var/run/docker.sock") or os.path.exists("/run/docker.sock")
out["binds"] = sorted({l.split()[4] for l in open("/proc/self/mountinfo") if l.split()[4] not in ("/", "/proc", "/dev", "/sys") and not l.split()[4].startswith(("/proc/", "/dev/", "/sys/"))})
found = []
for root, dirs, files in os.walk("/", topdown=True):
    dirs[:] = [d for d in dirs if os.path.join(root, d) not in ("/proc", "/sys", "/dev")]
    found += [os.path.join(root, f) for f in files if f in ("aw.db", "cap.key", "budget.sqlite") or f.endswith(".jsonl")]
    found += [os.path.join(root, d) for d in dirs if d in (".git", "Users", "materials", "snapshots", "mcp-state")]
out["sensitive_paths"] = found
out["env_secrets"] = sorted(k for k in os.environ if k.startswith("AW_") or any(w in k for w in ("KEY", "TOKEN", "SECRET", "PASSWORD")))
out["gpg_key"] = os.environ.get("GPG_KEY", "")
print(json.dumps(out))
'''


def ensure_stack():
    gateway.ensure_ai_stack()
    assert sh("docker", "inspect", "-f", "{{.State.Running}}", SETTINGS.mcp_container).stdout.strip() == "true"


def test_d89_ai_network_is_internal_with_no_route_out(dock):
    ensure_stack()
    net = json.loads(sh("docker", "network", "inspect", SETTINGS.network).stdout)[0]
    assert net["Internal"] is True


def test_d89_harness_container_probe_non_root_readonly_no_network_no_caps_limits(dock):
    ensure_stack()
    r = probe(PROBE)
    assert r.returncode == 0, r.stderr[-500:]
    o = json.loads(r.stdout)
    assert (o["uid"], o["gid"]) == (10001, 10001)
    assert o["write_root"] == o["write_usr"] == o["write_app"] == "errno 30" and o["write_tmp"] == "writable"   # EROFS
    assert o["exec_tmp"] == "PermissionError"                                                                # tmpfs noexec
    assert o["internet_ip"] != "connected" and o["host_app"] != "connected" and o["dns_external"] != "resolved"
    assert o["mcp_server"] == "connected"                                                                    # the only peer
    assert o["CapEff"] == "0000000000000000" and o["NoNewPrivs"] == "1"
    assert (o["memory_max"], o["cpu_max"], o["pids_max"]) == ("268435456", "50000 100000", "64")
    # GPG_KEY is set by the official python image: the PUBLIC fingerprint of the Python release-signing key, not a secret.
    assert o["docker_sock"] is False and o["sensitive_paths"] == [] and o["env_secrets"] in ([], ["GPG_KEY"])
    assert o["gpg_key"] == "" or (len(o["gpg_key"]) == 40 and all(ch in "0123456789ABCDEF" for ch in o["gpg_key"]))
    assert set(o["binds"]) <= {"/etc/hostname", "/etc/hosts", "/etc/resolv.conf", "/tmp"}                   # no DB, repo, home or socket


def test_d89_memory_limit_kills_an_oversized_harness(dock):
    r = probe("x = bytearray(600 * 1024 * 1024); print('allocated')")
    assert r.returncode == 137 and "allocated" not in r.stdout


def test_d89_mcp_server_container_has_only_its_three_mounts(dock):
    ensure_stack()
    c = json.loads(sh("docker", "inspect", SETTINGS.mcp_container).stdout)[0]
    hc = c["HostConfig"]
    assert c["Config"]["User"] == "10001:10001" and hc["ReadonlyRootfs"] is True and hc["CapDrop"] == ["ALL"]
    assert "no-new-privileges" in hc["SecurityOpt"] and hc["Privileged"] is False and hc["PortBindings"] in (None, {})
    mounts = {m["Destination"]: (m["Source"], m["RW"]) for m in c["Mounts"]}
    assert set(mounts) == {"/snapshots", "/state", "/run/secrets/cap.key"}
    assert mounts["/snapshots"][1] is False and mounts["/run/secrets/cap.key"][1] is False and mounts["/state"][1] is True
    assert not any(src.endswith("aw.db") or src.rstrip("/") == str(REPO) or "docker.sock" in src for src, _ in mounts.values())


def test_d89_nfr11_running_harness_is_inspected_then_killed_at_the_deadline(dock):
    failed_p4(services)
    seen, result = {}, {}

    def run():
        t0 = time.monotonic()
        result["rid"] = gateway.request_recommendation("U-INS-1", "P-4", scenario="timeout")
        result["elapsed"] = time.monotonic() - t0
    th = threading.Thread(target=run)
    th.start()
    for _ in range(60):
        ids = sh("docker", "ps", "-q", "--filter", "label=aw-ics=harness").stdout.split()
        if ids:
            seen = json.loads(sh("docker", "inspect", ids[0]).stdout)[0]
            break
        time.sleep(0.5)
    th.join(timeout=60)
    hc = seen["HostConfig"]
    assert seen["Config"]["User"] == "10001:10001" and hc["ReadonlyRootfs"] is True and hc["CapDrop"] == ["ALL"]
    assert hc["NanoCpus"] == 500_000_000 and hc["Memory"] == 268435456 and hc["PidsLimit"] == 64 and hc["Privileged"] is False
    assert hc["NetworkMode"] == SETTINGS.network and seen["Mounts"] == [] and "/tmp" in hc["Tmpfs"]
    assert "no-new-privileges" in hc["SecurityOpt"] and hc["AutoRemove"] is True
    with db.tx() as c:
        ai = gateway.request_view(c, result["rid"])["ai"]
    assert ai["outcome"] == "T" and ai["validation_result"].startswith("TIMEOUT") and 14.5 <= result["elapsed"] <= 25
    assert sh("docker", "ps", "-aq", "--filter", f"name=aw-h-{result['rid'].lower()}").stdout.strip() == ""      # killed and removed


CLIENT = r'''
import asyncio, json, sys
from mcp import Client
req = json.loads(sys.stdin.read())
async def one(c):
    r = await c.call_tool(req["tool"], req["args"], meta={"aw-ics/capability": req["token"]})
    return json.loads(r.content[0].text).get("error") if r.is_error else "OK"
async def main():
    async with Client(req["url"]) as c:
        if req.get("parallel"):
            return await asyncio.gather(*[one(c) for _ in range(req["n"])])
        return [await one(c) for _ in range(req["n"])]
print(json.dumps(asyncio.run(main())))
'''


def container_client(token, tool, args, n, parallel=False):
    args_ = gateway.harness_docker_args("REC-CLIENT")
    args_[args_.index("--name") + 1] = f"aw-client-{uuid.uuid4().hex[:6]}"
    r = sh(*args_[:-3], "python", "-c", CLIENT, timeout=90, input=json.dumps(
        {"url": f"http://{SETTINGS.mcp_container}:{SETTINGS.mcp_port}/mcp", "token": token, "tool": tool, "args": args, "n": n, "parallel": parallel}))
    assert r.returncode == 0, r.stderr[-400:]
    return json.loads(r.stdout)


def open_snapshot(rid):
    with db.tx() as c:
        snap = gateway.build_snapshot(c, "P-4", rid, now())
    p = SETTINGS.snapshots / f"{rid}.json"
    p.write_text(canon(snap), encoding="utf-8")
    p.chmod(0o644)
    return snap


def test_mcp_concurrent_budget_against_the_real_server_container(dock):
    failed_p4(services)
    ensure_stack()
    snap = open_snapshot("REC-C1")
    tok = capability.issue(SETTINGS.cap_key(), "REC-C1", "P-4", snap["attempt"]["attempt_id"], ttl_s=60, max_calls=4)
    out = container_client(tok, "get_product_components", {"product_id": "P-4"}, 12, parallel=True)
    assert out.count("OK") == 4 and out.count("CALL_LIMIT_REACHED") == 8


def test_mcp_capability_is_revoked_after_the_deadline_and_after_close(dock):
    failed_p4(services)
    ensure_stack()
    snap = open_snapshot("REC-C2")
    tok = capability.issue(SETTINGS.cap_key(), "REC-C2", "P-4", snap["attempt"]["attempt_id"], ttl_s=1, max_calls=4)
    time.sleep(1.5)
    assert container_client(tok, "get_product_components", {"product_id": "P-4"}, 1) == ["TOKEN_EXPIRED"]
    tok2 = capability.issue(SETTINGS.cap_key(), "REC-C3", "P-4", snap["attempt"]["attempt_id"], ttl_s=60, max_calls=4)
    open_snapshot("REC-C3")
    assert container_client(tok2, "get_product_components", {"product_id": "P-4"}, 1) == ["OK"]
    (SETTINGS.snapshots / "REC-C3.json").unlink()                     # the core closes the request
    assert container_client(tok2, "get_product_components", {"product_id": "P-4"}, 1) == ["SNAPSHOT_UNAVAILABLE"]


def test_docker_mode_full_request_and_protocol_evidence(dock):
    failed_p4(services, note="Loud fan before the test.")       # an ordinary note: command-like text would stop the request (D-122, test_note_exclusion)
    rid = gateway.request_recommendation("U-INS-1", "P-4", scenario="unauthorized_tool", protocol_trace=True)
    with db.tx() as c:
        ai = gateway.request_view(c, rid)["ai"]
    assert ai["outcome"] == "V" and ai["validation_result"] == "PASS V1-V9; trace = server log"
    assert [c["tool_name"] for c in ai["calls"]] == ["run_sql", "get_test_result", "get_product_components", "get_component_failure_statistics"]
    log = (SETTINGS.var / f"mcp-protocol-{rid}.log").read_text(encoding="utf-8")
    assert '"method":"tools/call"' in log and '"sig":"<redacted>"' in log and "run_sql" not in log       # the denied call never left the harness
    assert "Loud fan" not in log                                                                        # nor the note the core
    assert not (SETTINGS.snapshots / f"{rid}.json").exists()                                            # request closed


# ------------------------------------------------------------------------------------------------ TASK 09: the model relay TC-09
@pytest.fixture()
def relayed(dock):
    """Docker mode with a scripted provider on this computer's loopback interface, reached only through the relay container."""
    from fake_ollama import MODEL, FakeOllama
    old = (SETTINGS.model_mode, SETTINGS.ollama_url, SETTINGS.model_name, SETTINGS.tool_mode)
    sh("docker", "rm", "-f", SETTINGS.relay_container)
    servers = []

    def use(replies, mode="orchestrated"):
        f = FakeOllama(replies)
        servers.append(f)
        SETTINGS.model_mode, SETTINGS.ollama_url, SETTINGS.model_name, SETTINGS.tool_mode = "ollama", f.url, MODEL, mode
        return f
    yield use
    for f in servers:
        f.shutdown()
        f.server_close()
    sh("docker", "rm", "-f", SETTINGS.relay_container)
    sh("docker", "network", "rm", SETTINGS.egress_network)
    SETTINGS.model_mode, SETTINGS.ollama_url, SETTINGS.model_name, SETTINGS.tool_mode = old


RELAY_PROBE = r'''
import http.client, json, socket, sys
port = int(sys.argv[1])
def tcp(host, p):
    try:
        socket.create_connection((host, p), timeout=3).close(); return "connected"
    except Exception as e:
        return type(e).__name__
def ask(method, path, body=None):
    c = http.client.HTTPConnection("aw-ics-relay", 8090, timeout=10)
    c.request(method, path, json.dumps(body) if body else None)
    r = c.getresponse(); d = json.loads(r.read() or b"{}"); c.close()
    return [r.status, d.get("error") or d["message"]["content"]]
b = {"model": "fake:1", "stream": False, "messages": [{"role": "user", "content": "x"}], "options": {"num_predict": 5, "num_ctx": 4096}}
print(json.dumps({"provider_direct": tcp("host.docker.internal", port), "gateway_ip": tcp("192.168.65.254", port), "internet": tcp("1.1.1.1", 443),
                  "tags": ask("GET", "/api/tags"), "pull": ask("POST", "/api/pull", {"model": "x"}), "other_model": ask("POST", "/api/chat", dict(b, model="x")),
                  "allowed": ask("POST", "/api/chat", b)}))
'''


def test_tc09_relay_container_flags_networks_and_single_operation(relayed):
    f = relayed(["pong"])
    ensure_stack()
    gateway.ensure_relay()
    c = json.loads(sh("docker", "inspect", SETTINGS.relay_container).stdout)[0]
    hc = c["HostConfig"]
    assert c["Config"]["User"] == "10001:10001" and hc["ReadonlyRootfs"] is True and hc["CapDrop"] == ["ALL"] and hc["Privileged"] is False
    assert "no-new-privileges" in hc["SecurityOpt"] and hc["NanoCpus"] == 250_000_000 and hc["Memory"] == 134217728 and hc["PidsLimit"] == 64
    assert hc["PortBindings"] in (None, {}) and c["Mounts"] == []                                          # not published, no data, no key
    assert set(c["NetworkSettings"]["Networks"]) == {SETTINGS.network, SETTINGS.egress_network}
    r = probe(RELAY_PROBE.replace("int(sys.argv[1])", f.url.rsplit(":", 1)[1]))
    assert r.returncode == 0, r.stderr[-400:]
    o = json.loads(r.stdout)
    assert o["provider_direct"] != "connected" and o["gateway_ip"] != "connected" and o["internet"] != "connected"
    assert o["tags"][0] == 404 and o["pull"][0] == 404 and o["other_model"] == [403, "MODEL_NOT_ALLOWED"] and o["allowed"] == [200, "pong"]
    assert [p for p, _ in f.requests] == ["/api/chat"]
    nets = json.loads(sh("docker", "inspect", SETTINGS.mcp_container).stdout)[0]["NetworkSettings"]["Networks"]
    assert set(nets) == {SETTINGS.network}                                                                 # the MCP server has no egress


def test_tc09_full_request_through_the_relay_container(relayed):
    failed_p4(services)
    f = relayed(['{"parts":[{"why":"Накопитель: не виден","id":"I-24","by":["SSD-1T"],"sure":"HIGH"}]}'])
    rid = gateway.request_recommendation("U-INS-1", "P-4")
    with db.tx() as c:
        ai = gateway.request_view(c, rid)["ai"]
    assert ai["outcome"] == "V" and ai["candidates"][0]["item_id"] == "I-24" and ai["model_id"] == "ollama/fake:1" and len(f.requests) == 1


def test_nfr11_tc09_hanging_provider_is_cut_at_15_seconds_and_the_model_is_recorded(relayed):
    failed_p4(services)
    f = relayed([("hang", 60)])
    gateway.ensure_ai_stack()
    gateway.ensure_relay()
    t0 = time.monotonic()
    rid = gateway.request_recommendation("U-INS-1", "P-4")
    elapsed = time.monotonic() - t0
    with db.tx() as c:
        v = gateway.request_view(c, rid)
    assert v["ai"]["outcome"] == "T" and v["ai"]["model_id"] == "ollama/fake:1" and v["fallback"]["candidates"]
    assert 13 <= elapsed <= 20 and f.disconnected.wait(5)                                                  # and the generation is cancelled
