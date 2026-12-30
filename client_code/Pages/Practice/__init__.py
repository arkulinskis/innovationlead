import anvil.server
from anvil import *

from ._anvil_designer import PracticeTemplate
from ... import desk, px, state

KIND = {"workshop": ("Workshop", "Atelier"), "tender": ("Tender", "Appel d'offres"), "interview": ("Interview", "Entrevue"),
        "grave": ("Pilot graveyard", "Cimetière des pilotes"), "value": ("Value lab", "Labo de la valeur"), "hype": ("Hype or real", "Mythe ou réalité")}
PAGE = {"workshop": "workshop", "tender": "tender", "interview": "interview", "grave": "graveyard", "value": "value", "hype": "hype"}


class Practice(PracticeTemplate):
    """#practice: everything to practise, in one list (get_practice), and the member's last runs (get_practice_log)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        if state.me():
            desk.flush()
        t = state.t
        d = anvil.server.call("get_practice", state.lang(), px.today())

        def rows(items, page):
            return [{"title": x["title"], "sub": x["sub"], "href": "#%s/%s" % (page, x["id"]), "locked": x["locked"],
                     "val": "%d/100" % x["best"] if x["best"] is not None else ""} for x in items]
        self.workshop_panel.items = rows(d["workshops"], "workshop")
        self.tender_panel.items = rows(d["tenders"], "tender")
        self.value_panel.items = rows(d["values"], "value") + [
            {"title": t("Your own numbers", "Vos propres chiffres"), "sub": t("The same sheet, empty, for a case of yours", "La même feuille, vide, pour un cas à vous"), "href": "#value/own"},
            {"title": t("Six labs", "Six labos"), "sub": t("NPV, RFP, AI triage, data readiness, 7 Rs, stakeholders", "VAN, appel d'offres, tri de l'IA, données, 7 R, parties prenantes"), "href": "#labs"}]
        done = sum(1 for x in d["interviews"] if x["best"] is not None)
        m, h = d["month"], d["hype"]
        self.speak_panel.items = [
            {"title": t("Ready for the interview", "Prêt pour l'entrevue"), "sub": t("Ten questions you're likely to get, with a good answer after yours", "Dix questions probables, avec une bonne réponse après la vôtre"),
             "href": "#interview", "val": "%d/10" % done if done else ""},
            {"title": t("Record my pitch", "Enregistrer mon argumentaire"), "sub": t("Three minutes, played back to you. The recording stays on your device", "Trois minutes, à réécouter. L'enregistrement reste sur votre appareil"), "href": "#pitch"},
            {"title": t("French business vocabulary", "Vocabulaire d'affaires en français"), "sub": t("%d terms, with the words that sound right and aren't", "%d termes, avec les mots qui sonnent juste et ne le sont pas") % d["terms"], "href": "#vocab"}]
        self.quick_panel.items = [
            {"title": t("Hype or real: this week's ten", "Mythe ou réalité : les dix de la semaine"), "sub": t("Judge the claim, then read the study behind it", "Jugez l'affirmation, puis lisez l'étude qui la soutient"),
             "href": "#hype", "val": "%d/100" % h["best"] if h["best"] is not None else ""},
            {"title": t("Pilot of the month: %s", "Pilote du mois : %s") % m["name"], "sub": t("Which question would have saved it?", "Quelle question l'aurait sauvé?"), "href": "#graveyard/" + m["id"],
             "val": t("Done", "Fait") if m["done"] else ""},
            {"title": t("The pilot graveyard", "Le cimetière des pilotes"), "sub": t("Twelve pilots that never went live, and why", "Douze pilotes jamais mis en service, et pourquoi"), "href": "#graveyard",
             "val": "%d/%d" % (d["graves_done"], d["graves"]) if d["graves_done"] else ""}]
        self.meeting_panel.items = [
            {"title": t("Discovery question deck", "Jeu de questions de découverte"), "sub": t("%d questions by role and industry, with what to listen for", "%d questions par rôle et par secteur, avec quoi écouter") % d["cards"], "href": "#deck"},
            {"title": t("Template kit", "Trousse de modèles"), "sub": t("Follow-up email, business case, workshop agenda, pilot plan. In English and French", "Courriel de suivi, dossier de décision, atelier, projet pilote. En français et en anglais"), "href": "#kit"},
            {"title": t("The Clinic", "La clinique"), "sub": t("Margin notes on a document of yours", "Des notes en marge d'un document à vous"), "href": "#studio"},
            {"title": t("Client Day", "Journée client"), "sub": t("One engagement in timed rounds", "Un mandat en rondes chronométrées"), "href": "#loop"}]
        self.log_part.visible = False
        if state.me():
            log = anvil.server.call_s("get_practice_log", state.lang())
            self.log_part.visible = bool(log["runs"])
            self.log_panel.items = [{"title": r["title"] or t(*KIND[r["kind"]]), "sub": "%s · %s" % (t(*KIND[r["kind"]]), px.date(r["created"])), "val": "%d/100" % r["score"],
                                     "href": "#" + PAGE[r["kind"]] + ("/" + r["ref"] if r["kind"] != "hype" else "")} for r in log["runs"][:6]]
