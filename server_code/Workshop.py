"""The workshop simulator (#workshop): one hour, five people, and a wall that fills with what you learn.

The page sends the whole list of moves; play() replays it from the start and returns what the room looks like now. Nothing
is kept between calls, so a guest can play too, and the page never holds what it hasn't earned: which questions are weak,
the trust a person needs, the facts nobody asked for, the model read-back and the rubric only come with the debrief, after
the learner has written their own read-back.

A simplified model, and the page says so. The rules (all numbers are here):
    60 minutes, 8 of them kept for the read-back. People drift (-2 trust a move) while nobody has spoken to them, from move 5.
    A good question gets the full answer if the person trusts you enough and any question it builds on was answered;
    otherwise a guarded one, and it may be asked once more. A weak question costs a little trust, a pitch a lot.
    recap 4 min · quiet 3 min · objection 4 min (once) · break 10 min (once)
    The sceptic says it out loud after three moves if they still don't trust you. Leaving it unanswered costs you.
Score (100): facts 8 each (56), average trust 20, the sceptic at 50 or more 8, a recap 6, the read-back rubric 10.
"""
import typing

import anvil.server

from . import common as C
from . import Learning as L
from . import Practice as P
from . import content_en_workshops, content_fr_workshops

HOUR, RESERVE = 60, 8
MOVES = {"recap": 4, "quiet": 3, "objection": 4, "break": 10}
WORKSHOPS = {"en": content_en_workshops.WORKSHOPS, "fr": content_fr_workshops.WORKSHOPS}
BY_ID = {w["id"]: w for ws in WORKSHOPS.values() for w in ws}
FREE_IDS = {ws[0]["id"] for ws in WORKSHOPS.values()}

SAY: dict = {
    "en": {
        "again": "They trust you more now.", "less": "You lost a little trust.", "lot": "You lost trust in the whole room.",
        "guard": "A careful answer. There may be more behind it: earn some trust and ask once more.",
        "recap": "You read back what's on the wall. %s nods and corrects one word. People feel heard.",
        "recap2": "You read the wall back again. Useful, but they've heard it.",
        "quiet": "\"%s, I'd like to hear you on this.\" A pause. Then: %s",
        "quiet_none": "You leave a silence. Everyone has already had a turn, and it does no harm.",
        "objection": "You put your pen down. \"That's a fair worry. Tell me what happened last time.\" %s talks, and you don't defend anything.",
        "break": "Coffee. You stand beside %s and ask nothing about the project. The room comes back lighter.",
        "ignored": "You carried on without an answer. %s sits back, and the others noticed.",
        "tiers": ["They'd invite you back tomorrow", "Useful, with holes in it", "Polite and vague", "They bought a demo, not an answer"],
        "never": "Nobody asked.", "early": "You asked too early: the answer stayed guarded.",
        "after": "It needed an earlier question first.",
        "mood": {"closed": "Arms folded", "quiet": "Hasn't said a word yet", "neutral": "Listening", "lean": "Leaning in"},
    },
    "fr": {
        "again": "On vous fait un peu plus confiance.", "less": "Vous avez perdu un peu de confiance.", "lot": "Vous avez perdu la confiance de toute la salle.",
        "guard": "Une réponse prudente. Il y a peut-être autre chose derrière : gagnez un peu de confiance et reposez la question une fois.",
        "recap": "Vous relisez ce qui est au mur. %s approuve et corrige un mot. Les gens se sentent écoutés.",
        "recap2": "Vous relisez le mur encore une fois. C'est utile, mais on l'a déjà entendu.",
        "quiet": "« %s, j'aimerais vous entendre là-dessus. » Un temps. Puis : %s",
        "quiet_none": "Vous laissez un silence. Tout le monde a déjà parlé, et ça ne fait pas de tort.",
        "objection": "Vous déposez votre crayon. « C'est une inquiétude légitime. Racontez-moi ce qui s'est passé la dernière fois. » %s parle, et vous ne défendez rien.",
        "break": "Pause café. Vous restez près de %s sans parler du projet. La salle revient plus légère.",
        "ignored": "Vous avez continué sans répondre. %s se recule sur sa chaise, et les autres l'ont remarqué.",
        "tiers": ["On vous réinviterait demain", "Utile, avec des trous", "Poli et vague", "On vous a acheté une démo, pas une réponse"],
        "never": "Personne n'a posé la question.", "early": "Posée trop tôt : la réponse est restée prudente.",
        "after": "Il fallait d'abord une autre question.",
        "mood": {"closed": "Bras croisés", "quiet": "N'a pas encore dit un mot", "neutral": "À l'écoute", "lean": "Se penche vers vous"},
    },
}


def lang_of(w):
    return "fr" if w["id"].startswith("fr-") else "en"


def _clamp(v):
    return max(0, min(100, v))


