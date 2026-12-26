from anvil import *

from ._anvil_designer import PkTermTemplate
from ... import state


class PkTerm(PkTermTemplate):
    """A business term. item = a row from get_vocab + {known, voice (a French voice exists here), say: function(text),
    toggle: function(id)}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, n = self.item, self.dom_nodes
        for k in ("en", "fr", "ex"):
            n[k].textContent = i[k]
        n["avoid"].textContent = i["avoid"]
        n["avoid_row"].hidden = not i["avoid"]
        n["note"].textContent = i["note_fr"] if state.lang() == "fr" else i["note_en"]
        n["src"].hidden = not i["url"]
        if i["url"]:
            n["src"].setAttribute("href", i["url"])
        n["say"].hidden = not i["voice"]
        n["say"].setAttribute("aria-label", state.t("Listen: ", "Écouter : ") + i["fr"])
        self._known()

    def _known(self):
        b = self.dom_nodes["known"]
        b.classList.toggle("on", bool(self.item["known"]))
        b.setAttribute("aria-pressed", "true" if self.item["known"] else "false")

    def say_click(self, event):
        self.item["say"](self.item["fr"] + ". " + self.item["ex"])

    def known_click(self, event):
        self.item["known"] = not self.item["known"]
        self._known()
        self.item["toggle"](self.item["id"])
