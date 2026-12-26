import json

import anvil.server
from anvil import *

from ._anvil_designer import TenderTemplate
from ... import desk, px, state

MARKS = {"en": [("ok", "Fine"), ("ask", "Ask first"), ("stop", "Could stop us")], "fr": [("ok", "Ça va"), ("ask", "À clarifier"), ("stop", "Peut nous arrêter")]}
CHOICES = [("go", "Bid", "Soumissionner"), ("cond", "Bid on one condition", "Soumissionner à une condition"), ("no", "Pass", "Passer notre tour")]
PARTS = [("clauses", "Clauses", "Clauses", 30), ("scores", "Factors", "Facteurs", 30), ("decision", "Decision", "Décision", 20)]


class Tender(TenderTemplate):
    """#tender/<id>: read a short invented tender, mark six clauses, score six factors, estimate the chance, decide and
    write why. reveal_tender sends our reading only for a complete sheet; save_tender keeps the run."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.id = args[0] if args else state.t("museum", "fr-museum")
        r = anvil.server.call("get_tender", self.id)
        self.lock_part.visible, self.missing_part.visible, self.main_part.visible = bool(r.get("locked")), not r.get("ok") and not r.get("locked"), bool(r.get("ok"))
        if not r.get("ok"):
            px.set_text(self.dom_nodes["lock_title"], r.get("title"))
            return
        x, n, t = r["tender"], self.dom_nodes, state.t
        self.x = x
        self.d: dict = {}
        try:
            self.work = json.loads(state.store_get("pk_td_" + self.id) or "{}")
        except Exception:
            self.work = {}
        for k in ("clauses", "scores"):
            if not isinstance(self.work.get(k), dict):
                self.work[k] = {}
        px.title(x["title"])
        px.set_text(n["title"], x["title"])
        px.set_text(n["buyer"], x["buyer"])
        px.set_text(n["firm"], x["firm"])
        desk.fill(n["summary"], *[desk.el("p", "", p) for p in x["summary"]])
        desk.fill(n["facts"], *[desk.el("div", "", None, desk.el("dt", "", a), desk.el("dd", "", b)) for a, b in x["facts"]])
        n["learn"].setAttribute("href", "#module/" + x["module"])
        n["best"].hidden = r["best"] is None
        px.set_text(n["best"], t("Your best: %d/100", "Votre meilleur : %d/100") % (r["best"] or 0))
        n["chance"].value = str(self.work.get("chance") or 30)
        self.work["chance"] = int(n["chance"].value)
        self.after_part.visible = False
        self._sheets()
        self._bid()
        self._decide()
        self.answer.setup(self._reveal, self._save, lambda p: sum(self.d["parts"].values()) + 4 * sum(p), after=self._after, keep=self._text, value=self.work.get("text"),
                          label=t("Defend it to your partners, in a few sentences.", "Défendez-la devant vos associés, en quelques phrases."), placeholder=t("I would...", "Je proposerais de..."))

    def _keep(self):
        state.store_set("pk_td_" + self.id, json.dumps(self.work))

    def _text(self, text):
        self.work["text"] = text
        self._keep()

    def _sheets(self):
        lang, d = state.lang(), self.d
        ours = {c[0]: c for c in d["clauses"]} if d else {}
        self.clause_panel.items = [dict({"key": k, "text": text, "options": MARKS[lang], "on": self.work["clauses"].get(k), "pick": self._clause},
                                        **({"right": ours[k][2], "why": ours[k][3], "same": self.work["clauses"].get(k) == ours[k][2]} if d else {})) for k, text in self.x["clauses"]]
        five = [(i, str(i)) for i in range(6)]
        ours = {s[0]: s for s in d["scores"]} if d else {}
        self.factor_panel.items = [dict({"key": k, "text": label, "options": five, "on": self.work["scores"].get(k), "pick": self._factor},
                                        **({"right": ours[k][1], "why": ours[k][2], "same": abs(self.work["scores"].get(k, 9) - ours[k][1]) <= 1} if d else {})) for k, label in self.x["factors"]]

    def _clause(self, key, value):
        self.work["clauses"][key] = value
        self._keep()

    def _factor(self, key, value):
        self.work["scores"][key] = value
        self._keep()

    def chance_input(self, event):
        self.work["chance"] = int(self.dom_nodes["chance"].value)
        self._keep()
        self._bid()

    def _bid(self):
        b, n, t = self.x["bid"], self.dom_nodes, state.t
        cost, margin = b["hours"] * b["rate"], b["value"] * b["margin"] / 100.0
        worth, even = margin * self.work["chance"] / 100.0, 100.0 * cost / margin
        px.set_text(n["chance_out"], "%d%%" % self.work["chance"] if state.lang() == "en" else "%d\u00a0%%" % self.work["chance"])
        rows = [(t("Cost of bidding", "Coût de la soumission"), "%s h × %s = %s" % (desk.number(b["hours"]), desk.money(b["rate"]), desk.money(cost))),
                (t("Margin if you win", "Marge si vous gagnez"), "%s × %d%% = %s" % (desk.money(b["value"]), b["margin"], desk.money(margin))),
                (t("Expected value", "Valeur attendue"), "%s − %s = %s" % (desk.money(worth), desk.money(cost), desk.money(worth - cost))),
                (t("Break-even chance", "Chance au seuil de rentabilité"), "%s%%" % desk.number(even, 1))]
        desk.fill(n["bid"], *[desk.el("div", "bad" if i == 2 and worth < cost else "", None, desk.el("dt", "", a), desk.el("dd", "", v)) for i, (a, v) in enumerate(rows)])

    def _decide(self):
        self.choice_panel.items = [{"key": k, "text": state.t(en, fr), "on": self.work.get("decision") == k, "pick": self._choose, "off": bool(self.d)} for k, en, fr in CHOICES]

    def _choose(self, key):
        self.work["decision"] = key
        self._keep()
        focus = state.focus_key()
        self._decide()
        state.refocus(self.choice_panel, focus)

    def _reveal(self, text):
        self.work["text"] = text
        self.d = state.call("reveal_tender", self.id, self.work)
        return self.d

    def _save(self, points):
        r = desk.save("save_tender", self.id, self.work, points, px.today())
        if r or not state.me():
            state.store_set("pk_td_" + self.id, "{}")   # kept: the next visit starts with a clean sheet
        return r

    def _after(self):
        d, n, t = self.d, self.dom_nodes, state.t
        n["chance"].disabled = True
        self._sheets()
        self._decide()
        self.after_part.visible = True
        names = {k: t(en, fr) for k, en, fr in CHOICES}
        px.set_text(n["ours"], t("We'd say: %s, at about %d%%.", "Notre décision : %s, à environ %d %%.") % (names[d["decision"]], d["bid"]["chance"]))
        desk.fill(n["questions"], *[desk.el("li", "", q) for q in d["questions"]])
        desk.fill(n["parts"], *[desk.el("li", "", None, desk.el("span", "", t(en, fr)), desk.el("b", "", "%d/%d" % (d["parts"][k], top))) for k, en, fr, top in PARTS])

    @handle("again_button", "click")
    def again_button_click(self, **event_args):
        from ... import router
        state.store_set("pk_td_" + self.id, "{}")
        router.show()

    @handle("offer_button", "click")
    def offer_button_click(self, **event_args):
        desk.offer(state.t("This tender", "Cet appel d'offres"))
