import json

import anvil.media
import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import KitTemplate
from ... import desk, state


class Kit(KitTemplate):
    """#kit[/<template>]: four documents in English and French (get_kit). Fill in the blanks, watch the page, then copy it
    or take it as Word or Markdown (get_kit_file). What is typed stays in this browser; the server doesn't keep it."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.doc_lang = state.lang()
        self.at = args[0] if args else "email"
        self.data = {}
        self._load()

    def _load(self):
        if self.doc_lang not in self.data:
            self.data[self.doc_lang] = {t["id"]: t for t in anvil.server.call("get_kit", self.doc_lang)["templates"]}
        rows = self.data[self.doc_lang]
        if self.at not in rows:
            self.at = "email"
        try:
            self.values = json.loads(state.store_get("pk_kit_%s_%s" % (self.at, self.doc_lang)) or "{}")
        except Exception:
            self.values = {}
        key = state.focus_key()
        t = rows[self.at]
        self.t = t
        self.pick_panel.items = [{"key": x["id"], "text": x["title"], "on": x["id"] == self.at, "pick": self._pick,
                                  "sub": state.t("Free", "Gratuit") if x["free"] else state.t("Lifetime", "Accès à vie") if x["locked"] else ""} for x in rows.values()]
        self.lang_panel.items = [{"key": k, "text": name, "on": k == self.doc_lang, "pick": self._lang} for k, name in (("en", "English"), ("fr", "Français"))]
        n = self.dom_nodes
        n["use"].textContent = t["use"]
        n["paper"].setAttribute("lang", self.doc_lang)
        self.field_part.visible, self.lock_part.visible = not t["locked"], t["locked"]
        if t["locked"]:
            desk.fill(n["outline"], *[desk.el("li", "", h) for h in t["outline"]])
        else:
            self.field_panel.items = [{"key": k, "label": label, "example": ex, "value": self.values.get(k), "change": self._change} for k, label, ex in t["fields"]]
        self._paper()
        state.refocus(self, key)

    def _pick(self, key):
        self.at = key
        self._load()

    def _lang(self, key):
        self.doc_lang = key
        self._load()

    def _change(self, key, text):
        self.values[key] = text
        state.store_set("pk_kit_%s_%s" % (self.at, self.doc_lang), json.dumps(self.values))
        self._paper()

    def _filled(self):
        """The blocks with the blanks replaced: what was typed, or the field's name in brackets."""
        words = {k: ((self.values.get(k) or "").strip() or "[%s]" % label) for k, label, _ex in self.t["fields"]}

        def one(s):
            for k, w in words.items():
                s = s.replace("{%s}." % k, w.rstrip(".?!") + ".").replace("{%s}" % k, w)
            return s

        def walk(v):
            return one(v) if isinstance(v, str) else [walk(x) for x in v]
        return [[b[0]] + [walk(v) for v in b[1:]] for b in self.t["blocks"]]

    def _paper(self):
        desk.blocks(self.dom_nodes["paper"], self._filled())

    @handle("example_button", "click")
    def example_button_click(self, **event_args):
        for k, _label, ex in self.t["fields"]:
            if not self.values.get(k):
                self.values[k] = ex
        state.store_set("pk_kit_%s_%s" % (self.at, self.doc_lang), json.dumps(self.values))
        self._load()

    @handle("clear_button", "click")
    def clear_button_click(self, **event_args):
        state.store_set("pk_kit_%s_%s" % (self.at, self.doc_lang), "{}")
        self._load()

    @handle("copy_button", "click")
    def copy_button_click(self, **event_args):
        lines = []
        for b in self._filled():
            if b[0] in ("h", "p"):
                lines.append(b[1])
            elif b[0] == "b":
                lines.append("\n".join("- " + x for x in b[1]))
            elif b[0] == "t":
                lines.append("\n".join("\t".join(r) for r in [b[1]] + b[2]))
        window.ILND.copy("\n\n".join(lines))
        state.toast(state.t("Copied", "Copié"), "ok")

    def _file(self, kind):
        r = state.call("get_kit_file", self.doc_lang, self.at, self.values, kind)
        if r:
            anvil.media.download(r["file"])

    @handle("word_button", "click")
    def word_button_click(self, **event_args):
        self._file("docx")

    @handle("md_button", "click")
    def md_button_click(self, **event_args):
        self._file("md")

    @handle("offer_button", "click")
    def offer_button_click(self, **event_args):
        desk.offer(state.t("The template kit", "La trousse de modèles"))
