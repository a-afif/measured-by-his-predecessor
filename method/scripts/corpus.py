"""Shared helpers for the OpenITI corpus (read-only on the corpus).
Paragraph = text between OpenITI paragraph marks. Each paragraph gets the printed page(s) it lies on.
"""
import os, re

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
CORPUS = os.path.join(ROOT, "sources", "corpus-openiti")
PAGE = re.compile(r"PageV(\d+)P(\d+)")

def norm(s):
    """Normalise Arabic for matching: drop vowel marks and tatweel, unify alif/ya/ta-marbuta, collapse spaces."""
    s = re.sub(r"[\u064B-\u0652\u0670\u0640]", "", s)
    s = re.sub("[إأآٱا]", "ا", s).replace("ى", "ي").replace("ة", "ه")
    s = re.sub(r"[^\w\s]", " ", s)
    return re.sub(r"\s+", " ", s).strip()

def find_file(prefix):
    m = [f for f in os.listdir(CORPUS) if f.startswith(prefix) and not f.endswith(".md")]
    if len(m) != 1:
        raise SystemExit("prefix %r matches %d files" % (prefix, len(m)))
    return m[0]

def paragraphs(prefix):
    """Yield dicts: n (running number), kind ('h' heading / 'p' paragraph), text, page_start, page_end as (vol, page)."""
    raw = open(os.path.join(CORPUS, find_file(prefix)), encoding="utf-8", errors="replace").read()
    body = raw.split("#META#Header#End#")[-1]
    marks = [(m.start(), int(m.group(1)), int(m.group(2))) for m in PAGE.finditer(body)]
    def page_at(pos):
        # a marker closes its page, so the page at pos is the first marker at or after pos
        lo, hi = 0, len(marks)
        while lo < hi:
            mid = (lo + hi) // 2
            if marks[mid][0] < pos: lo = mid + 1
            else: hi = mid
        return (marks[lo][1], marks[lo][2]) if lo < len(marks) else None
    out, n = [], 0
    for m in re.finditer(r"\n(### [|$]+|# )(.*?)(?=\n### |\n# |\Z)", body, re.S):
        text = m.group(2)
        clean = re.sub(r"\s+", " ", PAGE.sub(" ", re.sub(r"~~|ms\d+", " ", text))).strip()
        if not clean:
            continue
        n += 1
        last = max(m.start(2), m.end(2) - 1)
        # if the paragraph ends exactly with a page marker, its last text is on that marker's page
        out.append({"n": n, "kind": "h" if m.group(1).startswith("###") else "p", "text": clean,
                    "page_start": page_at(m.start(2)), "page_end": page_at(max(m.start(2), last - 14))})
    return out

def fmt_page(p):
    return "?" if not p else "%d/%d" % p
