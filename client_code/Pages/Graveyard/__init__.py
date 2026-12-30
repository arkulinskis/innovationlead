import anvil.server
from anvil import *

from ._anvil_designer import GraveyardTemplate
from ... import desk, px, state


class Graveyard(GraveyardTemplate):
    """#graveyard[/<id>]: twelve invented pilots that never went live. Read one, choose the question that would have saved
    it, then see why. One of the twelve is the calendar's pick each month; the others are always open."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.graves = anvil.server.call("get_graves", state.lang(), px.today())["graves"]
        ids = [g["id"] for g in self.graves]
        month = next(g["id"] for g in self.graves if g["month"])
        self.at = args[0] if args and args[0] in ids else month
        self._draw()

    def _draw(self):
        t, key = state.t, state.focus_key()
        self.stone_panel.items = [{"key": g["id"], "text": g["name"].split(",")[0], "on": g["id"] == self.at, "pick": self._open, "tone": "done" if g["done"] else "",
                                   "sub": t("this month", "ce mois-ci") if g["month"] else g["lived"]} for g in self.graves]
        g = self.g = next(g for g in self.graves if g["id"] == self.at)
        n = self.dom_nodes
        px.set_text(n["name"], g["name"])
        px.set_text(n["client"], t("At %s. Time alive: %s.", "Chez %s. Durée de vie : %s.") % (g["client"], g["lived"]))
        px.set_text(n["story"], g["story"])
        n["proof"].hidden = True
        self._options()
        state.refocus(self, key)

    def _options(self, right=None, mine=None):
        self.ask_panel.items = [{"key": i, "text": q, "pick": self._answer, "off": right is not None, "on": i == mine if right is not None else None,
                                 "tone": "good" if i == right else "bad" if right is not None and i == mine else ""} for i, q in enumerate(self.g["ask"])]

    def _open(self, key):
        self.at = key
        from ... import router
        router.replace("graveyard", key)
        self._draw()
        self.grave_part.scroll_into_view(smooth=True)

    def _answer(self, i):
        r = state.call("answer_grave", self.at, int(i), px.today())
        if not r:
            return
        self.g["done"] = True
        self._options(r["right"], i)
        n, t = self.dom_nodes, state.t
        px.set_text(n["verdict"], t("That question would have saved it.", "Cette question l'aurait sauvé.") if r["correct"] else t("Another question would have saved it.", "Une autre question l'aurait sauvé."))
        px.set_text(n["why"], r["why"])
        n["learn"].setAttribute("href", "#module/" + self.g["module"])
        n["proof"].hidden = False

    @handle("next_button", "click")
    def next_button_click(self, **event_args):
        ids = [g["id"] for g in self.graves]
        start = ids.index(self.at)
        order = ids[start + 1:] + ids[:start]
        done = {g["id"] for g in self.graves if g["done"]}
        self._open(next((i for i in order if i not in done), order[0]))
