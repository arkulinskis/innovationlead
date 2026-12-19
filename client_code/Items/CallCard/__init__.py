from anvil import *

from ._anvil_designer import CallCardTemplate
from ... import state


class CallCard(CallCardTemplate):
    """A "Sound call or trap?" judgement call in a module's Essentials: pick, then see the verdict and why.
    Practice only (the drills and checks keep the score). item = {n, q, sound, why}."""

    def __init__(self, **properties):
        super().__init__(**properties)
        self.dom_nodes["n"].textContent = "%s %d" % (state.t("Call", "Décision"), self.item.get("n") or 1)
        self.dom_nodes["text"].textContent = self.item.get("q") or ""
        self.dom_nodes["why"].textContent = self.item.get("why") or ""
        self.out.visible = False
        state.live(self.verdict)

    def _pick(self, said_sound):
        right = bool(said_sound) == bool(self.item.get("sound"))
        verdict = state.t("Sound call", "Bon réflexe") if self.item.get("sound") else state.t("Trap", "Piège")
        self.verdict.text = ("%s · %s" % (state.t("Right", "Exact") if right else state.t("Not quite", "Pas tout à fait"), verdict))
        self.verdict.role = ["call-verdict", "ok" if right else "no"]
        self.btns.visible = False
        self.out.visible = True

    @handle("sound_button", "click")
    def sound_button_click(self, **event_args):
        self._pick(True)

    @handle("trap_button", "click")
    def trap_button_click(self, **event_args):
        self._pick(False)
