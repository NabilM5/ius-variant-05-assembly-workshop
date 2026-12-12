"""Russian working interface of the prototype (TC-01, NFR-14): seven screens after UI-01 … UI-07.

1 Сводка (dashboard) · 2 Изделие и испытания · 3 Рекомендация · 4 Решение человека · 5 Заключение ·
6 Подтверждение дефекта · 7 Журнал агента и вызовов инструментов.

Security: session login (synthetic accounts, D-105), a CSRF token on every form, Jinja2 autoescape, a strict
Content-Security-Policy with no scripts at all, no model text rendered as HTML. Every operation goes through the
services, which check the user's rights again (FR-39). Accepting a candidate never creates a defect (FR-21)."""
import json
import secrets
from datetime import datetime
from pathlib import Path

import jinja2
from fastapi import FastAPI, Form, Request
from fastapi.responses import HTMLResponse, RedirectResponse
from fastapi.staticfiles import StaticFiles
from starlette.middleware.sessions import SessionMiddleware

from .. import audit, services
from ..audit import MSK
from ..config import SETTINGS
from ..db import one, rows, tx
from ..services import Refused
from ..ai import gateway, harness
from . import ru

HERE = Path(__file__).parent
CSP = ("default-src 'none'; style-src 'self'; img-src 'self'; form-action 'self'; frame-ancestors 'none'; base-uri 'none'")
HISTORY_ROLES = {"INSPECTOR", "FOREMAN", "ADMIN", "MANAGEMENT"}


def fmt_dt(v):
    if not v:
        return "—"
    try:
        return datetime.fromisoformat(v).astimezone(MSK).strftime("%d.%m.%Y %H:%M")
    except ValueError:
        return v


def now_local():
    """Value for <input type=datetime-local>."""
    return datetime.now(MSK).strftime("%Y-%m-%dT%H:%M")


def now_ru():
    return datetime.now(MSK).strftime("%d.%m.%Y %H:%M")


env = jinja2.Environment(loader=jinja2.FileSystemLoader(HERE / "templates"), autoescape=True, undefined=jinja2.StrictUndefined)
def fromjson(v):
    try:
        return json.loads(v) if v else {}
    except ValueError:
        return {}


env.filters.update(dt=fmt_dt, tr=ru.tr, op=ru.op, fromjson=fromjson)
env.globals.update(L=ru.LABELS, now_local=now_local, now_ru=now_ru, SCENARIOS=harness.SCENARIOS)


class Forbidden(Exception):
    pass


def local_url(u):
    """Only same-site paths: no scheme, no '//' host and no backslash (browsers read '/\\host' as '//host')."""
    return u if u.startswith("/") and not u.startswith("//") and "\\" not in u else "/"


