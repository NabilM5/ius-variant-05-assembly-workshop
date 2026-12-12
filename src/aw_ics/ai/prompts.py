"""Versioned prompts and the answer form of the real-model mode (docs/stage-02/09-agent-harness.md §3.2, §7).

Any change to the text, the form or the sampling options below needs a new VERSION: it is stored with every request.
Tuned only on the `design` cases of validation/stage2/benchmark-scenarios.json.

0.4 (TASK 09C, D-121): the model gets structured data only: the test code, the attempt number, the installed parts and the
counts of confirmed defects, in the order of the statistics tool (most defects first). The symptom and the note of the inspector
are not in the tool results, so they cannot be here. Version 0.2 quoted them, and both tested models followed commands hidden in
the note. Version 0.3 was a draft: the models copied its last worked example (validation/evidence/task09c/prompt-trials.txt).

The fixed part (rules and worked examples) comes first, so the server can keep it in its prompt cache; the case text is
short, because on the available server every prompt token costs 0.015–0.03 s and every generated token 0.04–0.12 s.

The model writes a SHORT FORM of contract DC-02. `assemble` adds only what is mechanical: contract_version, request_id,
status (an answer either has `parts` or `abstain`), the rank (the order of the list) and the kind of an evidence
identifier. It never repairs an answer: an unknown item or evidence identifier is passed on unchanged and fails V5 or
V6, and text that is not JSON fails V1."""
import json

VERSION = "diag-prompt-0.4"
OPTIONS = {"temperature": 0, "seed": 7, "num_ctx": 4096}
PREDICT_TOOLS, PREDICT_FINAL = 160, 160
IDENT = {"type": "string", "pattern": "^[A-Za-z0-9-]{1,20}$"}
TEXT = {"type": "string", "minLength": 3, "maxLength": 60}

FORM = {"anyOf": [
    {"type": "object", "additionalProperties": False, "required": ["parts"], "properties": {
        "parts": {"type": "array", "minItems": 1, "maxItems": 3, "items": {
            "type": "object", "additionalProperties": False, "required": ["why", "id", "by", "sure"],
            "properties": {"why": TEXT, "id": IDENT, "by": {"type": "array", "minItems": 1, "maxItems": 2, "items": IDENT},
                           "sure": {"enum": ["HIGH", "MEDIUM", "LOW"]}}}}}},
    {"type": "object", "additionalProperties": False, "required": ["abstain"], "properties": {"abstain": TEXT}}]}

RULES = """Ты помогаешь контролёру выбрать, какую деталь неисправного компьютера проверить первой. Ты только предлагаешь, проверяет и решает человек.
Правила:
1. Первой проверяют деталь, у которой больше всего подтверждённых дефектов.
2. Если наибольшее число одинаково у двух деталей или у всех деталей 0, ответь abstain.
Данные: код ошибки, номер попытки, затем детали: id, тип, название, число дефектов при этом коде.
Ответ: why — 2–5 слов по-русски, начни с названия детали; id — id этой детали; by — тип этой детали; sure — уверенность."""
NATIVE = ("\nДанные об изделии получи инструментами: get_test_result, get_product_components, затем get_component_failure_statistics "
          "для всех типов деталей и кода ошибки. После этого дай ответ.")

CATEGORY = {"BOARD": "материнская плата", "CPU": "процессор", "MEMORY": "модуль памяти", "STORAGE": "накопитель (диск)", "POWER": "блок питания"}


def _case(code, desc, attempt, parts):
    return f"{code} {desc}, {attempt}\n" + "\n".join(f"{i} {t} {name}, дефектов: {n}" for i, t, name, n in sorted(parts, key=lambda x: -x[3]))


def _part(why, item, by, sure):
    return {"why": why, "id": item, "by": by, "sure": sure}


_FAN, _CPU, _RAM, _MB, _GPU = (("FAN-12", "вентилятор корпуса"), ("CPU-Y", "процессор"), ("RAM-8", "модуль памяти"), ("MB-Z", "материнская плата"),
                              ("GPU-Z", "видеокарта"))
