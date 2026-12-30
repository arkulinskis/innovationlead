from anvil import *

from ._anvil_designer import PkPersonTemplate


class PkPerson(PkPersonTemplate):
    """Someone in the workshop room, in words: the same facts the 3D room shows. item = a person from Workshop.public()."""

    def __init__(self, **properties):
        super().__init__(**properties)
        p, n = self.item, self.dom_nodes
        n["row"].className = "pk-person " + p["mood"]
        n["name"].textContent = p["name"]
        n["role"].textContent = p["role"]
        n["words"].textContent = p["words"]
        n["bar"].style.width = "%d%%" % p["trust"]
        n["trust"].textContent = p["trust"]
        n["stance"].textContent = p.get("stance") or ""
        n["stance"].hidden = not p.get("stance")