def create_app():
    app = FastAPI(title="ИУС СЦ — учебный прототип", docs_url=None, redoc_url=None, openapi_url=None)
    app.add_middleware(SessionMiddleware, secret_key=SETTINGS.secret("session.key").hex(), session_cookie="aw_session",
                       same_site="strict", https_only=False, max_age=8 * 3600)
    app.mount("/static", StaticFiles(directory=HERE / "static"), name="static")

    @app.middleware("http")
    async def headers(request: Request, call_next):
        resp = await call_next(request)
        resp.headers["Content-Security-Policy"] = CSP
        resp.headers["X-Content-Type-Options"] = "nosniff"
        resp.headers["X-Frame-Options"] = "DENY"
        resp.headers["Referrer-Policy"] = "no-referrer"
        resp.headers["Cache-Control"] = "no-store"
        return resp

    # ------------------------------------------------------------------ helpers
    def render(request, name, status=200, **ctx):
        user = ctx.pop("user", None)
        csrf = request.session.setdefault("csrf", secrets.token_urlsafe(24))
        flash = request.session.pop("flash", None)
        html = env.get_template(name).render(user=user, csrf=csrf, flash=flash, demo=SETTINGS.demo, ai_mode=SETTINGS.ai_mode,
                                             model_mode=SETTINGS.model_mode, model_name=SETTINGS.model_name, tool_mode=SETTINGS.tool_mode, **ctx)
        return HTMLResponse(html, status_code=status)

    def current(request):
        uid = request.session.get("uid")
        if not uid:
            return None
        with tx() as c:
            u = services.get_user(c, uid)
            if not u or u["status"] != "ACTIVE":
                request.session.clear()
                return None
            u["rights"] = services.rights(c, uid)
        return u

    def back(url, msg=None, kind="ok", request=None):
        if request is not None and msg:
            request.session["flash"] = {"kind": kind, "text": msg}
        return RedirectResponse(url, status_code=303)

    def check_csrf(request, token):
        if not token or not secrets.compare_digest(token, request.session.get("csrf", "")):
            raise Forbidden("CSRF")

    def login_redirect():
        return RedirectResponse("/login", status_code=303)

    @app.exception_handler(Forbidden)
    async def forbidden(request: Request, exc: Forbidden):
        return render(request, "error.html", status=403, user=current(request), title="Доступ запрещён",
                      message="Операция отклонена: неверный или отсутствующий токен формы." if str(exc) == "CSRF" else str(exc))

    # ------------------------------------------------------------------ login
    @app.get("/login", response_class=HTMLResponse)
    def login_form(request: Request):
        with tx() as c:
            users = rows(c, "SELECT u.login, u.user_id, u.role_code, u.status FROM app_user u ORDER BY u.user_id")
        return render(request, "login.html", users=users)

    @app.post("/login")
    def login(request: Request, login: str = Form(...), password: str = Form(...), csrf: str = Form("")):
        check_csrf(request, csrf)
        try:
            u = services.authenticate(login, password)
        except Refused as e:
            request.session["flash"] = {"kind": "err", "text": e.message}
            return login_redirect()
        request.session.clear()
        request.session["uid"] = u["user_id"]
        return RedirectResponse("/", status_code=303)

    @app.post("/logout")
    def logout(request: Request, csrf: str = Form("")):
        check_csrf(request, csrf)
        request.session.clear()
        return login_redirect()

    if SETTINGS.demo:
        @app.get("/demo-login/{login}")
        def demo_login(request: Request, login: str, next: str = "/"):
            """DEMO ONLY (AW_DEMO=1, for screenshots by headless Chrome): log in a synthetic user without a password."""
            with tx() as c:
                u = one(c, "SELECT * FROM app_user WHERE login = :l AND status = 'ACTIVE'", l=login)
                if not u:
                    raise Forbidden("Нет такой активной учётной записи.")
                audit.write(c, "app_user", u["user_id"], "LOGIN", actor=u["user_id"], reason="demo login (AW_DEMO=1)")
            request.session.clear()
            request.session["uid"] = u["user_id"]
            return RedirectResponse(local_url(next), status_code=303)

    # ------------------------------------------------------------------ 1 dashboard
    @app.get("/", response_class=HTMLResponse)
    def dashboard(request: Request):
        user = current(request)
        if not user:
            return login_redirect()
        with tx() as c:
            counts = rows(c, "SELECT status, count(*) AS n FROM product GROUP BY status")
            products = rows(c, "SELECT p.product_id, p.status, p.serial_number, w.order_number, w.production_type FROM product p "
                               "JOIN work_order w ON w.work_order_id = p.work_order_id ORDER BY (p.status = 'COMPLETED'), p.product_id")
            reqs = rows(c, "SELECT r.diag_request_id, r.product_id, r.requested_at, "
                           "(SELECT x.outcome FROM diagnostic_recommendation x WHERE x.diag_request_id = r.diag_request_id AND x.source = 'AI') AS ai_outcome, "
                           "(SELECT count(*) FROM recommendation_decision d JOIN diagnostic_recommendation y ON y.recommendation_id = d.recommendation_id "
                           " WHERE y.diag_request_id = r.diag_request_id) AS decided "
                           "FROM diagnostic_recommendation r WHERE r.source = 'FALLBACK' ORDER BY r.requested_at DESC LIMIT 8")
            ai_on = gateway.param(c, "AI_ENABLED", "0") == "1"
            timeout = gateway.param(c, "AI_TIMEOUT_S", "15")
            max_calls = gateway.param(c, "AI_MAX_TOOL_CALLS", "4")
            chain_ok, chain_n, _ = audit.verify_chain(c)
            defects = one(c, "SELECT count(*) AS n FROM confirmed_defect WHERE cancellation_id IS NULL AND stage = 'FINAL'")["n"]
        return render(request, "dashboard.html", user=user, counts={r["status"]: r["n"] for r in counts}, products=products, reqs=reqs,
                      ai_on=ai_on, demo_profile=SETTINGS.profile == "demonstration", timeout=timeout, max_calls=max_calls, chain_ok=chain_ok, chain_n=chain_n, defects=defects)

    # ------------------------------------------------------------------ 2 product and final test
    def product_ctx(c, pid):
        p = services.product(c, pid)
        if not p:
            return None
        comp = services.composition(c, pid)
        attempts = rows(c, "SELECT * FROM final_test_attempt WHERE product_id = :p ORDER BY attempt_no, recorded_at", p=pid)
        cur = services.current_attempt(c, pid)
        findings = rows(c, "SELECT f.*, (SELECT d.defect_id FROM confirmed_defect d WHERE d.finding_id = f.finding_id AND d.cancellation_id IS NULL) AS defect_id "
                           "FROM diagnostic_finding f WHERE f.product_id = :p ORDER BY f.recorded_at", p=pid)
        defects = rows(c, "SELECT * FROM confirmed_defect WHERE product_id = :p ORDER BY recorded_at", p=pid)
        reqs = rows(c, "SELECT r.diag_request_id, r.requested_at, r.case_version, "
                       "(SELECT x.outcome FROM diagnostic_recommendation x WHERE x.diag_request_id = r.diag_request_id AND x.source = 'AI') AS ai_outcome "
                       "FROM diagnostic_recommendation r WHERE r.product_id = :p AND r.source = 'FALLBACK' ORDER BY r.requested_at DESC", p=pid)
        # Item badges: suspected (proposed, no decision) · accepted for check (decision) · finding · confirmed defect (UI-04 legend)
        badge = {}
        if cur and reqs:
            last = reqs[0]["diag_request_id"]
            v = gateway.request_view(c, last)
            if v and not v["stale"]:
                lists = [r for r in (v["ai"], v["fallback"]) if r and r["shown_to_user"]]
                if not v["decision"]:
                    for r in lists:
                        for cand in r["candidates"]:
                            badge[cand["item_id"]] = "suspected"
                elif v["decision"]["decision"] == "ACCEPT_FOR_CHECK":
                    acc = one(c, "SELECT item_id FROM recommendation_candidate WHERE recommendation_id = :r AND rank = :k",
                              r=v["decision"]["recommendation_id"], k=v["decision"]["accepted_rank"])
                    badge[acc["item_id"]] = "accepted"
        for f in findings:
            if f["checked_item_id"] and not f["cancellation_id"]:
                badge[f["checked_item_id"]] = "finding"
        for d in defects:
            if not d["cancellation_id"]:
                badge[d["item_id"]] = "defect"
        return dict(p=p, comp=comp, attempts=attempts, cur=cur, findings=findings, defects=defects, reqs=reqs, badge=badge,
                    codes=rows(c, "SELECT * FROM test_result_code WHERE status = 'ACTIVE' ORDER BY result_code"))

    @app.get("/products/{pid}", response_class=HTMLResponse)
    def product_page(request: Request, pid: str):
        user = current(request)
        if not user:
            return login_redirect()
        with tx() as c:
            ctx = product_ctx(c, pid)
        if not ctx:
            return render(request, "error.html", status=404, user=user, title="Не найдено", message=f"Изделие {pid} не найдено.")
        return render(request, "product.html", user=user, **ctx)

    def act(request, fn, ok_url, err_url, ok_msg):
        try:
            res = fn()
        except Refused as e:
            if e.code == "FORBIDDEN":
                return render(request, "error.html", status=403, user=current(request), title="Нет права", message=e.message)
            return back(err_url, e.message, "err", request)
        return back(ok_url(res) if callable(ok_url) else ok_url, ok_msg(res) if callable(ok_msg) else ok_msg, "ok", request)

    @app.post("/products/{pid}/attempts")
    def post_attempt(request: Request, pid: str, csrf: str = Form(""), result: str = Form(""), test_step: str = Form(""),
                     result_code: str = Form(""), symptom: str = Form(""), note: str = Form(""), occurred_at: str = Form("")):
        user = current(request)
        if not user:
            return login_redirect()
        check_csrf(request, csrf)
        return act(request, lambda: services.register_attempt(user["user_id"], pid, result, test_step, result_code or None, symptom, note, occurred_at),
                   f"/products/{pid}", f"/products/{pid}", lambda a: f"Попытка {a} зарегистрирована.")

    @app.post("/products/{pid}/recommendations")
    def post_recommendation(request: Request, pid: str, csrf: str = Form(""), scenario: str = Form("")):
        user = current(request)
        if not user:
            return login_redirect()
        check_csrf(request, csrf)
        sc = scenario if (SETTINGS.demo and scenario in harness.SCENARIOS) else None
        return act(request, lambda: gateway.request_recommendation(user["user_id"], pid, scenario=sc),
                   lambda rid: f"/requests/{rid}", f"/products/{pid}", lambda rid: f"Запрос {rid} выполнен.")

    @app.post("/cancel")
    def post_cancel(request: Request, csrf: str = Form(""), table: str = Form(""), target_id: str = Form(""), reason: str = Form(""),
                    back_to: str = Form("/")):
        user = current(request)
        if not user:
            return login_redirect()
        check_csrf(request, csrf)
        url = local_url(back_to)
        return act(request, lambda: services.cancel_record(user["user_id"], table, target_id, reason), url, url,
                   lambda cid: f"Запись {target_id} аннулирована ({cid}).")

    # ------------------------------------------------------------------ 3 recommendation
    @app.get("/requests/{rid}", response_class=HTMLResponse)
    def request_page(request: Request, rid: str):
        user = current(request)
        if not user:
            return login_redirect()
        with tx() as c:
            v = gateway.request_view(c, rid)
            max_calls = gateway.param(c, "AI_MAX_TOOL_CALLS", "4")
        if not v:
            return render(request, "error.html", status=404, user=user, title="Не найдено", message=f"Запрос {rid} не найден.")
        return render(request, "request.html", user=user, v=v, max_calls=max_calls)

    # ------------------------------------------------------------------ 4 human review
    @app.get("/requests/{rid}/review", response_class=HTMLResponse)
    def review_page(request: Request, rid: str, rec: str = "", rank: int = 0, decision: str = "ACCEPT_FOR_CHECK"):
        user = current(request)
        if not user:
            return login_redirect()
        with tx() as c:
            v = gateway.request_view(c, rid)
        if not v:
            return render(request, "error.html", status=404, user=user, title="Не найдено", message=f"Запрос {rid} не найден.")
        recs = {r["recommendation_id"]: r for r in (v["ai"], v["fallback"]) if r}
        r = recs.get(rec)
        cand = next((x for x in (r or {}).get("candidates", []) if x["rank"] == rank), None)
        return render(request, "review.html", user=user, v=v, r=r, cand=cand, decision=decision)

    @app.post("/requests/{rid}/decision")
    def post_decision(request: Request, rid: str, csrf: str = Form(""), rec: str = Form(""), decision: str = Form(""),
                      rank: int = Form(0), comment: str = Form("")):
        user = current(request)
        if not user:
            return login_redirect()
        check_csrf(request, csrf)
        with tx() as c:
            r = one(c, "SELECT product_id FROM diagnostic_recommendation WHERE recommendation_id = :r AND diag_request_id = :q", r=rec, q=rid)
        if not r:
            return back(f"/requests/{rid}", "Рекомендация не относится к этому запросу.", "err", request)
        return act(request, lambda: services.decide(user["user_id"], rec, decision, rank or None, comment),
                   f"/products/{r['product_id']}", f"/requests/{rid}",
                   "Решение записано. Это НЕ дефект: проверьте экземпляр и зарегистрируйте заключение." if decision == "ACCEPT_FOR_CHECK"
                   else "Рекомендация отклонена. Статус изделия, заключения и дефекты не изменены.")

    # ------------------------------------------------------------------ 5 finding
    @app.get("/products/{pid}/finding", response_class=HTMLResponse)
    def finding_page(request: Request, pid: str, item: str = "", rec: str = ""):
        user = current(request)
        if not user:
            return login_redirect()
        with tx() as c:
            ctx = product_ctx(c, pid)
        if not ctx:
            return render(request, "error.html", status=404, user=user, title="Не найдено", message=f"Изделие {pid} не найдено.")
        return render(request, "finding.html", user=user, item=item, rec=rec, **ctx)

    @app.post("/products/{pid}/finding")
    def post_finding(request: Request, pid: str, csrf: str = Form(""), checked_item_id: str = Form(""), checked_unit: str = Form(""),
                     outcome: str = Form(""), evidence: str = Form(""), occurred_at: str = Form(""), confirm_time: str = Form(""),
                     rec: str = Form("")):
        user = current(request)
        if not user:
            return login_redirect()
        check_csrf(request, csrf)
        if confirm_time != "1":
            return back(f"/products/{pid}/finding?item={checked_item_id}&rec={rec}", "Подтвердите время проверки (BR-24).", "err", request)
        return act(request, lambda: services.register_finding(user["user_id"], pid, checked_item_id or None, checked_unit, outcome, evidence,
                                                              occurred_at, rec or None),
                   lambda fid: f"/findings/{fid}/defect" if outcome == "COMPONENT_DEFECT_CONFIRMED" else f"/products/{pid}",
                   f"/products/{pid}/finding?item={checked_item_id}&rec={rec}",
                   lambda fid: f"Заключение {fid} зарегистрировано." + (" Дефект ещё НЕ создан — подтвердите его отдельно (шаг 2)."
                                                                       if outcome == "COMPONENT_DEFECT_CONFIRMED" else ""))

    # ------------------------------------------------------------------ 6 defect confirmation
    @app.get("/findings/{fid}/defect", response_class=HTMLResponse)
    def defect_page(request: Request, fid: str):
        user = current(request)
        if not user:
            return login_redirect()
        with tx() as c:
            f = one(c, "SELECT * FROM diagnostic_finding WHERE finding_id = :f", f=fid)
            if not f:
                return render(request, "error.html", status=404, user=user, title="Не найдено", message=f"Заключение {fid} не найдено.")
            item = one(c, "SELECT i.*, t.name FROM component_item i JOIN item_type t ON t.item_type_code = i.item_type_code WHERE i.item_id = :i",
                       i=f["checked_item_id"] or "")
            d = one(c, "SELECT * FROM confirmed_defect WHERE finding_id = :f AND cancellation_id IS NULL", f=fid)
            p = services.product(c, f["product_id"])
        return render(request, "defect.html", user=user, f=f, item=item, d=d, p=p)

    @app.post("/findings/{fid}/defect")
    def post_defect(request: Request, fid: str, csrf: str = Form("")):
        user = current(request)
        if not user:
            return login_redirect()
        check_csrf(request, csrf)
        return act(request, lambda: services.confirm_defect(user["user_id"], fid), f"/findings/{fid}/defect", f"/findings/{fid}/defect",
                   lambda did: f"Подтверждённый дефект {did} зарегистрирован на основании заключения {fid}.")

    # ------------------------------------------------------------------ 7 agent and tool-call history
    @app.get("/history", response_class=HTMLResponse)
    def history(request: Request):
        user = current(request)
        if not user:
            return login_redirect()
        if user["role_code"] not in HISTORY_ROLES:
            with tx() as c:
                audit.write(c, "audit_log", "-", "REFUSED:FORBIDDEN", actor=user["user_id"], reason="history screen")
            return render(request, "error.html", status=403, user=user, title="Нет права", message="Журнал агента недоступен для вашей роли.")
        with tx() as c:
            ids = [r["diag_request_id"] for r in rows(c, "SELECT diag_request_id FROM diagnostic_recommendation WHERE source = 'FALLBACK' "
                                                         "ORDER BY requested_at DESC LIMIT 20")]
            views = [gateway.request_view(c, i) for i in ids]
            log = rows(c, "SELECT * FROM audit_log ORDER BY audit_id DESC LIMIT 25")
            chain_ok, chain_n, bad = audit.verify_chain(c)
        for e in log:
            e["new"] = json.loads(e["new_value_json"]) if e["new_value_json"] else None
        return render(request, "history.html", user=user, views=views, log=log, chain_ok=chain_ok, chain_n=chain_n, bad=bad)

    return app


app = None


def get_app():
    global app
    if app is None:
        app = create_app()
    return app
