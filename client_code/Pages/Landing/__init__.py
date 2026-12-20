import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import LandingTemplate
from ... import router, state

SAMPLE = {
    "en": {"holder": "Priya Raman", "credential": "Certificate in Business Value and Financial Modeling",
           "code": "ILC-VAL-2026-T4WX9N", "track": "value", "lang": "en", "demo": True,
           "modules": ["Value drivers, ROI and payback", "The business case a CFO signs",
                       "From IT shopping list to phased roadmap", "Value realization"]},
    "fr": {"holder": "Geneviève Tremblay", "credential": "Certificat en valeur d'affaires et modélisation financière",
           "code": "ILC-FVA-2026-K7PQ2M", "track": "fr-value", "lang": "fr", "demo": True,
           "modules": ["Leviers de valeur, RCI et récupération", "L'analyse de rentabilité qu'un VP Finances signe",
                       "De la liste d'achats TI à la feuille de route", "La réalisation des bénéfices"]},
}
YT_VIDEO = "Ud7qUj2UIIw"   # short pitch on YouTube
YT_HOWTO = "ZVUU4hCUeag"   # step-by-step how-to on YouTube
SAMPLE_DAYS_AGO = 12   # fallback only: the real date comes from get_catalog (sample_issued)


class Landing(LandingTemplate):
    """#landing (Persuade): the front door, in the current class. The hero is the strategy wall (Components/StrategyWall:
    an IT shopping list sorts into Now / Next / Later), then the three layers, practice (gap quiz, Clinic, Client Day),
    order-taker vs lead, the programs (get_catalog), the two classes, the labs (get_labs), three case files, the sample
    certificate with a credential lookup, the Honour Roll (get_honour_roll) and questions. Static copy lives in the
    template in both languages (.en-only / .fr-only, shown by html[data-class])."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        me = state.me()
        self.guest_cta.visible, self.member_cta.visible = not me, bool(me)
        self.band_guest.visible, self.band_member.visible = not me, bool(me)
        self.dom_nodes["yt_cover"].addEventListener("click", self._play)
        self.dom_nodes["yt_cover_howto"].addEventListener("click", self._play_howto)
        sample = SAMPLE[state.lang()]
        self.sample_cert.cert = dict(sample, issued=str(window.Date(window.Date.now() - SAMPLE_DAYS_AGO * 86400000).toISOString()))
        state.set_control_attr(self.code_box, "aria-label", "Credential ID")
        cat = state.call("get_catalog", state.lang())
        if cat and cat.get("sample_issued"):
            sample = SAMPLE[state.lang()]
        self.sample_cert.cert = dict(sample, issued=cat["sample_issued"])
        if cat:
            self.programs_panel.items = cat["tracks"]
            n = self.dom_nodes
            n["n_tracks"].textContent = str(len(cat["tracks"]))
            n["n_modules"].textContent = str(cat["totals"]["modules"])
            n["n_cases"].textContent = str(cat["cases"])
            n["n_hours"].textContent = ("%s" % cat["totals"]["essentials_hours"]).replace(".", "," if state.lang() == "fr" else ".")
        self.labs_panel.items = anvil.server.call_s("get_labs", state.lang())["labs"]
        cases = anvil.server.call_s("get_cases", state.lang())
        self.cases_panel.items = cases["cases"][:3]
        honour = anvil.server.call_s("get_honour_roll")["items"][:6]
        self.honour_panel.items = honour
        self.no_honour.visible = not honour
        self.honour_panel.visible = bool(honour)

    def _embed(self, node, vid, title):
        """Swap a video's cover for YouTube's player (privacy-enhanced); nothing loads from YouTube before this click."""
        self.dom_nodes[node].innerHTML = (
            '<iframe src="https://www.youtube-nocookie.com/embed/' + vid + '?autoplay=1&rel=0&playsinline=1" '
            'title="' + title + '" allow="autoplay; encrypted-media; picture-in-picture; fullscreen" allowfullscreen '
            'referrerpolicy="strict-origin-when-cross-origin"></iframe>')

    def _play(self, event):
        self._embed("yt_frame", YT_VIDEO, "Innovation Lead video")

    def _play_howto(self, event):
        self._embed("yt_frame_howto", YT_HOWTO, "Innovation Lead how-to video")

    @handle("code_box", "pressed_enter")
    def code_box_pressed_enter(self, **event_args):
        self.verify_button_click()

    @handle("verify_button", "click")
    def verify_button_click(self, **event_args):
        code = (self.code_box.text or "").strip()
        if code:
            router.go("verify", code.upper())
