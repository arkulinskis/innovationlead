"""Turns a filled-in template (blocks from content_kit.py) into Markdown or a real Word file, with the standard library only."""
import io
import zipfile
from xml.sax.saxutils import escape

W = "http://schemas.openxmlformats.org/wordprocessingml/2006/main"
TYPES = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
         '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
         '<Default Extension="xml" ContentType="application/xml"/>'
         '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
         '<Override PartName="/word/styles.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.styles+xml"/>'
         '<Override PartName="/word/numbering.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.numbering+xml"/></Types>')
REL = "http://schemas.openxmlformats.org/officeDocument/2006/relationships"
RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="%s/officeDocument" Target="word/document.xml"/></Relationships>' % REL)
DOC_RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
            '<Relationship Id="rId1" Type="%s/styles" Target="styles.xml"/><Relationship Id="rId2" Type="%s/numbering" Target="numbering.xml"/></Relationships>' % (REL, REL))
NUMBERING = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:numbering xmlns:w="%s"><w:abstractNum w:abstractNumId="0"><w:lvl w:ilvl="0"><w:start w:val="1"/>'
             '<w:numFmt w:val="bullet"/><w:lvlText w:val="&#8226;"/><w:lvlJc w:val="left"/><w:pPr><w:ind w:left="426" w:hanging="284"/></w:pPr></w:lvl></w:abstractNum>'
             '<w:num w:numId="1"><w:abstractNumId w:val="0"/></w:num></w:numbering>' % W)


def _styles(lang):
    def style(sid, name, size, bold, before, after, extra=""):
        return ('<w:style w:type="paragraph" w:styleId="%s"><w:name w:val="%s"/><w:basedOn w:val="Normal"/><w:qFormat/><w:pPr>%s<w:spacing w:before="%d" w:after="%d"/></w:pPr>'
                '<w:rPr>%s<w:sz w:val="%d"/></w:rPr></w:style>' % (sid, name, extra, before, after, "<w:b/>" if bold else "", size))
    return ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:styles xmlns:w="%s"><w:docDefaults><w:rPrDefault><w:rPr>'
            '<w:rFonts w:ascii="Calibri" w:hAnsi="Calibri" w:cs="Calibri"/><w:sz w:val="22"/><w:lang w:val="%s"/></w:rPr></w:rPrDefault></w:docDefaults>'
            '<w:style w:type="paragraph" w:default="1" w:styleId="Normal"><w:name w:val="Normal"/><w:pPr><w:spacing w:after="120" w:line="276" w:lineRule="auto"/></w:pPr></w:style>%s%s%s</w:styles>'
            % (W, "fr-CA" if lang == "fr" else "en-CA", style("Title", "Title", 40, True, 0, 200), style("Heading1", "heading 1", 26, True, 280, 80, "<w:keepNext/>"),
               style("Cell", "Table text", 20, False, 40, 40)))


def _p(text, style="", extra="", bold=False):
    ppr = ('<w:pStyle w:val="%s"/>' % style if style else "") + extra
    return '<w:p>%s<w:r>%s<w:t xml:space="preserve">%s</w:t></w:r></w:p>' % ("<w:pPr>%s</w:pPr>" % ppr if ppr else "", "<w:rPr><w:b/></w:rPr>" if bold else "", escape(text))


def _table(head, rows):
    n = len(head)
    width = 9360 // n
    edge = "".join('<w:%s w:val="single" w:sz="4" w:space="0" w:color="A8A39A"/>' % s for s in ("top", "left", "bottom", "right", "insideH", "insideV"))

    def row(cells, first):
        shade = '<w:shd w:val="clear" w:color="auto" w:fill="F3EFE4"/>' if first else ""
        return "<w:tr>%s%s</w:tr>" % ("<w:trPr><w:tblHeader/></w:trPr>" if first else "", "".join(
            '<w:tc><w:tcPr><w:tcW w:w="%d" w:type="dxa"/>%s</w:tcPr>%s</w:tc>' % (width, shade, _p(c, "Cell", bold=first)) for c in cells))
    return ('<w:tbl><w:tblPr><w:tblW w:w="9360" w:type="dxa"/><w:tblBorders>%s</w:tblBorders></w:tblPr><w:tblGrid>%s</w:tblGrid>%s</w:tbl><w:p/>'
            % (edge, '<w:gridCol w:w="%d"/>' % width * n, row(head, True) + "".join(row(r, False) for r in rows)))


def clean_xml(s):
    return "".join(c for c in s if c in "\t\n" or ord(c) >= 32)


def docx(title, blocks, lang):
    body = [] if blocks and blocks[0][0] == "p" and len(blocks) < 12 and not any(b[0] == "h" for b in blocks) else [_p(title, "Title")]
    for b in blocks:
        if b[0] == "h":
            body.append(_p(b[1], "Heading1"))
        elif b[0] == "p":
            body.append(_p(b[1]))
        elif b[0] == "b":
            body += [_p(x, extra='<w:numPr><w:ilvl w:val="0"/><w:numId w:val="1"/></w:numPr><w:spacing w:after="60"/>') for x in b[1]]
        elif b[0] == "t":
            body.append(_table(b[1], b[2]))
    doc = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document xmlns:w="%s"><w:body>%s<w:sectPr><w:pgSz w:w="12240" w:h="15840"/>'
           '<w:pgMar w:top="1440" w:right="1440" w:bottom="1440" w:left="1440" w:header="708" w:footer="708" w:gutter="0"/></w:sectPr></w:body></w:document>' % (W, clean_xml("".join(body))))
    out = io.BytesIO()
    with zipfile.ZipFile(out, "w", zipfile.ZIP_DEFLATED) as z:
        for name, text in (("[Content_Types].xml", TYPES), ("_rels/.rels", RELS), ("word/document.xml", doc), ("word/_rels/document.xml.rels", DOC_RELS),
                           ("word/styles.xml", _styles(lang)), ("word/numbering.xml", NUMBERING)):
            z.writestr(name, text.encode("utf-8"))
    return out.getvalue()


def markdown(title, blocks):
    has_heads = any(b[0] == "h" for b in blocks)
    out = ["# " + title] if has_heads else []
    for b in blocks:
        if b[0] == "h":
            out.append("## " + b[1])
        elif b[0] == "p":
            out.append(b[1])
        elif b[0] == "b":
            out.append("\n".join("- " + x for x in b[1]))
        elif b[0] == "t":
            line = lambda cells: "| " + " | ".join(str(c).replace("|", "/") for c in cells) + " |"
            out.append("\n".join([line(b[1]), "|" + " --- |" * len(b[1])] + [line(r) for r in b[2]]))
    return "\n\n".join(out) + "\n"
