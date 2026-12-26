"""Print a local, read-only PPTX inventory in presentation order."""

import argparse
import hashlib
import json
import posixpath as pp
import re
from pathlib import Path
from xml.etree import ElementTree as ET
from zipfile import ZipFile


def relationships(archive, part):
    folder, name = pp.split(part)
    path = pp.join(folder, "_rels", name + ".rels")
    if path not in archive.namelist():
        return {}
    return {
        item.get("Id"): pp.normpath(pp.join(folder, item.get("Target"))).lstrip("/")
        for item in ET.fromstring(archive.read(path))
        if item.get("TargetMode") != "External"
    }


def paragraphs(node):
    for para in node.findall(".//{*}p"):
        value = "".join(t.text or "" for t in para.findall(".//{*}t")).strip()
        if value:
            yield value


def placeholder(shape):
    ph = shape.find("./{*}nvSpPr/{*}nvPr/{*}ph")
    return ph.get("type", "") if ph is not None else ""


def math_review(root):
    """Look only at ordinary drawing runs. Do not report native math as raw text."""
    drawing = "{http://schemas.openxmlformats.org/drawingml/2006/main}"
    pattern = r"[₀-₉ᵢᵣₐₑₒₓα-ω≤≥∑∏√∫]|[A-Za-z]_[A-Za-z0-9{]|\\(?:frac|sqrt|mathrm|theta|begin)\b"
    # A PowerPoint round trip can also store a down-level plain-text copy.
    # Ignore it only where the corresponding primary branch has native math.
    legacy = set()
    for block in root.findall(".//{*}AlternateContent"):
        if block.find("./{*}Choice//{*}oMath") is not None:
            legacy.update(block.findall("./{*}Fallback//" + drawing + "r"))
    for run in root.iter(drawing + "r"):
        if run in legacy:
            continue
        value = run.findtext(drawing + "t") or ""
        attrs = run.find(drawing + "rPr")
        if attrs is not None and attrs.get("baseline", "0") != "0" and value.strip():
            return True
        if re.search(pattern, value) and not re.search(r"https?://", value):
            return True
    return False


def inventory(archive, details=False):
    part = "ppt/presentation.xml"
    root = ET.fromstring(archive.read(part))
    links = relationships(archive, part)
    for pos, slide in enumerate(root.findall("./{*}sldIdLst/{*}sldId"), 1):
        rel_id = next(v for k, v in slide.attrib.items() if k.endswith("}id"))
        path = links[rel_id]
        page = ET.fromstring(archive.read(path))
        shapes = page.findall(".//{*}sp")
        titles = [p for s in shapes if placeholder(s) in ("title", "ctrTitle")
                  for p in paragraphs(s)]
        body = list(paragraphs(page))
        fallback = [p for p in body if not re.fullmatch(r"[0-9. /]+", p)]
        notes = []
        note_math_count = 0
        note_math_hint = False
        for ref in relationships(archive, path).values():
            if ref.startswith("ppt/notesSlides/") and ref.endswith(".xml"):
                doc = ET.fromstring(archive.read(ref))
                note_math_count = len(doc.findall(".//{*}oMath"))
                note_math_hint = math_review(doc)
                notes = [p for s in doc.findall(".//{*}sp") if placeholder(s) == "body"
                         for p in paragraphs(s)]
                break
        item = {
            "number": pos, "part": path, "hidden": page.get("show") in ("0", "false"),
            "title_hint": (titles or fallback or [""])[0][:120],
            "pictures": [{"name": pic.get("name", ""), "description": pic.get("descr", "")}
                         for pic in page.findall(".//{*}pic/{*}nvPicPr/{*}cNvPr")],
            "tables": len(page.findall(".//{*}tbl")),
            "charts": len(page.findall(".//{*}graphicData/{*}chart")),
            "groups": len(page.findall(".//{*}grpSp")),
            "equations": len(page.findall(".//{*}oMath")),
            "notes_equations": note_math_count,
            "check_math_text": math_review(page),
            "check_notes_math_text": note_math_hint,
            "has_notes": bool(notes),
        }
        if details:
            item.update(text=body, notes=notes)
        yield item


def review(slides, expected):
    """Return prompts for manual review, never a claim of visual correctness."""
    hints = []
    if expected is not None and len(slides) != expected:
        hints.append({"expected": expected, "actual": len(slides), "check": "page_count"})
    for slide in slides:
        checks = []
        if slide["hidden"]:
            checks.append("hidden_slide")
        if not slide["has_notes"]:
            checks.append("missing_notes")
        if slide["check_math_text"]:
            checks.append("possible_plain_math")
        if slide["check_notes_math_text"]:
            checks.append("possible_plain_math_in_notes")
        if any(re.search(r"[？?]", line) for line in slide["text"]):
            checks.append("question_mark_in_slide_text")
        if checks:
            hints.append({"slide": slide["number"], "check": checks})
    return hints


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--details", action="store_true", help="Include text and speaker notes")
    parser.add_argument("--review", action="store_true", help="Flag page count, hidden pages, absent notes and question marks")
    parser.add_argument("--expected-pages", type=int, help="Compare with the agreed slide count")
    args = parser.parse_args()
    if args.expected_pages is not None and args.expected_pages < 1:
        parser.error("--expected-pages must be positive")
    digest = hashlib.sha256()
    with args.file.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
        with ZipFile(stream) as archive:
            check = args.review or args.expected_pages is not None
            slides = list(inventory(archive, args.details or check))
    report = {"sha256": digest.hexdigest(), "slides": slides}
    if check:
        report["review"] = review(slides, args.expected_pages)
        if not args.details:
            for slide in slides:
                slide.pop("text")
                slide.pop("notes")
    print(json.dumps(report, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
