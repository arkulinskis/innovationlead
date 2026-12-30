from anvil import *
import anvil.js
from anvil.js import window

from ._anvil_designer import RoomTemplate
from ... import px


class Room(RoomTemplate):
    """The workshop room in 3D (theme/assets/il-nd.js), drawn from the simulator's state: who leans in, who folds their
    arms, what is on the wall, how much of the hour is gone. show(room) after every move. The page says the same in words
    beside it; on_person(id) runs when someone in the room is clicked."""

    def __init__(self, **properties):
        self._scene, self._data, self._shown = None, None, False
        self.on_person = None
        super().__init__(**properties)
        self._pick = anvil.js.report_exceptions(self._person)
        self.add_event_handler("show", self._on_show)
        self.add_event_handler("hide", self._on_hide)

    def show(self, room, label=""):
        log = room.get("log") or []
        self._data = px.js({"people": [{"id": p["id"], "name": p["name"], "mood": p["mood"]} for p in room["people"]], "wall": room["wall"],
                            "left": room["left"], "minutes": room["minutes"], "speaker": log[-1].get("who") if log else None})
        self.dom_nodes["box"].setAttribute("aria-label", label)
        if self._shown:
            self._draw()

    def _draw(self):
        if self._data is None:
            return
        if self._scene is None:
            self._scene = window.ILND.room(self.dom_nodes["box"], self._data, self._pick)
        else:
            self._scene.update(self._data)

    def _on_show(self, **event_args):
        self._shown = True
        self._draw()

    def _on_hide(self, **event_args):
        self._shown = False
        if self._scene is not None:
            self._scene.dispose()
            self._scene = None

    def _person(self, pid):
        if self.on_person:
            self.on_person(str(pid))
