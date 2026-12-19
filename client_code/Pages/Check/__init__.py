import anvil.server
import anvil.js
from anvil import *
from anvil.js import window

from ._anvil_designer import CheckTemplate
from ... import px, router, state
from ...Dialogs.LinkBox import LinkBox

STORE_KEY = "check_code"


class Check(CheckTemplate):
    """#check: "Where are my gaps?", open to anyone, in the current class (English or French).
    - #check: the 5-question gap quiz, one question per area of the job (get_check("gap", lang)).
    - #check/<track>: that program's 5-question check. 5/5 opens the final exam (skip it), 3-4 = review, 0-2 = take it.
    - #check/r/<code>: a saved result, shown to anyone without names (get_check_result).
    Each choice is recorded on the server first and only then reveals the right answer and why (reveal_check);
    save_check scores the recorded choices. Keys: 1-4 choose, Enter / Space / right arrow for the next question."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self._items: list = []
        self._i, self._run, self._revealed, self._busy, self._listening = 0, None, False, False, False
        self._scope = "gap"
        self._code = ""
        self._opts = [self.opt0, self.opt1, self.opt2, self.opt3]
        self._key_fn = anvil.js.report_exceptions(self._key)
        self.dom_nodes["signup_link"].addEventListener("click", anvil.js.report_exceptions(self._signup_click))
        a = list(args or [])
        if a and a[0] == "r" and len(a) > 1:
            self._load_result(str(a[1]).strip().upper())
        else:
            if a and a[0]:
                self._scope = str(a[0])
            self._intro()

    # ---- views
    def _show(self, view):
        self.intro_part.visible = view == "intro"
        self.run_part.visible = view == "run"
        self.result_part.visible = view == "result"
        self.missing_part.visible = view == "missing"

    def _is_gap(self):
        return self._scope in ("gap", "fr-gap")

    def _intro(self):
        t = state.t
        n = self.dom_nodes
        cat = anvil.server.call_s("get_catalog", state.lang())
        tracks = cat["tracks"]
        gaps_name = t("Where are my gaps?", "Où sont mes lacunes?")
        if self._is_gap():
            self.hero.set(fig="judgement", title=gaps_name,
                          lead=t("Five real calls from the job, one per area: deals and RFPs, business value, tech breadth, "
                                 "executives, workshops and delivery. Three minutes, and you'll know which programs to take "
                                 "and which to skip.",
                                 "Cinq vraies décisions du métier, une par domaine : appels d'offres, valeur d'affaires, "
                                 "étendue technique, direction, ateliers et livraison. Trois minutes pour savoir quels "
                                 "programmes suivre et lesquels sauter."),
                          meta=[["clock", t("About 3 minutes", "Environ 3 minutes")], ["target", "5 questions"],
                                ["lock", t("No account needed", "Aucun compte requis")]])
            px.set_text(n["intro_note"], t("Every result gets its own link to share; it never shows your name. Already sure about a "
                                           "program? Check it on its own: 5 out of 5 opens its final exam.",
                                           "Chaque résultat a son propre lien à partager, sans jamais afficher votre nom. Déjà à "
                                           "l'aise avec un programme? Vérifiez-le seul : 5 sur 5 ouvre son examen final."))
            self.start_button.text = t("Start the gap quiz", "Commencer le questionnaire")
        else:
            tr = next((x for x in tracks if x["id"] == self._scope), None)
            if tr is None:
                self.hero.set(fig="judgement", title=t("Not found", "Introuvable"), crumbs=[["#check", gaps_name], [None, "?"]])
                self._show("missing")
                return
            self.hero.set(fig="judgement", title=t("Check: %s", "Vérification : %s") % tr["title"],
                          lead=t("Five questions from this program's four modules. 5 out of 5: skip it, the final exam opens "
                                 "now. 3 or 4: review the modules you missed. Fewer: take the program.",
                                 "Cinq questions tirées des quatre modules du programme. 5 sur 5 : passez votre tour, l'examen "
                                 "final s'ouvre. 3 ou 4 : revoyez les modules manqués. Moins : suivez le programme."),
                          crumbs=[["#check", gaps_name], ["#tracks/" + tr["id"], tr["code"]], [None, t("Check", "Vérification")]],
                          meta=[["clock", t("About 3 minutes", "Environ 3 minutes")], ["target", "5 questions"]])
            px.set_text(n["intro_note"], t("Answer honestly: a skip only helps if you really know it. The exam still has to be passed.",
                                           "Répondez honnêtement : sauter un programme n'aide que si vous le maîtrisez. "
                                           "Il faut quand même réussir l'examen."))
            self.start_button.text = t("Start the check", "Commencer la vérification")
        self.programs_panel.items = [{"id": x["id"], "code": x["code"], "title": x["title"], "best": x.get("check_best")}
                                     for x in tracks if x["id"] != self._scope]
        px.set_text(n["programs_head"], t("Or check one program", "Ou vérifiez un programme") if self._is_gap()
                    else t("Other programs", "Autres programmes"))
        last = state.store_get(STORE_KEY + "_" + state.lang())
        self.last_card.visible = bool(last) and self._is_gap()
        if last:
            n["last_link"].setAttribute("href", "#check/r/" + str(last))
            px.set_text(n["last_text"], t("Open result %s", "Ouvrir le résultat %s") % last)
        self._show("intro")

    @handle("start_button", "click")
    def start_button_click(self, **event_args):
        r = state.call("get_check", self._scope, state.lang())
        if not r:
            return
        self._run, self._items, self._scope = r["run"], list(r["items"]), r["scope"]
        self._i, self._revealed = 0, False
        px.title(state.t("Check in progress", "Vérification en cours"))
        self._show("run")
        self._listen(True)
        self._draw_item()
        state.focus(self.opt0)

    def _draw_item(self):
        it = self._items[self._i]
        n = self.dom_nodes
        total = len(self._items)
        self.bar.pct = 100.0 * (self._i + (1 if self._revealed else 0)) / max(1, total)
        px.set_text(n["count"], "%d / %d" % (self._i + 1, total))
        px.set_text(n["b_area"], it.get("area_title") or "")
        px.set_text(n["b_track"], "%s · %s" % (it["track_code"], it["track_title"]))
        px.set_text(n["q"], it["q"])
        for i, b in enumerate(self._opts):
            opt = it["options"][i] if i < len(it["options"]) else ""
            b.text = "%d.  %s" % (i + 1, opt)
            b.visible = bool(opt)
            b.enabled = not self._revealed
            if not self._revealed:
                b.role = ["ck-opt"]
        self.back.visible = self._revealed
        self.next_button.visible = self._revealed
        last = self._i + 1 >= total
        self.next_button.text = state.t("See my result", "Voir mon résultat") if last else state.t("Next question", "Question suivante")
        px.set_text(n["keys"], state.t("Enter for the next question", "Entrée pour la question suivante") if self._revealed
                    else state.t("Press 1 to 4 to choose", "Appuyez sur 1 à 4 pour choisir"))

    def _answer(self, choice):
        if self._revealed or self._busy or not self._items or choice >= len(self._items[self._i]["options"]):
            return
        it = self._items[self._i]
        self._busy = True
        try:
            r = anvil.server.call_s("reveal_check", self._run, it["id"], choice)
        finally:
            self._busy = False
        if not r or not r.get("ok"):
            state.toast((r or {}).get("error") or state.t("That didn't work. Start again.", "Ça n'a pas fonctionné. Recommencez."), "error")
            self._listen(False)
            self._intro()
            return
        self._revealed = True
        self._draw_item()
        right, first = int(r["answer"]), int(r["first"])
        for i, b in enumerate(self._opts):
            b.role = ["ck-opt"] + (["right"] if i == right else (["wrong"] if i == first else []))
        n = self.dom_nodes
        ok = bool(r["correct"])
        self.verdict.classes["sound"], self.verdict.classes["trap"] = ok, not ok
        n["verdict_ic"].className = "ic ic-check" if ok else "ic ic-alert"
        px.set_text(n["verdict_t"], state.t("Right call", "Bonne décision") if ok
                    else state.t("Not this time: the answer is %d", "Pas cette fois : la réponse est %d") % (right + 1))
        px.set_text(n["why"], r["why"])
        px.set_text(n["from"], state.t("Taught in: %s", "Enseigné dans : %s") % it["module_title"])
        state.focus(self.next_button)

    def _next(self):
        if not self._revealed or self._busy:
            return
        if self._i + 1 < len(self._items):
            self._i += 1
            self._revealed = False
            self._draw_item()
            state.focus(self.opt0)
            return
        self._busy = True
        try:
            r = state.call("save_check", self._run)
        finally:
            self._busy = False
        self._listen(False)
        if not r:
            self._intro()
            return
        if r["result"]["kind"] == "gap":
            state.store_set(STORE_KEY + "_" + r["result"]["lang"], r["code"])
        router.replace("check", "r", r["code"])
        self._draw_result(r["result"], claimable=False)
        if r["result"]["score"] >= 5:
            px.confetti()

    @handle("opt0", "click")
    def opt0_click(self, **event_args):
        self._answer(0)

    @handle("opt1", "click")
    def opt1_click(self, **event_args):
        self._answer(1)

    @handle("opt2", "click")
    def opt2_click(self, **event_args):
        self._answer(2)

    @handle("opt3", "click")
    def opt3_click(self, **event_args):
        self._answer(3)

    @handle("next_button", "click")
    def next_button_click(self, **event_args):
        self._next()

    # ---- result
    def _load_result(self, code):
        r = anvil.server.call("get_check_result", code)
        if not r.get("ok"):
            self.hero.set(fig="judgement", title=state.t("Result not found", "Résultat introuvable"),
                          crumbs=[["#check", state.t("Where are my gaps?", "Où sont mes lacunes?")], [None, "?"]])
            self._show("missing")
            return
        res = r["result"]
        if res["lang"] != state.lang():
            state.set_lang(res["lang"])
        self._draw_result(res, claimable=r["claimable"])

    def _draw_result(self, res, claimable):
        t = state.t
        self._code = res["code"]
        self._scope = res["scope"]
        n = self.dom_nodes
        gap = res["kind"] == "gap"
        if gap:
            head = res["band"]
            name = t("Where are my gaps?", "Où sont mes lacunes?")
        else:
            head = res["verdict"]
            name = "%s · %s" % (res["track"]["code"], res["track"]["title"]) if res.get("track") else t("Program check", "Vérification")
        px.title("%s: %d / 5" % (name, res["score"]))
        self.hero.set(fig="judgement", title=name, lead=head["title"],
                      crumbs=[["#check", t("Where are my gaps?", "Où sont mes lacunes?")], [None, res["code"]]],
                      meta=[["target", t("%d of 5 right", "%d sur 5") % res["score"]], ["calendar", px.date(res["created"], "long")]])
        px.set_text(n["score"], str(res["score"]))
        px.set_text(n["of"], "/ 5")
        px.set_text(n["band"], head["title"])
        px.set_text(n["band_text"], head["text"])
        px.set_text(n["when"], t("Taken %s", "Fait le %s") % px.date(res["created"], "long"))
        n["sample"].hidden = not res.get("demo")
        me = state.me()
        self.claim_box.visible = bool(me and claimable)
        self.guest_box.visible = not me
        n["again_link"].setAttribute("href", "#check" if gap else "#check/" + res["scope"])
        self.areas_card.visible = gap
        if gap:
            self.areas_panel.items = res["areas"]
            self.review_card.visible = False
            n["main_link"].setAttribute("href", "#plan" if me else "#auth/signup")
            px.set_text(n["main_text"], t("Build my 30-day plan", "Bâtir mon plan de 30 jours"))
        else:
            rev = res.get("review") or []
            self.review_panel.items = [{"id": m["id"], "title": m["title"], "track": t("Module %d", "Module %d") % m["n"]} for m in rev]
            self.review_card.visible = bool(rev)
            px.set_text(n["review_head"], t("Modules to review", "Modules à revoir"))
            px.set_text(n["review_lead"], t("Read the Essentials of each (about 10 minutes), then go to the exam.",
                                            "Lisez l'Essentiel de chacun (environ 10 minutes), puis passez à l'examen."))
            tid = res["track"]["id"] if res.get("track") else ""
            if head["key"] == "take":
                n["main_link"].setAttribute("href", "#tracks/" + tid)
                px.set_text(n["main_text"], t("Start the program", "Commencer le programme"))
            else:
                n["main_link"].setAttribute("href", ("#exam/" + tid) if me else "#auth/signup")
                px.set_text(n["main_text"], t("Go to the final exam", "Aller à l'examen final"))
        self._show("result")

    def _signup_click(self, event):
        if not state.me():
            router.remember_after("#check/r/" + self._code)

    @handle("share_button", "click")
    def share_button_click(self, **event_args):
        url = window.location.origin + window.location.pathname + "#check/r/" + self._code
        try:
            window.navigator.clipboard.writeText(url)
            state.toast(state.t("Link copied. It shows the score, never your name.",
                                "Lien copié. Il montre le score, jamais votre nom."), "ok")
        except Exception:
            alert(LinkBox(link=url), buttons=[], role="app-dialog")

    @handle("claim_button", "click")
    def claim_button_click(self, **event_args):
        r = state.call("claim_check", self._code)
        if r:
            self.claim_box.visible = False
            state.toast(state.t("Saved to your account.", "Enregistré dans votre compte."), "ok")

    # ---- keyboard
    def _listen(self, on):
        if on and not self._listening:
            window.document.addEventListener("keydown", self._key_fn)
            self._listening = True
        elif not on and self._listening:
            window.document.removeEventListener("keydown", self._key_fn)
            self._listening = False

    def _key(self, event):
        tag = str(getattr(event.target, "tagName", "") or "")
        if tag in ("INPUT", "TEXTAREA", "SELECT"):
            return
        k = str(getattr(event, "key", "") or "")
        if not self._revealed and k in ("1", "2", "3", "4"):
            self._answer(int(k) - 1)
        elif self._revealed and k in ("Enter", " ", "ArrowRight"):
            event.preventDefault()
            self._next()

    @handle("", "hide")
    def form_hide(self, **event_args):
        self._listen(False)

    @handle("", "show")
    def form_show(self, **event_args):
        if self.run_part.visible:
            self._listen(True)
