"""Shared by the practice pages (#practice, #workshop, #tender, #deck, #kit, #hype, #value, #vocab, #pitch, #interview, #graveyard).

    desk.save(fn, *args)     keep a finished run: now for a member; for a visitor it waits in this browser until they join
    desk.flush()             hand the waiting runs over (Home calls it after signing in); returns how many were kept
    desk.offer(feature)      the lifetime dialog, for something the server said is locked
    desk.el(tag, cls, text)  a small static DOM element (document previews, debrief lines); children with .appendChild
    desk.fill(node, *els)    replace what is inside a node
"""
import json

import anvil.server
from anvil.js import window

from . import lifetime, state

PENDING = "pk_pending"
KEEP = 20


def _pending():
    try:
        return json.loads(state.store_get(PENDING) or "[]")
    except Exception:
        return []


def save(fn, *args):
    if state.me():
        return state.call(fn, *args)
    rows = [r for r in _pending() if not (r[0] == fn and r[1][:1] == list(args[:1]))]   # a repeat replaces the earlier try
    state.store_set(PENDING, json.dumps((rows + [[fn, list(args)]])[-KEEP:]))
    return None


def flush():
    rows = _pending()
    if not rows or not state.me():
        return 0
    state.store_set(PENDING, "[]")
    kept, back = 0, []
    for fn, args in rows:
        try:
            r = anvil.server.call_s(fn, *args)
            kept += 1 if isinstance(r, dict) and r.get("ok") else 0
        except anvil.server.AppOfflineError:
            back.append([fn, args])
    if back:
        state.store_set(PENDING, json.dumps(back))
    return kept


def offer(feature=None):
    lifetime.offer(feature)


def el(tag, cls="", text=None, *kids):
    e = window.document.createElement(tag)
    if cls:
        e.className = cls
    if text is not None:
        e.textContent = str(text)
    for k in kids:
        e.appendChild(k)
    return e


def fill(node, *els):
    node.replaceChildren(*els)


def blocks(node, rows):
    """Draw a document's blocks (h, p, b, t, tip) into a node."""
    out = []
    for b in rows:
        if b[0] == "h":
            out.append(el("h3", "", b[1]))
        elif b[0] == "p":
            out.append(el("p", "", b[1]))
        elif b[0] == "tip":
            out.append(el("p", "pk-tip", b[1]))
        elif b[0] == "b":
            out.append(el("ul", "", None, *[el("li", "", x) for x in b[1]]))
        elif b[0] == "t":
            head = el("tr", "", None, *[el("th", "", c) for c in b[1]])
            body = [el("tr", "", None, *[el("td", "", c) for c in r]) for r in b[2]]
            wrap = el("div", "pk-table", None, el("table", "", None, el("thead", "", None, head), el("tbody", "", None, *body)))
            wrap.setAttribute("tabindex", "0")
            out.append(wrap)
    fill(node, *out)


def money(v, sign=False):
    """'$41,000' in English, '41 000 $' in French."""
    n = int(round(v))
    s = "{:,}".format(abs(n))
    s = s.replace(",", "\u00a0") + "\u00a0$" if state.lang() == "fr" else "$" + s
    return ("\u2212" if n < 0 else "+" if sign and n else "") + s


def number(v, places=0):
    s = format(v, ",.%df" % places)
    return s.replace(",", "\u00a0").replace(".", ",") if state.lang() == "fr" else s


def months(v):
    if v is None:
        return state.t("never", "jamais")
    if v > 120:
        return state.t("over 10 years", "plus de 10 ans")
    return state.t("%s months", "%s mois") % number(v, 0 if v >= 10 else 1)


def download(name, text):
    window.ILND.saveText(name, text)


def said(e, people):
    """One move of a workshop in words: what was asked, what they said, what it did to the room."""
    names = {p["id"]: p["name"] for p in people}
    kids = []
    if e["kind"] == "ask":
        kids += [el("p", "you", e["q"]), el("p", "they", None, el("b", "", names[e["who"]] + " "), el("span", "", e["text"]))]
    else:
        kids.append(el("p", "they", e["text"]))
    for k in ("note", "after"):
        if e.get(k):
            kids.append(el("p", "effect " + (e.get("tone") or "") if k == "note" else "effect weak", e[k]))
    if e.get("event"):
        kids.append(el("p", "event", e["event"]))
    return el("div", "pk-say", None, *kids)
