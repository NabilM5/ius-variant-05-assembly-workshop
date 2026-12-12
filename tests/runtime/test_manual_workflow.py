"""Manual diagnosis workflow without AI (TASK 08B §6, plan step 1; written and run before any AI code).
Test names carry the requirement IDs they check."""
import pytest
from sqlalchemy.exc import IntegrityError

from aw_ics import audit, db, services
from aw_ics.services import Refused

from conftest import failed_p4


def count(sql, **kw):
    with db.tx() as c:
        return db.one(c, sql, **kw)["n"]


def test_db_foreign_keys_are_on_for_every_connection(fresh):
    assert db.foreign_keys_on()
    with db.engine().connect() as c:
        assert c.exec_driver_sql("PRAGMA foreign_keys").scalar() == 1


def test_fr09_fr10_failed_attempt_sends_product_to_diagnosis_without_creating_a_defect(fresh):
    before = count("SELECT count(*) AS n FROM confirmed_defect")
    aid = failed_p4(services)
    with db.tx() as c:
        assert services.product(c, "P-4")["status"] == "UNDER_DIAGNOSIS"
        a = db.one(c, "SELECT * FROM final_test_attempt WHERE attempt_id = :a", a=aid)
    assert a["attempt_no"] == 1 and a["result"] == "FAILED" and a["result_code"] == "E-BOOT-01"
    assert count("SELECT count(*) AS n FROM confirmed_defect") == before


def test_fr09_failed_attempt_needs_a_valid_result_code(fresh):
    with pytest.raises(Refused) as e:
        services.register_attempt("U-INS-1", "P-4", "FAILED", "POST and boot", "E-UNKNOWN", None, None, "2026-12-09T08:00")
    assert e.value.code == "FR-09"


def test_br21_second_attempt_needs_a_justification(fresh):
    failed_p4(services)
    with pytest.raises(Refused) as e:
        services.register_attempt("U-INS-1", "P-4", "PASSED", "POST and boot", None, None, None, "2026-12-09T09:00")
    assert e.value.code == "BR-21"


def test_br24_event_time_later_than_registration_is_refused(fresh):
    with pytest.raises(Refused) as e:
        services.register_attempt("U-INS-1", "P-4", "FAILED", "POST and boot", "E-BOOT-01", None, None, "2099-01-01T08:00")
    assert e.value.code == "BR-24"


def test_fr32_finding_requires_mandatory_physical_evidence(fresh):
    failed_p4(services)
    with pytest.raises(Refused) as e:
        services.register_finding("U-INS-1", "P-4", "I-24", None, "COMPONENT_DEFECT_CONFIRMED", "   ", "2026-12-09T09:00")
    assert e.value.code == "FR-32"
    assert count("SELECT count(*) AS n FROM diagnostic_finding WHERE product_id = 'P-4'") == 0


def test_fr32_finding_only_for_an_item_of_the_current_composition(fresh):
    failed_p4(services)
    with pytest.raises(Refused):
        services.register_finding("U-INS-1", "P-4", "I-08", None, "COMPONENT_DEFECT_CONFIRMED", "Checked on the bench", "2026-12-09T09:00")


def test_fr11_defect_is_a_separate_confirmation_after_the_finding(fresh):
    failed_p4(services)
    fid = services.register_finding("U-INS-1", "P-4", "I-24", None, "COMPONENT_DEFECT_CONFIRMED",
                                    "Drive not detected in BIOS; not detected on the reference bench", "2026-12-09T09:00")
    assert count("SELECT count(*) AS n FROM confirmed_defect WHERE item_id = 'I-24'") == 0   # the finding alone creates no defect
    did = services.confirm_defect("U-INS-1", fid)
    with db.tx() as c:
        d = db.one(c, "SELECT * FROM confirmed_defect WHERE defect_id = :d", d=did)
    assert d["stage"] == "FINAL" and d["finding_id"] == fid and d["item_id"] == "I-24"


