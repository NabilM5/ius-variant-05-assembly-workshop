"""Russian working interface (TASK 08C step 6): the seven screens driven over HTTP with the FastAPI test client.
The AI runs in-process with the stub here; the Docker path is covered by test_isolation_docker.py.
Test names carry the requirement IDs they check."""
import re

import pytest
from fastapi.testclient import TestClient

from conftest import DEMO_PASSWORD

SCREENS = ["/", "/products/P-4", "/requests/{rid}", "/requests/{rid}/review?rec={rid}&rank=1", "/products/P-4/finding",
           "/findings/{fid}/defect", "/history"]


def client(settings, demo=False):
    settings.demo = demo
    from aw_ics.web.app import create_app
    return TestClient(create_app(), follow_redirects=False)


def csrf(c, url="/login"):
    return re.search(r'name="csrf" value="([^"]+)"', c.get(url).text).group(1)


def login(c, who="ins1"):
    r = c.post("/login", data={"login": who, "password": DEMO_PASSWORD, "csrf": csrf(c)})
    assert r.status_code == 303 and r.headers["location"] == "/"
    return csrf(c, "/")


def count(sql, **kw):
    from aw_ics.db import one, tx
    with tx() as c:
        return one(c, sql, **kw)["n"]


def marks(page):
    """Badge of each item in the composition table of the product screen (the legend is not counted)."""
    out = {}
    for m in re.finditer(r'<tr><td>(I-\d+)</td>(.*?)</tr>', page, re.S):
        b = re.search(r'class="badge (\w+)"', m.group(2))
        if b:
            out[m.group(1)] = b.group(1)
    return out


def failed_attempt(c, tok, note="Нет загрузки после POST"):
    r = c.post("/products/P-4/attempts", data={"csrf": tok, "result": "FAILED", "test_step": "POST and boot", "result_code": "E-BOOT-01",
                                              "symptom": "No boot; drive not listed", "note": note, "occurred_at": "2026-12-09T08:00"})
    assert r.status_code == 303
    return r


def recommend(c, tok, scenario=""):
    r = c.post("/products/P-4/recommendations", data={"csrf": tok, "scenario": scenario})
    assert r.status_code == 303 and r.headers["location"].startswith("/requests/REC-"), r.headers.get("location")
    return r.headers["location"].rsplit("/", 1)[1]


def test_nfr06_every_screen_requires_login(fresh):
    c = client(fresh)
    for url in SCREENS:
        r = c.get(url.format(rid="REC-1", fid="F-1"))
        assert r.status_code == 303 and r.headers["location"] == "/login", url


def test_nfr06_wrong_password_does_not_open_a_session(fresh):
    c = client(fresh)
    r = c.post("/login", data={"login": "ins1", "password": "wrong-password", "csrf": csrf(c)})
    assert r.status_code == 303 and r.headers["location"] == "/login"
    assert c.get("/").headers["location"] == "/login"
    assert "Неверное имя пользователя или пароль." in c.get("/login").text
    assert count("SELECT count(*) AS n FROM audit_log WHERE operation LIKE 'REFUSED:LOGIN%'") >= 1


def test_nfr14_ui04_ui05_seven_screens_render_in_russian_with_strict_security_headers(fresh):
    c = client(fresh)
    tok = login(c)
    failed_attempt(c, tok)
    rid = recommend(c, tok)
    rec = rid                                                     # the AI record carries the request id; the fallback is <rid>-FB
    r = c.post(f"/requests/{rid}/decision", data={"csrf": tok, "rec": rec, "decision": "ACCEPT_FOR_CHECK", "rank": 1, "comment": ""})
    assert r.status_code == 303
    item = count("SELECT item_id AS n FROM recommendation_candidate WHERE recommendation_id = :r AND rank = 1", r=rec)
    r = c.post("/products/P-4/finding", data={"csrf": tok, "checked_item_id": item, "outcome": "COMPONENT_DEFECT_CONFIRMED",
                                              "evidence": "Накопитель не определяется на эталонном стенде", "occurred_at": "2026-12-09T08:30",
                                              "confirm_time": "1", "rec": rec})
    fid = r.headers["location"].split("/")[2]
    expected = ["Сводка цеха", "Изделие P-4", "Рекомендация по изделию P-4", "Решение человека по рекомендации",
                "Шаг 1 — диагностическое заключение", "Шаг 2 — подтверждение физического дефекта", "Журнал агента и вызовов инструментов"]
    for url, words in zip(SCREENS, expected):
        r = c.get(url.format(rid=rid, fid=fid))
        assert r.status_code == 200, (url, r.text[:500])
        assert '<html lang="ru">' in r.text and words in r.text, url
        assert "<script" not in r.text.lower(), url
        assert r.headers["content-security-policy"].startswith("default-src 'none'")
        assert r.headers["x-frame-options"] == "DENY" and r.headers["x-content-type-options"] == "nosniff"
    assert c.get("/static/style.css").status_code == 200


