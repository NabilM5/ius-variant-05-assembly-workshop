"""Deterministic business core (FC-01 … FC-11 subset of the prototype). Every operation:

1. checks the user's right in role_permission (FR-39, BR-12) and the business rules (domain check first, CP-04);
2. writes the business rows and the audit entry in ONE transaction (FR-29, NFR-07);
3. on refusal, rolls back and writes a REFUSED:<code> audit entry in its own transaction (FR-29: «каждый отказ»).

The database triggers of schemas/logical-model.sql repeat the critical rules (defence in depth). A trigger refusal is
reported the same way as a domain refusal. Nothing here is called by the AI: the AI only proposes (AI-04, CP-05)."""
import functools
import hashlib
import hmac
import re
from datetime import datetime

from sqlalchemy.exc import IntegrityError

from . import audit
from .audit import MSK, now
from .config import SETTINGS
from .db import one, q, rows, tx

PRODUCT_STATUS_RU = {
    "CREATED": "Создано — ожидает сборки", "ASSEMBLED": "Собрано — ожидает теста", "UNDER_DIAGNOSIS": "На диагностике",
    "DIAGNOSIS_SUSPENDED": "Диагностика приостановлена", "AWAITING_REPLACEMENT": "Ожидает замены комплектующего",
    "AWAITING_RETEST": "Ожидает повторного теста", "TEST_PASSED": "Тест пройден — ожидает серийного номера",
    "SERIAL_ASSIGNED": "Серийный номер присвоен — ожидает отпуска",
    "HANDED_OVER": "Отпущен — ожидает оформления гарантийного талона", "COMPLETED": "Завершён",
}
FINDING_OUTCOMES = {
    "COMPONENT_DEFECT_CONFIRMED": "Дефект комплектующего подтверждён", "ASSEMBLY_ERROR_CONFIRMED": "Ошибка сборки подтверждена",
    "SUSPICION_NOT_CONFIRMED": "Подозрение не подтверждено", "CAUSE_NOT_ESTABLISHED": "Причина не установлена",
}
CANCEL_RIGHT = {"final_test_attempt": "REGISTER_TEST_ATTEMPT", "diagnostic_finding": "REGISTER_FINDING", "confirmed_defect": "CONFIRM_DEFECT"}


class Refused(Exception):
    """A refused operation. code = stable English code (audit, tests); message = Russian text for the user (NFR-14)."""

    def __init__(self, code, message, entity=("-", "-")):
        super().__init__(f"{code}: {message}")
        self.code, self.message, self.entity = code, message, entity


def operation(fn):
    """Run fn(conn, user_id, ...) in one transaction; audit a refusal (domain or trigger) separately and re-raise."""
    @functools.wraps(fn)
    def wrapper(user_id, *a, **kw):
        try:
            with tx() as conn:
                return fn(conn, user_id, *a, **kw)
        except Refused as e:
            _audit_refusal(user_id, fn.__name__, e)
            raise
        except IntegrityError as e:
            msg = str(e.orig) if getattr(e, "orig", None) else str(e)
            r = Refused("DB_RULE", f"Операция отклонена правилом целостности базы данных: {msg}")
            _audit_refusal(user_id, fn.__name__, r)
            raise r from e
    return wrapper


def _audit_refusal(user_id, op, e):
    with tx() as conn:
        known = one(conn, "SELECT 1 AS x FROM app_user WHERE user_id = :u", u=user_id) if user_id else None
        audit.write(conn, e.entity[0], e.entity[1], f"REFUSED:{e.code}", new={"operation": op, "detail": e.message[:300]},
                    actor=user_id if known else None, reason=e.message[:300])


# ------------------------------------------------------------------------------------------------ users and rights
def get_user(conn, user_id):
    return one(conn, "SELECT u.*, r.name AS role_name FROM app_user u JOIN role r ON r.role_code = u.role_code WHERE u.user_id = :u", u=user_id)


