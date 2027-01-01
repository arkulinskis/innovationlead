"""Page addresses: #name/arg1/arg2 -> a page Form (open_form), with sign-in rules. The addresses are the same as the
same in every version, so links people share (certificates, verification, case files, modules) keep working.

Links in templates are plain <a href="#home">; code calls router.go("module", id).

    PAGES[name] = (who may open it, browser-tab title)   who: None = anyone, "guest" = signed out only, "user", "admin"
    NAV = the main menu for members (header + phone tab bar): (page, label, icon). At most 4 (the tab bar).
    NAV_MORE = extra header links for members; GUEST_NAV = the header links for visitors.
New page: add it to PAGES, to _form() and (if it belongs in the menu) to NAV.
"""
import anvil
import anvil.js
from anvil.js import window

from . import state

PAGES = {
    "landing": (None, "Free training for strategy and innovation leads: deals, business cases, AI, workshops"),
    "auth": ("guest", "Sign in"),
    "home": ("user", "Dashboard"),
    "tracks": (None, "Programs"),
    "module": (None, "Module"),
    "study": ("user", "Review"),
    "challenge": ("user", "Challenge"),
    "exam": ("user", "Final examination"),
    "credentials": ("user", "Credentials"),
    "certificate": (None, "Certificate"),
    "verify": (None, "Verify a credential"),
    "cases": (None, "Case files"),
    "library": (None, "The Library"),
    "labs": (None, "Labs"),
    "plan": ("user", "Your study plan"),
    "check": (None, "Where are my gaps?"),
    "studio": (None, "The Clinic"),
    "loop": ("user", "Client Day"),
    "practice": (None, "Practise the job"),
    "workshop": (None, "Workshop simulator"),
    "tender": (None, "Bid or pass"),
    "deck": (None, "Discovery question deck"),
    "kit": (None, "Template kit"),
    "hype": (None, "Hype or real?"),
    "value": (None, "Value lab"),
    "vocab": (None, "French business vocabulary"),
    "pitch": (None, "Record my pitch"),
    "interview": (None, "Ready for the interview?"),
    "graveyard": (None, "The pilot graveyard"),
    "principles": (None, "First principles"),
    "audio": (None, "Listen to the course"),
    "profile": ("user", "Your profile"),
    "connect": ("user", "Connect a game"),
    "admin": ("admin", "Admin"),
}
NAV = [("home", "Home", "home"), ("tracks", "Programs", "columns"), ("practice", "Practice", "briefcase"),
       ("study", "Review", "cards")]
NAV_MORE = [("plan", "Plan", "calendar"), ("library", "Library", "book")]
GUEST_NAV = [("check", "Find my gaps", "target"), ("tracks", "Programs", "columns"), ("practice", "Practice", "briefcase"),
             ("library", "Library", "book"), ("cases", "Cases", "alert")]
APP_NAME = "Innovation Lead"
_r: dict = {"after": "", "listening": False}


def _form(name):
    """The page's Form class (imported when first needed, so start-up stays quick)."""
    if name == "landing":
        from .Pages.Landing import Landing
        return Landing
    if name == "auth":
        from .Pages.Auth import Auth
        return Auth
    if name == "home":
        from .Pages.Home import Home
        return Home
    if name == "tracks":
        from .Pages.Tracks import Tracks
        return Tracks
    if name == "module":
        from .Pages.Module import Module
        return Module
    if name == "study":
        from .Pages.Study import Study
        return Study
    if name == "challenge":
        from .Pages.Challenge import Challenge
        return Challenge
    if name == "exam":
        from .Pages.Exam import Exam
        return Exam
    if name == "credentials":
        from .Pages.Credentials import Credentials
        return Credentials
    if name == "certificate":
        from .Pages.Certificate import Certificate
        return Certificate
    if name == "verify":
        from .Pages.Verify import Verify
        return Verify
    if name == "cases":
        from .Pages.Cases import Cases
        return Cases
    if name == "library":
        from .Pages.Library import Library
        return Library
    if name == "labs":
        from .Pages.Labs import Labs
        return Labs
    if name == "plan":
        from .Pages.Plan import Plan
        return Plan
    if name == "principles":
        from .Pages.Principles import Principles
        return Principles
    if name == "audio":
        from .Pages.Audio import Audio
        return Audio
    if name == "profile":
        from .Pages.Profile import Profile
        return Profile
    if name == "connect":
        from .Pages.Connect import Connect
        return Connect
    if name == "check":
        from .Pages.Check import Check
        return Check
    if name == "studio":
        from .Pages.Studio import Studio
        return Studio
    if name == "loop":
        from .Pages.Loop import Loop
        return Loop
    if name == "practice":
        from .Pages.Practice import Practice
        return Practice
    if name == "workshop":
        from .Pages.Workshop import Workshop
        return Workshop
    if name == "tender":
        from .Pages.Tender import Tender
        return Tender
    if name == "deck":
        from .Pages.Deck import Deck
        return Deck
    if name == "kit":
        from .Pages.Kit import Kit
        return Kit
    if name == "hype":
        from .Pages.Hype import Hype
        return Hype
    if name == "value":
        from .Pages.Value import Value
        return Value
    if name == "vocab":
        from .Pages.Vocab import Vocab
        return Vocab
    if name == "pitch":
        from .Pages.Pitch import Pitch
        return Pitch
    if name == "interview":
        from .Pages.Interview import Interview
        return Interview
    if name == "graveyard":
        from .Pages.Graveyard import Graveyard
        return Graveyard
    from .Pages.Admin import Admin
    return Admin


