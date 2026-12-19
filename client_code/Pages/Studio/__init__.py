import json

import anvil.media
import anvil.server
import anvil.js
from anvil import *
from anvil.js import window

from ._anvil_designer import StudioTemplate
from ... import px, redpen, router, state
from ...Items.StudioField import StudioField


def _lang():
    """The class this browser is taking: 'en' or 'fr' (state.lang, with a default while it's being added)."""
    fn = getattr(state, "lang", None)
    return "fr" if fn is not None and fn() == "fr" else "en"


def _t(en, fr):
    return fr if _lang() == "fr" else en


class Studio(StudioTemplate):
    """#studio: the Clinic. Rule-based margin notes (client_code/redpen.py, the same rules the server uses) on a
    business case, an RFP response outline, an executive one-pager or a workshop agenda.
      #studio                    practice briefs of this class (get_studio_briefs(lang)), "My own" kinds, saved docs
      #studio/own/<kind>         My own: drafts live in this browser (UI.store) and NOTHING is sent to the server
      #studio/practice/<brief>   a practice brief: write, red-pen (in the browser), Save (members) -> the model answer
      #studio/doc/<id>           a saved practice doc (owner only, get_studio_doc)
    The field editors are a RepeatingPanel of Items/StudioField built from redpen.fields(kind, lang). English UI text
    lives in the template and here; tools/lang/studio.json holds its French. Notes, field labels and briefs arrive
    already in the class's language (marked data-il-skip in the templates)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self._lang = _lang()
        self._mode, self._kind, self._brief, self._doc_id = "", "case", None, None
        self._result = None
        self.docs_panel.add_event_handler("x-delete", self._delete_doc)
        state.set_control_attr(self.title_box, "maxlength", "120")
        state.set_control_attr(self.title_box, "aria-label", "Save as")
        self.dom_nodes["signin_link"].addEventListener("click", anvil.js.report_exceptions(self._signin_click))
        args = list(args or [])
        if not args:
            self._index()
        elif args[0] == "own" and len(args) > 1 and args[1] in redpen.KINDS:
            self._open_own(args[1])
        elif args[0] == "practice" and len(args) > 1:
            self._open_practice(args[1])
        elif args[0] == "doc" and len(args) > 1:
            self._open_doc(args[1])
        else:
            self._index()

    # ---- views
    def _show(self, view):
        self.index_part.visible = view == "index"
        self.edit_part.visible = view == "edit"
        self.missing_part.visible = view == "missing"

    def _index(self):
        self.hero.set(fig="studio", title="The Clinic",
                      lead="Write a business case, an RFP response, an executive one-pager or a workshop agenda and get "
                           "sourced margin notes in a second: no baseline, no do-nothing option, payback with no months, "
                           "risks with no mitigation, agendas that don't add up. Rule-based, so it's instant and nothing "
                           "goes to an AI.",
                      meta=[["pen", "Four document types"], ["lock", "My own mode stays in your browser"],
                            ["star", "+10 XP for your first B"]])
        briefs = anvil.server.call_s("get_studio_briefs", self._lang)["briefs"]
        self.briefs_panel.items = briefs
        self.briefs_error.visible = not briefs
        me = state.me()
        self.mine_part.visible = bool(me)
        if me:
            self._load_docs()
        self._show("index")

    def _load_docs(self):
        docs = anvil.server.call_s("list_studio_docs", self._lang)["items"]
        self.docs_panel.items = docs
        self.no_docs.visible = not docs
        self.docs_panel.visible = bool(docs)

    def _setup_editor(self, kind, mode):
        self._kind, self._mode = kind, mode
        self.local_note.visible = mode == "own"
        self.kinds_nav.visible = mode == "own"
        nodes = {"case": self.dom_nodes["kind_case"], "rfp": self.dom_nodes["kind_rfp"],
                 "onepager": self.dom_nodes["kind_onepager"], "agenda": self.dom_nodes["kind_agenda"]}
        for k, node in nodes.items():
            node.className = "on" if k == kind else ""
            if k == kind:
                node.setAttribute("aria-current", "page")
            else:
                node.removeAttribute("aria-current")
        me = state.me()
        practice = mode in ("practice", "doc")
        self.brief_box.visible = practice
        self.save_button.visible = practice and bool(me)
        self.dom_nodes["signin_link"].hidden = not (practice and not me)
        self.clear_button.visible = mode == "own"
        self.model_box.visible = False
        self._result = None
        self._draw_result()
        self._show("edit")

    def _kind_title(self, kind=None):
        return redpen.kind_title(kind or self._kind, self._lang)

    def _open_own(self, kind):
        name = self._kind_title(kind)
        if name[1:2].islower():  # "Business case" -> "business case", but "RFP response outline" stays
            name = name[:1].lower() + name[1:]
        self.hero.set(fig="studio", title=_t("Your own ", "Votre ") + name,
                      crumbs=[["#studio", "The Clinic"], [None, "My own"]],
                      lead="Paste or write your real document. It's saved in this browser only, and marked in the "
                           "browser too.")
        self._setup_editor(kind, "own")
        saved = self._local_get("own_" + kind)
        self._fill(saved.get("doc") if saved else redpen.blank(kind), (saved or {}).get("title") or "")
        if saved and saved.get("doc"):
            self._pen()

    def _open_practice(self, brief_id):
        briefs = anvil.server.call_s("get_studio_briefs", "fr" if brief_id.startswith("fr-") else "en")["briefs"]
        b = None
        for x in briefs:
            if x["id"] == brief_id:
                b = x
        if b is None:
            self._missing("That practice brief doesn't exist")
            return
        self._brief = b
        self._lang = b.get("lang") or self._lang
        self.hero.set(fig="studio", title=b["title"], crumbs=[["#studio", "The Clinic"], [None, "Practice brief"]],
                      lead="Red-pen the first draft, rewrite it, then save it to compare with the model answer.",
                      meta=[["pen", b.get("kind_title") or self._kind_title(b["kind"])], ["star", "+10 XP for your first B"]])
        self._setup_editor(b["kind"], "practice")
        self._draw_brief(b)
        saved = self._local_get("practice_" + brief_id)
        if saved and saved.get("doc"):
            self._fill(saved["doc"], saved.get("title") or b["title"])
        else:
            self._fill(b["start"], b["title"])
        self._pen()

    def _open_doc(self, doc_id):
        if not state.me():
            router.remember_after(window.location.hash)
            router.go("auth")
            return
        r = anvil.server.call("get_studio_doc", doc_id)
        if not r.get("ok"):
            self._missing("That document isn't here")
            return
        d = r["doc"]
        b = d.get("brief_data")
        self._doc_id = d["id"]
        self._brief = b
        self._lang = d.get("lang") or self._lang
        self.hero.set(fig="studio", title=d["title"], crumbs=[["#studio", "The Clinic"], [None, "Saved document"]],
                      meta=[["pen", d.get("kind_title") or self._kind_title(d["kind"])],
                            ["calendar", _t("Saved ", "Enregistré le ") + px.date(d["updated"], "long")]])
        self._setup_editor(d["kind"], "doc")
        if b:
            self._draw_brief(b)
        self._fill(d["doc"], d["title"])
        self._pen()
        if b and b.get("model"):
            self._draw_model(b)

    def _missing(self, head):
        self.hero.set(fig="studio", title="Not found", crumbs=[["#studio", "The Clinic"], [None, "Not found"]])
        px.set_text(self.dom_nodes["missing_head"], head)
        self._show("missing")

    def _draw_brief(self, b):
        n = self.dom_nodes
        px.set_text(n["brief_situation"], b["situation"])
        px.set_text(n["brief_ask"], b["ask"])

    def _draw_model(self, b):
        self.model_box.visible = True
        md = redpen.to_markdown(b["kind"], "Model", b["model"], None, None, self._lang)
        self.model_text.content = md.split("\n", 2)[2]
        mr = b.get("model_result") or redpen.grade(b["kind"], b["model"], self._lang)
        px.set_text(self.dom_nodes["model_grade"], _t("Red pen: %s · %d/100", "Correction : %s · %d/100") % (mr["grade"], mr["score"]))
        self.dom_nodes["model_ch"].setAttribute("href", "#module/" + b["module"])
        px.set_text(self.dom_nodes["model_ch"], _t("Study the module: ", "Étudier le module : ") +
                    (b.get("module_title") or _t("open it", "l'ouvrir")))

    # ---- the document: one StudioField per redpen field
    def _fill(self, doc, title):
        doc = redpen.clean(self._kind, doc or {})
        self.title_box.text = title or ""
        items = []
        for f in redpen.fields(self._kind, self._lang):
            items.append(dict(f, text=doc.get(f["key"]) or ""))
        self.fields_panel.items = items

    def _collect(self):
        doc = {}
        for comp in self.fields_panel.get_components():
            if isinstance(comp, StudioField):
                doc[comp.item["key"]] = comp.value()
        return redpen.clean(self._kind, doc)

    # ---- red pen (in the browser: no server call)
    def _pen(self):
        doc = self._collect()
        self._result = redpen.grade(self._kind, doc, self._lang)
        self._draw_result()
        self._remember(doc)
        return doc

    def _mark_fields(self):
        counts = {}
        if self._result:
            for nt in self._result["notes"]:
                c = counts.setdefault(nt["field"], [0, 0])
                if nt["level"] == "fix":
                    c[0] += 1
                elif nt["level"] == "improve":
                    c[1] += 1
        for comp in self.fields_panel.get_components():
            if isinstance(comp, StudioField):
                c = counts.get(comp.item["key"], [0, 0])
                comp.set_mark(c[0], c[1], bool(self._result))

    def _draw_result(self):
        r = self._result
        n = self.dom_nodes
        self.mark_box.visible = bool(r)
        self.no_notes.visible = not r
        self.notes_panel.visible = bool(r)
        self._mark_fields()
        if not r:
            self.notes_panel.items = []
            return
        n["stamp"].className = "sd-stamp g-" + r["grade"]
        px.set_text(n["grade"], r["grade"])
        px.set_text(n["score"], "%d/100" % r["score"])
        heads = {"A": "Ready for the meeting", "B": "Solid, with a few fixes", "C": "Needs another pass",
                 "D": "This one would be sent back"}
        px.set_text(n["mark_head"], heads[r["grade"]])
        bits = []
        if r["fixes"]:
            bits.append(_t(state.plural(r["fixes"], "fix", "fixes"), "%d à corriger" % r["fixes"]))
        if r["improves"]:
            bits.append(_t(state.plural(r["improves"], "improvement"), "%d à améliorer" % r["improves"]))
        if bits:
            sub = ", ".join(bits) + _t(". Start with the fixes.", ". Commencez par les corrections.")
        else:
            sub = _t("No problems found.", "Aucun problème trouvé.")
        px.set_text(n["mark_sub"], sub)
        self.notes_panel.items = r["notes"]
        self.print_text.content = redpen.to_markdown(self._kind, self.title_box.text or self._kind_title(),
                                                     self._collect(), r, self._brief["ask"] if self._brief else None,
                                                     self._lang)

    @handle("pen_button", "click")
    def pen_button_click(self, **event_args):
        self._pen()
        if self._result:
            anvil.js.get_dom_node(self.mark_box).scrollIntoView({"behavior": "smooth", "block": "nearest"})

    # ---- local drafts (My own, and practice drafts before saving)
    def _store_key(self):
        if self._mode == "own":
            return "own_" + self._kind
        if self._mode == "practice" and self._brief:
            return "practice_" + self._brief["id"]
        return None

    def _local_get(self, key):
        raw = state.store_get("studio_" + key)
        if not raw:
            return None
        try:
            v = json.loads(str(raw))
            return v if isinstance(v, dict) else None
        except Exception:
            return None

    def _remember(self, doc=None):
        key = self._store_key()
        if key is None:
            return
        state.store_set("studio_" + key, json.dumps({"doc": doc if doc is not None else self._collect(),
                                                      "title": self.title_box.text or ""}))

    @handle("clear_button", "click")
    def clear_button_click(self, **event_args):
        if not confirm("Clear this document? It can't be brought back.", title="Start over",
                       buttons=[("Cancel", False), ("Clear it", True)]):
            return
        state.store_set("studio_" + self._store_key(), "")
        self._fill(redpen.blank(self._kind), "")
        self._result = None
        self._draw_result()

    @handle("draft_button", "click")
    def draft_button_click(self, **event_args):
        if self._brief:
            self._fill(self._brief["start"], self.title_box.text or self._brief["title"])
            self._pen()

    @handle("blank_button", "click")
    def blank_button_click(self, **event_args):
        self._fill(redpen.blank(self._kind), self.title_box.text)
        self._result = None
        self._draw_result()

    # ---- save (members, practice briefs only)
    def _signin_click(self, event):
        self._remember()
        router.remember_after(window.location.hash)

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        if not self._brief:
            return
        doc = self._pen()
        self.save_button.enabled = False
        try:
            r = state.call("save_studio_doc", self._doc_id, self._brief["id"], doc, self.title_box.text, px.today())
        finally:
            self.save_button.enabled = True
        if not r:
            return
        d = r["doc"]
        self._doc_id = d["id"]
        if self._mode == "practice":
            state.store_set("studio_practice_" + self._brief["id"], "")
            self._mode = "doc"
            router.replace("studio", "doc", d["id"])
        self._result = r["result"]
        self._draw_result()
        if d.get("brief_data"):
            self._draw_model(d["brief_data"])
        msg = _t("Saved: %s (%d/100).", "Enregistré : %s (%d/100).") % (r["result"]["grade"], r["result"]["score"])
        if r.get("xp_gained"):
            msg += _t(" +%d XP for your first B.", " +%d XP pour votre premier B.") % r["xp_gained"]
            px.confetti()
        state.toast(msg, "ok")
        anvil.js.get_dom_node(self.model_box).scrollIntoView({"behavior": "smooth", "block": "start"})

    # ---- download / print
    @handle("download_button", "click")
    def download_button_click(self, **event_args):
        doc = self._pen()
        title = self.title_box.text or self._kind_title()
        md = redpen.to_markdown(self._kind, title, doc, self._result, self._brief["ask"] if self._brief else None,
                                self._lang)
        slug = "".join(ch if ch.isalnum() else "-" for ch in title.lower()).strip("-")[:50] or "clinic"
        anvil.media.download(anvil.BlobMedia("text/markdown", md.encode("utf-8"), name=slug + ".md"))

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        self._pen()
        window.print()

    # ---- saved docs list
    def _delete_doc(self, doc_id, **event_args):
        if not confirm("Delete this document? It can't be brought back.", title="Delete",
                       buttons=[("Cancel", False), ("Delete", True)]):
            return
        if state.call("delete_studio_doc", doc_id):
            state.toast("Deleted.", "ok")
            self._load_docs()

    @handle("", "hide")
    def form_hide(self, **event_args):
        if self.edit_part.visible and self._mode in ("own", "practice"):
            self._remember()