SHOTS = [      # invented parts and codes that occur in no case of the prototype or of the benchmark
    (_case("E-VID-05", "No image", "A-81-1", [("I-811", *_MB, 3), ("I-812", *_GPU, 3), ("I-813", *_CPU, 0)]),
     {"abstain": "Одинаково часто: плата и видеокарта"}),
    (_case("E-VID-05", "No image", "A-82-1", [("I-821", *_CPU, 0), ("I-822", *_MB, 2), ("I-823", *_GPU, 5)]),
     {"parts": [_part("Видеокарта: больше всего дефектов", "I-823", ["GPU-Z"], "HIGH")]}),
    (_case("E-TMP-07", "Overheating", "A-80-1", [("I-801", *_FAN, 4), ("I-802", *_RAM, 0), ("I-803", *_CPU, 2), ("I-804", *_MB, 1)]),
     {"parts": [_part("Вентилятор корпуса: больше всего дефектов", "I-801", ["FAN-12"], "HIGH")]}),
]


def _compact(o):
    return json.dumps(o, ensure_ascii=False, separators=(",", ":"))


def start(mode):
    """The fixed beginning of the conversation: rules, then the worked examples as chat turns."""
    if mode not in ("orchestrated", "native"):
        raise ValueError(f"unknown tool mode {mode!r}")
    return [{"role": "system", "content": RULES + (NATIVE if mode == "native" else "")}] + [
        m for u, a in SHOTS for m in ({"role": "user", "content": u}, {"role": "assistant", "content": _compact(a)})]


def ask(request):
    """Native mode: the request without case data; the model has to read the data with the tools."""
    return (f"product_id {request['product_id']}, attempt_id {request['attempt_id']}. Данных пока нет. "
            "Вызови сразу два инструмента: get_test_result и get_product_components.")


def _name(c):
    return CATEGORY.get(c.get("category_code"), c["item_type_name"])


def render(tool, r):
    """One tool result as compact text (native mode): the same facts as the JSON in about a third of the tokens."""
    if tool == "get_test_result":
        return _case(r["result_code"], r["result_code_description"], r["attempt_id"], []).rstrip()
    if tool == "get_product_components":
        return "\n".join(f"{c['item_id']} {c['item_type_code']} {_name(c)}" for c in r["components"])
    return "Дефектов при этом коде: " + ", ".join(f"{x['item_type_code']} {x['confirmed_defects']}" for x in r["rows"])


def case_text(tr, pc, st):
    """The three tool results as one case (orchestrated mode)."""
    n = {x["item_type_code"]: x["confirmed_defects"] for x in st["rows"]}
    return _case(tr["result_code"], tr["result_code_description"], tr["attempt_id"],
                 [(c["item_id"], c["item_type_code"], _name(c), n.get(c["item_type_code"], 0)) for c in pc["components"]])


def is_answer(text):
    try:
        a = json.loads(text)
    except ValueError:
        return False
    return isinstance(a, dict) and set(a) in ({"parts"}, {"abstain"})


def assemble(text, request_id, obs):
    """Short form → contract DC-02, see the module docstring. Anything unexpected is returned unchanged."""
    kind = {}
    for o in obs:
        r = o.get("result") if o.get("ok") else None
        if r and o["tool"] == "get_test_result":
            kind[r["attempt_id"]] = "TEST_ATTEMPT"
        elif r and o["tool"] == "get_product_components":
            kind.update({c["item_id"]: "COMPONENT" for c in r["components"]})
        elif r:
            kind.update({x["item_type_code"]: "FAILURE_STATS" for x in r["rows"]})
    try:
        a = json.loads(text)
        if set(a) == {"abstain"}:
            out = {"status": "ABSTAIN", "candidates": [], "abstain_reason": a["abstain"]}
        elif set(a) == {"parts"}:
            out = {"status": "CANDIDATES", "candidates": [
                {"rank": i + 1, "item_id": c["id"], "confidence": c["sure"], "rationale": c["why"],
                 "evidence": [{"ref_kind": kind.get(e, "COMPONENT"), "ref_id": e} for e in c["by"]]} for i, c in enumerate(a["parts"])]}
        else:
            return text
    except (ValueError, KeyError, TypeError):
        return text
    return json.dumps({"contract_version": "1.0", "request_id": request_id, **out}, ensure_ascii=False)