def parse(hash_text):
    h = (hash_text or "").lstrip("#").lstrip("!").lstrip("/").split("?")[0]
    parts = [window.decodeURIComponent(p) for p in h.split("/") if p]
    return (parts[0] if parts else ""), parts[1:]


def href(name, *args):
    """'#name/arg1/arg2' with every part URL-encoded."""
    return "#" + "/".join([name] + [window.encodeURIComponent(str(a)) for a in args if a not in (None, "")])


def home_page():
    return "home" if state.me() else "landing"


MIRRORED = ("module", "tracks", "study", "challenge", "exam", "check", "workshop", "tender", "value", "interview", "graveyard")   # pages whose id has a twin in the other class

SHARED = ("review", "gap", "r", "own")   # words after the page name that are the same in both classes


def _class_of(arg):
    return "fr" if "fr-" in str(arg) else "en"


def twin(name, args, lang):
    """The same page in the other class: #module/deal-rfp <-> #module/fr-deal-rfp (cases differ: back to the list)."""
    if name not in MIRRORED or not args or args[0] in SHARED:
        return (name, list(args)) if name != "cases" or not args else ("cases", [])
    a = str(args[0])
    if lang == "en":
        a = a.replace("fr-", "", 1)
    elif "fr-" not in a:
        if name == "challenge":
            if a.startswith("cd-"):
                return "loop", []
            a = a[:3] + "fr-" + a[3:] if a.startswith(("ch-",)) else ("cap-fr-" + a[4:] if a.startswith("cap-") else a)
        else:
            a = "fr-" + a
    return name, [a] + list(args[1:])


def switch_lang(lang):
    """The header's EN / FR switch: change class and open this page's twin in that class."""
    state.set_lang(lang)
    name, args = parse(window.location.hash)
    if name in ("", "fr", "en"):
        name, args = home_page(), []
    name, args = twin(name, args, lang)
    target = href(name, *args)
    if window.location.hash != target:
        window.location.hash = target   # _on_hash shows it
    else:
        show()


def show():
    """Open the page for the current address."""
    name, args = parse(window.location.hash)
    if name in ("fr", "en"):   # yourupskill.com/innovation links straight into a class: #fr or #en
        state.set_lang(name)
        name, args = home_page(), []
        replace(name)
    elif name in MIRRORED and args and args[0] not in SHARED and _class_of(args[0]) != state.lang():
        state.set_lang(_class_of(args[0]))   # a shared link into the other class: follow it
    if name not in PAGES:
        name, args = home_page(), []
    who = PAGES[name][0]
    if who == "guest" and state.me():
        name, args = "home", []
    elif who in ("user", "admin") and not state.me():
        _r["after"] = window.location.hash
        name, args = "auth", []
    elif who == "admin" and not state.is_admin():
        state.toast("That page is for admins only.", "error")
        name, args = "home", []
    window.document.title = PAGES[name][1] + " · " + APP_NAME
    window.UI_READY = False
    page = _form(name)(args=args)
    anvil.open_form(page)
    shell = getattr(page, "layout", None)
    if shell is not None and hasattr(shell, "refresh"):
        shell.refresh(name)  # Anvil reuses the layout between pages: tell it who is signed in and which page is open
    window.scrollTo(0, 0)
    window.UI_READY = True  # tests and screenshots wait for this


def go(name, *args):
    """Go to a page. Same address again = reload the page."""
    target = href(name, *args)
    if window.location.hash == target:
        show()
    else:
        window.location.hash = target


def replace(name, *args):
    """Change the address without opening anything (a page that switches its own view)."""
    window.history.replaceState(None, "", href(name, *args))


def after_sign_in():
    """Where to go once someone signs in: the page they were heading for, or home."""
    target = _r["after"]
    _r["after"] = ""
    if target and target != window.location.hash:
        window.location.hash = target
    else:
        go("home")


def remember_after(target):
    _r["after"] = target


def _on_hash(event):
    show()


def start():
    if not _r["listening"]:
        window.addEventListener("hashchange", anvil.js.report_exceptions(_on_hash))
        _r["listening"] = True
    show()