class Room(object):
    def __init__(self, w):
        self.w, self.t = w, SAY[lang_of(w)]
        self.trust = {p[0]: p[3] for p in w["people"]}
        self.names = {p[0]: p[1] for p in w["people"]}
        self.sponsor, self.sceptic = w["people"][0][0], w["sceptic"]
        self.heard, self.stance = set(), set()
        self.asked, self.opened, self.early = {}, set(), {}
        self.wall, self.log = [], []
        self.left, self.n = HOUR, 0
        self.used, self.recaps = set(), 0
        self.event, self.fired, self.closed = False, False, False
        self.line = [self.average()]

    def average(self):
        return sum(self.trust.values()) / float(len(self.trust))

    def bump(self, who, d):
        self.trust[who] = _clamp(self.trust[who] + d)

    def others(self, who, d):
        for p in self.trust:
            if p != who:
                self.bump(p, d)

    def first(self, who):
        return self.names[who].split()[0]

    def cost(self, move):
        if move in MOVES:
            return MOVES[move]
        q = next((q for q in self.w["qs"] if q["id"] == move), None)
        return q["min"] if q else None

    def can(self, move):
        """May this move be made now?"""
        cost = self.cost(move)
        if self.closed or cost is None or self.left - cost < RESERVE:
            return False
        if move == "recap":
            return len(self.wall) >= 2
        if move in ("objection", "break"):
            return move not in self.used
        if move == "quiet":
            return True
        return move not in self.opened and self.asked.get(move, 0) < 2

    def do(self, move):
        if move == "close":
            self.closed = self.n > 0
            return self.closed
        if not self.can(move):
            return False
        waiting = self.event
        self.left -= self.cost(move)
        self.n += 1
        before = dict(self.trust)
        if move in MOVES:
            entry = getattr(self, "_" + move)()
        else:
            entry = self._ask(next(q for q in self.w["qs"] if q["id"] == move))
        if waiting and move != "objection":
            self.event = False
            self.bump(self.sceptic, -8)
            entry["after"] = self.t["ignored"] % self.first(self.sceptic)
        for p in self.trust:
            if self.n > 4 and p not in self.heard:
                self.bump(p, -2)
        if self.n >= 3 and not self.fired and "objection" not in self.used and self.trust[self.sceptic] < 45:
            self.fired = self.event = True
            self.others(self.sceptic, -4)
            entry["event"] = self.w["objection"]
        entry["move"], entry["left"] = move, self.left
        entry["change"] = {p: self.trust[p] - before[p] for p in self.trust if self.trust[p] != before[p]}
        self.log.append(entry)
        self.line.append(self.average())
        return True

    def _ask(self, q):
        who, t = q["to"], self.t
        self.heard.add(who)
        self.asked[q["id"]] = self.asked.get(q["id"], 0) + 1
        e = {"kind": "ask", "who": who, "q": q["q"]}
        if q["kind"] == "good":
            wrong_order = bool(q.get("after")) and q["after"] not in self.opened
            if self.trust[who] >= q.get("need", 0) and not wrong_order:
                self.opened.add(q["id"])
                self.wall.append(q["fact"])
                self.bump(who, 8)
                self.others(who, 2)
                e.update(text=q["open"], note=t["again"], tone="good", fact=q["fact"])
            else:
                self.early[q["id"]] = "after" if wrong_order else "early"
                self.bump(who, 5)
                e.update(text=q.get("guarded") or "...", note=t["guard"], tone="guarded")
        elif q["kind"] == "weak":
            self.opened.add(q["id"])
            self.bump(who, -3)
            self.others(who, -2)
            e.update(text=q["open"], note=t["less"], tone="weak")
        else:
            self.opened.add(q["id"])
            for p in self.trust:
                self.bump(p, (4 if who == self.sponsor else -12) if p == who and p != self.sceptic else -16 if p == self.sceptic else -5)
            e.update(text=q["open"], note=t["lot"], tone="weak")
        return e

    def _recap(self):
        self.recaps += 1
        for p in self.trust:
            self.bump(p, 6 if self.recaps == 1 else 2)
        text = self.t["recap"] % self.first(self.sceptic) if self.recaps == 1 else self.t["recap2"]
        return {"kind": "move", "text": text, "tone": "good" if self.recaps == 1 else ""}

    def _quiet(self):
        silent = [p for p in self.trust if p not in self.heard]
        if not silent:
            return {"kind": "move", "text": self.t["quiet_none"], "tone": ""}
        who = min(silent, key=lambda p: self.trust[p])
        self.heard.add(who)
        self.stance.add(who)
        self.bump(who, 9)
        stance = next(p[4] for p in self.w["people"] if p[0] == who)
        return {"kind": "move", "who": who, "text": self.t["quiet"] % (self.first(who), stance), "tone": "good"}

    def _objection(self):
        self.used.add("objection")
        self.event = False
        self.heard.add(self.sceptic)
        self.bump(self.sceptic, 15)
        return {"kind": "move", "who": self.sceptic, "text": self.t["objection"] % self.first(self.sceptic), "tone": "good"}

    def _break(self):
        self.used.add("break")
        low = min(self.trust, key=lambda p: self.trust[p])
        for p in self.trust:
            self.bump(p, 8 if p == low else 3)
        return {"kind": "move", "who": low, "text": self.t["break"] % self.first(low), "tone": "good"}

    def mood(self, p):
        v = self.trust[p]
        if v < 30:
            return "closed"
        if v >= 55:
            return "lean"
        return "neutral" if p in self.heard else "quiet"

    def public(self):
        facts = {f[0]: f[1] for f in self.w["facts"]}
        people = []
        for pid, name, role, _start, stance in self.w["people"]:
            m = self.mood(pid)
            people.append({"id": pid, "name": name, "role": role, "trust": int(round(self.trust[pid])), "mood": m,
                           "words": self.t["mood"][m], "heard": pid in self.heard, "stance": stance if pid in self.stance else ""})
        return {"left": self.left, "minutes": HOUR, "reserve": RESERVE, "n": self.n, "people": people, "closed": self.closed,
                "wall": [facts[f] for f in self.wall], "log": self.log, "event": self.event, "sceptic": self.sceptic,
                "qs": [{"id": q["id"], "to": q["to"], "name": self.first(q["to"]), "q": q["q"], "min": q["min"], "can": self.can(q["id"]),
                        "again": self.asked.get(q["id"], 0) > 0} for q in self.w["qs"] if q["id"] not in self.opened and self.asked.get(q["id"], 0) < 2],
                "moves": {m: {"min": MOVES[m], "can": self.can(m)} for m in MOVES}}

    def score(self, ticks=0):
        parts = {"facts": 8 * len(self.wall), "trust": int(round(20 * self.average() / 100.0)), "sceptic": 8 if self.trust[self.sceptic] >= 50 else 0,
                 "recap": 6 if self.recaps else 0, "readback": 2 * ticks}
        total = min(100, sum(parts.values()))
        tier = 0 if total >= 80 else 1 if total >= 60 else 2 if total >= 40 else 3
        return total, parts, self.t["tiers"][tier]

    def debrief(self):
        rows = []
        for fid, note, why in self.w["facts"]:
            q = next(q for q in self.w["qs"] if q.get("fact") == fid)
            how = "" if fid in self.wall else self.t["after" if self.early.get(q["id"]) == "after" else "early" if q["id"] in self.early else "never"]
            rows.append({"note": note, "why": why, "found": fid in self.wall, "how": how, "q": q["q"], "tip": q["why"], "to": self.names[q["to"]]})
        weak = [{"q": q["q"], "why": q["why"]} for q in self.w["qs"] if q["kind"] != "good" and self.asked.get(q["id"])]
        return {"facts": rows, "weak": weak, "line": [int(round(v)) for v in self.line]}


