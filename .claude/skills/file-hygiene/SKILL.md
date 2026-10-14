---
name: file-hygiene
description: Find and remove invisible or confusable Unicode (zero-width characters, bidi controls, tag characters, non-breaking and exotic spaces) in text and code files, and report or strip metadata (EXIF/PNG text chunks, Office document properties) from images and .xlsx/.docx/.pptx files before sharing. Use when the user asks to check files for hidden characters, fix weird whitespace that breaks diffs or search, or remove author/device metadata from files they are about to share.
---

# File hygiene

One script, two modes. Always run the report first, show the user what was
found, and only run with `--fix` once they agree; `--fix` edits files in place.

```bash
S=.claude/skills/file-hygiene/scripts/file_hygiene.py

python3 $S unicode .              # report hidden/odd Unicode in text files
python3 $S unicode --fix FILE...  # remove it (exotic spaces become plain spaces)

python3 $S metadata .             # report image metadata and Office doc properties
python3 $S metadata --fix FILE... # strip it
```

Exit code is 1 when the report finds something (useful as a pre-commit or CI
check), 0 otherwise.

## Notes

- A BOM at the very start of a file is left alone; it's an encoding marker.
- Non-breaking spaces can be intentional in prose (e.g. "10 kg"); mention this
  before fixing Markdown or notebooks.
- Images need Pillow. Stripping re-encodes the image, so JPEGs lose a little
  quality; prefer PNG where that matters.
- Office files: author, last-modified-by, title/subject/keywords and
  created/modified timestamps are cleared; cell contents are untouched.
- This is hygiene for files the user owns. Don't use it, or rewrite text, to
  hide that content was AI-assisted where disclosure is expected.
