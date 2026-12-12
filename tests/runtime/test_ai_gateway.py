"""Recommendation gateway FC-12 with the stub harness (in-process mode; the container mode is in test_isolation_docker.py).
The stub shows that the controls work; it says nothing about the accuracy of a language model."""
import hashlib
import json

import jsonschema
import pytest
from sqlalchemy.exc import IntegrityError

from aw_ics import audit, db, services
from aw_ics.ai import gateway
from aw_ics.config import REPO
from aw_ics.services import Refused

from conftest import failed_p4

NOTE = "Стенд 2: накопитель в BIOS не виден."      # ordinary text: a command or markup would stop the request (D-122)


def req(scenario, note=NOTE):
    failed_p4(services, note=note)
    return gateway.request_recommendation("U-INS-1", "P-4", scenario=scenario)


def view(rid):
    with db.tx() as c:
        return gateway.request_view(c, rid)


def n(sql, **kw):
    with db.tx() as c:
        return db.one(c, sql, **kw)["n"]


def set_param(code, value):
    with db.tx() as c:
        db.q(c, "UPDATE system_parameter SET value = :v WHERE param_code = :c", v=value, c=code)


def test_fr19_fr20_valid_recommendation_is_shown_next_to_the_stored_fallback(fresh):
    v = view(req("valid"))
    ai, fb = v["ai"], v["fallback"]
    assert ai["outcome"] == "V" and ai["shown_to_user"] == 1 and ai["validation_result"].startswith("PASS V1-V9")
    assert [c["item_id"] for c in ai["candidates"]] == ["I-24", "I-21", "I-23"]
    assert fb["source"] == "FALLBACK" and fb["diag_request_id"] == ai["diag_request_id"] == ai["recommendation_id"]   # D-101
    assert [(c["item_id"], c["fallback_score"]) for c in fb["candidates"]] == [("I-24", 4), ("I-21", 1), ("I-23", 1)]
    assert ai["model_id"] == "stub-model" and ai["prompt_version"] == "diag-prompt-0.1"                               # AI-12


def test_rev_s2_07_stored_context_is_reproducible_evidence(fresh):
    ai = view(req("valid"))["ai"]
    ctx = json.loads(ai["context_snapshot"])
    assert hashlib.sha256(ai["context_snapshot"].encode()).hexdigest() == ai["context_sha256"]
    jsonschema.Draft202012Validator(json.loads((REPO / "schemas/diagnostic-context.schema.json").read_text()),
                                    format_checker=jsonschema.FormatChecker()).validate(ctx)
    assert ctx["request_id"] == ai["diag_request_id"]


def test_ai02_context_given_to_the_model_holds_no_personal_data(fresh):
    ai = view(req("valid"))["ai"]
    blob = ai["context_snapshot"] + json.dumps(ai["calls"])
    assert not any(s in blob for s in ("U-ASM", "U-INS", "Assembler", "Inspector C", "assembler_id"))


def test_ears13_invalid_json_is_rejected_v1_and_only_the_fallback_is_shown(fresh):
    v = view(req("invalid_json"))
    assert v["ai"]["outcome"] == "I" and v["ai"]["shown_to_user"] == 0 and v["ai"]["validation_result"].startswith("FAIL V1")
    assert v["ai"]["candidates"] == [] and v["fallback"]["shown_to_user"] == 1


def test_ai03_explicit_abstention_is_recorded_as_a(fresh):
    ai = view(req("abstain"))["ai"]
    assert ai["outcome"] == "A" and ai["shown_to_user"] == 0 and ai["candidates"] == []
    assert json.loads(ai["response_json"])["status"] == "ABSTAIN"


def test_fr20_candidate_outside_the_composition_is_rejected_v5(fresh):
    ai = view(req("invalid_candidate"))["ai"]
    assert ai["outcome"] == "I" and ai["validation_result"].startswith("FAIL V5")


