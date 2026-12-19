from anvil import *

from ._anvil_designer import PlanTemplate
from ... import px, state


class Plan(PlanTemplate):
    """#plan (Operate): the member's study plan for the current class. Choose background, pace (one week of Essentials,
    30 days, full depth) and hours a week (save_plan); see the steps day by day or week by week (get_plan)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.hero.set(fig="director", title=state.t("Your study plan", "Votre plan d'étude"),
                      lead=state.t("Fast by default, deep by choice: one week of Essentials, thirty days with depth where it matters, or everything at your pace.",
                                   "Rapide par défaut, approfondi au besoin : une semaine d'Essentiel, trente jours avec de la profondeur là où ça compte, ou tout à votre rythme."),
                      crumbs=[["#home", state.t("Home", "Accueil")], [None, "Plan"]])
        self._opts = None
        r = state.call("get_plan", state.lang())
        if r:
            self._draw(r)

    def _draw(self, r):
        o = r["options"]
        if self._opts is None:
            self._opts = o
            self.bg_box.items = [(x["label"], x["id"]) for x in o["backgrounds"]]
            self.goal_box.items = [(x["label"], x["id"]) for x in o["paces"]]
            self.hours_box.items = [(state.t("%d hours a week", "%d heures par semaine") % h, h) for h in o["hours"]]
            for box, label in ((self.bg_box, "Your background"), (self.goal_box, "Your pace"), (self.hours_box, "Hours a week")):
                state.set_control_attr(box, "aria-label", label)
        p = r.get("plan")
        if p:
            self.bg_box.selected_value = p["background"]
            self.goal_box.selected_value = p["pace"]
            self.hours_box.selected_value = p["hours"]
            self.save_button.text = "Update my plan"
        else:
            self.bg_box.selected_value = "consult"
            self.goal_box.selected_value = "month"
            self.hours_box.selected_value = 5
        self.restart_button.visible = bool(p)
        self.empty_box.visible, self.plan_box.visible = not p, bool(p)
        s = r.get("schedule")
        if not s:
            return
        self.goal_label.text = p["pace_label"]
        self.interview_box.visible = p.get("pace") != "full"
        unit = s.get("unit") or "week"
        self.ends_label.text = "%s · %s" % (px.date(s["ends"], "long"), state.plural(s["total_weeks"], unit))
        self.done_label.text = "%d of %d steps" % (s["done_steps"], s["total_steps"])
        self.behind_label.visible = bool(s["behind"])
        if state.lang() == "fr":
            late = "%d %s" % (s["behind"], "jour(s)" if unit == "day" else "semaine(s)")
            self.behind_label.text = "Vous avez %s de retard. Ce n'est pas grave : repartez d'aujourd'hui, ou ajoutez une heure." % late
        else:
            self.behind_label.text = "You're %s behind. That's fine: restart the dates from today, or add an hour." % state.plural(s["behind"], unit)
        self.warm_panel.items = s["warmup"]
        self.warm_box.visible = bool(s["warmup"])
        self.weeks_panel.items = s["weeks"]

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        r = state.call("save_plan", self.bg_box.selected_value, self.goal_box.selected_value, self.hours_box.selected_value,
                       state.lang(), px.today())
        if r:
            state.toast(state.t("Plan saved. Here's your route.", "Plan enregistré. Voici votre parcours."), "ok")
            self._draw(r)

    @handle("restart_button", "click")
    def restart_button_click(self, **event_args):
        r = state.call("restart_plan", state.lang(), px.today())
        if r:
            state.toast(state.t("Dates restarted from today.", "Dates reprises à partir d'aujourd'hui."), "ok")
            self._draw(r)
