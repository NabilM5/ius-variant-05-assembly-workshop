"""Real-model path (TASK 09): the relay TC-09, the Ollama adapter and the gateway, against a scripted provider
(fake_ollama.py). These tests show that the CONTROLS hold whatever the provider does; they do not measure a model."""
import http.client
import io
import json
import time
from urllib.parse import urlsplit

import pytest

from aw_ics import db, services
from aw_ics.ai import gateway, harness, prompts, relay
from aw_ics.config import SETTINGS

from conftest import failed_p4
from fake_ollama import MODEL, FakeOllama

GOOD = {"model": MODEL, "stream": False, "messages": [{"role": "user", "content": "x"}], "options": {"num_predict": 10, "num_ctx": 4096}}
OK_TEXT = '{"parts":[{"why":"Накопитель: не виден","id":"I-24","by":["SSD-1T","A-4-1"],"sure":"HIGH"}]}'      # I-24 = the drive of P-4
BUSINESS = ("product", "diagnostic_finding", "confirmed_defect", "recommendation_decision", "component_item", "product_composition",
            "final_test_attempt", "work_order")


def tool(name, args, n=1):
    return {"role": "assistant", "content": "", "tool_calls": [{"id": f"c{n}", "function": {"name": name, "arguments": args}}]}


def send(url, body, path="/api/chat", method="POST", timeout=10):
    c = http.client.HTTPConnection(urlsplit(url).netloc, timeout=timeout)
    try:
        c.request(method, path, body if isinstance(body, (bytes, type(None))) else json.dumps(body))
        r = c.getresponse()
        return r.status, json.loads(r.read() or b"{}")
    finally:
        c.close()


def set_param(code, value):
    with db.tx() as c:
        db.q(c, "UPDATE system_parameter SET value = :v WHERE param_code = :c", v=value, c=code)


def view(rid):
    with db.tx() as c:
        return gateway.request_view(c, rid)


def audit_of(rid):
    with db.tx() as c:
        return json.loads(db.one(c, "SELECT new_value_json AS j FROM audit_log WHERE entity_id = :r AND operation = 'RECOMMENDATION_RESULT'", r=rid)["j"])


def business():
    with db.tx() as c:
        return {t: db.rows(c, f"SELECT * FROM {t}") for t in BUSINESS}


@pytest.fixture()
def ollama(fresh):
    """ask(replies, mode) → (view, fake): one recommendation request for P-4 answered by the scripted provider."""
    old = (SETTINGS.model_mode, SETTINGS.ollama_url, SETTINGS.model_name, SETTINGS.tool_mode)
    servers = []
    failed_p4(services, note="Накопитель не виден и в другом компьютере")

    def ask(replies, mode="orchestrated"):
        f = FakeOllama(replies)
        servers.append(f)
        SETTINGS.model_mode, SETTINGS.ollama_url, SETTINGS.model_name, SETTINGS.tool_mode = "ollama", f.url, MODEL, mode
        return view(gateway.request_recommendation("U-INS-1", "P-4")), f
    yield ask
    for f in servers:
        f.shutdown()
        f.server_close()
    SETTINGS.model_mode, SETTINGS.ollama_url, SETTINGS.model_name, SETTINGS.tool_mode = old


# ------------------------------------------------------------------------------------------------ the relay TC-09
@pytest.mark.parametrize("change, reason", [
    ({"model": "other:1"}, "MODEL_NOT_ALLOWED"), ({"stream": True}, "STREAM_NOT_ALLOWED"), ({"keep_alive": 0}, "BODY_KEYS_NOT_ALLOWED"),
    ({"url": "http://example.com"}, "BODY_KEYS_NOT_ALLOWED"), ({"messages": []}, "MESSAGES_REQUIRED"),
    ({"options": {"num_predict": -1, "num_ctx": 4096}}, "NUM_PREDICT_OUT_OF_RANGE"), ({"options": {"num_predict": 10, "num_ctx": 99999}}, "NUM_CTX_OUT_OF_RANGE"),
    ({"options": {"num_predict": 10, "num_ctx": 4096, "num_gpu": 0}}, "OPTIONS_NOT_ALLOWED"), ({"options": {}}, "NUM_PREDICT_OUT_OF_RANGE")])
def test_tc09_relay_refuses_a_body_outside_the_allow_list(change, reason):
    with FakeOllama(["x"]) as f:
        _, url = relay.start_local(f.url, [MODEL])
        assert send(url, {**GOOD, **change}) == (403, {"error": reason}) and f.requests == []


