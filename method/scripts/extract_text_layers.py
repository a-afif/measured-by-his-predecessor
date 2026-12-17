"""Write the text layer of filed PDFs to sources/ocr-text/<key>.txt, page by page.

Usage:  python -I method/scripts/extract_text_layers.py [--force] <key> [<key> ...]

For each key the PDF is looked up in the folders of sources/. The output has one
"=== pdf page N ===" marker per page (N = PDF page, 1-based), like the extracts
already in sources/ocr-text/. It is a finding aid: a passage found here is read
on the PDF page before it is quoted, and the printed page number is taken from
the page itself.

Arabic text layers are normalised so that a search finds the words:
  - Unicode NFKC (presentation forms become ordinary letters);
  - vowel marks and tatweel removed;
  - lam-alef with hamza or madda, which some PDFs store back to front
    ("اإل" for "الإ"), put right.
Plain lam-alef stored back to front ("سالم" for "سلام") cannot be told from a
real word and is left as it is: search for both spellings.
"""
import io
import os
import re
import sys
import unicodedata

import pymupdf

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
SOURCES = os.path.join(ROOT, "sources")
OUT = os.path.join(SOURCES, "ocr-text")
FOLDERS = ["primary", "modern-arabic", "western", "articles", "theory"]

MARKS = re.compile("[ً-ْٰـ]")
ARABIC = re.compile("[ء-ي]")


def normalise(text):
    text = unicodedata.normalize("NFKC", text)
    text = MARKS.sub("", text)
    for wrong, right in (("اإل", "الإ"), ("األ", "الأ"), ("اآل", "الآ")):
        text = text.replace(wrong, right)
    lines = [re.sub(r"[ \t ]+", " ", ln).strip() for ln in text.splitlines()]
    lines = [ln for ln in lines if ln]
    # some text layers store one word per line: join the page so that a phrase can be found
    if len(lines) > 20 and sorted(len(ln) for ln in lines)[len(lines) // 2] < 12:
        return " ".join(lines)
    return "\n".join(lines)


def looks_broken(text):
    """True when an Arabic text layer is not real text (a font with its own letter codes)."""
    words = re.findall("[ء-ي]+", text)
    if len(words) < 500:
        return False
    article = sum(1 for w in words if len(w) > 3 and w.startswith("ال")) / float(len(words))
    single = sum(1 for w in words if len(w) == 1) / float(len(words))
    mixed = len(re.findall("[ء-ي][0-9¬�][ء-ي]", text)) / float(len(words))
    return article < 0.08 or single > 0.30 or mixed > 0.01


def find_pdf(key):
    for folder in FOLDERS:
        path = os.path.join(SOURCES, folder, key + ".pdf")
        if os.path.exists(path):
            return path
    return None


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = [a for a in sys.argv[1:] if a != "--force"]
    force = "--force" in sys.argv
    for key in args:
        pdf = find_pdf(key)
        if not pdf:
            print("NOT FOUND  %s" % key)
            continue
        out = os.path.join(OUT, key + ".txt")
        if os.path.exists(out) and not force:
            print("exists     %s" % key)
            continue
        doc = pymupdf.open(pdf)
        parts, empty, chars, arabic = [], 0, 0, 0
        for i in range(doc.page_count):
            raw = doc[i].get_text("text") or ""
            page = normalise(raw)
            if len(page) < 40:
                empty += 1
            chars += len(page)
            arabic += len(ARABIC.findall(page))
            parts.append("=== pdf page %d ===\n%s\n" % (i + 1, page))
        body = "\n".join(parts)
        if looks_broken(body):
            # do not leave a file of nonsense behind: such a PDF needs OCR instead
            if os.path.exists(out):
                os.remove(out)
            print("BROKEN     %-62s the text layer is not real text: use OCR" % key)
            continue
        head = ("# text layer of %s.pdf | %d pages | normalised (NFKC; vowel marks and tatweel removed; "
                "reversed lam-alef with hamza or madda put right) | finding aid only: read the PDF page "
                "before quoting\n\n" % (key, doc.page_count))
        io.open(out, "w", encoding="utf-8", newline="\n").write(head + body)
        print("written    %-62s pages %4d | nearly empty %4d | chars %8d | Arabic %3d%%"
              % (key, doc.page_count, empty, chars, round(100.0 * arabic / max(chars, 1))))


if __name__ == "__main__":
    main()
