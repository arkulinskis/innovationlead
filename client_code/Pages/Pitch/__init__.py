import json

from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import PitchTemplate
from ... import px, state

TOPICS = {
    "en": [("who", "Who you are, in 60 seconds", 60, ["The kind of client you help", "One result, with a number", "What you'd like to talk about today"]),
           ("rec", "A recommendation, in 3 minutes", 180, ["The decision you want, in the first sentence", "The problem, in the client's words", "The number, and where it comes from", "What could go wrong, said by you first", "The next step, with a date"]),
           ("no", "Why we shouldn't build this, in 2 minutes", 120, ["What you heard and respect in the idea", "The one reason that settles it", "What you'd do in its place", "A question, then silence"])],
    "fr": [("who", "Qui vous êtes, en 60 secondes", 60, ["Le genre de client que vous aidez", "Un résultat, avec un chiffre", "Ce dont vous aimeriez parler aujourd'hui"]),
           ("rec", "Une recommandation, en 3 minutes", 180, ["La décision demandée, dès la première phrase", "Le problème, dans les mots du client", "Le chiffre, et d'où il vient", "Ce qui pourrait mal tourner, dit par vous en premier", "La prochaine étape, avec une date"]),
           ("no", "Pourquoi on ne devrait pas le faire, en 2 minutes", 120, ["Ce que vous retenez de bon dans l'idée", "La raison qui tranche", "Ce que vous feriez à la place", "Une question, puis le silence"])]}


class Pitch(PitchTemplate):
    """#pitch: record yourself, listen, take it again. The recorder is the engine in theme/assets/il-nd.js (ILND.recorder):
    it asks for the microphone or camera only on a click, keeps the takes in this browser and never uploads anything."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self._rec, self.at = None, "rec"
        self.notes_box.text = state.store_get("pk_pitch_notes") or ""
        self._topic()

    def _topic(self):
        rows = TOPICS[state.lang()]
        self.topic_panel.items = [{"key": k, "text": text, "on": k == self.at, "pick": self._pick} for k, text, _s, _p in rows]
        row = next(r for r in rows if r[0] == self.at)
        self.seconds = row[2]
        self.rubric.items = row[3]
        if self._rec is not None:
            self._rec.limit(self.seconds)

    def _pick(self, key):
        self.at = key
        focus = state.focus_key()
        self._topic()
        state.refocus(self.topic_panel, focus)

    @handle("notes_box", "change")
    def notes_box_change(self, **event_args):
        state.store_set("pk_pitch_notes", self.notes_box.text or "")

    @handle("", "show")
    def form_show(self, **event_args):
        self._rec = window.ILND.recorder(self.dom_nodes["rec"], px.js({"limit": self.seconds, "lang": state.lang()}))

    @handle("", "hide")
    def form_hide(self, **event_args):
        if self._rec is not None:
            self._rec.dispose()   # stops the microphone and the camera too
            self._rec = None
