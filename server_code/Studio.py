"""The Clinic (#studio): rule-based margin notes on the four documents a strategy and innovation lead writes.

Kinds: "case" (business case), "rfp" (RFP response outline), "onepager" (executive one-pager), "agenda" (workshop
agenda); every kind is a set of text fields (redpen.fields). The rules live in client_code/redpen.py (pure Python,
shared): the browser marks a draft instantly and "My own" mode never calls the server. Practice briefs are BRIEFS in
content_en_days.py (English class) and content_fr_days.py (French class, ids "fr-..."): a fictional situation, a weak
first draft and a model answer (shown only after a member saves their version). save_studio_doc rescores what it
stores with the same rules in the brief's language, so a tampered score is ignored. +10 XP the first time a doc earns
a B or better. tools/testing/test_server.py checks every start grades D and every model A or B.

Table studio_docs: user, kind, brief, title, doc (obj: {"kind", "brief", "lang", "fields": {field: text}}), score,
grade, created, updated, xp_awarded, is_demo. Only the owner can list, open or delete their docs.
"""
import anvil.server
import anvil.tables as tables
from anvil.tables import app_tables

from . import common as C
from . import Curriculum as K
from . import redpen
from . import content_en_days as _EN

try:
    from . import content_fr_days as _FR
except ImportError:  # the French class isn't written yet
    _FR = None

MAX_DOCS = 60
XP_FIRST_B = 10
LANGS = ("en", "fr")


def _briefs(lang):
    mod = _FR if lang == "fr" else _EN
    out = []
    for b in (getattr(mod, "BRIEFS", None) or []) if mod else []:
        if b.get("kind") in redpen.KINDS:
            out.append(dict(b, lang=lang))
    return out


BRIEFS = {"en": _briefs("en"), "fr": _briefs("fr")}
BRIEF_BY_ID = {}
for _lang_key in LANGS:
    for _b in BRIEFS[_lang_key]:
        BRIEF_BY_ID[_b["id"]] = _b


def _lang(value):
    return "fr" if value == "fr" else "en"


def _t(lang, en, fr):
    return fr if lang == "fr" else en


def brief_public(b, with_model=False):
    m = K.MODULES.get(b["module"])
    out = {"id": b["id"], "kind": b["kind"], "lang": b["lang"], "title": b["title"], "situation": b["situation"],
           "ask": b["ask"], "start": redpen.clean(b["kind"], b["start"]), "module": b["module"],
           "module_title": m["title"] if m else "", "kind_title": redpen.kind_title(b["kind"], b["lang"])}
    if with_model:
        out["model"] = redpen.clean(b["kind"], b["model"])
        out["model_result"] = redpen.grade(b["kind"], b["model"], b["lang"])
    return out


def _fields_of(row):
    doc = row["doc"] or {}
    return doc.get("fields") if isinstance(doc.get("fields"), dict) else doc


def _lang_of(row):
    doc = row["doc"] or {}
    b = BRIEF_BY_ID.get(row["brief"])
    return _lang(doc.get("lang") or (b["lang"] if b else "en"))


def _doc_public(row, full=False):
    lang = _lang_of(row)
    out = {"id": row.get_id(), "kind": row["kind"], "brief": row["brief"], "lang": lang, "title": row["title"],
           "kind_title": redpen.kind_title(row["kind"], lang), "score": int(row["score"] or 0), "grade": row["grade"],
           "updated": C.iso(row["updated"]), "created": C.iso(row["created"])}
    if full:
        out["doc"] = redpen.clean(row["kind"], _fields_of(row))
        b = BRIEF_BY_ID.get(row["brief"])
        out["brief_data"] = brief_public(b, with_model=True) if b else None
    return out


def _own(doc_id, me):
    row = C.row_by_id(app_tables.studio_docs, doc_id)
    if row is None or row["user"] != me:
        return None
    return row


@anvil.server.callable
def get_studio_briefs(lang="en"):
    """Public: the practice briefs of one class (situation, ask, the draft to red-pen), without their model answers."""
    return {"briefs": [brief_public(b) for b in BRIEFS[_lang(lang)]]}


@anvil.server.callable(require_user=True)
def save_studio_doc(doc_id, brief_id, doc, title=None, client_day=None):
    """Save (or update) the member's practice doc for a brief. Rescored here in the brief's language; returns the
    model answer too."""
    me = C.require_user()
    b = BRIEF_BY_ID.get(brief_id)
    if b is None:
        return C.fail("That practice brief doesn't exist.")
    kind, lang = b["kind"], b["lang"]
    clean = redpen.clean(kind, doc)
    if clean == redpen.clean(kind, b["start"]):
        return C.fail(_t(lang, "That's still the first draft. Rewrite it first, then save.",
                         "C'est encore la première ébauche. Réécrivez-la d'abord, puis enregistrez."))
    if C.rate_limited("studio_save", 40, 3600):
        return C.fail(_t(lang, "That's a lot of saves in one hour. Take a break and come back.",
                         "Beaucoup d'enregistrements en une heure. Prenez une pause et revenez."))
    result = redpen.grade(kind, clean, lang)
    title = C.text(title, 120) or b["title"]
    row = _own(doc_id, me) if doc_id else None
    if doc_id and row is None:
        return C.fail(_t(lang, "That document isn't yours, or it was deleted.",
                         "Ce document n'est pas à vous, ou il a été supprimé."))
    stored = {"kind": kind, "brief": brief_id, "lang": lang, "fields": clean}
    if row is None:
        if len(app_tables.studio_docs.search(user=me)) >= MAX_DOCS:
            return C.fail(_t(lang, "You have %d saved documents. Delete a few first.",
                             "Vous avez %d documents enregistrés. Supprimez-en quelques-uns d'abord.") % MAX_DOCS)
        row = app_tables.studio_docs.add_row(user=me, kind=kind, brief=brief_id, title=title, doc=stored,
                                             score=result["score"], grade=result["grade"], created=C.now(),
                                             updated=C.now(), xp_awarded=False, is_demo=False)
    else:
        row.update(kind=kind, brief=brief_id, title=title, doc=stored, score=result["score"], grade=result["grade"],
                   updated=C.now())
    gained = 0
    if redpen.passing(result) and not row["xp_awarded"]:
        from .Learning import add_xp, today
        row["xp_awarded"] = True
        add_xp(me, XP_FIRST_B, today(client_day))
        gained = XP_FIRST_B
    return C.ok(doc=_doc_public(row, full=True), result=result, xp_gained=gained)


@anvil.server.callable(require_user=True)
def list_studio_docs(lang=None):
    """The member's saved practice docs, newest first; lang "en" | "fr" keeps one class's docs (None = all)."""
    me = C.require_user()
    rows = app_tables.studio_docs.search(tables.order_by("updated", ascending=False), user=me)
    items = [_doc_public(r) for r in rows]
    if lang in LANGS:
        items = [d for d in items if d["lang"] == lang]
    return {"items": items}


@anvil.server.callable(require_user=True)
def get_studio_doc(doc_id):
    me = C.require_user()
    row = _own(doc_id, me)
    if row is None:
        return C.fail("That document isn't yours, or it was deleted.")
    return C.ok(doc=_doc_public(row, full=True))


@anvil.server.callable(require_user=True)
def delete_studio_doc(doc_id):
    me = C.require_user()
    row = _own(doc_id, me)
    if row is None:
        return C.fail("That document isn't yours, or it was deleted.")
    row.delete()
    return C.ok()