def replay(w, moves):
    room = Room(w)
    if isinstance(moves, (list, tuple)):
        for m in moves[:40]:
            if isinstance(m, str):
                room.do(m)
    return room


def _open(workshop_id) -> typing.Any:
    """(the workshop, None) or (None, a refusal): unknown id, or one that belongs to lifetime access."""
    w = BY_ID.get(workshop_id) if isinstance(workshop_id, str) else None
    if w is None:
        return None, C.fail("That workshop doesn't exist.")
    if w["id"] not in FREE_IDS and not P.unlocked():
        return None, dict(P.locked(), title=w["title"])
    return w, None


@anvil.server.callable
def get_workshop(workshop_id, moves=None):
    """The brief and the room, replayed to `moves` (a draft kept in the browser)."""
    w, refusal = _open(workshop_id)
    if refusal:
        return refusal
    return C.ok(workshop={k: w[k] for k in ("id", "title", "client", "situation", "goal", "module")}, room=replay(w, moves).public(),
                best=P.best("workshop", w["id"]))


@anvil.server.callable
def play_workshop(workshop_id, moves):
    w, refusal = _open(workshop_id)
    return refusal or C.ok(room=replay(w, moves).public())


@anvil.server.callable
def debrief_workshop(workshop_id, moves, readback):
    """What was missed and why, the model read-back and the rubric: only once the learner has written theirs."""
    w, refusal = _open(workshop_id)
    if refusal:
        return refusal
    room = replay(w, moves)
    if not room.closed:
        return C.fail("Close the workshop first.")
    if len(C.text(readback, 4000, multiline=True)) < P.MIN_ANSWER:
        return C.fail("Write your read-back first: at least a few sentences (%d characters)." % P.MIN_ANSWER)
    total, parts, tier = room.score()
    return C.ok(debrief=room.debrief(), model=w["model"], rubric=w["rubric"], score=total, parts=parts, tier=tier)


@anvil.server.callable(require_user=True)
def save_workshop(workshop_id, moves, readback, points, client_day=None):
    me = C.require_user()
    w, refusal = _open(workshop_id)
    if refusal:
        return refusal
    room = replay(w, moves)
    text = C.text(readback, 4000, multiline=True)
    if not room.closed or len(text) < P.MIN_ANSWER:
        return C.fail("Close the workshop and write your read-back first.")
    clean, _pct = L.score_points(points, len(w["rubric"]))
    total, parts, tier = room.score(sum(clean))
    r = P.record(me, "workshop", w["id"], total, {"moves": [e["move"] for e in room.log], "text": text, "points": clean}, client_day, xp=20)
    return dict(r, parts=parts, tier=tier) if r.get("ok") else r
