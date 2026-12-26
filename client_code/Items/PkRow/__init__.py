from anvil import *

from ._anvil_designer import PkRowTemplate


class PkRow(PkRowTemplate):
    """One line of a practice list. item = {title, sub, href, val, locked, tone}: a link, with a score or a lock at the end."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, n = self.item, self.dom_nodes
        n["a"].setAttribute("href", i.get("href") or "#practice")
        n["title"].textContent = i.get("title") or ""
        n["sub"].textContent = i.get("sub") or ""
        n["sub"].hidden = not i.get("sub")
        n["val"].textContent = i.get("val") or ""
        n["val"].hidden = not i.get("val")
        n["lock"].hidden = not i.get("locked")
