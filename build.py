"""Build the one-page public résumé or a private application copy."""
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
NAME = "Weizheng_Liang_Resume"
# Body line spacing, section gap, project gap, bullet gap (points)
LAYOUT = (13.4, 8.6, 6.2, 2)
INK, GRAY = "152940", "354F68"
CONTACT = re.compile(r"[a-zA-Z0-9._%+-]+@[a-zA-Z0-9.-]+\.[a-zA-Z]{2,}|(?:\+?1[ .-]?)?\(?\d{3}\)?[ .-]\d{3}[ .-]\d{4}")


def load(path):
    try:
        return json.loads(path.read_text(encoding="utf-8"))
    except OSError as error:
        raise ValueError(f"Cannot read {path}: {error.strerror}") from error
    except ValueError as error:
        raise ValueError(f"{path} is not valid JSON: {error}") from error


def load_contact():
    contact = load(ROOT / "private/contact.json")
    if not contact.get("phone") or not contact.get("email"):
        raise ValueError("Provide both phone and email in private/contact.json")
    return contact


def merge(base, changes):
    """Return base with the values in changes added or replaced, at every level."""
    merged = dict(base)
    for key, value in changes.items():
        old = merged.get(key)
        both = isinstance(old, dict) and isinstance(value, dict)
        merged[key] = merge(old, value) if both else value
    return merged


def require(source, value, keys):
    missing = [key for key in keys if key not in value]
    if missing:
        raise ValueError(f"{source} has no {', '.join(missing)}")


def load_selection(file=None):
    """Return the selection and its entries, from FILE in private/ or from data/resume.json."""
    private = file is not None
    path = Path(file).resolve() if private else ROOT / "data/resume.json"
    if private and not path.is_relative_to((ROOT / "private").resolve()):
        raise ValueError(f"{path} is outside private/. Keep tailored copies there, "
                         "because git ignores that folder")
    resume, jobs = load(path), load(ROOT / "data/experience.json")
    require(path.name, resume, ("title", "subtitle", "color", "sections", "skills"))
    if private:
        jobs = merge(jobs, resume.get("entries", {}))
    for entries in resume["sections"].values():
        for slug, refs in entries.items():
            if slug not in jobs:
                raise ValueError(f"{path.name} selects the entry {slug}, which does not exist")
            require(f"The entry {slug}", jobs[slug], ("name", "role", "date", "bullets"))
            for ref in refs:
                if ref not in jobs[slug]["bullets"]:
                    raise ValueError(f"{path.name} selects the bullet {slug}.{ref}, "
                                     "which does not exist")
    return resume, jobs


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


def render(resume, jobs, folder, contact=None):
    profile = load(ROOT / "data/profile.json")
    season = profile["season"]
    if contact and contact.get("note"):
        season = f"{contact['note']} · {season}"
    accent = resume["color"]
    leading, section_gap, job_gap, gap = LAYOUT
    doc = Document()
    doc.core_properties.author = profile["name"]
    doc.core_properties.title = profile["name"] + " | " + resume["title"]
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
    text(p, "\t" + season.upper(), 10, True, accent)
    p = paragraph(20, 1)
    text(p, resume["title"], 15, True, accent)
    text(p, "    |    " + resume["subtitle"], 11.3, True, GRAY)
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

    for section, entries in resume["sections"].items():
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
    for i, (label, value) in enumerate(resume["skills"].items()):
        p = paragraph(13.6, 1 if i else 5)
        text(p, label + ":  ", 10.45, True, accent)
        text(p, value, 10.45)
    path = folder / f"{NAME}.docx"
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


def check_published(doc):
    """Return an error for each problem with the PDFs in public/."""
    public = ROOT / "public"
    pdf = public / f"{NAME}.pdf"
    errors = [f"{other.relative_to(ROOT)} does not belong in public/, which holds only "
              f"{pdf.name}. Remove it." for other in sorted(public.rglob("*"))
              if other.suffix.lower() == ".pdf" and other != pdf]
    fix = "Run `python build.py` and commit the result."
    try:
        check(pdf, doc, True)
        print("Matches the data:", pdf)
    except subprocess.CalledProcessError:
        errors.append(f"{pdf.name} is missing or is not a readable PDF. {fix}")
    except ValueError as error:
        errors.append(f"{error}. {fix}")
    return errors


def build(resume, jobs, out, words, contact=None):
    """Put a checked PDF in out and its Word file in words."""
    with tempfile.TemporaryDirectory() as tmp:
        folder = Path(tmp)
        path, doc = render(resume, jobs, folder, contact)
        subprocess.run(["soffice", "-env:UserInstallation=" + (folder / "lo").as_uri(),
                        "--headless", "--convert-to", "pdf", "--outdir", str(folder),
                        str(path)], check=True, stdout=subprocess.PIPE)
        pdf = path.with_suffix(".pdf")
        check(pdf, doc, contact is None)
        out.mkdir(exist_ok=True, parents=True)
        words.mkdir(exist_ok=True, parents=True)
        shutil.copyfile(path, words / path.name)
        shutil.copyfile(pdf, out / pdf.name)
        print("Verified", out / pdf.name)


def run(args):
    if args.private is not None:
        file = None if args.private is True else args.private
        out = ROOT / "private/exports" / Path(file or "resume").stem
        build(*load_selection(file), out, out, load_contact())
        return
    for source in (ROOT / "data").glob("*.json"):
        if CONTACT.search(source.read_text(encoding="utf-8")):
            raise ValueError(f"Check {source.name} for private contact details")
    resume, jobs = load_selection()
    if args.check:
        with tempfile.TemporaryDirectory() as tmp:
            errors = check_published(render(resume, jobs, Path(tmp))[1])
        sys.exit("\n".join(errors) or None)
    build(resume, jobs, ROOT / "public", ROOT / "build")


def main():
    cli = argparse.ArgumentParser(description=__doc__)
    mode = cli.add_mutually_exclusive_group()
    mode.add_argument("--private", nargs="?", const=True, metavar="FILE",
                      help="Build a copy with private/contact.json from FILE, a selection "
                           "in private/. Without FILE, use data/resume.json")
    mode.add_argument("--check", action="store_true",
                      help="Compare the PDF in public/ with the data, and change no file")
    try:
        run(cli.parse_args())
    except ValueError as error:
        sys.exit(f"build.py: error: {error}")


if __name__ == "__main__":
    main()