def has_right(conn, user_id, op):
    return one(conn, "SELECT 1 AS x FROM app_user u JOIN role_permission p ON p.role_code = u.role_code "
                     "WHERE u.user_id = :u AND u.status = 'ACTIVE' AND p.operation_code = :op", u=user_id, op=op) is not None


def require(conn, user_id, op, entity):
    if not has_right(conn, user_id, op):
        raise Refused("FORBIDDEN", f"У вашей роли нет права на операцию {op} (FR-39).", entity)


def rights(conn, user_id):
    return {r["operation_code"] for r in rows(conn, "SELECT p.operation_code FROM app_user u JOIN role_permission p ON p.role_code = u.role_code "
                                                     "WHERE u.user_id = :u AND u.status = 'ACTIVE'", u=user_id)}


def _pw_hash(password, salt):
    return hashlib.pbkdf2_hmac("sha256", password.encode("utf-8"), salt, 200_000).hex()


def set_demo_password(password):
    """Prototype authentication (D-105): synthetic accounts share one local demo password, stored only as a salted hash."""
    salt = SETTINGS.secret("demo-password.salt", 16)
    p = SETTINGS.secrets_dir / "demo-password.hash"
    p.write_text(_pw_hash(password, salt))
    p.chmod(0o600)


def authenticate(login, password):
    with tx() as conn:
        u = one(conn, "SELECT * FROM app_user WHERE login = :l", l=login)
    p = SETTINGS.secrets_dir / "demo-password.hash"
    ok_pw = p.exists() and hmac.compare_digest(p.read_text().strip(), _pw_hash(password, SETTINGS.secret("demo-password.salt", 16)))
    if not u or not ok_pw:
        with tx() as conn:
            audit.write(conn, "app_user", login[:40] or "-", "REFUSED:LOGIN", reason="unknown login or wrong password")
        raise Refused("LOGIN", "Неверное имя пользователя или пароль.")
    if u["status"] != "ACTIVE":
        with tx() as conn:
            audit.write(conn, "app_user", u["user_id"], "REFUSED:LOGIN_BLOCKED", actor=u["user_id"], reason="account blocked (FR-40)")
        raise Refused("LOGIN_BLOCKED", "Учётная запись заблокирована (FR-40).")
    with tx() as conn:
        audit.write(conn, "app_user", u["user_id"], "LOGIN", actor=u["user_id"])
    return u


# ------------------------------------------------------------------------------------------------ helpers
def next_id(conn, table, col, prefix):
    n = 0
    for (v,) in conn.exec_driver_sql(f"SELECT {col} FROM {table} WHERE {col} LIKE ?", (prefix + "%",)):
        m = re.fullmatch(re.escape(prefix) + r"(\d+)", v)
        if m:
            n = max(n, int(m.group(1)))
    return f"{prefix}{n + 1}"


def event_time(value, field="Время события"):
    """BR-24: the event time is mandatory and not later than the registration time. Accepts 'YYYY-MM-DDTHH:MM[:SS]'."""
    if not value:
        raise Refused("BR-24", f"{field}: обязательно (BR-24).")
    try:
        dt = datetime.fromisoformat(value)
    except ValueError:
        raise Refused("BR-24", f"{field}: неверный формат даты и времени.")
    if dt.tzinfo is None:
        dt = dt.replace(tzinfo=MSK)
    t = dt.astimezone(MSK).isoformat(timespec="seconds")
    if t > now():
        raise Refused("BR-24", f"{field} не может быть позже времени регистрации (BR-24).")
    return t


def set_status(conn, product_id, new, actor, reason=None):
    old = one(conn, "SELECT status FROM product WHERE product_id = :p", p=product_id)["status"]
    q(conn, "UPDATE product SET status = :s WHERE product_id = :p", s=new, p=product_id)
    audit.write(conn, "product", product_id, "STATUS_CHANGE", old={"status": old}, new={"status": new}, actor=actor, reason=reason)


