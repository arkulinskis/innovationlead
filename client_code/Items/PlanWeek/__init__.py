from anvil import *

from ._anvil_designer import PlanWeekTemplate
from ... import px, state


class PlanWeek(PlanWeekTemplate):
    """One day or week of a study plan: its dates, total minutes and its steps. item = a week from Plan.build."""

    def __init__(self, **properties):
        super().__init__(**properties)
        w = self.item
        n = self.dom_nodes
        n["box"].classList.toggle("current", bool(w.get("current")))
        n["box"].classList.toggle("done", bool(w.get("done")))
        day = w.get("unit") == "day"
        if state.lang() == "fr":
            head = ("Jour %d%s" if day else "Semaine %d%s") % (w["n"], (" · aujourd'hui" if day else " · cette semaine") if w.get("current") else "")
            meta = "%s · environ %s h%s" % (px.date(w["begins"]), px.hours(w.get("minutes") or 0), " · fait" if w.get("done") else "")
        else:
            head = ("Day %d%s" if day else "Week %d%s") % (w["n"], (" · today" if day else " · this week") if w.get("current") else "")
            meta = "%s%s · about %s h%s" % ("" if day else "from ", px.date(w["begins"]), px.hours(w.get("minutes") or 0),
                                          " · done" if w.get("done") else "")
        n["title"].textContent = head
        n["meta"].textContent = meta
        self.steps_panel.items = w["steps"]
