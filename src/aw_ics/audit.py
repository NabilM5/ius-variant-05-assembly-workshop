"""Append-only audit log with a hash chain (FR-29, NFR-07, ENT-18).

The entry is written by the caller's connection, i.e. inside the same transaction as the business change it
describes: if the change rolls back, so does its audit entry. Refusals are audited in their own transaction.
The database triggers reject UPDATE and DELETE of audit rows; the hash chain makes a rewrite of the file detectable."""
import hashlib
import json
from datetime import datetime, timezone, timedelta

from .db import one, q, rows

MSK = timezone(timedelta(hours=3))
GENESIS = "0" * 64


def now():
    return datetime.now(MSK).isoformat(timespec="seconds")


def canon(obj):
    return json.dumps(obj, ensure_ascii=False, sort_keys=True, separators=(",", ":"))


def _hash(prev, fields):
    return hashlib.sha256((prev + canon(fields)).encode("utf-8")).hexdigest()


def write(conn, entity_table, entity_id, operation, old=None, new=None, actor=None, reason=None, actor_kind=None):
    kind = actor_kind or ("USER" if actor else "SYSTEM")
    last = one(conn, "SELECT entry_hash FROM audit_log ORDER BY audit_id DESC LIMIT 1")
    prev = last["entry_hash"] if last else GENESIS
    fields = {"entity_table": entity_table, "entity_id": entity_id, "operation": operation,
              "old_value_json": canon(old) if old is not None else None, "new_value_json": canon(new) if new is not None else None,
              "actor_kind": kind, "actor_user_id": actor if kind == "USER" else None, "reason": reason, "recorded_at": now()}
    h = _hash(prev, fields)
    q(conn, "INSERT INTO audit_log (entity_table, entity_id, operation, old_value_json, new_value_json, actor_kind, actor_user_id, "
            "reason, recorded_at, prev_hash, entry_hash) VALUES (:entity_table, :entity_id, :operation, :old_value_json, :new_value_json, "
            ":actor_kind, :actor_user_id, :reason, :recorded_at, :prev, :h)", **fields, prev=prev, h=h)
    return h


def verify_chain(conn):
    """Return (ok, number_of_entries, first_bad_audit_id)."""
    prev = GENESIS
    n = 0
    for r in rows(conn, "SELECT * FROM audit_log ORDER BY audit_id"):
        n += 1
        fields = {k: r[k] for k in ("entity_table", "entity_id", "operation", "old_value_json", "new_value_json", "actor_kind",
                                    "actor_user_id", "reason", "recorded_at")}
        if r["prev_hash"] != prev or _hash(prev, fields) != r["entry_hash"]:
            return False, n, r["audit_id"]
        prev = r["entry_hash"]
    return True, n, None
