from anvil import *

from ._anvil_designer import PkFieldTemplate


class PkField(PkFieldTemplate):
    """A blank of a template. item = {key, label, example, value, change: function(key, text)}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, n = self.item, self.dom_nodes
        n["label"].textContent = i["label"]
        n["box"].setAttribute("placeholder", i["example"])
        n["box"].value = i.get("value") or ""

    def changed(self, event):
        self.item["change"](self.item["key"], str(self.dom_nodes["box"].value))
