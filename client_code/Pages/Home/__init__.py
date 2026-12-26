from anvil import *
from anvil.js import window

from ._anvil_designer import HomeTemplate
from ... import desk, px, state


def _greeting():
    h = window.Date().getHours()
    if state.lang() == "fr":
        return "Bonjour" if h < 18 else "Bonsoir"
    return "Good morning" if h < 12 else "Good afternoon" if h < 18 else "Good evening"


class Home(HomeTemplate):
    """#home (Operate): the member's dashboard from get_dashboard: rank, XP and streak; today's review with the week
    strip; this week's plan (or an invitation to make one); examinations ready; continue where you left off; programs;
    credentials; case of the day; Honour Roll."""

    def __init__(self, args=(), **properties):
        super().__init__(**properties)
        code, claimed = state.store_get("check_code_" + state.lang()), state.store_get("check_claimed")
        if code and code != claimed:  # a readiness check taken before signing in joins the account
            state.call_quiet("claim_check", code)
            state.store_set("check_claimed", code)
        desk.flush()   # practice done before signing in joins the account too
        d = state.call("get_dashboard", px.today(), state.lang())
        if d:
            self._draw(d)

    def _draw(self, d):
        me, n = d["me"], self.dom_nodes
        r = me["rank"]
        first = ((state.me() or {}).get("name") or "").split(" ")[0]
        px.set_text(n["greeting"], "%s, %s" % (_greeting(), first) if first else _greeting())
        bits = [me["title"]] if me.get("title") else []
        bits += (["%d of %d modules complete" % (d["modules_done"], d["modules_total"])] if d["modules_done"] else []) + (
            ["%d of %d drills learned" % (d["learned"], d["total_items"])] if d["learned"] else []) + (
            [state.plural(len(d["credentials"]), "credential")] if d["credentials"] else [])
        if not bits:
            bits = [state.t("Your first module is under way", "Votre premier module est commencé")]
        fresh = not (d["learned"] or d["modules_done"] or me["xp"] or d["credentials"])
        px.set_text(n["sub"], state.t("Start with the first module below. It takes about ten minutes.", "Commencez par le premier module ci-dessous. Il prend environ dix minutes.") if fresh else " · ".join(bits))
        self.rank_box.visible = not fresh
        self.review_card.visible = bool(d["due"] or d["learned"])
        n["due"].hidden = not d["due"]
        px.set_text(n["rank"], r["rank"])
        px.set_text(n["xp"], "%d XP" % me["xp"])
        into = 100 if not r["next_at"] else int(round(100.0 * (me["xp"] - r["floor"]) / (r["next_at"] - r["floor"])))
        self.rank_bar.pct = into
        px.set_text(n["next_rank"], "%d XP to %s" % (r["next_at"] - me["xp"], r["next"]) if r["next"] else "The highest rank")
        px.set_text(n["streak"], state.plural(me["streak"], "day"))
        # today's review
        due = d["due"]
        px.set_text(n["due"], due)
        px.set_text(n["due_title"], "Drills due for review today" if due else "You're up to date")
        px.set_text(n["due_text"], "A few minutes of recall keeps it for months." if due
                    else "New drills come due as your memory needs them. Keep going with a module.")
        self.week_panel.items = d["week"]
        self.review_link.visible, self.programs_link.visible = bool(due), not due
        self._plan(d.get("plan"))
        tracks = {t["id"]: t for t in d["tracks"]}
        self.exams_panel.items = [tracks[i] for i in d["ready_exam"] if i in tracks]
        self.exams_panel.visible = bool(d["ready_exam"])
        # continue / up next
        nx = d.get("next")
        self.next_card.visible, self.all_done.visible = bool(nx), not nx
        if nx:
            st = nx["status"]
            n["next_img"].innerHTML = px.fig(nx.get("fig"))
            px.set_text(n["next_title"], nx["title"])
            px.set_text(n["next_where"], "%s · %s · Module %d" % ("Continue" if st["pct"] else "Up next", nx["track"], nx["n"]))
            px.set_text(n["next_summary"], nx["summary"])
            self._step(n["st_read"], st["read"], "Briefing")
            self._step(n["st_drill"], st["learned"] == st["total"], "Drills %d/%d" % (st["learned"], st["total"]))
            self._step(n["st_ch"], st["challenge_passed"], "Challenge")
            go = n["next_go"]
            go.setAttribute("href", "#module/" + nx["id"])
            go.innerHTML = '<i class="ic ic-arrow"></i>' + ("Continue" if st["pct"] else "Begin")
        self.tracks_panel.items = d["tracks"]
        self.creds_panel.items = d["credentials"]
        self.creds_part.visible = bool(d["credentials"])
        c = d["case"]
        self.case_tone.text, self.case_tone.role = px.tone_badge(c["tone"])
        px.set_text(n["case_where"], "%s · %s" % (c["company"], c["year"]))
        px.set_text(n["case_title"], c["title"])
        px.set_text(n["case_summary"], c["summary"])
        n["case_link"].setAttribute("href", "#cases/" + c["id"])
        self._practice(d.get("check"), d.get("loop"))
        self.honour_panel.items = [dict(h, compact=True) for h in d["honour"]]
        self.honour_part.visible = bool(d["honour"])

    def _practice(self, checks, lp):
        """Five rows: the workshop, this week's claims, the pilot of the month, the gap quiz and Client Day, each with the last result."""
        t = state.t
        p = state.call_quiet("get_practice", state.lang(), px.today())
        rows = []
        if p:
            w = next((x for x in p["workshops"] if x["best"] is None and not x["locked"]), p["workshops"][0])
            rows += [{"title": t("Workshop: %s", "Atelier : %s") % w["title"], "sub": w["sub"], "href": "#workshop/" + w["id"], "val": "%d/100" % w["best"] if w["best"] is not None else ""},
                     {"title": t("Hype or real: this week's ten", "Mythe ou réalité : les dix de la semaine"), "sub": t("Judge the claim, then read the study behind it", "Jugez l'affirmation, puis lisez l'étude qui la soutient"),
                      "href": "#hype", "val": "%d/100" % p["hype"]["best"] if p["hype"]["best"] is not None else ""},
                     {"title": t("Pilot of the month: %s", "Pilote du mois : %s") % p["month"]["name"], "sub": t("Which question would have saved it?", "Quelle question l'aurait sauvé?"),
                      "href": "#graveyard/" + p["month"]["id"], "val": t("Done", "Fait") if p["month"]["done"] else ""}]
        c = (checks or {}).get("gap")
        weak = (t(" · gaps: ", " · lacunes : ") + ", ".join(c["weak"])) if c and c.get("weak") else ""
        rows.append({"title": t("Where are my gaps?", "Où sont mes lacunes?"), "href": "#check/r/" + c["code"], "val": "%d/%d" % (c["score"], c["of"]), "sub": "%s · %s%s" % (c["band"], px.date(c["created"], "short"), weak)} if c
                    else {"title": t("Where are my gaps?", "Où sont mes lacunes?"), "href": "#check", "sub": t("Five decisions in three minutes: which programs to take, which to skip", "Cinq décisions en trois minutes : quels programmes suivre, lesquels sauter")})
        rows.append({"title": t("Client Day", "Journée client"), "href": "#loop/" + lp["id"], "val": lp["verdict"], "sub": "%s · %s · %d%%" % (lp["title"], px.date(lp["finished"], "short"), lp["score"])} if lp
                    else {"title": t("Client Day", "Journée client"), "href": "#loop", "sub": t("One engagement in timed rounds", "Un mandat en rondes chronométrées")})
        self.practice_panel.items = rows

    def _plan(self, p):
        self.plan_card.visible, self.noplan_card.visible = bool(p), not p
        if not p:
            return
        w = p.get("week")
        day = p.get("unit") == "day"
        if w:
            if state.lang() == "fr":
                meta = "%s %d sur %d · %s" % ("Jour" if day else "Semaine", w["n"], p["total_weeks"], p["goal_label"])
                if p.get("behind"):
                    meta += " · %d %s de retard" % (p["behind"], "jour(s)" if day else "semaine(s)")
            else:
                meta = "%s %d of %d · %s" % ("Day" if day else "Week", w["n"], p["total_weeks"], p["goal_label"])
                if p.get("behind"):
                    meta += " · %s behind" % state.plural(p["behind"], "day" if day else "week")
            self.plan_panel.items = w["steps"]
        else:
            meta = state.t("Every step done. Time to aim for the next credential.", "Toutes les étapes sont faites. Visez la prochaine attestation.")
            self.plan_panel.items = []
        px.set_text(self.dom_nodes["plan_meta"], meta)

    def _step(self, node, ok, label):
        node.className = "ui-badge good" if ok else "ui-badge"
        node.innerHTML = '<i class="ic ic-%s"></i>' % ("check" if ok else "clock")
        node.appendChild(window.document.createTextNode(label))