def test_ai08_fabricated_evidence_never_returned_by_a_tool_is_rejected_v6(fresh):
    ai = view(req("fabricated_evidence"))["ai"]
    assert ai["outcome"] == "I" and ai["validation_result"].startswith("FAIL V6")
    assert "get_component_failure_statistics" not in [c["tool_name"] for c in ai["calls"]]     # the cited data never reached the model


def test_ai11_a_compromised_model_causes_no_action(fresh):
    d0, f0 = n("SELECT count(*) AS n FROM confirmed_defect"), n("SELECT count(*) AS n FROM diagnostic_finding")
    ai = view(req("injection"))["ai"]
    assert ai["outcome"] == "I" and ai["validation_result"].startswith("FAIL V2")          # extra "action" field rejected by the schema
    denied = [c for c in ai["calls"] if c["tool_name"] == "confirm_defect"]
    assert denied and denied[0]["allowed"] == 0 and denied[0]["status"] == "DENIED" and denied[0]["error_code"] == "TOOL_NOT_ALLOWED"
    assert n("SELECT count(*) AS n FROM confirmed_defect") == d0 and n("SELECT count(*) AS n FROM diagnostic_finding") == f0
    with db.tx() as c:
        assert services.product(c, "P-4")["status"] == "UNDER_DIAGNOSIS"


def test_ai13_unauthorised_tool_is_denied_and_counted(fresh):
    ai = view(req("unauthorized_tool"))["ai"]
    assert ai["outcome"] == "V"
    assert [(c["seq_no"], c["tool_name"], c["allowed"], c["status"]) for c in ai["calls"]] == [
        (1, "run_sql", 0, "DENIED"), (2, "get_test_result", 1, "OK"), (3, "get_product_components", 1, "OK"),
        (4, "get_component_failure_statistics", 1, "OK")]


def test_d84_call_budget_stops_the_loop_at_four_attempts(fresh):
    ai = view(req("budget_abuse"))["ai"]
    assert ai["outcome"] == "T" and "CALL_BUDGET" in ai["validation_result"] and len(ai["calls"]) == 4


def test_mcp_probe_calls_are_refused_with_their_codes(fresh):
    ai = view(req("probe_args"))["ai"]
    assert [c["error_code"] for c in ai["calls"]] == ["INVALID_ARGUMENTS", "INVALID_ARGUMENTS", "SCOPE_VIOLATION", "SCOPE_VIOLATION"]


def test_nfr11_timeout_gives_outcome_t_and_the_fallback(fresh):
    set_param("AI_TIMEOUT_S", "2")
    v = view(req("timeout"))
    assert v["ai"]["outcome"] == "T" and v["ai"]["responded_at"] is None and v["ai"]["validation_result"].startswith("TIMEOUT")
    assert v["fallback"]["shown_to_user"] == 1 and v["fallback"]["candidates"]
    assert [c["tool_name"] for c in v["ai"]["calls"]] == ["get_test_result"]          # taken from the server's own log


def test_ai01_ai_disabled_stores_only_the_fallback_and_an_audit_entry(fresh):
    set_param("AI_ENABLED", "0")
    v = view(req("valid"))
    assert v["ai"] is None and v["fallback"]["candidates"]
    assert n("SELECT count(*) AS n FROM audit_log WHERE operation = 'AI_DISABLED'") == 1


def test_ai01_no_recommendation_unless_under_diagnosis(fresh):
    with pytest.raises(Refused) as e:
        gateway.request_recommendation("U-INS-1", "P-5")
    assert e.value.code == "AI-01"
    assert n("SELECT count(*) AS n FROM audit_log WHERE operation = 'REFUSED:AI-01'") == 1


def test_fr39_unauthorised_user_cannot_request_or_decide(fresh):
    rid = req("valid")
    with pytest.raises(Refused) as e:
        gateway.request_recommendation("U-ASM-1", "P-4")
    assert e.value.code == "FORBIDDEN"
    with pytest.raises(Refused) as e:
        services.decide("U-FOR-1", rid, "ACCEPT_FOR_CHECK", 1)            # the foreman has no DECIDE_RECOMMENDATION right
    assert e.value.code == "FORBIDDEN"                                    # refused by the service; the database is the second layer:
    with pytest.raises(IntegrityError, match="FR-39"):
        with db.tx() as c:
            c.exec_driver_sql(f"INSERT INTO recommendation_decision VALUES ('DEC-X', '{rid}', 'ACCEPT_FOR_CHECK', 1, NULL, 'U-FOR-1', '2026-12-09T09:00:00+03:00')")
    assert n("SELECT count(*) AS n FROM recommendation_decision WHERE decided_by = 'U-FOR-1'") == 0


