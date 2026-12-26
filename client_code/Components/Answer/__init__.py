from anvil import *

from ._anvil_designer import AnswerTemplate
from ... import desk, px, state


class Answer(AnswerTemplate):
    """Write first, compare after. setup(...) and it runs the whole exchange:
        reveal(text) -> {"model", "rubric"} or None (the server refused and said why)
        save(points) -> the server's reply, or None for a visitor (kept in the browser until they join)
        score(points) -> the result to show a visitor
        after() -> optional, once the model answer is on the page"""

    def __init__(self, **properties):
        super().__init__(**properties)
        self._s: dict = {}

    def setup(self, reveal, save, score, label, placeholder="", button=None, minimum=60, value="", after=None, keep=None):
        self._s = {"reveal": reveal, "save": save, "score": score, "minimum": minimum, "after": after, "keep": keep}
        px.set_text(self.dom_nodes["label"], label)
        self.box.placeholder = placeholder
        self.box.text = value or ""
        state.set_control_attr(self.box, "maxlength", "4000")
        self.hand_button.text = button or state.t("Hand it in and compare", "Remettre et comparer")
        self.write_part.visible, self.model_part.visible, self.result_part.visible = True, False, False
        self.hand_button.enabled = self.save_button.enabled = True
        self.save_button.visible = True

    @property
    def text(self):
        return (self.box.text or "").strip()

    @handle("box", "change")
    def box_change(self, **event_args):
        if self._s.get("keep"):
            self._s["keep"](self.box.text or "")

    @handle("hand_button", "click")
    def hand_button_click(self, **event_args):
        need = self._s["minimum"]
        if len(self.text) < need:
            state.toast(state.t("Write a few sentences first (at least %d characters).", "Écrivez d'abord quelques phrases (au moins %d caractères).") % need, "error")
            state.focus(self.box)
            return
        self.hand_button.enabled = False
        r = self._s["reveal"](self.text)
        self.hand_button.enabled = True
        if not r:
            return
        n = self.dom_nodes
        px.set_text(n["mine"], self.text)
        px.set_text(n["model"], r["model"])
        self.rubric.items = r["rubric"]
        self.write_part.visible, self.model_part.visible = False, True
        if self._s["after"]:
            self._s["after"]()
        self.model_part.scroll_into_view(smooth=True)

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        self.save_button.enabled = False
        points = self.rubric.value()
        r = self._s["save"](points)
        if r is None and state.me():   # the server said why
            self.save_button.enabled = True
            return
        self.rubric.lock()
        self.save_button.visible = False
        n = self.dom_nodes
        px.set_text(n["score"], "%d/100" % (r["score"] if r else self._s["score"](points)))
        if r:
            px.set_text(n["said"], state.t("Saved. Your best: %d. +%d XP", "Enregistré. Votre meilleur résultat : %d. +%d XP") % (r["best"], r["xp_gained"]))
        else:
            px.set_text(n["said"], state.t("Kept in this browser. Create a free account and it joins your record.", "Gardé dans ce navigateur. Créez un compte gratuit et il rejoindra votre dossier."))
        self.join.visible = not r
        self.result_part.visible = True
