from anvil import *

from ._anvil_designer import PenNoteTemplate
from ... import px

LEVELS = {"fix": ("Fix", "ui-badge bad"), "improve": ("Improve", "ui-badge warn"), "good": ("Good", "ui-badge good")}


class PenNote(PenNoteTemplate):
    """One red-pen margin note (the Clinic, #studio). item = a note from redpen.grade, already in the class's language:
    {level fix|improve|good, field_label, title, text, why, source {label, url}, module}. The badge words (Fix, Improve,
    Good) and "Study the module" are English UI text that the translation engine switches (tools/lang/studio.json)."""

    def __init__(self, **properties):
        super().__init__(**properties)
        x = self.item
        n = self.dom_nodes
        level = x.get("level") if x.get("level") in LEVELS else "improve"
        label, cls = LEVELS[level]
        n["box"].className = "sd-note " + level
        px.set_text(n["level"], label)
        n["level"].className = cls
        px.set_text(n["where"], x.get("field_label"))
        px.set_text(n["title"], x.get("title"))
        px.set_text(n["text"], x.get("text"))
        if x.get("why"):
            px.set_text(n["why"], x["why"])
        else:
            n["why"].hidden = True
        src = x.get("source")
        if src:
            px.set_text(n["src"], src["label"])
            n["src"].setAttribute("href", src["url"])
        else:
            n["src"].hidden = True
        if x.get("module") and level != "good":
            n["mod"].setAttribute("href", "#module/" + x["module"])
        else:
            n["mod"].hidden = True