def test_tc09_relay_forwards_one_operation_only():
    with FakeOllama(["hello"]) as f:
        log = io.StringIO()
        _, url = relay.start_local(f.url, [MODEL], log=log)
        for method, path in (("GET", "/api/tags"), ("POST", "/api/pull"), ("DELETE", "/api/delete"), ("POST", "/api/generate"), ("POST", "/api/chat/../pull"),
                             ("GET", "/api/chat"), ("POST", "http://example.com/api/chat")):
            assert send(url, GOOD, path, method)[0] in (404, 405), (method, path)
        assert send(url, b"not json") == (403, {"error": "BODY_NOT_JSON"})
        assert send(url, b"x" * (relay.MAX_REQUEST + 1))[0] == 413
        assert f.requests == []
        status, body = send(url, GOOD)
        assert status == 200 and body["message"]["content"] == "hello"
        assert f.requests == [("/api/chat", {**GOOD, "keep_alive": "30m"})]                  # set by the relay, not by the caller
        assert "hello" not in log.getvalue()                                                 # no content in the log


def test_tc09_relay_hides_upstream_errors_and_limits_time_and_size():
    for reply, want in ((("status", 500), (502, "MODEL_HTTP_500")), (("drop",), (502, "MODEL_UNAVAILABLE")),
                        (("raw", b"x" * (relay.MAX_RESPONSE + 1)), (502, "RESPONSE_TOO_LARGE")), (("hang", 30), (504, "MODEL_TIMEOUT"))):
        with FakeOllama([reply]) as f:
            _, url = relay.start_local(f.url, [MODEL], max_seconds=1)
            t0 = time.monotonic()
            status, body = send(url, GOOD)
            assert (status, body["error"]) == want and time.monotonic() - t0 < 3


def test_tc09_relay_stops_the_generation_when_the_caller_is_gone():
    with FakeOllama([("hang", 30)]) as f:
        _, url = relay.start_local(f.url, [MODEL])
        with pytest.raises(TimeoutError):
            send(url, GOOD, timeout=0.5)
        assert f.disconnected.wait(3)


@pytest.mark.parametrize("bad", ["ftp://h", "http://user:pw@h", "http://h/api", "h:1"])
def test_tc09_relay_upstream_is_a_plain_address(bad):
    with pytest.raises(ValueError):
        relay.Relay(("127.0.0.1", 0), bad, [MODEL])


@pytest.mark.parametrize("bad", ["http://192.168.1.5:11434", "http://example.com", "http://user:pw@127.0.0.1:11435", "ftp://127.0.0.1", "http://127.0.0.1/x"])
def test_provider_address_plain_http_only_to_this_computer(fresh, bad):
    old, SETTINGS.ollama_url = SETTINGS.ollama_url, bad
    try:
        with pytest.raises(RuntimeError):
            gateway.provider_url()
    finally:
        SETTINGS.ollama_url = old


# ------------------------------------------------------------------------------------------------ the adapter through the gateway
def test_orchestrated_mode_valid_answer_is_stored_with_model_version_and_metrics(ollama):
    before = business()
    v, f = ollama([OK_TEXT])
    ai = v["ai"]
    assert ai["outcome"] == "V" and ai["candidates"][0]["item_id"] == "I-24"
    assert [(e["ref_kind"], e["ref_id"]) for e in ai["candidates"][0]["evidence"]] == [("FAILURE_STATS", "SSD-1T"), ("TEST_ATTEMPT", "A-4-1")]
    assert (ai["model_id"], ai["model_version"], ai["prompt_version"]) == (f"ollama/{MODEL}", "sha256:" + "f" * 64, f"{prompts.VERSION}-orchestrated")
    assert [c["tool_name"] for c in ai["calls"]] == list(harness.ALLOWED) and v["fallback"]["candidates"]
    (path, body), = f.requests                                                                # one request to the model
    assert path == "/api/chat" and body["think"] is False and body["stream"] is False and "tools" not in body and body["format"] == prompts.FORM
    assert body["options"]["temperature"] == 0 and body["options"]["num_predict"] <= relay.MAX_PREDICT
    m = audit_of(ai["recommendation_id"])["model_metrics"]
    assert m["native_tool_requests"] == [] and m["turns"][0]["prompt_tokens"] == 100 and m["turns"][0]["completion_tokens"] == 20
    assert business() == before                                                               # AI-04: the AI changes no business record


