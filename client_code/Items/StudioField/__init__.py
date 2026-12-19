from anvil import *

from ._anvil_designer import StudioFieldTemplate
from ... import px, redpen, state

SIZE_ROLE = {"sm": "sd-ta-sm", "md": "sd-ta", "lg": "sd-ta-lg"}


def _t(en, fr):
    lang = getattr(state, "lang", None)
    return fr if (lang() if lang else "en") == "fr" else en


class StudioField(StudioFieldTemplate):
    """One field of a Clinic document (#studio): its label and hint (from redpen.fields, already in the class's
    language), the text box, and a badge with the red pen's count for this field.
    item = {key, label, hint, size, text}. value() -> the text; set_mark(fixes, improves, graded) updates the badge."""

    def __init__(self, **properties):
        super().__init__(**properties)
        f = self.item
        n = self.dom_nodes
        px.set_text(n["label"], f.get("label"))
        px.set_text(n["hint"], f.get("hint"))
        self.text_box.role = [SIZE_ROLE.get(f.get("size"), "sd-ta")]
        self.text_box.text = f.get("text") or ""
        n["box"].setAttribute("data-field", f.get("key") or "")
        state.set_control_attr(self.text_box, "maxlength", str(redpen.FIELD_MAX))
        state.set_control_attr(self.text_box, "aria-label", f.get("label") or "")
        n["hint"].setAttribute("id", "sd-hint-" + (f.get("key") or ""))
        state.set_control_attr(self.text_box, "aria-describedby", "sd-hint-" + (f.get("key") or ""))

    def value(self):
        return self.text_box.text or ""

    def set_mark(self, fixes, improves, graded=True):
        node = self.dom_nodes["mark"]
        box = self.dom_nodes["box"]
        if not graded:
            node.hidden = True
            box.className = "sd-field"
            return
        node.hidden = False
        if fixes:
            px.set_text(node, _t("%d to fix" % fixes, "%d à corriger" % fixes))
            node.className = "ui-badge bad"
            box.className = "sd-field is-fix"
        elif improves:
            px.set_text(node, _t("%d to improve" % improves, "%d à améliorer" % improves))
            node.className = "ui-badge warn"
            box.className = "sd-field is-improve"
        else:
            px.set_text(node, "OK")
            node.className = "ui-badge good"
            box.className = "sd-field is-good"
