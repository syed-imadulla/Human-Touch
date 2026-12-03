"""Build small .docx files for tests (standard library only)."""
import json
import zipfile
from xml.sax.saxutils import escape

CT = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
      '<Types xmlns="http://schemas.openxmlformats.org/package/2006/content-types">'
      '<Default Extension="rels" ContentType="application/vnd.openxmlformats-package.relationships+xml"/>'
      '<Default Extension="xml" ContentType="application/xml"/>'
      '<Override PartName="/word/document.xml" ContentType="application/vnd.openxmlformats-officedocument.wordprocessingml.document.main+xml"/>'
      '</Types>')
RELS = ('<?xml version="1.0" encoding="UTF-8" standalone="yes"?>'
        '<Relationships xmlns="http://schemas.openxmlformats.org/package/2006/relationships">'
        '<Relationship Id="rId1" Type="http://schemas.openxmlformats.org/officeDocument/2006/relationships/officeDocument" Target="word/document.xml"/>'
        '</Relationships>')
NS = ('xmlns:w="http://schemas.openxmlformats.org/wordprocessingml/2006/main" '
      'xmlns:m="http://schemas.openxmlformats.org/officeDocument/2006/math"')


def run(text, bold=False):
    rpr = "<w:rPr><w:b/></w:rPr>" if bold else ""
    return f'<w:r>{rpr}<w:t xml:space="preserve">{escape(text)}</w:t></w:r>'


def para(*runs):
    return "<w:p>" + "".join(runs) + "</w:p>"


def zotero_field(items, shown):
    data = {"citationID": "x", "properties": {"plainCitation": shown},
            "citationItems": [{"id": i, "itemData": it} for i, it in enumerate(items)]}
    instr = escape(" ADDIN ZOTERO_ITEM CSL_CITATION " + json.dumps(data))
    half = len(instr) // 2  # split across two runs, as Word does
    return ('<w:r><w:fldChar w:fldCharType="begin"/></w:r>'
            f'<w:r><w:instrText xml:space="preserve">{instr[:half]}</w:instrText></w:r>'
            f'<w:r><w:instrText xml:space="preserve">{instr[half:]}</w:instrText></w:r>'
            '<w:r><w:fldChar w:fldCharType="separate"/></w:r>'
            f'{run(shown)}<w:r><w:fldChar w:fldCharType="end"/></w:r>')


def write(path, paragraphs_xml):
    doc = (f'<?xml version="1.0" encoding="UTF-8" standalone="yes"?><w:document {NS}><w:body>'
           + "".join(paragraphs_xml) + '<w:sectPr/></w:body></w:document>')
    with zipfile.ZipFile(path, "w", zipfile.ZIP_DEFLATED) as z:
        z.writestr("[Content_Types].xml", CT)
        z.writestr("_rels/.rels", RELS)
        z.writestr("word/document.xml", doc)


def sample(path):
    items = [{"type": "article-journal", "title": "Sleep, memory, and plasticity", "DOI": "10.1146/annurev.psych.56.091103.070307",
              "author": [{"family": "Walker", "given": "Matthew"}], "issued": {"date-parts": [[2006]]}}]
    write(path, [
        para(run("Introduction")),
        para(run("Furthermore, it is important to note that sleep loss impairs memory in adults.")),
        para(run("Naps restore alertness "), zotero_field(items, "(Walker, 2006)"), run(".")),
        para(run("The effect was "), run("large", bold=True), run(" in every group.")),
        para(run("We measured recall after 24 hours.")),
    ])