def current_attempt(conn, product_id):
    """The latest active attempt of the product (or None)."""
    return one(conn, "SELECT * FROM final_test_attempt WHERE product_id = :p AND cancellation_id IS NULL ORDER BY attempt_no DESC LIMIT 1",
               p=product_id)


def composition(conn, product_id):
    return rows(conn, "SELECT c.item_id, i.item_type_code, t.name AS item_type_name, t.category_code, c.source, c.installed_at "
                      "FROM product_composition c JOIN component_item i ON i.item_id = c.item_id JOIN item_type t ON t.item_type_code = i.item_type_code "
                      "WHERE c.product_id = :p AND c.removed_at IS NULL ORDER BY c.item_id", p=product_id)


def product(conn, product_id):
    return one(conn, "SELECT p.*, w.order_number, w.production_type, b.model_code FROM product p JOIN work_order w ON w.work_order_id = p.work_order_id "
                     "LEFT JOIN bom_version b ON b.bom_version_id = w.bom_version_id WHERE p.product_id = :p", p=product_id)


def _need_product(conn, product_id):
    p = product(conn, product_id)
    if not p:
        raise Refused("NOT_FOUND", f"Изделие {product_id} не найдено.", ("product", product_id))
    return p


# ------------------------------------------------------------------------------------------------ FR-09, FR-10: final test
@operation
def register_attempt(conn, user_id, product_id, result, test_step, result_code=None, symptom=None, note=None, occurred_at=None):
    ent = ("product", product_id)
    require(conn, user_id, "REGISTER_TEST_ATTEMPT", ent)
    p = _need_product(conn, product_id)
    if p["status"] == "DIAGNOSIS_SUSPENDED":
        raise Refused("BR-23", "Диагностика приостановлена: попытка теста не регистрируется (BR-23).", ent)
    if p["status"] == "AWAITING_RETEST":
        raise Refused("BR-21", "Повторная попытка требует зарегистрированного основания (BR-21); основание и замена — вне объёма прототипа.", ent)
    if p["status"] != "ASSEMBLED":
        raise Refused("BR-21", f"Попытка теста регистрируется только для изделия «Собрано — ожидает теста»; сейчас: «{PRODUCT_STATUS_RU[p['status']]}».", ent)
    if result not in ("PASSED", "FAILED"):
        raise Refused("FR-09", "Результат: «пройдена» или «не пройдена».", ent)
    if not (test_step or "").strip():
        raise Refused("FR-09", "Шаг теста обязателен.", ent)
    if result == "FAILED":
        if not one(conn, "SELECT 1 AS x FROM test_result_code WHERE result_code = :c AND status = 'ACTIVE'", c=result_code or ""):
            raise Refused("FR-09", "Для отрицательной попытки нужен действующий код результата.", ent)
    else:
        result_code = None
    t = event_time(occurred_at, "Время выполнения теста")
    last = one(conn, "SELECT MAX(attempt_no) AS n FROM final_test_attempt WHERE product_id = :p AND cancellation_id IS NULL", p=product_id)
    no = (last["n"] or 0) + 1
    base = f"A-{product_id.split('-', 1)[-1]}-{no}"
    aid, k = base, 0
    while one(conn, "SELECT 1 AS x FROM final_test_attempt WHERE attempt_id = :a", a=aid):
        k += 1
        aid = f"{base}{chr(ord('a') + k)}"
    q(conn, "INSERT INTO final_test_attempt (attempt_id, product_id, attempt_no, result, test_step, result_code, symptom, inspector_note, "
            "inspector_id, justification_id, occurred_at, occurred_at_quality, recorded_at) VALUES (:a, :p, :n, :r, :s, :c, :sy, :no, :u, NULL, :t, "
            "'CONFIRMED', :rec)", a=aid, p=product_id, n=no, r=result, s=test_step.strip()[:120], c=result_code,
      sy=(symptom or "").strip()[:500] or None, no=(note or "").strip()[:1000] or None, u=user_id, t=t, rec=now())
    audit.write(conn, "final_test_attempt", aid, "REGISTER_TEST_ATTEMPT",
                new={"product_id": product_id, "attempt_no": no, "result": result, "result_code": result_code}, actor=user_id)
    # FR-10: a failed attempt sends the product to diagnosis and creates NO defect; a passed one opens the serial number step.
    set_status(conn, product_id, "UNDER_DIAGNOSIS" if result == "FAILED" else "TEST_PASSED", user_id, reason=f"attempt {aid}")
    return aid


