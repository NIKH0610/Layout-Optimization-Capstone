#!/usr/bin/env python3
"""File hygiene: invisible Unicode in text files, metadata in images/Office files.

Usage:
    file_hygiene.py unicode [--fix] PATH...   report (or remove) invisible/odd Unicode
    file_hygiene.py metadata [--fix] PATH...  report (or strip) image/Office metadata

Directories are walked recursively (skipping .git and hidden dirs).
Without --fix nothing is modified; exit code 1 means something was found.
"""

import argparse
import io
import os
import re
import sys
import zipfile

TEXT_EXTS = {".py", ".md", ".txt", ".json", ".csv", ".ipynb", ".yml", ".yaml",
             ".toml", ".cfg", ".ini", ".html", ".tex", ".rst"}
IMAGE_EXTS = {".png", ".jpg", ".jpeg", ".webp", ".tiff", ".tif"}
OFFICE_EXTS = {".xlsx", ".docx", ".pptx"}

# Characters that are invisible or easily confused with ordinary whitespace.
# Removed outright on --fix, except the space-like ones, which become a plain space.
REMOVE = {
    "​": "ZERO WIDTH SPACE",
    "‌": "ZERO WIDTH NON-JOINER",
    "‍": "ZERO WIDTH JOINER",
    "⁠": "WORD JOINER",
    "﻿": "ZERO WIDTH NO-BREAK SPACE / BOM",
    "­": "SOFT HYPHEN",
    "᠎": "MONGOLIAN VOWEL SEPARATOR",
    "‪": "LRE", "‫": "RLE", "‬": "PDF", "‭": "LRO", "‮": "RLO",
    "⁦": "LRI", "⁧": "RLI", "⁨": "FSI", "⁩": "PDI",
    "‎": "LEFT-TO-RIGHT MARK", "‏": "RIGHT-TO-LEFT MARK",
}
TO_SPACE = {
    " ": "NO-BREAK SPACE",
    " ": "FIGURE SPACE",
    " ": "NARROW NO-BREAK SPACE",
    " ": "EN SPACE", " ": "EM SPACE", " ": "THIN SPACE",
    " ": "HAIR SPACE", "　": "IDEOGRAPHIC SPACE",
}
# Unicode tag characters (U+E0000-U+E007F) can carry hidden ASCII text.
TAG_RE = re.compile("[\U000e0000-\U000e007f]")
PATTERN = re.compile("[" + "".join(REMOVE) + "".join(TO_SPACE) + "]|" + TAG_RE.pattern)


def iter_files(paths, exts):
    for p in paths:
        if os.path.isdir(p):
            for root, dirs, files in os.walk(p):
                dirs[:] = [d for d in dirs if not d.startswith(".")]
                for f in sorted(files):
                    if os.path.splitext(f)[1].lower() in exts:
                        yield os.path.join(root, f)
        elif os.path.splitext(p)[1].lower() in exts:
            yield p


def char_name(ch):
    if ch in REMOVE:
        return REMOVE[ch]
    if ch in TO_SPACE:
        return TO_SPACE[ch]
    return "TAG CHARACTER"


def do_unicode(paths, fix):
    found = False
    for path in iter_files(paths, TEXT_EXTS):
        try:
            with open(path, encoding="utf-8") as fh:
                text = fh.read()
        except (UnicodeDecodeError, OSError) as exc:
            print(f"{path}: skipped ({exc})", file=sys.stderr)
            continue
        hits = list(PATTERN.finditer(text))
        # A leading BOM is a legitimate encoding marker; leave it alone.
        hits = [m for m in hits if not (m.start() == 0 and m.group() == "﻿")]
        if not hits:
            continue
        found = True
        for m in hits:
            line = text.count("\n", 0, m.start()) + 1
            print(f"{path}:{line}: U+{ord(m.group()):04X} {char_name(m.group())}")
        if fix:
            def repl(m):
                if m.start() == 0 and m.group() == "﻿":
                    return m.group()
                return " " if m.group() in TO_SPACE else ""
            with open(path, "w", encoding="utf-8", newline="") as fh:
                fh.write(PATTERN.sub(repl, text))
            print(f"{path}: fixed {len(hits)} character(s)")
    return found


