from anvil import *
from anvil.js import window

from ._anvil_designer import PkFigureTemplate
from ... import desk, state


class PkFigure(PkFigureTemplate):
    """One figure of a value case: the sources that disagree, the number you use, your reason. item = {key, label,
    sources [[who, what they say, number]], value, note, change: function(key, value, note), pick and why after the reveal}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        i, n = self.item, self.dom_nodes
        n["label"].textContent = i["label"]
        n["num"].setAttribute("aria-label", i["label"])
        n["num"].value = "" if i.get("value") is None else "%g" % i["value"] if i["value"] < 1e6 else str(int(i["value"]))
        n["note"].value = i.get("note") or ""
        n["note"].hidden = not i.get("sources")
        n["note"].setAttribute("aria-label", state.t("Why this figure: ", "Pourquoi ce chiffre : ") + i["label"])
        self._rows = []
        for who, says, value in i.get("sources") or []:
            b = desk.el("button", "pk-src", None, desk.el("b", "", who), desk.el("span", "", says))
            b.type = "button"
            b.addEventListener("click", self._use(value))
            n["sources"].appendChild(b)
            self._rows.append((value, b))
        self._mark()
        done = i.get("why") is not None
        n["after"].hidden = not done
        if done:
            same = abs((i.get("value") or 0) - i["pick"]) <= 0.05 * max(i["pick"], 1)
            n["after"].className = "after good" if same else "after"
            n["ours"].textContent = state.t("We use %s.", "Nous retenons %s.") % desk.number(i["pick"])
            n["why"].textContent = i["why"]
            n["num"].disabled = n["note"].disabled = True
            for _v, b in self._rows:
                b.disabled = True

    def _use(self, value):
        def use(event):
            self.dom_nodes["num"].value = str(value)
            self.changed(event)
        return use

    def _mark(self):
        try:
            now = float(self.dom_nodes["num"].value)
        except Exception:
            now = None
        for value, b in self._rows:
            b.classList.toggle("on", now == value)
            b.setAttribute("aria-pressed", "true" if now == value else "false")

    def changed(self, event):
        try:
            v = float(self.dom_nodes["num"].value)
        except Exception:
            v = None
        self._mark()
        self.item["value"], self.item["note"] = v, str(self.dom_nodes["note"].value)
        self.item["change"](self.item["key"], v, self.item["note"])
