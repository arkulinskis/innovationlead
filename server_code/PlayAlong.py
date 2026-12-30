"""Learn while you play: another app (first: City Fun Time) plays this course's recorded lessons, with captions.

This app stays in charge of who hears what. A game never gets the lessons themselves, only a key that its player gave it
here and that this app can take back at any moment:
    1. the game asks  POST /_/api/play/start   {app}              -> {code, secret, url}
    2. the player opens  #connect/<code>  here, signs in and says yes (client_code/Pages/Connect)
    3. the game asks  POST /_/api/play/claim   {secret}           -> {status: waiting | gone | ready, key}
    4. with the key   POST /_/api/play/lessons {key}              -> the list; "open" says which ones this person may hear
                      POST /_/api/play/lesson  {key, id}          -> {url, says: [[millisecond, text], ...]}: a link good for hours
                      POST /_/api/play/leave   {key}              -> the key stops working
Bodies are JSON sent as text/plain (so the browser needs no preflight); a refusal is {ok: false, why, error}. why:
"key" connect again, "locked" not for this person, "off" switched off here, "setup" the App Secret is missing, "ask" bad question.

WHO may listen is one setting, play_access (Admin > Overview > Lessons in games): "everyone" with an account, "buyers" of lifetime
access, or "nobody". may_hear() is the one place that decides, so a rule per lesson or per game goes there.

The recordings are in a private bucket behind a Worker (APP_MAKER/media/voice) that only answers signed links; the App Secret
`voice_key` is https://<key>@<worker's address>. play_data.py (texts + timings) is written by course-voice/playalong.py.
Only hashes of keys are stored (table play_links)."""
import base64
import datetime as dt
import hashlib
import hmac
import json
import re
import secrets
import time
import zlib

import anvil.server
from anvil.tables import app_tables

from . import Lifetime
from . import common as C

GAMES = {"cityfuntime": "City Fun Time"}      # who may ask at all: key -> the name the player reads on the connect page
ACCESS = ("everyone", "buyers", "nobody")
WAIT = dt.timedelta(minutes=15)               # a code nobody confirmed is worthless after this
LETTERS = "ABCDEFGHJKMNPQRSTUVWXYZ23456789"    # no I, L, O, 0, 1
MAX_WAITING = 400                             # codes waiting at once, so nobody can fill the table


def _hash(s):
    return hashlib.sha256(("play:" + str(s)).encode()).hexdigest()


def _old(row):
    c = row["created"]
    return c is None or C.now() - (c if c.tzinfo else c.replace(tzinfo=dt.timezone.utc)) > WAIT


def access():
    a = C.get_setting("play_access")
    return a if a in ACCESS else "everyone"


def may_hear(user, track=None):
    """May this person hear this lesson in a game? (track None = any lesson)"""
    if C.is_admin(user):
        return True
    return {"everyone": True, "buyers": Lifetime.unlocked(user), "nobody": False}[access()]


def signed(file, secs):
    """A link to the recording that works for a few hours (long enough to pause and come back), or None without the secret."""
    m = re.match(r"^https://([0-9a-f]{64})@([\w.-]+)/?$", Lifetime._secret("voice_key"))
    if not m:
        return None
    from . import play_data as P
    path, exp = "%s/%s.mp3" % (P.COURSE, file), int(time.time()) + int(secs) * 2 + 3 * 3600
    sig = hmac.new(m.group(1).encode(), ("GET\n%s\n%d" % (path, exp)).encode(), hashlib.sha256).hexdigest()
    return "https://%s/%s?exp=%d&sig=%s" % (m.group(2), path, exp, sig)


# ------------------------------------------------------------------------------------------------ the game asks
def _no(why, error):
    return {"ok": False, "why": why, "error": error}


def _ask():
    """The question as a dict of short strings."""
    try:
        b = anvil.server.request.body   # a Media object, or already text
        raw = getattr(b, "get_bytes")() if hasattr(b, "get_bytes") else b.encode("utf-8") if isinstance(b, str) else bytes(b or b"")
        d = json.loads(raw.decode("utf-8")) if len(raw) < 4000 else None
    except Exception:   # not JSON: the caller reads "ask"
        d = None
    return {k: v for k, v in d.items() if isinstance(v, str)} if isinstance(d, dict) else {}


def _holder(q):
    """(row, user) behind a key, or (None, None): unknown, disconnected, or the account is gone or switched off."""
    key = q.get("key") or ""
    row = app_tables.play_links.get(key_hash=_hash(key)) if len(key) > 20 else None
    user = C.live_user(row["user"]) if row is not None else None
    if user is None or user["enabled"] is False:
        return None, None
    return row, user


GONE = ("key", "This game isn't connected any more. Connect it again.")


