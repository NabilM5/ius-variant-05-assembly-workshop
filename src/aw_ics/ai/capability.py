"""Capability token of one recommendation request (docs/stage-02/08-mcp-integration.md §4, D-90, D-104).

The core (FC-12) issues the token; the MCP server (FC-14) verifies it on every call. The harness carries it unchanged
in the MCP request _meta and never holds the key, so it can neither widen the scope nor extend the deadline or budget.
Fields: request_id, product_id, attempt_id, exp (start + AI_TIMEOUT_S), max_calls (AI_MAX_TOOL_CALLS), nonce; sig =
HMAC-SHA256 over the canonical JSON of the other fields. Standard library only (this module runs in the container)."""
import hashlib
import hmac
import json
import re
import secrets
import time

FIELDS = {"request_id": str, "product_id": str, "attempt_id": str, "exp": (int, float), "max_calls": int, "nonce": str}
REQUEST_ID = re.compile(r"^REC-[A-Za-z0-9-]{1,40}$")
META_KEY = "aw-ics/capability"


def _canon(payload):
    return json.dumps(payload, sort_keys=True, separators=(",", ":"), ensure_ascii=True).encode()


def sign(key, payload):
    return hmac.new(key, _canon(payload), hashlib.sha256).hexdigest()


def issue(key, request_id, product_id, attempt_id, ttl_s, max_calls, now=None):
    if not REQUEST_ID.match(request_id):
        raise ValueError("bad request_id")
    payload = {"request_id": request_id, "product_id": product_id, "attempt_id": attempt_id,
               "exp": round((now if now is not None else time.time()) + ttl_s, 3), "max_calls": int(max_calls), "nonce": secrets.token_hex(16)}
    return dict(payload, sig=sign(key, payload))


def verify(key, token, now=None):
    """Return (code, payload). code is None (valid), TOKEN_INVALID (shape or signature) or TOKEN_EXPIRED.
    An expired token has a valid signature, so its payload is trusted for logging and budget accounting."""
    if not isinstance(token, dict) or set(token) != set(FIELDS) | {"sig"}:
        return "TOKEN_INVALID", None
    payload = {k: token[k] for k in FIELDS}
    if any(not isinstance(payload[k], t) or isinstance(payload[k], bool) for k, t in FIELDS.items()) or not isinstance(token["sig"], str):
        return "TOKEN_INVALID", None
    if not REQUEST_ID.match(payload["request_id"]) or not hmac.compare_digest(sign(key, payload), token["sig"]):
        return "TOKEN_INVALID", None
    if (now if now is not None else time.time()) >= payload["exp"]:
        return "TOKEN_EXPIRED", payload
    return None, payload


def redact(token):
    """Token for logs and evidence: the signature and nonce are replaced (they are bearer material during the 15 s)."""
    if not isinstance(token, dict):
        return token
    return {k: ("<redacted>" if k in ("sig", "nonce") else v) for k, v in token.items()}
