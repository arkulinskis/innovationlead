"""List the interface strings the French class still needs.

Reads every client template (text and the attributes il-lang.js translates), the string literals in client Python,
and the messages of C.fail(...) in server modules; drops what tools/lang/*.json already covers; writes the rest to
tools/lang/_todo.json (a list) and prints the count. Copy inside .fr-only / .en-only / [data-il-skip] is skipped.
Strings with %d / %s become patterns in build_lang.py.

  python -I tools/lang_scan.py           (writes tools/lang/_todo.json)
  python -I tools/lang_scan.py --check   (exit 1 if anything is missing)
"""
import ast
import html
import json
import pathlib
import re
import sys
from html.parser import HTMLParser

ROOT = pathlib.Path(__file__).resolve().parent.parent
LANG = ROOT / "tools" / "lang"
ATTRS = {"placeholder", "aria-label", "title", "alt", "data-label", "prop:text", "prop:placeholder", "prop:label",
         "prop:title"}
VOID = {"br", "img", "input", "meta", "link", "hr", "source", "wbr"}
SKIP_FILES = {"redpen.py"}
# owner-only or switched-off parts stay in English: the admin console and the (unused) payment kits
SKIP_DIRS = ("Pages/Admin", "Dialogs/ItemSales", "Dialogs/ItemOffer", "Dialogs/PlanOffer", "Dialogs/PlanAdmin",
             "Dialogs/LifetimeSales", "Dialogs/LifetimeOffer", "Items/CredAdminRow", "Items/UserRow", "Items/FeedbackRow")
SKIP_PY = {"lifetime.py", "subscription.py", "items.py", "Lifetime.py", "Admin.py"}


def skipped_file(f):
    rel = str(f).replace("\\", "/")
    return f.name in SKIP_FILES or f.name in SKIP_PY or any(d in rel for d in SKIP_DIRS)


def wanted(s):
    s = re.sub(r"\s+", " ", s).strip()
    if len(s) < 2 or not re.search(r"[a-z]", s):
        return None
    if re.search(r"^[#./]|https?:|ic-|anvil|_[a-z]|\.(py|js|css|html|png|svg)\b|^[a-z0-9-]+$|^[A-Z0-9_]+$|[{}<>=]|^%", s):
        return None
    if s.startswith(("btn", "ui-", "px-", "lp-")):
        return None
    return s


class TextGrab(HTMLParser):
    def __init__(self):
        super().__init__(convert_charrefs=True)
        self.out, self.stack, self.skip_depth = [], [], 0
        self.in_front = False

    def handle_starttag(self, tag, attrs):
        a = dict(attrs)
        cls = (a.get("class") or "").split()
        skip = "fr-only" in cls or "en-only" in cls or "data-il-skip" in a or tag in ("script", "style")
        if tag not in VOID:
            self.stack.append(skip)
            if skip:
                self.skip_depth += 1
        if self.skip_depth:
            return
        for k, v in attrs:
            if k in ATTRS and v:
                if k.startswith("prop:") and v.startswith(("[", "{")):
                    continue
                w = wanted(v.strip('"'))
                if w:
                    self.out.append(w)

    def handle_endtag(self, tag):
        if tag in VOID or not self.stack:
            return
        if self.stack.pop():
            self.skip_depth -= 1

    def handle_data(self, data):
        if not self.skip_depth:
            w = wanted(data)
            if w:
                self.out.append(w)


def templates():
    for f in sorted((ROOT / "client_code").rglob("form_template.html")):
        if skipped_file(f):
            continue
        text = f.read_text(encoding="utf-8")
        if text.startswith("---"):   # custom component frontmatter
            end = text.find("\n---", 3)
            text = text[end + 4:] if end > 0 else text
        g = TextGrab()
        g.feed(text)
        for s in g.out:
            yield s, f


