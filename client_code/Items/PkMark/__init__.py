from anvil import *
from anvil.js import window

from ._anvil_designer import PkMarkTemplate
from ... import state


class PkMark(PkMarkTemplate):
    """A line to judge: a clause (ok / ask / stop) or a factor (0 to 5). item = {key, text, options [(value, label)], on,
    pick: function(key, value), right (after the reveal), why, same}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, n = self.item, self.dom_nodes
        n["text"].textContent = i["text"]
        box = n["opts"]
        box.setAttribute("aria-label", i["text"])
        done = i.get("why") is not None
        self._buttons = []
        for value, label in i["options"]:
            b = window.document.createElement("button")
            b.setAttribute("type", "button")
            b.textContent = label
            b.toggleAttribute("disabled", done)
            b.addEventListener("click", self._picker(value))
            box.appendChild(b)
            self._buttons.append((value, b))
        self._show()
        n["after"].hidden = not done
        if done:
            n["after"].className = "after good" if i.get("same") else "after"
            n["ours"].textContent = state.t("We say: %s.", "Notre avis : %s.") % dict(i["options"]).get(i["right"], i["right"])
            n["why"].textContent = i["why"]

    def _picker(self, value):
        def pick(event):
            self.item["on"] = value
            self._show()
            self.item["pick"](self.item["key"], value)
        return pick

    def _show(self):
        for value, b in self._buttons:
            on = value == self.item.get("on")
            b.classList.toggle("on", on)
            b.setAttribute("aria-pressed", "true" if on else "false")
