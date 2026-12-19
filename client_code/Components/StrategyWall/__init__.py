from anvil import *
from anvil.js import window

from ._anvil_designer import StrategyWallTemplate
from ... import state


class StrategyWall(StrategyWallTemplate):
    """The landing hero's strategy wall (PX.wall). Mounted when shown, in the class's language; cleaned up when hidden."""

    def __init__(self, **properties):
        self._stop = None
        super().__init__(**properties)
        self.add_event_handler("show", self._on_show)
        self.add_event_handler("hide", self._on_hide)

    def _on_show(self, **event_args):
        if self._stop is None:
            self._stop = window.PX.wall(self.dom_nodes["box"], state.lang())

    def _on_hide(self, **event_args):
        if self._stop is not None:
            self._stop()
            self._stop = None
