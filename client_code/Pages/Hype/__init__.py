import anvil.server
from anvil import *

from ._anvil_designer import HypeTemplate
from ... import desk, px, state

VERDICTS = [("real", "Real", "Vrai"), ("depends", "It depends", "Ça dépend"), ("hype", "Hype", "Mythe")]


class Hype(HypeTemplate):
    """#hype[/<set 1-3>]: ten claims, one at a time. Judge it, then the study behind it opens (answer_hype). The first
    answer counts; at the end the set is kept (save_hype). The calendar picks one of three sets each week."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self._start(int(args[0]) - 1 if args and str(args[0]) in ("1", "2", "3") else None)

    def _start(self, number):
        t = state.t
        d = anvil.server.call("get_hype", state.lang(), number, px.today())
        self.d, self.at, self.answers, self.log = d, 0, {}, []
        self.set_panel.items = [{"key": i, "text": t("Set %d", "Série %d") % (i + 1), "sub": t("this week", "cette semaine") if i == d["week"] else "", "on": i == d["set"], "pick": self._start} for i in range(d["sets"])]
        self.end_part.visible, self.card_part.visible = False, True
        self._card()

    def _card(self):
        c, n = self.d["cards"][self.at], self.dom_nodes
        px.set_text(n["count"], "%d / %d" % (self.at + 1, len(self.d["cards"])))
        px.set_text(n["claim"], c["claim"])
        n["proof"].hidden = True
        self.next_button.visible = False
        self._buttons()

    def _buttons(self, right=None, mine=None):
        self.verdict_panel.items = [{"key": k, "text": state.t(en, fr), "pick": self._judge, "off": right is not None, "on": k == mine if right is not None else None,
                                     "tone": "good" if k == right else "bad" if right is not None and k == mine else ""} for k, en, fr in VERDICTS]

    def _judge(self, key):
        c = self.d["cards"][self.at]
        r = state.call("answer_hype", c["id"], key, state.lang())
        if not r:
            return
        self.answers[c["id"]] = key
        self.log.append((c["claim"], r["verdict"], r["right"]))
        self._buttons(r["verdict"], key)
        n, t = self.dom_nodes, state.t
        name = {k: t(en, fr) for k, en, fr in VERDICTS}[r["verdict"]]
        px.set_text(n["verdict"], t("You're right: %s.", "Bien vu : %s.") % name.lower() if r["right"] else t("We'd say: %s.", "Nous dirions : %s.") % name.lower())
        px.set_text(n["evidence"], r["evidence"])
        px.set_text(n["ask"], r["ask"])
        px.set_text(n["src"], r["source"])
        n["src"].setAttribute("href", r["url"])
        px.set_text(n["read"], t("read on %s", "lue le %s") % px.date(r["read"], "long"))
        n["proof"].hidden = False
        self.next_button.visible = True
        self.next_button.text = t("Next claim", "Affirmation suivante") if self.at + 1 < len(self.d["cards"]) else t("See my result", "Voir mon résultat")
        state.focus(self.next_button)

    @handle("next_button", "click")
    def next_button_click(self, **event_args):
        self.at += 1
        if self.at < len(self.d["cards"]):
            self._card()
            return
        n, t = self.dom_nodes, state.t
        self.card_part.visible, self.end_part.visible = False, True
        good = sum(1 for x in self.log if x[2])
        px.set_text(n["score"], t("%d of 10", "%d sur 10") % good)
        names = {k: t(en, fr) for k, en, fr in VERDICTS}
        desk.fill(n["list"], *[desk.el("li", "good" if ok else "bad", None, desk.el("span", "", claim), desk.el("b", "", names[v])) for claim, v, ok in self.log])
        r = desk.save("save_hype", self.d["set"], self.answers, state.lang(), px.today())
        px.set_text(n["said"], t("Saved. Your best: %d/100", "Enregistré. Votre meilleur : %d/100") % r["best"] if r else
                    t("Kept in this browser until you create a free account.", "Gardé dans ce navigateur jusqu'à la création d'un compte gratuit."))

    @handle("again_button", "click")
    def again_button_click(self, **event_args):
        self._start((self.d["set"] + 1) % self.d["sets"])