# ------------------------------------------------------------------------------------------------ FR-32: finding
@operation
def register_finding(conn, user_id, product_id, checked_item_id=None, checked_unit=None, outcome=None, evidence=None, occurred_at=None,
                     recommendation_id=None):
    ent = ("product", product_id)
    require(conn, user_id, "REGISTER_FINDING", ent)
    p = _need_product(conn, product_id)
    if p["status"] == "DIAGNOSIS_SUSPENDED":
        raise Refused("BR-23", "Диагностика приостановлена: заключение не регистрируется (BR-23).", ent)
    if p["status"] != "UNDER_DIAGNOSIS":
        raise Refused("FR-32", "Заключение регистрируется только для изделия «На диагностике».", ent)
    a = current_attempt(conn, product_id)
    if not a or a["result"] != "FAILED":
        raise Refused("FR-32", "У изделия нет текущей отрицательной попытки теста.", ent)
    if outcome not in FINDING_OUTCOMES:
        raise Refused("FR-32", "Выберите итог проверки.", ent)
    checked_item_id = checked_item_id or None
    checked_unit = (checked_unit or "").strip()[:120] or None
    if not checked_item_id and not checked_unit:
        raise Refused("FR-32", "Укажите проверенный экземпляр или узел.", ent)
    if outcome == "COMPONENT_DEFECT_CONFIRMED" and not checked_item_id:
        raise Refused("FR-32", "Итог «дефект комплектующего подтверждён» требует проверенного экземпляра.", ent)
    if checked_item_id and checked_item_id not in {c["item_id"] for c in composition(conn, product_id)}:
        raise Refused("FR-32", f"Экземпляр {checked_item_id} не входит в текущий состав изделия.", ent)
    if not (evidence or "").strip():
        raise Refused("FR-32", "Доказательства обязательны: опишите выполненную физическую проверку (FR-32, BR-17).", ent)
    if recommendation_id:
        r = one(conn, "SELECT * FROM diagnostic_recommendation WHERE recommendation_id = :r", r=recommendation_id)
        if not r or r["product_id"] != product_id or r["attempt_id"] != a["attempt_id"]:
            recommendation_id = None   # information-only link; dropped if it is not of this case
    t = event_time(occurred_at, "Время проверки")
    fid = next_id(conn, "diagnostic_finding", "finding_id", "F-")
    q(conn, "INSERT INTO diagnostic_finding (finding_id, product_id, attempt_id, checked_item_id, checked_unit, outcome, evidence, author_id, "
            "recommendation_id, occurred_at, occurred_at_quality, recorded_at) VALUES (:f, :p, :a, :i, :u, :o, :e, :au, :r, :t, 'CONFIRMED', :rec)",
      f=fid, p=product_id, a=a["attempt_id"], i=checked_item_id, u=checked_unit, o=outcome, e=evidence.strip()[:2000], au=user_id,
      r=recommendation_id, t=t, rec=now())
    audit.write(conn, "diagnostic_finding", fid, "REGISTER_FINDING",
                new={"product_id": product_id, "attempt_id": a["attempt_id"], "item": checked_item_id, "outcome": outcome}, actor=user_id)
    return fid


