"""Build one-page public résumés or private application copies."""
import argparse
import json
import re
import shutil
import subprocess
import sys
import tempfile
import unicodedata
from pathlib import Path

from docx import Document
from docx.enum.text import WD_TAB_ALIGNMENT
from docx.opc.constants import RELATIONSHIP_TYPE as RT
from docx.oxml import OxmlElement
from docx.oxml.ns import qn
from docx.shared import Pt, RGBColor

ROOT = Path(__file__).resolve().parent
# Body line spacing, section gap, project gap, bullet gap (points)
LAYOUT = {
    "gameplay": (13.4, 8.6, 6.2, 2),
    "technical-design": (13.65, 9.3, 6.6, 2.25),
    "software": (13.5, 8.6, 6.3, 2.1),
    "ai": (14, 10, 7, 2.6),
}
INK, GRAY = "152940", "354F68"
CONTACT = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}|(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}")


def load(name):
    return json.loads((ROOT / "data" / f"{name}.json").read_text(encoding="utf-8"))


def text(p, value, size=11, bold=False, color=INK, href=None):
    run = p.add_run(value)
    run.font.name = "Lato"
    run.font.size = Pt(size)
    run.bold = bold
    run.font.color.rgb = RGBColor.from_string(color)
    if href:
        if not href.startswith(("https://", "mailto:")):
            raise ValueError(f"Unexpected link scheme in {href}")
        link = OxmlElement("w:hyperlink")
        link.set(qn("r:id"), p.part.relate_to(href, RT.HYPERLINK, is_external=True))
        run.underline = True
        link.append(run._r)
        p._p.append(link)


def render(key, folder, contact):
    profile, jobs, role = load("profile"), load("experience"), load(key)
    accent = role["color"]
    leading, section_gap, job_gap, gap = LAYOUT[key]
    doc = Document()
    doc.core_properties.author = profile["name"]
    doc.core_properties.title = profile["name"] + " | " + role["title"]
    page = doc.sections[0]
    page.page_width, page.page_height = Pt(612), Pt(792)
    page.left_margin = page.right_margin = Pt(38)
    page.top_margin, page.bottom_margin = Pt(34), Pt(30)
    doc.styles["Normal"].font.name = "Lato"
    doc.styles["Normal"].font.size = Pt(11)

    def paragraph(height, before=0, rule=None, bullet=False):
        p = doc.add_paragraph()
        f = p.paragraph_format
        f.space_before, f.space_after, f.line_spacing = Pt(before), Pt(0), Pt(height)
        f.widow_control = f.keep_together = f.keep_with_next = False
        if bullet:
            f.left_indent, f.first_line_indent = Pt(13), Pt(-13)
            f.tab_stops.add_tab_stop(Pt(13))
            text(p, "•\t", 10, True, accent)
        f.tab_stops.add_tab_stop(Pt(535), WD_TAB_ALIGNMENT.RIGHT)
        if rule:
            border = OxmlElement("w:pBdr")
            edge = OxmlElement("w:" + rule)
            top = rule == "top"
            attrs = {"val": "single", "sz": "16" if top else "5", "space": "3",
                     "color": accent if top else "BDCCDA"}
            for attr, val in attrs.items():
                edge.set(qn("w:" + attr), val)
            border.append(edge)
            p._p.get_or_add_pPr().append(border)
        return p

    def heading(label):
        text(paragraph(14, section_gap, "bottom"), label.upper(), 10.2, True, accent)

    p = paragraph(34, rule="top")
    text(p, profile["name"], 26, True)
    text(p, "\t" + profile["season"].upper(), 10, True, accent)
    p = paragraph(20, 1)
    text(p, role["title"], 15, True, accent)
    text(p, "    |    " + role["subtitle"], 11.3, True, GRAY)
    p = paragraph(15, 3)
    text(p, profile["location"], 10.6, False, GRAY)
    if contact:
        text(p, "    •    " + contact["phone"] + "    •    ", 10.6, False, GRAY)
        text(p, contact["email"], 10.6, False, GRAY, "mailto:" + contact["email"])
    text(p, "\t")
    text(p, "LinkedIn", 10.6, True, accent, profile["linkedin"])
    text(p, "      ")
    text(p, "GitHub", 10.6, True, accent, profile["github"])
    text(p, "      ")
    text(p, "Portfolio", 10.6, True, accent, profile["portfolio"])
    heading("Education")
    for i, school in enumerate(profile["education"]):
        p = paragraph(14, 1 if i else 5.2)
        text(p, school["school"], 11.15, True)
        text(p, "   " + school["degree"], 10.9)
        text(p, "\t" + school["date"], 10.3, True, GRAY)

    for section, entries in role["sections"].items():
        heading(section)
        for i, (slug, refs) in enumerate(entries.items()):
            item = jobs[slug]
            p = paragraph(16, job_gap if i else 5.4)
            text(p, item["name"], 12, True)
            text(p, "   ·   " + item["role"], 11.1, True, GRAY)
            if "link" in item:
                link = item["link"]
                text(p, "    ")
                text(p, link["label"], 9.6, True, accent, link["url"])
            text(p, "\t" + item["date"], 10, True, GRAY)
            for ref in refs:
                p = paragraph(leading, gap, bullet=True)
                parts = item["bullets"][ref].split("**")
                if len(parts) % 2 == 0:
                    raise ValueError(f"Unpaired bold marker in {slug}.{ref}")
                for n, part in enumerate(parts):
                    award = ref == "award"
                    text(p, part, 11, award or n % 2 == 1, accent if award else INK)
    heading("Technical skills")
    for i, (label, value) in enumerate(role["skills"].items()):
        p = paragraph(13.6, 1 if i else 5)
        text(p, label + ":  ", 10.45, True, accent)
        text(p, value, 10.45)
    path = folder / f"Weizheng_Liang_{key}.docx"
    doc.save(path)
    return path, doc


