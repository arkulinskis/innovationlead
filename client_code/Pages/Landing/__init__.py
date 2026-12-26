import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import LandingTemplate
from ... import desk, lifetime, px, router, state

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
    """#landing (Persuade): the front door, in the current class. The hero is the workshop room (Components/Room): a real
    example three moves in, and the visitor asks the next ones. Then the exercises, the strategy wall (a wish list sorts into Now / Next / Later), then the three layers, practice (gap quiz, Clinic, Client Day),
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
            self.sample_cert.cert = dict(sample, issued=cat["sample_issued"])
        if cat:
            self.programs_panel.items = cat["tracks"]
            n = self.dom_nodes
            n["n_tracks"].textContent = str(len(cat["tracks"]))
            n["n_modules"].textContent = str(cat["totals"]["modules"])
            n["n_cases"].textContent = str(cat["cases"])
            n["n_hours"].textContent = ("%s" % cat["totals"]["essentials_hours"]).replace(".", "," if state.lang() == "fr" else ".")
        self.labs_panel.items = [{"title": x["title"], "sub": x["blurb"], "href": "#labs/" + x["id"], "val": "%d min" % x["minutes"]} for x in anvil.server.call_s("get_labs", state.lang())["labs"]]
        self._price()
        self._exercises()
        self._workshop()
        cases = anvil.server.call_s("get_cases", state.lang())
        self.cases_panel.items = cases["cases"][:3]
        honour = anvil.server.call_s("get_honour_roll")["items"][:6]
        self.honour_panel.items = honour
        self.honour_part.visible = bool(honour)

    def _price(self):
        """The answer to "Is it really free?": the one-time price only once it can be paid."""
        on, price = lifetime.gate_on(), lifetime.status().get("price") or 39
        px.set_text(self.dom_nodes["price_en"], "Lifetime access, $%d once, adds the other workshops and tenders and the full template kit." % price if on
                    else "The practice exercises are open to everyone too.")
        px.set_text(self.dom_nodes["price_fr"], "L'accès à vie, %d $ une seule fois, ajoute les autres ateliers et appels d'offres et la trousse de modèles complète." % price if on
                    else "Les exercices de pratique sont ouverts à tous eux aussi.")

    def _exercises(self):
        t, p = state.t, state.t("", "fr-")
        self.ex_panel.items = [
            {"title": t("Find your gaps", "Trouvez vos lacunes"), "sub": t("Five decisions in three minutes: which programs to take, which to skip", "Cinq décisions en trois minutes : quels programmes suivre, lesquels sauter"), "href": "#check"},
            {"title": t("Bid or pass", "Soumissionner ou passer"), "sub": t("Read the tender, mark the clauses, defend the decision", "Lisez l'appel d'offres, annotez les clauses, défendez la décision"), "href": "#tender/" + p + "museum"},
            {"title": t("Build the numbers", "Monter les chiffres"), "sub": t("Sources that disagree, and a finance director who asks", "Des sources qui se contredisent, et une direction des finances qui questionne"), "href": "#value/" + p + "notes"},
            {"title": t("Ready for the interview", "Prêt pour l'entrevue"), "sub": t("Ten questions, with a good answer after yours", "Dix questions, avec une bonne réponse après la vôtre"), "href": "#interview"},
            {"title": t("Record my pitch", "Enregistrer mon argumentaire"), "sub": t("Three minutes. The recording stays on your device", "Trois minutes. L'enregistrement reste sur votre appareil"), "href": "#pitch"}]
        self.ex2_panel.items = [
            {"title": t("Hype or real", "Mythe ou réalité"), "sub": t("Thirty claims clients repeat, and what the study found", "Trente phrases que les clients répètent, et ce que l'étude a trouvé"), "href": "#hype"},
            {"title": t("The pilot graveyard", "Le cimetière des pilotes"), "sub": t("Twelve pilots that never went live, and why", "Douze pilotes jamais mis en service, et pourquoi"), "href": "#graveyard"},
            {"title": t("Discovery question deck", "Jeu de questions de découverte"), "sub": t("By role and industry, for the meeting itself", "Par rôle et par secteur, pour la rencontre elle-même"), "href": "#deck"},
            {"title": t("French business vocabulary", "Vocabulaire d'affaires en français"), "sub": t("What a Québec boardroom says, and what to avoid", "Ce qui se dit dans une salle de conférence québécoise, et quoi éviter"), "href": "#vocab"},
            {"title": t("Template kit", "Trousse de modèles"), "sub": t("Four documents you'll be asked for in the first month", "Quatre documents qu'on vous demandera le premier mois"), "href": "#kit"}]

    # ---- the workshop room: an example three moves in, then the visitor's own turns, all answered by the simulator
    def _workshop(self):
        t = state.t
        self.ws = t("first", "fr-first")
        self.dom_nodes["ws_go"].setAttribute("href", "#workshop/" + self.ws)
        self.moves = [t("complaint", "gel"), t("freeze", "poste"), "demo"]     # two good questions, then one that costs trust
        self.ahead = [t("before", "avant"), t("walk", "lundi"), t("count", "commande"), t("twice", "signature")]
        w = anvil.server.call_s("get_workshop", self.ws, self.moves)
        px.set_text(self.dom_nodes["ws_where"], w["workshop"]["client"])
        self.asked = 0
        self._room(w["room"])

    def _room(self, room):
        t, n = state.t, self.dom_nodes
        words = "; ".join("%s: %s" % (p["name"], p["words"]) for p in room["people"])
        self.stage.show(room, t("The workshop room. ", "La salle de l'atelier. ") + words)
        desk.fill(n["moods"], *[desk.el("li", p["mood"], None, desk.el("b", "", p["name"].split(" ")[0]), desk.el("span", "", p["words"])) for p in room["people"]])
        desk.fill(n["ws_latest"], desk.said(room["log"][-1], room["people"]))
        qs = {q["id"]: q for q in room["qs"]}
        left = [qs[i] for i in self.ahead if i in qs and i not in self.moves][:2] if self.asked < 3 else []
        px.set_text(n["ws_next"], (t("Your turn. Ask a better one:", "À vous. Posez une meilleure question :") if not self.asked else t("Ask another:", "Une autre question :")) if left
                    else t("%d minutes left on the clock. Play the whole hour from the start.", "Il reste %d minutes. Jouez l'heure au complet, depuis le début.") % room["left"])
        self.turn_panel.items = [{"key": q["id"], "text": q["q"], "sub": "%s · %s min" % (q["name"], q["min"]), "off": not q["can"], "pick": self._turn} for q in left]

    def _turn(self, qid):
        r = state.call("play_workshop", self.ws, self.moves + [qid])
        if r:
            self.moves.append(qid)
            self.asked += 1
            self._room(r["room"])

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