# ------------------------------------------------------------------------------------------------ FR-11, BR-17: defect
@operation
def confirm_defect(conn, user_id, finding_id):
    ent = ("diagnostic_finding", finding_id)
    require(conn, user_id, "CONFIRM_DEFECT", ent)
    f = one(conn, "SELECT * FROM diagnostic_finding WHERE finding_id = :f", f=finding_id)
    if not f:
        raise Refused("NOT_FOUND", f"Заключение {finding_id} не найдено.", ent)
    if f["cancellation_id"]:
        raise Refused("BR-17", "Заключение аннулировано и не может быть основанием дефекта.", ent)
    if f["outcome"] != "COMPONENT_DEFECT_CONFIRMED":
        raise Refused("BR-17", "Дефект подтверждается только по заключению «дефект комплектующего подтверждён» (BR-17).", ent)
    p = product(conn, f["product_id"])
    a = current_attempt(conn, f["product_id"])
    if p["status"] != "UNDER_DIAGNOSIS" or not a or a["attempt_id"] != f["attempt_id"]:
        raise Refused("REV-S2-05", "Диагностический случай изменился: заключение относится не к текущей попытке.", ent)
    if one(conn, "SELECT 1 AS x FROM confirmed_defect WHERE item_id = :i AND cancellation_id IS NULL", i=f["checked_item_id"]):
        raise Refused("DUPLICATE", f"У экземпляра {f['checked_item_id']} уже есть действующий подтверждённый дефект.", ent)
    did = next_id(conn, "confirmed_defect", "defect_id", "D-")
    t = now()
    q(conn, "INSERT INTO confirmed_defect (defect_id, item_id, stage, confirmed_by, product_id, attempt_id, finding_id, occurred_at, "
            "occurred_at_quality, recorded_at) VALUES (:d, :i, 'FINAL', :u, :p, :a, :f, :t, 'CONFIRMED', :t)",
      d=did, i=f["checked_item_id"], u=user_id, p=f["product_id"], a=f["attempt_id"], f=finding_id, t=t)
    audit.write(conn, "confirmed_defect", did, "CONFIRM_DEFECT", new={"item_id": f["checked_item_id"], "finding_id": finding_id}, actor=user_id)
    return did


# ------------------------------------------------------------------------------------------------ NFR-17: cancellation
@operation
def cancel_record(conn, user_id, table, target_id, reason):
    ent = (table, target_id)
    if table not in CANCEL_RIGHT:
        raise Refused("NFR-17", "Аннулировать можно только попытку теста, заключение или подтверждённый дефект.", ent)
    require(conn, user_id, CANCEL_RIGHT[table], ent)
    if not (reason or "").strip():
        raise Refused("NFR-17", "Причина аннулирования обязательна (NFR-17).", ent)
    key = {"final_test_attempt": "attempt_id", "diagnostic_finding": "finding_id", "confirmed_defect": "defect_id"}[table]
    rec = one(conn, f"SELECT * FROM {table} WHERE {key} = :i", i=target_id)
    if not rec or rec["cancellation_id"]:
        raise Refused("NFR-17", "Запись не найдена или уже аннулирована.", ent)
    if table == "final_test_attempt":
        if current_attempt(conn, rec["product_id"])["attempt_id"] != target_id:
            raise Refused("NFR-17", "Аннулировать можно только последнюю попытку изделия.", ent)
        st = product(conn, rec["product_id"])["status"]
        if st not in ("UNDER_DIAGNOSIS", "TEST_PASSED"):
            raise Refused("NFR-17", f"Попытку нельзя аннулировать в статусе «{PRODUCT_STATUS_RU[st]}».", ent)
    cid = next_id(conn, "record_cancellation", "cancellation_id", "X-")
    q(conn, "INSERT INTO record_cancellation VALUES (:c, :t, :i, :r, :u, :rec)", c=cid, t=table, i=target_id, r=reason.strip()[:500], u=user_id, rec=now())
    audit.write(conn, table, target_id, "CANCEL", new={"cancellation_id": cid}, actor=user_id, reason=reason.strip()[:300])
    if table == "final_test_attempt":
        # The product returns to the state before the attempt, so that the corrected attempt can be entered (validator C2).
        set_status(conn, rec["product_id"], "ASSEMBLED" if rec["attempt_no"] == 1 else "AWAITING_RETEST", user_id, reason=f"attempt {target_id} cancelled")
    return cid