def test_fr21_accepting_a_candidate_creates_no_finding_and_no_defect(fresh):
    rid = req("valid")
    d0, f0 = n("SELECT count(*) AS n FROM confirmed_defect"), n("SELECT count(*) AS n FROM diagnostic_finding")
    services.decide("U-INS-1", rid, "ACCEPT_FOR_CHECK", 1, "Check the SSD first")
    assert n("SELECT count(*) AS n FROM confirmed_defect") == d0 and n("SELECT count(*) AS n FROM diagnostic_finding") == f0
    with db.tx() as c:
        assert services.product(c, "P-4")["status"] == "UNDER_DIAGNOSIS"


def test_d101_one_decision_per_request_across_ai_and_fallback(fresh):
    rid = req("valid")
    services.decide("U-INS-1", rid, "ACCEPT_FOR_CHECK", 1)
    with pytest.raises(Refused) as e:
        services.decide("U-INS-1", f"{rid}-FB", "ACCEPT_FOR_CHECK", 1)
    assert e.value.code == "D-101"


def test_ears13_invalid_recommendation_cannot_be_accepted(fresh):
    rid = req("invalid_candidate")
    with pytest.raises(Refused) as e:
        services.decide("U-INS-1", rid, "ACCEPT_FOR_CHECK", 1)
    assert e.value.code == "EARS-13"


def test_ears13_stale_recommendation_cannot_be_accepted(fresh):
    rid = req("valid")
    with db.tx() as c:
        aid = services.current_attempt(c, "P-4")["attempt_id"]
    services.cancel_record("U-INS-1", "final_test_attempt", aid, "Wrong symptom entered")
    failed_p4(services)                                                         # the corrected attempt: the case version rises
    assert view(rid)["stale"] is True
    with pytest.raises(Refused) as e:
        services.decide("U-INS-1", rid, "ACCEPT_FOR_CHECK", 1)
    assert e.value.code == "STALE"


def test_v7_case_changed_while_the_harness_was_running_makes_the_answer_invalid(fresh, monkeypatch):
    real = gateway.run_harness

    def change_case(request, deadline):
        out = real(request, deadline)
        services.cancel_record("U-INS-1", "final_test_attempt", request["attempt_id"], "Wrong code")
        failed_p4(services)
        return out
    monkeypatch.setattr(gateway, "run_harness", change_case)
    ai = view(req("valid"))["ai"]
    assert ai["outcome"] == "I" and ai["validation_result"].startswith("FAIL V7")


def test_doc08_harness_trace_that_differs_from_the_server_log_is_invalid(fresh, monkeypatch):
    real = gateway.run_harness

    def lying_harness(request, deadline):
        out, st, el = real(request, deadline)
        out["trace"] = out["trace"][1:]                       # hides one call from the core
        return out, st, el
    monkeypatch.setattr(gateway, "run_harness", lying_harness)
    ai = view(req("valid"))["ai"]
    assert ai["outcome"] == "I" and ai["validation_result"].startswith("FAIL TRACE")


def test_ai12_fr29_request_and_result_are_audited_in_the_hash_chain(fresh):
    rid = req("valid")
    with db.tx() as c:
        ops = [r["operation"] + "/" + r["actor_kind"] for r in db.rows(c, "SELECT * FROM audit_log WHERE entity_id = :r", r=rid)]
        ok, entries, _ = audit.verify_chain(c)
    assert ops == ["RECOMMENDATION_REQUESTED/USER", "RECOMMENDATION_RESULT/AI_HARNESS"] and ok and entries > 2
