from anvil import *

from ._anvil_designer import StudioDocRowTemplate
from ... import px, state


def _t(en, fr):
    lang = getattr(state, "lang", None)
    return fr if (lang() if lang else "en") == "fr" else en


class StudioDocRow(StudioDocRowTemplate):
    """A saved Clinic practice doc on #studio. item = {id, kind, kind_title, title, grade, score, updated}. Delete raises
    x-delete(doc_id) on the panel; the page confirms and deletes."""

    def __init__(self, **properties):
        super().__init__(**properties)
        d = self.item
        n = self.dom_nodes
        title = d.get("title") or _t("Untitled", "Sans titre")
        n["a"].setAttribute("href", "#studio/doc/" + d["id"])
        px.set_text(n["title"], title)
        px.set_text(n["sub"], "%s · %d/100 · %s" % (d.get("kind_title") or d.get("kind"), d.get("score") or 0,
                                                   px.date(d.get("updated"), "short")))
        px.set_text(n["grade"], d.get("grade") or "-")
        n["grade"].className = "sd-mini g-" + (d.get("grade") or "D")
        state.set_control_attr(self.delete_button, "aria-label", _t("Delete ", "Supprimer ") + title)

    @handle("delete_button", "click")
    def delete_button_click(self, **event_args):
        self.parent.raise_event("x-delete", doc_id=self.item["id"])
