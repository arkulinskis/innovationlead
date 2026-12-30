from anvil import *

from ._anvil_designer import PkCardTemplate
from ... import state


class PkCard(PkCardTemplate):
    """A discovery question: the question, what to listen for, the follow-up. item = {id, group, q, listen, next, star,
    toggle: function(id)}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, n = self.item, self.dom_nodes
        for k in ("group", "q", "listen", "next"):
            n[k].textContent = i[k]
        self._star()

    def _star(self):
        b = self.dom_nodes["star"]
        b.setAttribute("aria-pressed", "true" if self.item["star"] else "false")
        b.setAttribute("aria-label", state.t("Keep this question", "Garder cette question"))

    def star_click(self, event):
        self.item["star"] = not self.item["star"]
        self._star()
        self.item["toggle"](self.item["id"])
