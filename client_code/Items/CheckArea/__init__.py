from anvil import *
import anvil.js

from ._anvil_designer import CheckAreaTemplate
from ... import state


class CheckArea(CheckAreaTemplate):
    """One area of the job on a gap-quiz result: strong or a gap, with links to its programs and their 5-question
    checks. item = {id, title, ok, tracks: [{id, code, title}]} from Check.result_public."""

    def __init__(self, **properties):
        super().__init__(**properties)
        a = self.item
        n = self.dom_nodes
        ok = bool(a.get("ok"))
        n["row"].className = "ck-area " + ("ok" if ok else "gap")
        n["ic"].className = "ic " + ("ic-check" if ok else "ic-alert")
        n["title"].textContent = a.get("title") or ""
        n["state"].textContent = state.t("Strong: confirm with the program check", "Solide : confirmez avec la vérification") if ok \
            else state.t("A gap: start here", "Une lacune : commencez ici")
        doc = anvil.js.window.document
        for t in a.get("tracks") or []:
            link = doc.createElement("a")
            link.className = "ui-badge" + ("" if ok else " accent")
            link.setAttribute("href", ("#check/" if ok else "#tracks/") + t["id"])
            link.textContent = "%s · %s" % (t["code"], t["title"])
            n["links"].appendChild(link)
