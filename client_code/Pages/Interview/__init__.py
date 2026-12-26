import anvil.server
from anvil import *

from ._anvil_designer import InterviewTemplate
from ... import desk, px, state


class Interview(InterviewTemplate):
    """#interview: ten questions for a strategy and innovation lead interview. #interview/<id>: one of them: answer, then a
    good answer, the trap and a rubric. Open to visitors: no account needed to practise."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.list_part.visible = self.one_part.visible = self.missing_part.visible = False
        if not args:
            t = state.t
            rows = anvil.server.call("get_practice", state.lang())["interviews"]
            self.list_part.visible = True
            self.question_panel.items = [{"title": x["title"], "sub": x["sub"], "href": "#interview/" + x["id"], "val": "%d/100" % x["best"] if x["best"] is not None else ""} for x in rows]
            done = sum(1 for x in rows if x["best"] is not None)
            px.set_text(self.dom_nodes["done"], t("%d of %d answered", "%d sur %d faites") % (done, len(rows)) if done else "")
            return
        self.id = args[0]
        r = anvil.server.call("get_interview", self.id)
        if not r.get("ok"):
            self.missing_part.visible = True
            return
        self.one_part.visible = True
        self.r = r
        q, n, t = r["question"], self.dom_nodes, state.t
        px.title(q["title"])
        px.set_text(n["count"], "%s · %d/%d" % (q["who"], r["n"], r["of"]))
        for k in ("title", "q", "tests"):
            px.set_text(n[k], q[k])
        n["learn"].setAttribute("href", "#module/" + q["module"])
        n["best"].hidden = r["best"] is None
        px.set_text(n["best"], t("Your best: %d/100", "Votre meilleur : %d/100") % (r["best"] or 0))
        self.after_part.visible = False
        self.answer.setup(self._reveal, lambda p: desk.save("save_interview", self.id, self.answer.text, p, px.today()), lambda p: 20 * sum(p), after=self._after,
                          label=t("Your answer, the way you'd say it", "Votre réponse, comme vous la diriez"), placeholder=t("Two minutes of speech is about 250 words.", "Deux minutes à l'oral, c'est environ 250 mots."))

    def _reveal(self, text):
        self.d = state.call("reveal_interview", self.id, text)
        return self.d

    def _after(self):
        px.set_text(self.dom_nodes["trap"], self.d["trap"])
        self.after_part.visible = True
        nxt = self.r["next"]
        self.dom_nodes["next"].setAttribute("href", "#interview/" + nxt if nxt else "#interview")
        px.set_text(self.dom_nodes["next"], state.t("Next question", "Question suivante") if nxt else state.t("All ten questions", "Les dix questions"))
