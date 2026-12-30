import json

import anvil.server
from anvil import *

from ._anvil_designer import ValueTemplate
from ... import desk, px, state, valuemodel as vm

LABELS = {"volume": ("Items a year", "Unités par année"), "minutes": ("Minutes saved per item", "Minutes gagnées par unité"), "rate": ("Cost of an hour ($)", "Coût d'une heure ($)"),
          "adoption": ("Items that will use it (%)", "Unités qui l'utiliseront (%)"), "cash": ("Freed time that becomes money (%)", "Temps libéré qui devient de l'argent (%)"),
          "oneoff": ("One-time cost ($)", "Coût de départ ($)"), "run": ("Yearly cost to run ($)", "Coût annuel d'exploitation ($)")}


class Value(ValueTemplate):
    """#value[/<case>|own]: choose one figure out of sources that disagree, watch the result move (valuemodel.py), answer
    the finance director on the two figures it depends on most, then compare. "own": the same sheet, empty, for a case of
    your own; it never leaves the browser."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.id = args[0] if args else state.t("notes", "fr-notes")
        self.own = self.id == "own"
        n, t = self.dom_nodes, state.t
        self.d: dict = {}
        self.case: dict = {}
        self.answers: list = []
        try:
            self.w = json.loads(state.store_get("pk_val_" + self.id) or "{}")
        except Exception:
            self.w = {}
        for k in ("picks", "notes"):
            if not isinstance(self.w.get(k), dict):
                self.w[k] = {}
        r: dict = {"ok": True, "best": None} if self.own else anvil.server.call("get_value", self.id)
        self.main_part.visible, self.missing_part.visible = bool(r.get("ok")), not r.get("ok")
        if not r.get("ok"):
            return
        if self.own:
            self.case = {"title": t("Your own numbers", "Vos propres chiffres"), "client": t("Only in this browser", "Seulement dans ce navigateur"), "module": t("value-case", "fr-value-case"),
                         "situation": t("The same sheet for a case of yours. For each figure, write where it comes from: finance will ask.", "La même feuille pour un cas à vous. Pour chaque chiffre, notez d'où il vient : les finances le demanderont."),
                         "inputs": [{"key": k, "label": t(*LABELS[k]), "sources": None} for k in vm.KEYS]}
        else:
            self.case = r["case"]
        c = self.case
        px.title(c["title"])
        px.set_text(n["title"], c["title"])
        px.set_text(n["client"], c["client"])
        px.set_text(n["situation"], c["situation"])
        n["learn"].setAttribute("href", "#module/" + c["module"])
        n["best"].hidden = r["best"] is None
        px.set_text(n["best"], t("Your best: %d/100", "Votre meilleur : %d/100") % (r["best"] or 0))
        self.cfo_part.visible = self.after_part.visible = False
        self.ask_button.visible, self.export_button.visible = not self.own, self.own
        self._figures()
        self._result()

    def _figures(self):
        ours = {x["key"]: x for x in self.d["lines"]} if self.d else {}
        self.figure_panel.items = [dict({"key": i["key"], "label": i["label"], "sources": i["sources"], "value": self.w["picks"].get(i["key"]), "note": self.w["notes"].get(i["key"]), "change": self._change},
                                        **({"pick": ours[i["key"]]["pick"], "why": ours[i["key"]]["why"]} if ours else {})) for i in self.case["inputs"]]
        if self.own:
            for form in self.figure_panel.get_components():
                getattr(form, "dom_nodes")["note"].hidden = False

    def _change(self, key, value, note):
        self.w["picks"][key], self.w["notes"][key] = value, note
        state.store_set("pk_val_" + self.id, json.dumps(self.w))
        self._result()

    def _result(self):
        n, t = self.dom_nodes, state.t
        v = vm.clean(self.w["picks"])
        n["waiting"].hidden, n["shown"].hidden = v is not None, v is None
        self.ask_button.enabled = self.export_button.enabled = v is not None
        if v is None:
            left = sum(1 for k in vm.KEYS if self.w["picks"].get(k) is None)
            px.set_text(n["waiting"], t("%d figures still to choose.", "Encore %d chiffres à choisir.") % left)
            return
        r = vm.result(v)
        px.set_text(n["net"], desk.money(r["net"]))
        px.set_text(n["payback"], desk.months(r["payback"]))
        px.set_text(n["npv"], desk.money(r["npv"]))
        n["npv"].className = "bad" if r["npv"] < 0 else ""
        px.set_text(n["path"], t("%s hours freed, worth %s. Money that leaves a budget: %s. Less %s to run it.", "%s heures libérées, d'une valeur de %s. Argent qui sort d'un budget : %s. Moins %s d'exploitation.")
                    % (desk.number(r["hours"]), desk.money(r["gross"]), desk.money(r["gain"]), desk.money(v["run"])))
        names = {i["key"]: i["label"] for i in self.case["inputs"]}
        rows = vm.swings(v)
        top = max(1.0, rows[0][1])
        out = []
        for k, drop in rows:
            bar = desk.el("i")
            bar.style.width = "%.1f%%" % max(0.0, 100 * drop / top)
            edge = vm.breakeven(v, k)
            out.append(desk.el("li", "", None, desk.el("span", "", names[k]), desk.el("span", "bar", None, bar), desk.el("b", "", desk.money(-drop)),
                               desk.el("small", "muted", t("zero at %s", "zéro à %s") % desk.number(edge, 0 if edge >= 100 else 1) if edge is not None else t("no single value brings it to zero", "aucune valeur ne le ramène à zéro"))))
        desk.fill(n["swings"], *out)

    # ---- the finance director
    @handle("ask_button", "click")
    def ask_button_click(self, **event_args):
        r = state.call("ask_value", self.id, vm.clean(self.w["picks"]))
        if not r:
            return
        n = self.dom_nodes
        for i, q in enumerate(r["questions"]):
            px.set_text((n["cfo1"], n["cfo2"])[i], "%s : « %s »" % (q["label"], q["q"]) if state.lang() == "fr" else "%s: \u201c%s\u201d" % (q["label"], q["q"]))
        self.cfo_part.visible = True
        self.cfo_part.scroll_into_view(smooth=True)

    @handle("compare_button", "click")
    def compare_button_click(self, **event_args):
        self.answers = [(self.cfo1_box.text or "").strip(), (self.cfo2_box.text or "").strip()]
        r = state.call("reveal_value", self.id, vm.clean(self.w["picks"]), self.answers)
        if not r:
            return
        self.d = r
        n, t = self.dom_nodes, state.t
        self._figures()
        px.set_text(n["model"], r["model"])
        px.set_text(n["ours"], t("With our figures: %s a year net, paid back in %s, %s over three years.", "Avec nos chiffres : %s net par année, récupéré en %s, %s sur trois ans.")
                    % (desk.money(r["result"]["net"]), desk.months(r["result"]["payback"]), desk.money(r["result"]["npv"])))
        self.rubric.items = [t("My first answer would satisfy a finance director", "Ma première réponse convaincrait une direction des finances"), t("My second answer would too", "Ma deuxième réponse aussi")]
        self.compare_button.visible = self.ask_button.visible = False
        self.cfo1_box.enabled = self.cfo2_box.enabled = False
        self.after_part.visible = True
        self.after_part.scroll_into_view(smooth=True)

    @handle("save_button", "click")
    def save_button_click(self, **event_args):
        points, t = self.rubric.value(), state.t
        r = desk.save("save_value", self.id, vm.clean(self.w["picks"]), self.answers, points, px.today())
        if r is None and state.me():
            return
        self.rubric.lock()
        self.save_button.visible = False
        px.set_text(self.dom_nodes["score"], "%d/100" % (r["score"] if r else self.d["points"] + 15 * sum(points)))
        px.set_text(self.dom_nodes["said"], t("Saved. +%d XP", "Enregistré. +%d XP") % r["xp_gained"] if r else t("Kept in this browser until you create a free account.", "Gardé dans ce navigateur jusqu'à la création d'un compte gratuit."))

    @handle("clear_button", "click")
    def clear_button_click(self, **event_args):
        from ... import router
        state.store_set("pk_val_" + self.id, "{}")
        router.show()

    @handle("export_button", "click")
    def export_button_click(self, **event_args):
        t, v = state.t, vm.clean(self.w["picks"])
        r = vm.result(v)
        lines = ["# " + t("Value sheet", "Feuille de valeur"), "| %s | %s | %s |" % (t("Figure", "Chiffre"), t("Value", "Valeur"), t("Where it comes from", "D'où il vient")) + "\n| --- | --- | --- |\n" + "\n".join(
            "| %s | %s | %s |" % (i["label"], desk.number(v[i["key"]], 0 if v[i["key"]] == int(v[i["key"]]) else 1), (self.w["notes"].get(i["key"]) or "").replace("|", "/")) for i in self.case["inputs"]),
            "- %s: %s\n- %s: %s\n- %s: %s" % (t("Net per year", "Net par année"), desk.money(r["net"]), t("Payback", "Récupération"), desk.months(r["payback"]), t("Three years, at 10%", "Trois ans, à 10 %"), desk.money(r["npv"])),
            t("A simplified model: the same benefit every year, no tax, 10% discount rate.", "Modèle simplifié : même gain chaque année, sans impôt, taux d'actualisation de 10 %.")]
        desk.download("value-sheet.md", "\n\n".join(lines) + "\n")