def start(q):
    game = q.get("app")
    if game not in GAMES:
        return _no("ask", "Unknown game.")
    waiting = list(app_tables.play_links.search(user=None))
    for r in [r for r in waiting if _old(r)]:
        r.delete()
        waiting.remove(r)
    if len(waiting) >= MAX_WAITING:
        return _no("busy", "Too many people are connecting right now. Try again in a few minutes.")
    code = "".join(secrets.choice(LETTERS) for _ in range(8))
    secret = secrets.token_urlsafe(32)
    app_tables.play_links.add_row(game=game, code=code, secret_hash=_hash(secret), created=C.now(), plays=0)
    return C.ok(code=code[:4] + "-" + code[4:], secret=secret, page="#connect/" + code, minutes=int(WAIT.total_seconds() // 60))


def claim(q):
    secret = q.get("secret") or ""
    row = app_tables.play_links.get(secret_hash=_hash(secret)) if len(secret) > 20 else None
    if row is None or _old(row):
        return C.ok(status="gone")
    if row["user"] is None:
        return C.ok(status="waiting")
    key = secrets.token_urlsafe(32)
    row["key_hash"], row["secret_hash"], row["code"] = _hash(key), None, None   # the key is handed out once
    return C.ok(status="ready", key=key)


def lessons(q):
    row, user = _holder(q)
    if row is None:
        return _no(*GONE)
    from . import play_data as P
    open_ = may_hear(user)
    return C.ok(course=P.COURSE, name=C.name_of(user), access=access(), groups=P.GROUPS,
                lessons=[{"id": t[0], "group": t[2], "title": t[3], "lang": t[4], "secs": t[5], "open": open_ and may_hear(user, t)}
                         for t in P.TRACKS])


def lesson(q):
    row, user = _holder(q)
    if row is None:
        return _no(*GONE)
    from . import play_data as P
    t = next((t for t in P.TRACKS if t[0] == q.get("id")), None)
    if t is None:
        return _no("ask", "That lesson doesn't exist any more.")
    if not may_hear(user, t):
        return _no("off", "Listening in games is switched off right now.") if access() == "nobody" \
            else _no("locked", "This lesson comes with full access to the course.")
    url = signed(t[1], t[5])
    if url is None:
        return _no("setup", "The recordings aren't connected yet. Please try again later.")
    row["used"], row["plays"] = C.now(), (row["plays"] or 0) + 1
    return C.ok(id=t[0], title=t[3], group=P.GROUPS[t[2]], lang=t[4], secs=t[5], url=url,
                says=json.loads(zlib.decompress(base64.b85decode(t[6])).decode("utf-8")))


def leave(q):
    row, _user = _holder(q)
    if row is not None:
        row.delete()
    return C.ok()


def _reply(f):
    return anvil.server.HttpResponse(200, json.dumps(f(_ask()), ensure_ascii=False),
                                     headers={"Content-Type": "application/json; charset=utf-8", "Cache-Control": "no-store"})


@anvil.server.http_endpoint("/play/start", methods=["POST"], enable_cors=True)
def play_start(**kw):
    return _reply(start)


@anvil.server.http_endpoint("/play/claim", methods=["POST"], enable_cors=True)
def play_claim(**kw):
    return _reply(claim)


@anvil.server.http_endpoint("/play/lessons", methods=["POST"], enable_cors=True)
def play_lessons(**kw):
    return _reply(lessons)


@anvil.server.http_endpoint("/play/lesson", methods=["POST"], enable_cors=True)
def play_lesson(**kw):
    return _reply(lesson)


@anvil.server.http_endpoint("/play/leave", methods=["POST"], enable_cors=True)
def play_leave(**kw):
    return _reply(leave)


# ------------------------------------------------------------------------------------------------ the player says yes, here
def _waiting(code):
    code = re.sub(r"[^A-Z0-9]", "", str(code or "").upper())
    row = app_tables.play_links.get(code=code) if len(code) == 8 else None
    return row if row is not None and row["user"] is None and not _old(row) else None


@anvil.server.callable(require_user=True)
def play_look(code):
    """What the connect page shows: which game waits behind this code."""
    if C.rate_limited("play_code", 30, 600):
        return C.fail("Too many tries. Wait ten minutes, please.")
    row = _waiting(code)
    if row is None:
        return C.ok(found=False)
    return C.ok(found=True, game=GAMES.get(row["game"], "A game"), code=row["code"][:4] + "-" + row["code"][4:],
                may=may_hear(C.me()))


@anvil.server.callable(require_user=True)
def play_connect(code):
    if C.rate_limited("play_code", 30, 600):
        return C.fail("Too many tries. Wait ten minutes, please.")
    row = _waiting(code)
    if row is None:
        return C.fail("That code has expired. Press Connect in the game again.")
    row["user"] = C.require_user()
    return C.ok(game=GAMES.get(row["game"], "A game"))


@anvil.server.callable(require_user=True)
def my_games():
    """The games this person connected (Profile)."""
    rows = sorted(app_tables.play_links.search(user=C.require_user()), key=lambda r: C.iso(r["created"]) or "", reverse=True)
    return {"items": [{"id": r.get_id(), "game": GAMES.get(r["game"], "A game"), "created": C.iso(r["created"]),
                       "used": C.iso(r["used"]), "plays": r["plays"] or 0} for r in rows if r["key_hash"]]}


@anvil.server.callable(require_user=True)
def disconnect_game(link_id):
    row = C.row_by_id(app_tables.play_links, link_id)
    if row is None or row["user"] != C.require_user():
        return C.fail("That connection is already gone.")
    row.delete()
    return C.ok()


# ------------------------------------------------------------------------------------------------ admin
@anvil.server.callable(require_user=True)
def admin_play(access_to=None):
    """Who may listen in games, and how much it is used. With a value: change it."""
    C.require_admin()
    if access_to is not None:
        if access_to not in ACCESS:
            return C.fail("Pick everyone, buyers or nobody.")
        C.set_setting("play_access", access_to)
    rows = [r for r in app_tables.play_links.search() if r["key_hash"]]
    return C.ok(access=access(), links=len(rows), plays=int(sum(r["plays"] or 0 for r in rows)),
                ready=signed("x", 0) is not None)
