from anvil import *

from ._anvil_designer import StudioBriefTemplate
from ... import px


class StudioBrief(StudioBriefTemplate):
    """A Clinic practice brief on #studio. item = a brief from get_studio_briefs {id, kind, kind_title, title,
    situation, module_title}, already in the class's language."""

    def __init__(self, **properties):
        super().__init__(**properties)
        b = self.item
        n = self.dom_nodes
        n["a"].setAttribute("href", "#studio/practice/" + b["id"])
        px.set_text(n["kind"], b.get("kind_title") or b.get("kind"))
        px.set_text(n["from"], b.get("module_title") or "")
        px.set_text(n["title"], b.get("title"))
        sit = b.get("situation") or ""
        px.set_text(n["sit"], sit if len(sit) <= 190 else sit[:187].rsplit(" ", 1)[0] + "...")