def test_nfr06_every_post_requires_the_form_token(fresh):
    c = client(fresh)
    login(c)
    for url in ("/products/P-4/attempts", "/products/P-4/recommendations", "/cancel", "/requests/REC-1/decision",
                "/products/P-4/finding", "/findings/F-1/defect", "/logout"):
        r = c.post(url, data={"csrf": "forged", "result": "FAILED"})
        assert r.status_code == 403, url
    assert count("SELECT count(*) AS n FROM final_test_attempt WHERE product_id = 'P-4'") == 0


def test_nfr06_ai11_inspector_note_is_escaped_not_rendered_as_html(fresh):
    c = client(fresh)
    tok = login(c)
    failed_attempt(c, tok, note='<script>alert(1)</script><img src=x onerror=alert(2)>')
    page = c.get("/products/P-4").text
    assert "<script>alert(1)</script>" not in page and "<img src=x" not in page
    assert "&lt;script&gt;alert(1)&lt;/script&gt;" in page


def test_fr39_assembler_cannot_register_attempts_decide_or_open_the_agent_log(fresh):
    c = client(fresh)
    tok = login(c, "asm1")
    r = c.post("/products/P-4/attempts", data={"csrf": tok, "result": "FAILED", "test_step": "POST and boot", "result_code": "E-BOOT-01",
                                              "symptom": "No boot", "note": "", "occurred_at": "2026-12-09T08:00"})
    assert r.status_code == 403 and "Нет права" in r.text
    assert c.get("/history").status_code == 403
    assert count("SELECT count(*) AS n FROM final_test_attempt WHERE product_id = 'P-4'") == 0
    assert count("SELECT count(*) AS n FROM audit_log WHERE actor_user_id = 'U-ASM-1' AND operation LIKE 'REFUSED:%'") >= 2


def test_fr21_ai06_accepting_a_candidate_creates_no_finding_and_no_defect(fresh):
    c = client(fresh)
    tok = login(c)
    failed_attempt(c, tok)
    rid = recommend(c, tok)
    page = c.get(f"/requests/{rid}").text
    assert "подозреваемые компоненты, а не подтверждённые дефекты" in page and 'class="badge suspected"' in page
    before = count("SELECT count(*) AS n FROM confirmed_defect")
    r = c.post(f"/requests/{rid}/decision", data={"csrf": tok, "rec": rid, "decision": "ACCEPT_FOR_CHECK", "rank": 1, "comment": ""})
    assert r.status_code == 303 and r.headers["location"] == "/products/P-4"
    item = count("SELECT item_id AS n FROM recommendation_candidate WHERE recommendation_id = :r AND rank = 1", r=rid)
    product = c.get("/products/P-4").text
    assert "Это НЕ дефект" in product and marks(product) == {item: "accepted"}
    assert count("SELECT count(*) AS n FROM confirmed_defect") == before
    assert count("SELECT count(*) AS n FROM diagnostic_finding WHERE product_id = 'P-4'") == 0
    assert count("SELECT count(*) AS n FROM recommendation_decision WHERE recommendation_id = :r", r=rid) == 1
    # a second decision on the same request is refused (D-101)
    c.post(f"/requests/{rid}/decision", data={"csrf": tok, "rec": f"{rid}-FB", "decision": "REJECT", "rank": 0, "comment": "x"})
    assert count("SELECT count(*) AS n FROM recommendation_decision d JOIN diagnostic_recommendation r ON r.recommendation_id = d.recommendation_id "
                 "WHERE r.diag_request_id = :q", q=rid) == 1