def test_fr11_br17_defect_refused_without_a_component_defect_finding(fresh):
    failed_p4(services)
    fid = services.register_finding("U-INS-1", "P-4", "I-24", None, "SUSPICION_NOT_CONFIRMED", "Drive works on the bench", "2026-12-09T09:00")
    with pytest.raises(Refused) as e:
        services.confirm_defect("U-INS-1", fid)
    assert e.value.code == "BR-17"


def test_duplicate_defect_for_the_same_item_is_refused(fresh):
    failed_p4(services)
    f1 = services.register_finding("U-INS-1", "P-4", "I-24", None, "COMPONENT_DEFECT_CONFIRMED", "Bench check 1", "2026-12-09T09:00")
    f2 = services.register_finding("U-INS-1", "P-4", "I-24", None, "COMPONENT_DEFECT_CONFIRMED", "Bench check 2", "2026-12-09T09:10")
    services.confirm_defect("U-INS-1", f1)
    with pytest.raises(Refused) as e:
        services.confirm_defect("U-FOR-1", f2)
    assert e.value.code == "DUPLICATE"


def test_fr39_unauthorised_user_is_refused_and_the_refusal_is_audited(fresh):
    failed_p4(services)
    n0 = count("SELECT count(*) AS n FROM audit_log WHERE operation = 'REFUSED:FORBIDDEN'")
    with pytest.raises(Refused) as e:
        services.register_finding("U-ASM-1", "P-4", "I-24", None, "COMPONENT_DEFECT_CONFIRMED", "Assembler tries", "2026-12-09T09:00")
    assert e.value.code == "FORBIDDEN"
    assert count("SELECT count(*) AS n FROM diagnostic_finding WHERE product_id = 'P-4'") == 0
    assert count("SELECT count(*) AS n FROM audit_log WHERE operation = 'REFUSED:FORBIDDEN' AND actor_user_id = 'U-ASM-1'") == n0 + 1


def test_fr40_blocked_user_cannot_log_in_or_act(fresh):
    from conftest import DEMO_PASSWORD
    with db.tx() as c:
        db.q(c, "UPDATE app_user SET status = 'BLOCKED' WHERE user_id = 'U-INS-1'")
    with pytest.raises(Refused) as e:
        services.authenticate("ins1", DEMO_PASSWORD)
    assert e.value.code == "LOGIN_BLOCKED"
    with pytest.raises(Refused):
        failed_p4(services)


def test_nfr17_attempt_finding_and_defect_cannot_be_changed_or_deleted(fresh):
    aid = failed_p4(services)
    fid = services.register_finding("U-INS-1", "P-4", "I-24", None, "COMPONENT_DEFECT_CONFIRMED", "Bench check", "2026-12-09T09:00")
    did = services.confirm_defect("U-INS-1", fid)
    for sql in (f"UPDATE final_test_attempt SET result = 'PASSED' WHERE attempt_id = '{aid}'",
                f"DELETE FROM final_test_attempt WHERE attempt_id = '{aid}'",
                f"UPDATE diagnostic_finding SET evidence = 'changed' WHERE finding_id = '{fid}'",
                f"DELETE FROM confirmed_defect WHERE defect_id = '{did}'"):
        with pytest.raises(IntegrityError, match="NFR-17"):
            with db.tx() as c:
                c.exec_driver_sql(sql)


def test_nfr17_correction_by_cancellation_then_reentry_raises_the_case_version(fresh):
    aid = failed_p4(services, code="E-MEM-02")
    with db.tx() as c:
        v0 = services.product(c, "P-4")["diag_version"]
    with pytest.raises(Refused):
        services.cancel_record("U-INS-1", "final_test_attempt", aid, "  ")       # reason is mandatory
    services.cancel_record("U-INS-1", "final_test_attempt", aid, "Wrong result code entered")
    with db.tx() as c:
        assert services.product(c, "P-4")["status"] == "ASSEMBLED"
    aid2 = failed_p4(services)
    with db.tx() as c:
        p = services.product(c, "P-4")
        old = db.one(c, "SELECT cancellation_id FROM final_test_attempt WHERE attempt_id = :a", a=aid)
    assert aid2 != aid and old["cancellation_id"] and p["status"] == "UNDER_DIAGNOSIS" and p["diag_version"] > v0