def literals(tree):
    docs = set()
    for node in ast.walk(tree):
        if isinstance(node, (ast.Module, ast.ClassDef, ast.FunctionDef)) and node.body and isinstance(node.body[0], ast.Expr) \
                and isinstance(node.body[0].value, ast.Constant):
            docs.add(id(node.body[0].value))
    keys = set()
    for node in ast.walk(tree):
        if isinstance(node, ast.Dict):
            for k in node.keys:
                if isinstance(k, ast.Constant):
                    keys.add(id(k))
        if isinstance(node, ast.Subscript) and isinstance(node.slice, ast.Constant):
            keys.add(id(node.slice))
        if isinstance(node, ast.Call):
            fn = node.func
            name = fn.attr if isinstance(fn, ast.Attribute) else getattr(fn, "id", "")
            if name in ("call", "call_s", "call_quiet", "get", "store_get", "store_set", "setAttribute", "go", "replace",
                        "handle", "add_event_handler", "raise_event", "createElement", "querySelector", "getattr",
                        "set_control_attr", "remember_after", "toggle", "remove", "add"):
                for a in node.args[:1]:
                    keys.add(id(a))
            if name == "t":   # state.t("English", "Français"): already bilingual
                for a in node.args:
                    keys.add(id(a))
    for node in ast.walk(tree):
        if isinstance(node, ast.Constant) and isinstance(node.value, str) and id(node) not in docs and id(node) not in keys:
            yield node.value


def client_python():
    for f in sorted((ROOT / "client_code").rglob("*.py")):
        if skipped_file(f) or "_anvil_designer" in f.name:
            continue
        for s in literals(ast.parse(f.read_text(encoding="utf-8"))):
            w = wanted(s)
            if w and not re.search(r"[àâçéèêëîïôûùüÿœ«»]", w):
                yield w, f


def server_messages():
    for f in sorted((ROOT / "server_code").glob("*.py")):
        if f.name.startswith("content_") or skipped_file(f):
            continue
        tree = ast.parse(f.read_text(encoding="utf-8"))
        for node in ast.walk(tree):
            if isinstance(node, ast.Call) and isinstance(node.func, ast.Attribute) and node.func.attr == "fail":
                for a in node.args:
                    if isinstance(a, ast.Constant) and isinstance(a.value, str):
                        w = wanted(a.value)
                        if w:
                            yield w, f


def known():
    have, pats = set(), []
    for f in sorted(LANG.glob("*.json")):
        if f.name.startswith("_"):
            continue
        d = json.loads(f.read_text(encoding="utf-8"))
        if "strings" not in d and "patterns" not in d:   # a flat {"English": "Français"} file
            d = {"strings": {k: v for k, v in d.items() if not re.search(r"%\d*[ds]", k)},
                 "patterns": {k: v for k, v in d.items() if re.search(r"%\d*[ds]", k)}}
        have.update(d.get("strings", {}))
        pats += [re.compile("^" + to_regex(k) + "$") for k in d.get("patterns", {})]
    return have, pats


def to_regex(en):
    """'%d of %d modules' -> regex with groups."""
    out, i = "", 0
    for m in re.finditer(r"%(\d*)[ds]|%%", en):
        out += re.escape(en[i:m.start()])
        out += "%" if m.group(0) == "%%" else (r"(\d+)" if m.group(0).endswith("d") else "(.+?)")
        i = m.end()
    return out + re.escape(en[i:])


def main():
    have, pats = known()
    seen, todo = set(), []
    for s, f in list(templates()) + list(client_python()) + list(server_messages()):
        s = html.unescape(s)
        if s in seen or s in have or any(p.match(s) for p in pats):
            continue
        seen.add(s)
        todo.append({"en": s, "file": str(f.relative_to(ROOT)).replace("\\", "/")})
    (LANG / "_todo.json").write_bytes(json.dumps(todo, ensure_ascii=False, indent=1).encode("utf-8"))
    print("%d strings still need French (tools/lang/_todo.json)" % len(todo))
    if "--check" in sys.argv and todo:
        sys.exit(1)


if __name__ == "__main__":
    main()
