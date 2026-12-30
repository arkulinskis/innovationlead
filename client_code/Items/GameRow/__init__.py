from anvil import *

from ._anvil_designer import GameRowTemplate
from ... import px, state


class GameRow(GameRowTemplate):
    """A game connected to this account. item = {id, game, created, used, plays} (my_games). Raises x-changed."""

    def __init__(self, **properties):
        super().__init__(**properties)
        g = self.item
        px.set_text(self.dom_nodes["title"], g["game"])
        px.set_text(self.dom_nodes["sub"], "connected %s · %s played" % (px.date(g["created"]), state.plural(g["plays"], "lesson")))

    @handle("off_button", "click")
    def off_button_click(self, **event_args):
        if state.call("disconnect_game", self.item["id"]):
            state.toast("%s is disconnected." % self.item["game"], "ok")
            self.parent.raise_event("x-changed")
