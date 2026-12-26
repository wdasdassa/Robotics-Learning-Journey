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
        for ref in relationships(archive, path).values():
            if ref.startswith("ppt/notesSlides/") and ref.endswith(".xml"):
                doc = ET.fromstring(archive.read(ref))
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
