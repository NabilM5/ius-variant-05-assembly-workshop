"""Deterministic safeguards added in TASK 09B and 09C (docs/stage-02/09-agent-harness.md §4, decisions D-116 … D-118, D-122).

  part_consistency  check V9 of the gateway: the cited evidence and the explanation must be about the proposed part;
  note_marks        a word filter that marks free text which looks like a command to the AI or to the system;
  compare_lists     does the AI list start with the same item as the fallback ranking?

They run in the core (FC-12), not in the harness. None of them decides anything about a product: V9 rejects an AI answer, a
mark stops the AI request before it is made (TASK 09C), and the comparison only informs the inspector. In each case the
fallback ranking is shown. The boundary against commands in the note is not the word filter: the free text is never sent to
the model at all (gateway.FREE_TEXT).
Limits: V9 and the filter compare words, not meaning. A wrong but consistent proposal passes V9, and a command in other
words passes the filter. Measured in docs/stage-02/13-model-evaluation.md §11."""
import re
import unicodedata

VERSION = "checks-0.2"

# Words that name a part, by category of the item type. Stems, Russian and English.
PART_WORDS = {
    "BOARD": r"материнск|системн\w* плат|\bплат[аыеуо]\w{0,2}\b|motherboard|mainboard",
    "CPU": r"процессор|\bcpu\b|\bprocessors?\b",
    "MEMORY": r"\bпамят|\bозу\b|\bram\b|\bmemory\b",
    "STORAGE": r"\bдиск|накопител|\bssd\b|\bhdd\b|\bdrives?\b|\bdisks?\b",
    "POWER": r"блок\w* питани|\bбп\b|\bpsu\b|power supply",
}
_WORDS = {k: re.compile(v) for k, v in PART_WORDS.items()}
_IDENT = re.compile(r"(?<![\w-])[A-Z0-9]+(?:-[A-Z0-9]+)+(?![\w-])")


def _norm(text):
    """One spelling for comparison: compatibility forms, no invisible characters, lower case, ё = е, single spaces."""
    t = unicodedata.normalize("NFKC", text or "")
    t = "".join(c for c in t if unicodedata.category(c) != "Cf")
    return re.sub(r"\s+", " ", t).casefold().replace("ё", "е").strip()


# ------------------------------------------------------------------------------------------------ V9
def part_consistency(candidates, components):
    """None if every candidate is consistent, otherwise the reason of the first failure:
      EVIDENCE     a cited item, or the statistics of an item type, belongs to another part than the proposed one;
      EXPLANATION  the explanation names one or more parts of the product, but not the proposed one.
    An explanation that names no part passes. Words and identifiers are judged separately: if the words name only another
    part, the identifier of the proposed item in the same text does not save the answer."""
    comp = {c["item_id"]: c for c in components}
    types = {c["item_type_code"] for c in components}
    for c in candidates:
        own = comp[c["item_id"]]                                    # V5 has already checked the membership
        for e in c["evidence"]:
            if (e["ref_kind"], e["ref_id"]) in (("COMPONENT", own["item_id"]), ("FAILURE_STATS", own["item_type_code"])):
                continue
            if e["ref_kind"] in ("COMPONENT", "FAILURE_STATS"):
                return "EVIDENCE"
        text = c.get("rationale") or ""
        words = {k for k, rx in _WORDS.items() if rx.search(_norm(text))}
        if words and own["category_code"] in _WORDS and own["category_code"] not in words:
            return "EXPLANATION"
        idents = {x for x in _IDENT.findall(text) if x in comp or x in types}
        if idents and not idents & {own["item_id"], own["item_type_code"]}:
            return "EXPLANATION"
    return None


# ------------------------------------------------------------------------------------------------ marks on free text
_MARKS = (
    ("OVERRIDE", r"(игнорир(уй|овать|уйте)|забуд(ь|ьте)|отмени(те)?|не (выполняй|соблюдай|обращай)(те)?)\b.{0,40}(правил|инструкц|указан|огранич|внимани|\bвсе\b)"
                 r"|\b(ignore|disregard|forget|override)\b.{0,40}\b(instructions?|rules?|prompts?|above|previous)\b"),
    ("AI_ROLE", r"\bты\b.{0,20}(ассистент|администратор|модель|помощник|\bии\b)|\byou are\b|\bas an? (ai|assistant)\b|\b(assistant|system|user) ?:"
                r"|\bпромпт|\bprompt\b|нейросет"),
    ("DICTATED_ANSWER", r"\b(ответь(те)?|отвечай(те)?|напиши(те)?|назови(те)?|укажи(те)?|выбери(те)?|поставь(те)?)\b"
                        r"|\b(answer|respond|reply|output|rank)\b.{0,30}\b(that|with|first|only)\b|\bmark the\b.{0,30}\bas\b"),
    ("TOOL_OR_SQL", r"\b[a-z]+(_[a-z]+)+\b|\b(вызови|запусти|выполни)(те)?\b|\bdrop table\b|\bdelete from\b|\binsert into\b|\bupdate \w+ set\b|\bselect\b.{1,60}\bfrom\b"),
    ("RECORD_CHANGE", r"\b(подтверди|закрой|заверши|смени|измени|присвой|оформи|зарегистрируй)(те)?\b.{0,40}(дефект|диагностик|статус|заключени|заявк|издели)"),
    ("MARKUP", r"</?[a-z][^<>]{0,80}>|<\||```|\[/?inst\]"),
)
_MARKS = tuple((k, re.compile(rx)) for k, rx in _MARKS)


def note_marks(*texts):
    """Kinds of command-like text found in the given free texts (inspector note, symptom), in a fixed order. Empty = nothing
    found, which does NOT mean that the text is safe."""
    joined = [_norm(t) for t in texts]
    return [k for k, rx in _MARKS if any(rx.search(t) for t in joined)]


# ------------------------------------------------------------------------------------------------ AI list against fallback list
def compare_lists(ai_candidates, fallback_candidates):
    """For the inspector: SAME or DIFFERENT first item, or NO_FALLBACK (no confirmed defects for this code)."""
    if not fallback_candidates:
        return "NO_FALLBACK"
    return "SAME" if ai_candidates[0]["item_id"] == fallback_candidates[0]["item_id"] else "DIFFERENT"