def compact(s):
    return "".join(unicodedata.normalize("NFKC", s).split())


def check_fonts(name, listing):
    """Raise unless every font in the output of pdffonts is Lato."""
    # Skip the two header lines and drop the subset prefix, as in BAAAAA+Lato-Bold.
    fonts = [re.sub(r"^[A-Z]{6}\+", "", line.split()[0]) for line in listing.splitlines()[2:]]
    if not fonts or any(font.split("-")[0] != "Lato" for font in fonts):
        raise ValueError(f"{name} must use only Lato, found: {', '.join(fonts) or 'no fonts'}. "
                         "See Build in README.md")


def check(pdf, doc, public):
    # Check fonts first, because a wrong font can also cause the page and text errors below.
    check_fonts(pdf.name, subprocess.check_output(["pdffonts", str(pdf)]).decode())
    raw = subprocess.check_output(["pdftotext", "-layout", str(pdf), "-"]).decode()
    if raw.count("\f") != 1:
        raise ValueError(f"{pdf.name} must fit on one page")
    if public and CONTACT.search(raw):
        raise ValueError(f"{pdf.name} has possible contact details")
    expected = "".join(t.text or "" for p in doc.paragraphs for t in p._p.xpath(".//w:t"))
    if compact(raw) != compact(expected):
        raise ValueError(f"{pdf.name} does not match the data: "
                         "text is missing, extra, changed or in another order")


def check_published(docs):
    """Return an error for each PDF in public/ that fails a check."""
    errors = []
    for path, doc in docs:
        pdf = ROOT / "public" / path.with_suffix(".pdf").name
        try:
            check(pdf, doc, True)
            print("Matches the data:", pdf)
        except subprocess.CalledProcessError:
            errors.append(f"{pdf.name} is missing or is not a readable PDF")
        except ValueError as error:
            errors.append(str(error))
    return [f"{error}. Run `python build.py` and commit the result." for error in errors]


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    cli.add_argument("--role", choices=LAYOUT, help="Build or check only this role")
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--private", action="store_true", help="Use private/contact.json")
    mode.add_argument("--check", action="store_true",
                      help="Compare the PDFs in public/ with the data, and change no file")
    args = cli.parse_args()
    contact = None
    if args.private:
        contact = json.loads((ROOT / "private/contact.json").read_text(encoding="utf-8"))
        if not contact.get("phone") or not contact.get("email"):
            cli.error("Provide both phone and email in private/contact.json")
    else:
        for source in (ROOT / "data").glob("*.json"):
            if CONTACT.search(source.read_text(encoding="utf-8")):
                cli.error(f"Check {source.name} for private contact details")
    keys = [args.role] if args.role else LAYOUT
    if args.check:
        with tempfile.TemporaryDirectory() as tmp:
            errors = check_published([render(k, Path(tmp), None) for k in keys])
        sys.exit("\n".join(errors) or None)
    out = ROOT / ("private/exports" if args.private else "public")
    words = out if args.private else ROOT / "build"
    out.mkdir(exist_ok=True, parents=True)
    words.mkdir(exist_ok=True, parents=True)
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        docs = [render(k, folder, contact) for k in keys]
        subprocess.run(["soffice", "-env:UserInstallation=" + (folder / "lo").as_uri(),
                        "--headless", "--convert-to", "pdf", "--outdir", str(folder),
                        *(str(path) for path, _ in docs)], check=True, stdout=subprocess.PIPE)
        for path, doc in docs:
            check(path.with_suffix(".pdf"), doc, not args.private)
        for path, _ in docs:
            shutil.copyfile(path, words / path.name)
            pdf = path.with_suffix(".pdf")
            shutil.copyfile(pdf, out / pdf.name)
            print("Verified", out / pdf.name)


if __name__ == "__main__":
    main()