# ------------------------------------------------------------------------------------------------ FR-21: human decision
@operation
def decide(conn, user_id, recommendation_id, decision, rank=None, comment=None):
    ent = ("diagnostic_recommendation", recommendation_id)
    require(conn, user_id, "DECIDE_RECOMMENDATION", ent)
    r = one(conn, "SELECT r.*, p.status AS product_status, p.diag_version FROM diagnostic_recommendation r JOIN product p ON p.product_id = r.product_id "
                  "WHERE r.recommendation_id = :r", r=recommendation_id)
    if not r:
        raise Refused("NOT_FOUND", "Рекомендация не найдена.", ent)
    if decision not in ("ACCEPT_FOR_CHECK", "REJECT"):
        raise Refused("FR-21", "Решение: принять к проверке или отклонить.", ent)
    if one(conn, "SELECT 1 AS x FROM recommendation_decision d JOIN diagnostic_recommendation x ON x.recommendation_id = d.recommendation_id "
                 "WHERE x.diag_request_id = :q", q=r["diag_request_id"]):
        raise Refused("D-101", "По этому запросу решение уже принято.", ent)
    if decision == "ACCEPT_FOR_CHECK":
        if not r["shown_to_user"]:
            raise Refused("EARS-13", "Принять можно только показанную рекомендацию, прошедшую проверки (EARS-13).", ent)
        if r["product_status"] != "UNDER_DIAGNOSIS" or r["case_version"] != r["diag_version"]:
            raise Refused("STALE", "Рекомендация устарела: диагностический случай изменился после запроса. Запросите новую.", ent)
        if not one(conn, "SELECT 1 AS x FROM recommendation_candidate WHERE recommendation_id = :r AND rank = :k", r=recommendation_id, k=rank):
            raise Refused("FR-21", "Кандидат с таким рангом отсутствует.", ent)
    else:
        rank = None
    before = product(conn, r["product_id"])["status"]
    did = next_id(conn, "recommendation_decision", "decision_id", "DEC-")
    q(conn, "INSERT INTO recommendation_decision VALUES (:d, :r, :dec, :k, :c, :u, :t)", d=did, r=recommendation_id, dec=decision, k=rank,
      c=(comment or "").strip()[:300] or None, u=user_id, t=now())
    audit.write(conn, "recommendation_decision", did, decision, new={"recommendation_id": recommendation_id, "rank": rank}, actor=user_id)
    assert product(conn, r["product_id"])["status"] == before   # FR-21: a decision changes no business data
    return did


# ------------------------------------------------------------------------------------------------ FR-22: fallback ranking
def fallback_candidates(context):
    """Deterministic ranking (FR-22): item types of the current composition ordered by the number of confirmed FINAL defects
    for the attempt's result code (from the DC-01 context); items with zero defects are not proposed; at most 3."""
    count = {r["item_type_code"]: r["confirmed_defects"] for r in context["failure_statistics"]["rows"]}
    comps = sorted(context["components"], key=lambda c: (-count.get(c["item_type_code"], 0), c["item_type_code"], c["item_id"]))
    return [{"rank": i + 1, "item_id": c["item_id"], "item_type_code": c["item_type_code"], "score": count.get(c["item_type_code"], 0)}
            for i, c in enumerate([c for c in comps if count.get(c["item_type_code"], 0) > 0][:3])]