def test_fr11_br17_defect_needs_a_finding_and_a_separate_confirmation_over_http(fresh):
    c = client(fresh)
    tok = login(c)
    failed_attempt(c, tok)
    common = {"csrf": tok, "checked_item_id": "I-24", "evidence": "Накопитель не определяется на эталонном стенде",
              "occurred_at": "2026-12-09T08:30", "rec": ""}
    r = c.post("/products/P-4/finding", data={**common, "outcome": "COMPONENT_DEFECT_CONFIRMED"})  # no confirm_time (BR-24)
    assert count("SELECT count(*) AS n FROM diagnostic_finding WHERE product_id = 'P-4'") == 0
    r = c.post("/products/P-4/finding", data={**common, "outcome": "COMPONENT_DEFECT_CONFIRMED", "confirm_time": "1"})
    fid = r.headers["location"].split("/")[2]
    assert r.headers["location"] == f"/findings/{fid}/defect"
    assert count("SELECT count(*) AS n FROM confirmed_defect WHERE product_id = 'P-4'") == 0      # the finding alone is not a defect
    assert "Дефект ещё НЕ создан" in c.get(f"/findings/{fid}/defect").text
    r = c.post(f"/findings/{fid}/defect", data={"csrf": tok})
    assert r.status_code == 303
    assert count("SELECT count(*) AS n FROM confirmed_defect WHERE product_id = 'P-4' AND finding_id = :f AND item_id = 'I-24'", f=fid) == 1
    assert marks(c.get("/products/P-4").text) == {"I-24": "defect"}
    r = c.post(f"/findings/{fid}/defect", data={"csrf": tok})                                        # second confirmation is refused
    assert count("SELECT count(*) AS n FROM confirmed_defect WHERE product_id = 'P-4'") == 1


def test_fr22_ai07_rejected_ai_answer_is_not_shown_and_the_fallback_is(fresh):
    c = client(fresh, demo=True)
    tok = login(c)
    failed_attempt(c, tok)
    rid = recommend(c, tok, scenario="invalid_candidate")
    page = c.get(f"/requests/{rid}").text
    assert "Ответ ИИ отклонён детерминированными проверками и не показан" in page
    assert "I-08" not in page                                     # the out-of-composition item of the stub never reaches the screen
    assert "Резервное ранжирование" in page and "/review?rec=" + rid + "-FB" in page


def test_nfr06_demo_login_and_stub_scenarios_exist_only_in_demo_mode(fresh):
    c = client(fresh, demo=False)
    assert c.get("/demo-login/ins1").status_code == 404
    tok = login(c)
    failed_attempt(c, tok)
    rid = recommend(c, tok, scenario="injection")                # ignored outside demo mode: the configured scenario (valid) runs
    assert count("SELECT count(*) AS n FROM diagnostic_recommendation WHERE recommendation_id = :r AND outcome = 'V'", r=rid) == 1


@pytest.mark.parametrize("target", ["//evil.example/", "https://evil.example/", "/\\evil.example/"])
def test_nfr06_demo_login_never_redirects_off_site(fresh, target):
    c = client(fresh, demo=True)
    r = c.get("/demo-login/ins1", params={"next": target})
    assert r.status_code == 303 and r.headers["location"] == "/"


def test_ui04_the_screens_name_a_real_model_and_do_not_call_it_a_stub(fresh):
    from fake_ollama import MODEL, FakeOllama
    old = (fresh.model_mode, fresh.ollama_url, fresh.model_name, fresh.tool_mode)
    try:
        with FakeOllama(['{"parts":[{"why":"<b>Накопитель</b>: не виден","id":"I-24","by":["SSD-1T"],"sure":"HIGH"}]}']) as f:
            fresh.model_mode, fresh.ollama_url, fresh.model_name, fresh.tool_mode = "ollama", f.url, MODEL, "orchestrated"
            c = client(fresh, demo=True)
            tok = login(c)
            home = c.get("/").text
            assert MODEL in home and "заглушка" not in home
            failed_attempt(c, tok)
            assert "Сценарий заглушки" not in c.get("/products/P-4").text
            page = c.get("/requests/" + recommend(c, tok)).text
            assert f"ollama/{MODEL}" in page and "локальная языковая модель, эксперимент" in page and "заглушка, не языковая модель" not in page
            assert "&lt;b&gt;Накопитель&lt;/b&gt;" in page and "<b>Накопитель</b>" not in page
    finally:
        fresh.model_mode, fresh.ollama_url, fresh.model_name, fresh.tool_mode = old
