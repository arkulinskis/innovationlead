import json

import anvil.server
from anvil import *

from ._anvil_designer import WorkshopTemplate
from ... import desk, px, state

MOVES = {"recap": ("Read back what's on the wall", "Relire ce qui est au mur"), "quiet": ("Make room for whoever is quiet", "Donner la parole à qui se tait"),
         "objection": ("Name the worry in the room", "Nommer l'inquiétude dans la salle"), "break": ("Take a coffee break", "Prendre une pause café")}
PARTS = [("facts", "Facts on the wall", "Faits au mur", 56), ("trust", "Trust in the room", "Confiance dans la salle", 20), ("sceptic", "The sceptic, won over", "La personne sceptique, gagnée", 8),
         ("recap", "You played it back", "Vous avez relu à voix haute", 6), ("readback", "Your read-back", "Votre relecture", 10)]


class Workshop(WorkshopTemplate):
    """#workshop/<id>: the workshop simulator. Every move goes to the server, which replays the hour (Workshop.py) and
    returns the room; the 3D room and the words beside it are drawn from that same reply. Then the learner writes the
    read-back, and only after that come the missed facts, the model answer and the rubric. The moves are kept in this
    browser, so a reload continues the same hour."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        self.id = args[0] if args else state.t("first", "fr-first")
        self.moves, self.filter, self.text = [], "", ""
        self.d: dict = {}
        self._load_draft()
        r = anvil.server.call("get_workshop", self.id, self.moves)
        self.lock_part.visible = self.missing_part.visible = self.main_part.visible = False
        if r.get("locked"):
            px.set_text(self.dom_nodes["lock_title"], r["title"])
            self.lock_part.visible = True
            return
        if not r.get("ok"):
            self.missing_part.visible = True
            return
        self.main_part.visible = True
        w, n = r["workshop"], self.dom_nodes
        self.w, self.room = w, r["room"]
        px.title(w["title"])
        for k in ("title", "client", "situation", "goal"):
            px.set_text(n[k], w[k])
        n["learn"].setAttribute("href", "#module/" + w["module"])
        n["best"].hidden = r["best"] is None
        px.set_text(n["best"], state.t("Your best: %d/100", "Votre meilleur : %d/100") % (r["best"] or 0))
        self.stage.on_person = self._only
        self._draw()

    # ---- the draft in this browser
    def _load_draft(self):
        try:
            d = json.loads(state.store_get("pk_ws_" + self.id) or "{}")
            self.moves, self.text = [m for m in d.get("moves", []) if isinstance(m, str)], d.get("text") or ""
        except Exception:
            pass

    def _keep(self, text=None):
        if text is not None:
            self.text = text
        state.store_set("pk_ws_" + self.id, json.dumps({"moves": self.moves, "text": self.text}))

    # ---- drawing
    def _draw(self):
        r, n, t = self.room, self.dom_nodes, state.t
        started, closed = bool(self.moves), r["closed"]
        self.brief_part.visible, self.play_part.visible = not started, started and not closed
        self.end_part.visible = closed
        words = "; ".join("%s: %s" % (p["name"], p["words"]) for p in r["people"])
        self.stage.show(r, t("The workshop room. ", "La salle de l'atelier. ") + words)
        px.set_text(n["clock"], r["left"])
        self.people_panel.items = r["people"]
        desk.fill(n["wall"], *[desk.el("li", "", x) for x in r["wall"]])
        n["wall_none"].hidden = bool(r["wall"])
        self._log()
        if closed:
            self._end()
        elif started:
            self._choices()

    def _log(self):
        n, log = self.dom_nodes, self.room["log"]
        names = {p["id"]: p["name"] for p in self.room["people"]}

        def entry(e):
            kids = []
            if e["kind"] == "ask":
                kids += [desk.el("p", "you", e["q"]), desk.el("p", "they", None, desk.el("b", "", names[e["who"]] + " "), desk.el("span", "", e["text"]))]
            else:
                kids.append(desk.el("p", "they", e["text"]))
            for k in ("note", "after"):
                if e.get(k):
                    kids.append(desk.el("p", "effect " + (e.get("tone") or "") if k == "note" else "effect weak", e[k]))
            if e.get("event"):
                kids.append(desk.el("p", "event", e["event"]))
            return desk.el("div", "pk-say", None, *kids)
        desk.fill(n["latest"], *([entry(log[-1])] if log else []))
        desk.fill(n["before"], *[entry(e) for e in reversed(log[:-1])])
        n["before_box"].hidden = len(log) < 2

    def _only(self, pid):
        """Clicking someone in the room shows the questions for them."""
        if self.moves and not self.room["closed"]:
            self.filter = "" if self.filter == pid else pid
            self._choices()

    def _choices(self):
        r, t = self.room, state.t
        key = state.focus_key()
        event = r["event"]
        self.who_panel.items = [{"key": "", "text": t("Everyone", "Tout le monde"), "on": not self.filter, "pick": self._filter}] + [
            {"key": p["id"], "text": p["name"].split(" ")[0], "on": self.filter == p["id"], "pick": self._filter} for p in r["people"]]
        qs = [q for q in r["qs"] if not self.filter or q["to"] == self.filter]
        self.q_panel.items = [{"key": "q-" + q["id"], "text": q["q"], "off": not q["can"], "pick": self._ask,
                               "sub": "%s · %s min%s" % (q["name"], q["min"], t(" · asked once already", " · déjà posée une fois") if q["again"] else "")} for q in qs]
        self.dom_nodes["no_q"].hidden = bool(qs)
        order = ["objection", "quiet", "recap", "break"] if event else ["recap", "quiet", "objection", "break"]
        self.move_panel.items = [{"key": "m-" + m, "text": t(*MOVES[m]), "sub": "%d min" % r["moves"][m]["min"], "off": not r["moves"][m]["can"], "pick": self._ask,
                                  "tone": "call" if event and m == "objection" else ""} for m in order]
        state.refocus(self.play_part, key)

    def _filter(self, pid):
        self.filter = pid
        self._choices()

    # ---- moves
    def _ask(self, key):
        self._play(key[2:])

    def _play(self, move):
        r = state.call("play_workshop", self.id, self.moves + [move])
        if not r:
            return
        self.moves.append(move)
        self.room = r["room"]
        self._keep()
        self._draw()

    @handle("start_button", "click")
    def start_button_click(self, **event_args):
        self.brief_part.visible, self.play_part.visible = False, True
        self._choices()
        self.play_part.scroll_into_view(smooth=True)

    @handle("close_button", "click")
    def close_button_click(self, **event_args):
        if not self.moves:
            state.toast(state.t("Ask at least one question first.", "Posez au moins une question d'abord."), "error")
            return
        self._play("close")

    @handle("restart_button", "click")
    def restart_button_click(self, **event_args):
        self._again()

    @handle("again_button", "click")
    def again_button_click(self, **event_args):
        self._again()

    def _again(self):
        self.moves, self.text, self.filter = [], "", ""
        self._keep()
        self.room = anvil.server.call("get_workshop", self.id)["room"]
        self._draw()
        self.stage.scroll_into_view()

    # ---- the read-back and the debrief
    def _end(self):
        t = state.t
        self.debrief_part.visible = False
        self.d = {}
        self.answer.setup(self._reveal, self._save, lambda points: self.d["score"] + 2 * sum(points), after=self._debrief, keep=self._keep, value=self.text,
                          label=t("Eight minutes left. Read back what you heard, then say the next step.", "Il reste huit minutes. Relisez ce que vous avez entendu, puis dites la prochaine étape."),
                          placeholder=t("What I heard today is...", "Voici ce que j'ai entendu aujourd'hui..."))

    def _reveal(self, text):
        self.d = state.call("debrief_workshop", self.id, self.moves, text)
        return self.d

    def _save(self, points):
        r = desk.save("save_workshop", self.id, self.moves, self.answer.text, points, px.today())
        self._parts(dict(self.d["parts"], readback=2 * sum(points)))
        if r or not state.me():
            state.store_set("pk_ws_" + self.id, "{}")   # kept: the next visit starts a new hour
        return r

    def _parts(self, parts):
        t = state.t
        desk.fill(self.dom_nodes["parts"], *[desk.el("li", "", None, desk.el("span", "", t(en, fr)), desk.el("b", "", "%d/%d" % (parts[k], top))) for k, en, fr, top in PARTS])

    def _debrief(self):
        d, n, t = self.d, self.dom_nodes, state.t
        self.debrief_part.visible = True
        px.set_text(n["tier"], d["tier"])
        self._parts(d["parts"])
        rows = d["debrief"]["facts"]
        missed = [f for f in rows if not f["found"]]
        px.set_text(n["missed_head"], t("What stayed in the room: %d of %d facts", "Ce qui est resté dans la salle : %d faits sur %d") % (len(missed), len(rows)) if missed
                    else t("You left with every fact", "Vous repartez avec tous les faits"))
        out = []
        for f in missed:
            out.append(desk.el("li", "", None, desk.el("b", "", f["note"]), desk.el("p", "", f["why"]), desk.el("p", "muted", "%s %s: \u201c%s\u201d" % (f["how"], f["to"], f["q"]) if state.lang() == "en"
                               else "%s %s : « %s »" % (f["how"], f["to"], f["q"])), desk.el("p", "tip", f["tip"])))
        for w in d["debrief"]["weak"]:
            out.append(desk.el("li", "weak", None, desk.el("b", "", t("You asked: %s", "Vous avez demandé : %s") % w["q"]), desk.el("p", "tip", w["why"])))
        desk.fill(n["missed"], *out)
        self._line(d["debrief"]["line"])

    def _line(self, values):
        """Average trust after each move, as a small line with its first and last value in words."""
        n = max(1, len(values) - 1)
        pts = " ".join("%.1f,%.1f" % (i * 300.0 / n, 74 - v * 0.68) for i, v in enumerate(values))
        self.dom_nodes["line"].innerHTML = ('<svg viewBox="-4 0 308 80" preserveAspectRatio="none" aria-hidden="true"><path d="M0 40h300" stroke="var(--c-line)" stroke-dasharray="4 4" vector-effect="non-scaling-stroke"/>'
                                            '<polyline points="%s" fill="none" stroke="var(--c-accent)" stroke-width="3" stroke-linejoin="round" vector-effect="non-scaling-stroke"/></svg>' % pts)
        px.set_text(self.dom_nodes["line_text"], state.t("Average trust went from %d to %d.", "La confiance moyenne est passée de %d à %d.") % (values[0], values[-1]))

    @handle("offer_button", "click")
    def offer_button_click(self, **event_args):
        desk.offer(state.t("This workshop", "Cet atelier"))