def image_metadata(img):
    # Structural keys that carry nothing identifying.
    keep = ("dpi", "transparency", "gamma", "progressive", "progression", "adobe",
            "adobe_transform")
    keys = [k for k in img.info if k not in keep and not k.startswith("jfif")]
    if img.getexif() and "exif" not in keys:
        keys.append("exif")
    return keys


def strip_image(path):
    from PIL import Image

    with Image.open(path) as img:
        keys = image_metadata(img)
        if not keys:
            return []
        clean = Image.new(img.mode, img.size)
        clean.paste(img)
        if img.mode == "P":
            clean.putpalette(img.getpalette())
        fmt = img.format
    return keys, clean, fmt


def do_metadata(paths, fix):
    found = False
    for path in iter_files(paths, IMAGE_EXTS | OFFICE_EXTS):
        ext = os.path.splitext(path)[1].lower()
        if ext in IMAGE_EXTS:
            try:
                result = strip_image(path)
            except ImportError:
                print("Pillow is required for images: pip install Pillow", file=sys.stderr)
                return found
            if not result:
                continue
            keys, clean, fmt = result
            found = True
            print(f"{path}: metadata {', '.join(keys)}")
            if fix:
                clean.save(path, format=fmt)
                print(f"{path}: stripped")
        else:
            with zipfile.ZipFile(path) as zf:
                fields = office_fields(zf)
                if not fields:
                    continue
                found = True
                print(f"{path}: document properties {', '.join(fields)}")
                if not fix:
                    continue
                buf = io.BytesIO()
                with zipfile.ZipFile(buf, "w", zipfile.ZIP_DEFLATED) as out:
                    for item in zf.infolist():
                        data = zf.read(item.filename)
                        if item.filename == "docProps/core.xml":
                            data = blank_core_props(data)
                        elif item.filename == "docProps/app.xml":
                            data = APP_FIELDS.sub(b"", data)
                        elif item.filename == "docProps/custom.xml":
                            data = CUSTOM_PROPS.sub(b"", data)
                        out.writestr(item, data)
            with open(path, "wb") as fh:
                fh.write(buf.getvalue())
            print(f"{path}: document properties cleared")
    return found


CORE_FIELDS = re.compile(
    rb"<(dc:creator|cp:lastModifiedBy|dc:title|dc:subject|dc:description|cp:keywords|"
    rb"cp:category|cp:lastPrinted|dcterms:created|dcterms:modified)\b[^>]*>.*?</\1>", re.S)
APP_FIELDS = re.compile(rb"<(Company|Manager)\b[^>]*>.*?</\1>", re.S)
CUSTOM_PROPS = re.compile(rb"<property\b.*?</property>", re.S)


def office_fields(zf):
    """Names of populated identifying properties in an Office zip."""
    names = set(zf.namelist())
    found = []
    for part, pattern in (("docProps/core.xml", CORE_FIELDS), ("docProps/app.xml", APP_FIELDS)):
        if part in names:
            found += [m.group(1).decode() for m in pattern.finditer(zf.read(part))]
    if "docProps/custom.xml" in names and CUSTOM_PROPS.search(zf.read("docProps/custom.xml")):
        found.append("custom properties")
    return found


def blank_core_props(data):
    """Drop author/editor/title-style fields and timestamps from core.xml."""
    return CORE_FIELDS.sub(b"", data)


def main():
    parser = argparse.ArgumentParser(description=__doc__.splitlines()[0])
    parser.add_argument("mode", choices=["unicode", "metadata"])
    parser.add_argument("--fix", action="store_true", help="modify files in place")
    parser.add_argument("paths", nargs="+")
    args = parser.parse_args()
    run = do_unicode if args.mode == "unicode" else do_metadata
    found = run(args.paths, args.fix)
    if not found:
        print("nothing found")
    return 1 if found and not args.fix else 0


if __name__ == "__main__":
    sys.exit(main())
