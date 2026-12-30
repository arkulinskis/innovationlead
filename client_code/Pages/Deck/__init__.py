import json

import anvil.js
import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import DeckTemplate
from ... import desk, state


class Deck(DeckTemplate):
    """#deck: 84 discovery questions by role and by industry (get_deck). Keep the good ones, flip them to the other
    language, print them, or open one at a time during the meeting. Kept cards follow a member's account (save_marks)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        d = anvil.server.call("get_deck")
        self.cards = d["cards"]
        side = 2 if state.lang() == "fr" else 1
        self.names = {("r", r[0]): r[side] for r in d["roles"]}
        self.names.update({("i", r[0]): r[side] for r in d["industries"]})
        try:
            local = json.loads(state.store_get("pk_deck") or "[]")
        except Exception:
            local = []
        self.stars = list(dict.fromkeys((d["marks"] or []) + local))
        self.group, self.show_lang, self.at = ("r", "sponsor"), state.lang(), 0
        self._keys = anvil.js.report_exceptions(self._key)
        self.meet.visible = False
        self._draw()

    def _draw(self):
        t, key = state.t, state.focus_key()

        def chips(kind):
            return [{"key": kind + ":" + k[1], "text": name, "on": self.group == k, "pick": self._group} for k, name in self.names.items() if k[0] == kind]
        self.role_panel.items = chips("r")
        self.industry_panel.items = chips("i")
        self.kept_button.text = t("Kept (%d)", "Gardées (%d)") % len(self.stars)
        self.kept_button.role = ["btn", "ic-star"] + (["btn-primary"] if self.group is None else [])
        self.flip_button.text = t("Voir en français", "See them in English") if self.show_lang == state.lang() else t("Back to English", "Revenir au français")
        rows = self._rows()
        self.card_panel.items = [dict(c[self.show_lang], id=c["id"], group=self.names[(c["kind"], c["group"])], star=c["id"] in self.stars, toggle=self._toggle) for c in rows]
        self.dom_nodes["none"].hidden = bool(rows)
        self.meet_button.enabled = self.save_button.enabled = self.print_button.enabled = bool(rows)
        state.refocus(self, key)

    def _rows(self):
        if self.group is None:
            return [c for c in self.cards if c["id"] in self.stars]
        return [c for c in self.cards if (c["kind"], c["group"]) == self.group]

    def _group(self, key):
        self.group = tuple(key.split(":"))
        self._draw()

    def _toggle(self, cid):
        if cid in self.stars:
            self.stars.remove(cid)
        else:
            self.stars.append(cid)
        state.store_set("pk_deck", json.dumps(self.stars))
        self.kept_button.text = state.t("Kept (%d)", "Gardées (%d)") % len(self.stars)
        if state.me():
            state.call_quiet("save_marks", "deck", self.stars)

    @handle("kept_button", "click")
    def kept_button_click(self, **event_args):
        self.group = None
        self._draw()

    @handle("flip_button", "click")
    def flip_button_click(self, **event_args):
        self.show_lang = "en" if self.show_lang == "fr" else "fr"
        self._draw()

    @handle("print_button", "click")
    def print_button_click(self, **event_args):
        window.print()

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        fr = self.show_lang == "fr"
        labels = ("À écouter", "Relance") if fr else ("Listen for", "Follow up")
        lines = ["# " + ("Questions de découverte" if fr else "Discovery questions")]
        for c in self._rows():
            x = c[self.show_lang]
            lines.append("## %s\n\n- %s : %s\n- %s : %s" % (x["q"], labels[0], x["listen"], labels[1], x["next"]) if fr
                         else "## %s\n\n- %s: %s\n- %s: %s" % (x["q"], labels[0], x["listen"], labels[1], x["next"]))
        desk.download("questions.md", "\n\n".join(lines) + "\n")

    # ---- one card at a time, large, for the table
    @handle("meet_button", "click")
    def meet_button_click(self, **event_args):
        self.at = 0
        self.meet.visible = True
        window.document.addEventListener("keydown", self._keys)
        self._card()
        state.focus(self.next_button)

    def _card(self):
        rows, n = self._rows(), self.dom_nodes
        self.at = max(0, min(self.at, len(rows) - 1))
        x = rows[self.at][self.show_lang]
        for k in ("q", "listen", "next"):
            n["m_" + k].textContent = x[k]
        n["m_count"].textContent = "%d / %d" % (self.at + 1, len(rows))
        self.prev_button.enabled, self.next_button.enabled = self.at > 0, self.at < len(rows) - 1

    @handle("prev_button", "click")
    def prev_button_click(self, **event_args):
        self.at -= 1
        self._card()

    @handle("next_button", "click")
    def next_button_click(self, **event_args):
        self.at += 1
        self._card()

    @handle("done_button", "click")
    def done_button_click(self, **event_args):
        self.meet.visible = False
        window.document.removeEventListener("keydown", self._keys)
        state.focus(self.meet_button)

    @handle("", "hide")
    def form_hide(self, **event_args):
        window.document.removeEventListener("keydown", self._keys)

    def _key(self, event):
        k = str(event.key)
        if k == "Escape":
            self.done_button_click()
        elif k == "ArrowRight" and self.next_button.enabled:
            self.next_button_click()
        elif k == "ArrowLeft" and self.prev_button.enabled:
            self.prev_button_click()
