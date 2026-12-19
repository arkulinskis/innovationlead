from anvil import *

from ._anvil_designer import CheckProgramTemplate


class CheckProgram(CheckProgramTemplate):
    """A program in the "check one program" list: link to #check/<track>, with the best score if any.
    item = {id, code, title, best (int or None)}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        t = self.item
        n = self.dom_nodes
        n["a"].setAttribute("href", "#check/" + t["id"])
        n["code"].textContent = t.get("code") or ""
        n["title"].textContent = t.get("title") or ""
        best = t.get("best")
        n["score"].textContent = "" if best is None else "%d/5" % best
        n["score"].hidden = best is None