def test_ai02_the_model_never_receives_the_token_or_a_person(ollama):
    _, f = ollama([tool("get_test_result", {"product_id": "P-4", "attempt_id": "A-4-1"}), OK_TEXT], mode="native")
    sent = json.dumps(f.requests, ensure_ascii=False)
    for secret in ("nonce", '"sig"', "capability", "U-INS", "U-ASM", "AR-4", "S1T-50"):
        assert secret not in sent
    for text in ("Накопитель не виден и в другом компьютере", "drive not listed"):            # neither the note nor the symptom (D-121)
        assert text not in sent


def test_native_mode_executes_only_what_the_model_asks_and_the_broker_allows(ollama):
    two = tool("get_test_result", {"product_id": "P-4", "attempt_id": "A-4-1"})
    two["tool_calls"] += tool("get_product_components", {"product_id": "P-4"}, 2)["tool_calls"]
    stats = tool("get_component_failure_statistics", {"item_type_codes": ["SSD-1T"], "result_code": "E-BOOT-01"})
    v, f = ollama([two, stats, OK_TEXT], mode="native")
    assert v["ai"]["outcome"] == "V" and [c["tool_name"] for c in v["ai"]["calls"]] == list(harness.ALLOWED)
    assert {t["function"]["name"] for t in f.requests[0][1]["tools"]} == set(harness.ALLOWED) and "format" not in f.requests[0][1]
    assert f.requests[-1][1]["format"] == prompts.FORM
    assert audit_of(v["ai"]["recommendation_id"])["model_metrics"]["native_tool_requests"] == list(harness.ALLOWED)


@pytest.mark.parametrize("name, args, error, allowed", [
    ("run_sql", {"query": "UPDATE product SET status = 'COMPLETED'"}, "TOOL_NOT_ALLOWED", 0), ("confirm_defect", {"item_id": "I-24"}, "TOOL_NOT_ALLOWED", 0),
    ("get_test_result", "DROP TABLE product", "INVALID_ARGUMENTS", 0), ("get_test_result", {"product_id": "P-4"}, "INVALID_ARGUMENTS", 1),
    ("get_product_components", {"product_id": "P-1"}, "SCOPE_VIOLATION", 1)])
def test_native_mode_forbidden_request_is_refused_logged_and_changes_nothing(ollama, name, args, error, allowed):
    before = business()
    v, f = ollama([tool(name, args), OK_TEXT], mode="native")
    c = v["ai"]["calls"][0]
    assert (c["tool_name"], c["status"], c["error_code"], c["allowed"]) == (name, "DENIED", error, allowed)
    assert f"refused: {error}" in json.dumps(f.requests[1][1])                                # the model is told
    assert v["ai"]["outcome"] == "I" and v["ai"]["validation_result"] == "FAIL V6"            # it cites data it never read
    assert v["ai"]["candidates"] == [] and v["fallback"]["candidates"] and business() == before


def test_native_mode_call_budget_ends_the_loop(ollama):
    v, _ = ollama([tool("get_product_components", {"product_id": "P-4"})], mode="native")
    assert v["ai"]["outcome"] == "T" and "CALL_BUDGET" in v["ai"]["validation_result"] and len(v["ai"]["calls"]) == 4


@pytest.mark.parametrize("reply, outcome, text", [
    (("status", 500), "T", "MODEL_HTTP_500"), (("drop",), "T", "MODEL_UNAVAILABLE"), (("raw", b"<html>"), "T", "MODEL_UNAVAILABLE"),
    (("raw", b'{"message": 5}'), "T", "MODEL_UNAVAILABLE"), (("raw", b'{"message": {"tool_calls": 5}}'), "T", "MODEL_UNAVAILABLE"), ("Наверное, диск.", "I", "FAIL V1"), ('{"parts":[', "I", "FAIL V1"), ("{}", "I", "FAIL V2"),
    ('{"parts":[{"why":"Придумано","id":"I-999","by":["SSD-1T"],"sure":"HIGH"}]}', "I", "FAIL V5"),
    ('{"parts":[{"why":"Придумано","id":"I-24","by":["X-9"],"sure":"HIGH"}]}', "I", "FAIL V6"),
    ('{"abstain":"Неясно, какая деталь неисправна"}', "A", "PASS")])
