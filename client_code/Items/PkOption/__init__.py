from anvil import *

from ._anvil_designer import PkOptionTemplate


class PkOption(PkOptionTemplate):
    """A choice as a real button. item = {key, text, sub, on (True/False/None), off (cannot be chosen now), tone ('good',
    'bad' or ''), pick: function(key)}. on=None: an action, not a toggle."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, n = self.item, self.dom_nodes
        b = n["b"]
        b.setAttribute("data-key", str(i["key"]))
        n["text"].textContent = i["text"]
        n["sub"].textContent = i.get("sub") or ""
        n["sub"].hidden = not i.get("sub")
        b.className = " ".join(c for c in ["pk-opt", "on" if i.get("on") else "", i.get("tone") or ""] if c)
        if i.get("on") is not None:
            b.setAttribute("aria-pressed", "true" if i["on"] else "false")
        b.disabled = bool(i.get("off"))

    def choose(self, event):
        self.item["pick"](self.item["key"])
