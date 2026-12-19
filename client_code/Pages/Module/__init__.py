import anvil.js
import anvil.server
from anvil import *
from anvil.js import window

from ._anvil_designer import ModuleTemplate
from ... import px, router, state


LAB_NAMES = {"roi": ("NPV, IRR and payback", "VAN, TRI et délai de récupération"), "rfp": ("RFP decomposer", "Décortiquer un appel d'offres"),
             "triage": ("AI use-case triage", "Trier les cas d'usage d'IA"), "readiness": ("AI-readiness score", "Indice de maturité IA"),
             "sevenr": ("7R picker", "Choisir parmi les 7 R"), "stake": ("Stakeholder map", "Carte des parties prenantes")}
LAYERS = ("ess", "deep", "expert")


class Module(ModuleTemplate):
    """#module/<id>[/deep|/expert]: a module in three layers, open to anyone. Essentials (the must-know ideas, a worked
    example, three "Sound call or trap?" calls), Go deeper (the briefing, Do / Avoid, case files) and Expert notes (the
    senior take, sources, further reading). The last layer chosen is remembered. Members also get the three steps beside
    it: read (mark_read), drill (#study/<id>), the challenge (#challenge/<id>)."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.id = args[0] if args else ""
        want = args[1] if len(args) > 1 else state.store_get("layer", "ess")
        self.layer = want if want in LAYERS else "ess"
        if not self.id:
            router.go("tracks")
            return
        self._load()

    def _load(self):
        r = anvil.server.call("get_module", self.id)
        if not r.get("ok"):
            self.hero.set(title="Module not found", crumbs=[["#tracks", "Programs"], [None, "Not found"]])
            self.body.visible, self.missing_part.visible = False, True
            return
        self.missing_part.visible = False
        self._draw(r["module"])

    def _draw(self, m):
        self.m = m
        px.title(m["title"])
        t = m["track"]
        self.hero.set(fig=m["fig"], title=m["title"], lead=m["summary"],
                      crumbs=[["#tracks", state.t("Programs", "Programmes")], ["#tracks/" + t["id"], t["title"]], [None, "Module %d" % m["n"]]],
                      meta=[["clock", state.t("%d min Essentials · %d min deeper", "%d min d'Essentiel · %d min en profondeur") % (m["essentials_minutes"], m["minutes"])],
                            ["cards", state.t("%d recall · %d calls", "%d rappels · %d décisions") % (m["cards"], m["advice"])],
                            ["target", state.t("Challenge: ", "Défi : ") + m["challenge"]["title"]]])
        self.ess_panel.items = [{"n": i + 1, "text": x} for i, x in enumerate(m["essentials"])]
        px.set_text(self.dom_nodes["ex_title"], m["example"]["title"])
        px.set_text(self.dom_nodes["ex_text"], m["example"]["text"])
        self.calls_panel.items = [dict(c, n=i + 1) for i, c in enumerate(m["calls"])]
        self.expert_panel.items = m["expert"]
        self._show_layer()
        self.brief_panel.items = m["briefing"]
        self.do_panel.items = [{"text": x, "good": True} for x in m["do"]]
        self.dont_panel.items = [{"text": x, "good": False} for x in m["dont"]]
        self.cases_sec.visible = bool(m["cases"])
        self.cases_panel.items = m["cases"]
        self.sources_panel.items = m["sources"]
        self.reading_panel.items = m.get("reading") or []
        self.reading_sec.visible = bool(m.get("reading"))
        self.dom_nodes["library_link"].setAttribute("href", "#library/" + t["id"])
        lab = m.get("lab")
        self.lab_card.visible = bool(lab)
        if lab:
            self.dom_nodes["lab_link"].setAttribute("href", "#labs/" + lab)
            px.set_text(self.dom_nodes["lab_text"], LAB_NAMES.get(lab, ("Open the lab", "Ouvrir le labo"))[1 if m["lang"] == "fr" else 0])
        st = m.get("status")
        self.read_box.visible = bool(st and not st["read"])
        self.guest_card.visible, self.steps_card.visible = not st, bool(st)
        n = self.dom_nodes
        if not st:
            px.set_text(n["guest_text"], "Enrol to drill the %d recall items with spaced repetition, take the challenge "
                        "\u201c%s\u201d, and work toward the %s certificate." % (m["items"], m["challenge"]["title"], t["title"]))
            return
        learned = st["learned"] == st["total"]
        px.set_text(n["mod_of"], "Module %d of %d" % (m["n"], t["count"]))
        self.ring.pct = st["pct"]
        self.complete_box.visible = st["complete"]
        self._dot(self.step1, n["dot1"], st["read"], "I")
        self.read_button.visible = not st["read"]
        self._dot(self.step2, n["dot2"], learned, "II")
        px.set_text(n["drill_title"], "Drill: %d of %d learned" % (st["learned"], st["total"]))
        px.set_text(n["drill_text"], "%d mastered. Rate each one honestly." % st["mastered"])
        self.drill_bar.pct = 100.0 * st["learned"] / max(1, st["total"])
        self._link(n["drill_link"], "#study/" + m["id"], "cards", "Drill again" if st["learned"] else "Start drilling",
                   st["read"] and not learned)
        self._dot(self.step3, n["dot3"], st["challenge_passed"], "III")
        px.set_text(n["ch_title"], "Challenge: " + m["challenge"]["title"])
        px.set_text(n["ch_text"], ("Best score %d%%" % st["challenge"] + ("" if st["challenge_passed"] else " · 70% to pass"))
                    if st["challenge"] else "A realistic scenario. 70% to pass.")
        self._link(n["ch_link"], "#challenge/" + m["challenge"]["id"], "target", "Try again" if st["challenge"] else "Take the challenge",
                   learned and not st["challenge_passed"])
        nl = n["next_link"]
        if m.get("next"):
            nl.setAttribute("href", "#module/" + m["next"]["id"])
            px.set_text(n["next_k"], "Next module")
            px.set_text(n["next_t"], m["next"]["title"])
        else:
            nl.setAttribute("href", "#tracks/" + t["id"])
            px.set_text(n["next_k"], "Last module")
            px.set_text(n["next_t"], "Back to " + t["title"])

    def _show_layer(self):
        for key, part, tab in (("ess", self.ess_part, self.ess_tab), ("deep", self.deep_part, self.deep_tab),
                               ("expert", self.expert_part, self.expert_tab)):
            part.visible = key == self.layer
            tab.role = ["seg", "md-tab", "on"] if key == self.layer else ["seg", "md-tab"]
            state.set_control_attr(tab, "aria-pressed", "true" if key == self.layer else "false")

    def _go_layer(self, key, scroll=False):
        self.layer = key
        state.store_set("layer", key)
        self._show_layer()
        if scroll:
            anvil.js.get_dom_node(self.ess_tab).scrollIntoView({"block": "start", "behavior": "smooth"})

    @handle("ess_tab", "click")
    def ess_tab_click(self, **event_args):
        self._go_layer("ess")

    @handle("deep_tab", "click")
    def deep_tab_click(self, **event_args):
        self._go_layer("deep")

    @handle("expert_tab", "click")
    def expert_tab_click(self, **event_args):
        self._go_layer("expert")

    @handle("to_deep_button", "click")
    def to_deep_button_click(self, **event_args):
        self._go_layer("deep", True)

    @handle("to_expert_button", "click")
    def to_expert_button_click(self, **event_args):
        self._go_layer("expert", True)

    def _dot(self, step, dot, done, numeral):
        step.classes["done"] = bool(done)
        dot.innerHTML = '<i class="ic ic-check"></i><span class="ui-sr">Done</span>' if done else numeral

    def _link(self, a, href, icon, text, primary):
        a.setAttribute("href", href)
        a.className = "ui-btn sm" + (" primary" if primary else "")
        a.innerHTML = '<i class="ic ic-%s"></i>' % icon
        a.appendChild(window.document.createTextNode(text))

    def _mark(self, to_drill):
        r = state.call("mark_read", self.id, px.today())
        if not r:
            return
        state.toast(state.t("Module complete!", "Module terminé!") if r["module_completed"] else state.t("Marked as read · +10 XP", "Marqué comme lu · +10 XP"), "ok")
        if r["module_completed"]:
            px.confetti()
        if to_drill:
            router.go("study", self.id)
        else:
            self._load()

    @handle("read_button", "click")
    def read_button_click(self, **event_args):
        self._mark(False)

    @handle("read_drill_button", "click")
    def read_drill_button_click(self, **event_args):
        self._mark(True)
