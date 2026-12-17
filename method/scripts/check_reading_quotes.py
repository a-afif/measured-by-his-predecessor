"""Check that every quotation logged from the theory and literature reading stands on the page named.

Usage:  python -I check_reading_quotes.py <project_root> <quotes.jsonl> [<quotes.jsonl> ...]

Each line of a quotes file is {"file": <path from the project root>, "pdf_page": <1-based>, "printed_page": ..., "quote": ...}.
For a PDF the quotation is looked for in the text layer of that page (and, failing that, the page before or
after, which is reported as a near miss). For an OCR text file the page is the block after "=== page N ===".
Whitespace, line-end hyphens, ligatures and the style of quotation marks and dashes are ignored.
For Arabic a third, looser comparison follows (added 28 Nov 2026): some text layers drop the hamza or store
lam-alef back to front, so the forms of alef, ya and ta marbuta are folded and Arabic punctuation is ignored.
A match found only in that way is reported as "ok, Arabic spelling of the text layer differs".
Writes <quotes>.check.txt beside each input and prints a summary.
"""
import json
import os
import re
import sys
import unicodedata

import pymupdf

root = sys.argv[1]
LIG = {"ﬁ": "fi", "ﬂ": "fl", "ﬀ": "ff", "ﬃ": "ffi", "ﬄ": "ffl", "’": "'", "‘": "'", "“": '"', "”": '"', "–": "-", "—": "-", "‐": "-", "‑": "-", "­": "", " ": " ", "…": "..."}


def norm(s):
    s = unicodedata.normalize("NFKC", s)
    for a, b in LIG.items():
        s = s.replace(a, b)
    s = re.sub(r"-\s*\n\s*", "", s)          # hyphen at a line end
    s = re.sub(r"[ً-ْـ]", "", s)  # Arabic vowel marks and tatweel
    s = re.sub(r"\s+", " ", s)
    return s.strip().lower()


def loose(s):
    return re.sub(r"[^0-9a-z؀-ۿÀ-ɏ]+", "", norm(s))


ARFIX = (("اإل", "الإ"), ("األ", "الأ"), ("اآل", "الآ"))
FOLD = str.maketrans({"أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا", "ى": "ي",
                      "ؤ": "و", "ئ": "ي", "ة": "ه"})


def arabic(s):
    """Loose form for an Arabic text layer: lam-alef put right, hamza forms folded, punctuation dropped."""
    s = norm(s)
    for a, b in ARFIX:
        s = s.replace(a, b)
    s = re.sub(r"[،؛؟ء]", "", s)
    return re.sub(r"[^0-9a-z؀-ۿÀ-ɏ]+", "", s).translate(FOLD)


_pdf, _ocr = {}, {}


def page_text(path, n):
    full = os.path.join(root, path)
    if path.lower().endswith(".pdf"):
        if path not in _pdf:
            _pdf[path] = pymupdf.open(full)
        d = _pdf[path]
        return d[n - 1].get_text() if 1 <= n <= len(d) else ""
    if path not in _ocr:
        with open(full, encoding="utf-8", errors="replace") as fh:
            t = fh.read()
        parts = re.split(r"=== page (\d+) ===", t)
        _ocr[path] = {int(parts[i]): parts[i + 1] for i in range(1, len(parts) - 1, 2)}
    return _ocr[path].get(n, "")


tot = ok = near = 0
for qf in sys.argv[2:]:
    out = []
    with open(qf, encoding="utf-8") as fh:
        lines = [l for l in fh if l.strip()]
    for i, l in enumerate(lines, 1):
        try:
            q = json.loads(l)
        except Exception as e:
            out.append("line %d: not JSON (%s)" % (i, e))
            tot += 1
            continue
        tot += 1
        path, n, quote = q.get("file", ""), int(q.get("pdf_page") or 0), q.get("quote", "")
        if not os.path.exists(os.path.join(root, path)):
            out.append("line %d: FILE MISSING %s" % (i, path))
            continue
        want, wl, wa = norm(quote), loose(quote), arabic(quote)
        res = None
        for delta, tag in ((0, "ok"), (-1, "near: page before"), (1, "near: page after")):
            t = page_text(path, n + delta)
            if want and want in norm(t):
                res = tag
                break
            if wl and wl in loose(t):
                res = tag + " (punctuation differs)"
                break
            if wa and re.search("[ء-ي]", wa) and wa in arabic(t):
                res = tag + " (Arabic spelling of the text layer differs)"
                break
        if res is None:
            out.append("line %d: NOT FOUND %s p.%s (printed %s): %s" % (i, os.path.basename(path), n, q.get("printed_page"), quote[:110]))
        elif res.startswith("ok"):
            ok += 1
            if "Arabic spelling" in res:
                out.append("line %d: ok, Arabic spelling of the text layer differs: %s p.%s" % (i, os.path.basename(path), n))
            elif "punctuation" in res:
                out.append("line %d: ok, punctuation differs: %s p.%s" % (i, os.path.basename(path), n))
        else:
            near += 1
            out.append("line %d: %s %s p.%s: %s" % (i, res.upper(), os.path.basename(path), n, quote[:80]))
    with open(qf + ".check.txt", "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    print(os.path.basename(qf), "lines", len(lines), "| problems listed:", len([o for o in out if "ok," not in o]))
print("total %d | found on the page %d | on a neighbouring page %d | not found %d" % (tot, ok, near, tot - ok - near))
