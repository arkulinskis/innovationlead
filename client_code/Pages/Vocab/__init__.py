import json
import random

import anvil.js
import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import VocabTemplate
from ... import desk, px, state


class Vocab(VocabTemplate):
    """#vocab: French business terms with a sentence to say, the tempting wrong word, and the OQLF page where we checked it
    (get_vocab). Sound comes from the device's own French voice; without one the buttons don't show. A quiz asks the ones
    not marked as known. Known words follow a member's account (save_marks)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        d = anvil.server.call("get_vocab")
        self.terms, self.cats = d["terms"], d["cats"]
        try:
            local = json.loads(state.store_get("pk_vocab") or "[]")
        except Exception:
            local = []
        self.known = list(dict.fromkeys((d["marks"] or []) + local))
        self.cat, self.voice = "traps", False
        self.quiz_part.visible = False
        px.set_text(self.dom_nodes["read"], state.t("OQLF pages read on %s.", "Pages de l'OQLF lues le %s.") % px.date(d["read"], "long"))
        self._draw()
        window.ILND.voice(anvil.js.report_exceptions(self._voice))

    def _voice(self, name):
        """The French voice this device offers, or "" (some browsers only know it a moment after loading)."""
        if bool(name) == self.voice and self.dom_nodes["voice"].textContent:
            return
        self.voice = bool(name)
        px.set_text(self.dom_nodes["voice"], state.t("The voice is your device's own (%s), so it differs from one device to another.", "La voix est celle de votre appareil (%s) : elle change d'un appareil à l'autre.") % name if name
                    else state.t("This device has no French voice, so there is no sound here.", "Cet appareil n'a pas de voix française : il n'y a donc pas de son ici."))
        self._draw()

    def _draw(self):
        side, key = 2 if state.lang() == "fr" else 1, state.focus_key()
        self.cat_panel.items = [{"key": c[0], "text": c[side], "on": c[0] == self.cat, "pick": self._cat} for c in self.cats]
        self.term_panel.items = [dict(x, known=x["id"] in self.known, voice=self.voice, say=self._say, toggle=self._toggle) for x in self.terms if x["cat"] == self.cat]
        self._count()
        state.refocus(self, key)

    def _count(self):
        px.set_text(self.dom_nodes["count"], state.t("%d of %d known", "%d sur %d connus") % (len(self.known), len(self.terms)))

    def _cat(self, key):
        self.cat = key
        self._draw()

    def _say(self, text):
        window.ILND.say(text)

    def _toggle(self, tid):
        if tid in self.known:
            self.known.remove(tid)
        else:
            self.known.append(tid)
        self._store()

    def _store(self):
        state.store_set("pk_vocab", json.dumps(self.known))
        self._count()
        if state.me():
            state.call_quiet("save_marks", "vocab", self.known)

    # ---- the quiz: see the English, say the French, check
    @handle("quiz_button", "click")
    def quiz_button_click(self, **event_args):
        todo = [x for x in self.terms if x["id"] not in self.known] or list(self.terms)
        random.shuffle(todo)
        self.quiz, self.at, self.got = todo[:10], 0, 0
        self.list_part.visible, self.quiz_part.visible = False, True
        self._question()

    def _question(self):
        n = self.dom_nodes
        over = self.at >= len(self.quiz)
        n["q_open"].hidden = True
        self.show_button.visible = not over
        self.yes_button.visible = self.no_button.visible = False
        if over:
            px.set_text(n["q_count"], "")
            px.set_text(n["q_en"], state.t("%d of %d", "%d sur %d") % (self.got, len(self.quiz)))
            return
        x = self.quiz[self.at]
        px.set_text(n["q_count"], "%d / %d" % (self.at + 1, len(self.quiz)))
        px.set_text(n["q_en"], x["en"])
        state.focus(self.show_button)

    @handle("show_button", "click")
    def show_button_click(self, **event_args):
        x, n = self.quiz[self.at], self.dom_nodes
        px.set_text(n["q_fr"], x["fr"])
        px.set_text(n["q_ex"], x["ex"])
        n["q_open"].hidden = False
        self.show_button.visible = False
        self.yes_button.visible = self.no_button.visible = True
        if self.voice:
            window.ILND.say(x["fr"])
        state.focus(self.yes_button)

    @handle("yes_button", "click")
    def yes_button_click(self, **event_args):
        x = self.quiz[self.at]
        self.got += 1
        if x["id"] not in self.known:
            self.known.append(x["id"])
            self._store()
        self.at += 1
        self._question()

    @handle("no_button", "click")
    def no_button_click(self, **event_args):
        x = self.quiz[self.at]
        if x["id"] in self.known:
            self.known.remove(x["id"])
            self._store()
        self.at += 1
        self._question()

    @handle("back_button", "click")
    def back_button_click(self, **event_args):
        self.list_part.visible, self.quiz_part.visible = True, False
        self._draw()