def test_fr29_nfr07_audit_is_written_in_the_same_transaction_and_is_append_only(fresh):
    n0 = count("SELECT count(*) AS n FROM audit_log")
    failed_p4(services)                                   # attempt + status change = 2 entries, same transaction
    assert count("SELECT count(*) AS n FROM audit_log") == n0 + 2
    # A business change that fails inside the transaction leaves neither the row nor its audit entry.
    with pytest.raises(IntegrityError, match="NFR-17"):
        with db.tx() as c:
            audit.write(c, "product", "P-4", "TEST_ENTRY", actor="U-INS-1")
            c.exec_driver_sql("UPDATE final_test_attempt SET result = 'PASSED' WHERE product_id = 'P-4'")
    assert count("SELECT count(*) AS n FROM audit_log WHERE operation = 'TEST_ENTRY'") == 0
    with pytest.raises(IntegrityError, match="NFR-07"):
        with db.tx() as c:
            c.exec_driver_sql("UPDATE audit_log SET reason = 'x'")
    with db.tx() as c:
        ok, n, bad = audit.verify_chain(c)
    assert ok and n >= 2 and bad is None


def test_db_integrity_trigger_blocks_a_defect_inserted_directly_without_a_finding(fresh):
    failed_p4(services)
    with pytest.raises(IntegrityError, match="BR-17"):
        with db.tx() as c:
            c.exec_driver_sql("INSERT INTO confirmed_defect (defect_id, item_id, stage, confirmed_by, product_id, attempt_id, finding_id, occurred_at, "
                              "occurred_at_quality, recorded_at) VALUES ('D-X','I-24','FINAL','U-INS-1','P-4','A-4-1','F-NONE',"
                              "'2026-12-09T09:00:00+03:00','CONFIRMED','2026-12-09T09:00:00+03:00')")


def test_fr39_only_an_authorised_person_confirms_a_defect_in_the_service_and_in_the_database(fresh):
    """Two layers: the service refuses and audits the attempt; a row written past the service is refused by the trigger."""
    failed_p4(services)
    fid = services.register_finding("U-INS-1", "P-4", "I-24", None, "COMPONENT_DEFECT_CONFIRMED", "Bench check", "2026-12-09T09:00")
    with pytest.raises(Refused) as e:
        services.confirm_defect("U-ASM-1", fid)
    assert e.value.code == "FORBIDDEN"
    assert count("SELECT count(*) AS n FROM audit_log WHERE operation = 'REFUSED:FORBIDDEN' AND actor_user_id = 'U-ASM-1'") == 1
    with pytest.raises(IntegrityError, match="FR-39"):
        with db.tx() as c:
            c.exec_driver_sql("INSERT INTO confirmed_defect (defect_id, item_id, stage, confirmed_by, product_id, attempt_id, finding_id, occurred_at, "
                              f"occurred_at_quality, recorded_at) SELECT 'D-X', checked_item_id, 'FINAL', 'U-ASM-1', product_id, attempt_id, finding_id, "
                              f"occurred_at, 'CONFIRMED', occurred_at FROM diagnostic_finding WHERE finding_id = '{fid}'")
    assert count("SELECT count(*) AS n FROM confirmed_defect WHERE item_id = 'I-24'") == 0


def test_fr22_fallback_ranking_orders_composition_types_by_confirmed_final_defects():
    import json
    from aw_ics.config import REPO
    ctx = json.loads((REPO / "schemas/examples/diagnostic-context.valid.json").read_text())
    got = [(c["rank"], c["item_id"], c["score"]) for c in services.fallback_candidates(ctx)]
    assert got == [(1, "I-08", 7), (2, "I-05", 3), (3, "I-07", 1)]       # = REC-1-FB in the synthetic dataset