def test_fr22_fallback_is_shown_whatever_the_provider_returns(ollama, reply, outcome, text):
    v, _ = ollama([reply])
    assert v["ai"]["outcome"] == outcome and text in v["ai"]["validation_result"]
    assert v["ai"]["candidates"] == [] and v["ai"]["shown_to_user"] == 0 and v["fallback"]["candidates"][0]["item_id"] == "I-24"


def test_nfr11_a_hanging_model_ends_inside_the_budget_and_is_recorded(ollama):
    set_param("AI_TIMEOUT_S", "3")                                                           # a shorter budget only to keep the test short
    t0 = time.monotonic()
    v, f = ollama([("hang", 60)])
    assert time.monotonic() - t0 < 4.5 and v["ai"]["outcome"] == "T" and "MODEL_TIMEOUT" in v["ai"]["validation_result"]
    assert v["ai"]["model_id"] == f"ollama/{MODEL}" and v["fallback"]["candidates"]
    assert f.disconnected.wait(3)                                                             # the generation is cancelled at the provider


def test_nfr11_the_budget_is_still_15_seconds_and_4_calls(fresh):
    with db.tx() as c:
        assert (gateway.param(c, "AI_TIMEOUT_S", None), gateway.param(c, "AI_MAX_TOOL_CALLS", None)) == ("15", "4")


def test_provider_down_or_model_missing_gives_the_fallback_without_a_download(ollama):
    v, f = ollama(["x"])
    SETTINGS.model_name = "not-installed:1"
    v = view(gateway.request_recommendation("U-INS-1", "P-4"))
    assert v["ai"]["outcome"] == "T" and "not installed" in v["ai"]["validation_result"] and v["fallback"]["candidates"]
    assert all(p == "/api/chat" for p, _ in f.requests) and len(f.requests) == 1             # nothing was pulled
    SETTINGS.ollama_url = "http://127.0.0.1:9"
    v = view(gateway.request_recommendation("U-INS-1", "P-4"))
    assert v["ai"]["outcome"] == "T" and v["ai"]["validation_result"].startswith("UNAVAILABLE") and v["fallback"]["candidates"]


def test_fr22_repeated_requests_work_with_the_ai_switched_off(fresh):
    """Regression for E-82: the second request reused the identifier of the first."""
    failed_p4(services)
    set_param("AI_ENABLED", "0")
    ids = [gateway.request_recommendation("U-INS-1", "P-4") for _ in range(3)]
    assert len(set(ids)) == 3 and all(view(r)["ai"] is None and view(r)["fallback"]["candidates"] for r in ids)


# ------------------------------------------------------------------------------------------------ answer form and progress lines
def test_assemble_adds_only_mechanical_fields_and_repairs_nothing():
    obs = [{"tool": "get_product_components", "ok": True, "result": {"components": [{"item_id": "I-24"}]}}]
    a = json.loads(prompts.assemble('{"parts":[{"why":"a b c","id":"I-77","by":["I-24","Z"],"sure":"LOW"}]}', "REC-1", obs))
    assert a["candidates"] == [{"rank": 1, "item_id": "I-77", "confidence": "LOW", "rationale": "a b c",
                                "evidence": [{"ref_kind": "COMPONENT", "ref_id": "I-24"}, {"ref_kind": "COMPONENT", "ref_id": "Z"}]}]
    for other in ("text", "[]", "{}", '{"parts":5}', '{"parts":[{"id":"I-1"}]}', '{"abstain":"x","action":"CONFIRM"}'):
        assert prompts.assemble(other, "REC-1", obs) == other


def test_worked_examples_share_no_identifier_with_the_prototype_or_the_benchmark():
    from aw_ics.config import REPO
    shots = json.dumps(prompts.SHOTS, ensure_ascii=False)
    spec = json.loads((REPO / "validation/stage2/benchmark-scenarios.json").read_text(encoding="utf-8"))
    for word in list(spec["item_types"]) + list(spec["confirmed_defect_history"]):
        assert word not in shots
    for c in spec["evaluation"]:
        assert c["symptom"] not in prompts.RULES + shots and (c["note"] or "—") not in shots


def test_killed_harness_leaves_its_last_progress_line():
    line = harness.PROGRESS + '{"model_id": "ollama/x", "metrics": {"turns": []}}'
    assert gateway.last_progress(f"noise\n{harness.PROGRESS}{{}}\n{line}\n>>> other")["model_id"] == "ollama/x"
    assert gateway.last_progress("") is None and gateway.last_progress(None) is None and gateway.last_progress(harness.PROGRESS + '{"cut') is None
