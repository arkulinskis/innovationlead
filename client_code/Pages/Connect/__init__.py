from anvil import *

from ._anvil_designer import ConnectTemplate
from ... import auth, px, router, state


class Connect(ConnectTemplate):
    """#connect/<code>: a game (City Fun Time) asks to play this person's lessons. The code is the one the game shows;
    saying yes gives the game its key (server_code/PlayAlong.py). Signed-out visitors sign in first and come back here."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        state.heading(self.title, 1)
        state.live(self.lead)
        state.set_control_attr(self.code_box, "aria-label", "The code the game shows")
        self._code = args[0] if args else ""
        self._look()

    def _show(self, title, lead, part=None):
        self.title.text, self.lead.text = title, lead
        self.ask_part.visible, self.code_part.visible = part == "ask", part == "code"

    def _look(self):
        if not self._code:
            self._show("Connect a game", "Type the code the game shows you.", "code")
            return
        d = state.call("play_look", self._code)
        if not d or not d["found"]:
            self._show("That code has expired", "Press Connect in the game again, or type the code it shows now.", "code")
            return
        px.set_text(self.dom_nodes["code"], d["code"])
        self._show("Connect %s?" % d["game"], "You are signed in as %s. Check that the game shows the same code." % state.me()["email"], "ask")

    @handle("yes_button", "click")
    def yes_button_click(self, **event_args):
        r = state.call("play_connect", self._code)
        if r:
            self._show("Connected", "Go back to %s: your lessons are waiting there. You can close this tab." % r["game"])
        else:
            self._code = ""
            self._look()

    @handle("other_button", "click")
    def other_button_click(self, **event_args):
        auth.sign_out()
        router.go("connect", self._code)

    @handle("code_box", "pressed_enter")
    def code_box_pressed_enter(self, **event_args):
        self.code_button_click()

    @handle("code_button", "click")
    def code_button_click(self, **event_args):
        self._code = (self.code_box.text or "").strip()
        if self._code:
            router.replace("connect", self._code)
            self._look()
