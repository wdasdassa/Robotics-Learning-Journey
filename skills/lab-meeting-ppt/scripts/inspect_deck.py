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
            "equations": len(page.findall(".//{*}oMath")),
            "has_notes": bool(notes),
        }
        if details:
            item.update(text=body, notes=notes)
        yield item


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("file", type=Path)
    parser.add_argument("--details", action="store_true", help="Include text and speaker notes")
    args = parser.parse_args()
    digest = hashlib.sha256()
    with args.file.open("rb") as stream:
        for block in iter(lambda: stream.read(1024 * 1024), b""):
            digest.update(block)
        with ZipFile(stream) as archive:
            slides = list(inventory(archive, args.details))
    print(json.dumps({"sha256": digest.hexdigest(), "slides": slides}, ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
