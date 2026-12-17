"""Make reading batches for module S and render their pages as images.

Usage:
  python -I method/scripts/make_sound_batches.py <root> <volume> <prefix> <pages per batch> <pages per part> <first no.> <range> [<range> ...]

    volume   umar | uthman
    prefix   batch names are <prefix><two-digit number>, numbered from <first no.>
    range    printed pages, e.g. 271-280. The ranges are taken in the order given and cut into batches.

  The form used for the full reading (sheet v1.0). Each page is one image of its printed area, the margins cut away,
  the print 1,000 pixels wide (evidence/sound/pages/<volume>/NNNNc1000.png, made once). Inside a batch the own pages
  form runs of consecutive pages; after the last page of each run comes a tail page (the next page of the book), which
  the reader uses only to finish the report that runs over. The own pages are divided into parts of <pages per part>
  pages; the reader writes one output file for each part, so that no single file is too long to write in one go.
  Written to evidence/sound/in/<batch>.json.

  python -I method/scripts/make_sound_batches.py --check-crop <root> <volume> <range> [<range> ...]
    For each page: how much ink lies outside the cut (it should be next to none). Prints only pages to look at.

Pilot forms, kept so that the pilot can be made again:
  --halves <root> <volume> <prefix> <pages per batch> <first no.> <range> ...   two overlapping half-page images, 1,400 px
  --full-variant <root> <batch> ...        one image of the whole page, 1,300 px      -> <batch>.full.json
  --crop-variant <root> <width> <batch> ...  the first cropping rule (it cut short last lines; do not use) -> <batch>.crop.json
"""
import json
import os
import sys

import pymupdf

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))  # "python -I" leaves the script's folder off the path
from sound_common import BOOKS  # noqa: E402

WIDTH = 1000                     # pixels across the printed area, full reading
HALF_WIDTH, SPLIT = 1400, (0.0, 0.54, 0.46, 1.0)


# ---------------------------------------------------------------- the printed area of a page
def ink(page, px=500):
    """A small grey rendering -> (zoom, width, height, rows, cols): the number of inked dots in each row and column.
    A dot counts as ink when it is clearly darker than paper (grey value under 170)."""
    zoom = px / page.rect.width
    pm = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), colorspace=pymupdf.csGRAY, alpha=False)
    w, h, s = pm.width, pm.height, pm.samples
    rows, cols = [0] * h, [0] * w
    for y in range(h):
        base = y * w
        for x in range(w):
            if s[base + x] < 170:
                rows[y] += 1
                cols[x] += 1
    return zoom, w, h, rows, cols


def text_block(page):
    """The rectangle that holds the print. The outer 2% of the page is ignored (shadows of the scan). Any row or column
    with two or more inked dots belongs to the print, so a short last line is kept; then a margin of 2.5% of the page
    is left on every side."""
    zoom, w, h, rows, cols = ink(page)
    ex, ey = int(w * 0.02), int(h * 0.02)
    ys = [y for y in range(ey, h - ey) if rows[y] >= 2]
    xs = [x for x in range(ex, w - ex) if cols[x] >= 2]
    if not ys or not xs:
        return page.rect
    px, py = int(w * 0.025), int(h * 0.025)
    x0, x1 = max(0, xs[0] - px), min(w, xs[-1] + px + 1)
    y0, y1 = max(0, ys[0] - py), min(h, ys[-1] + py + 1)
    r = page.rect
    return pymupdf.Rect(r.x0 + x0 / zoom, r.y0 + y0 / zoom, r.x0 + x1 / zoom, r.y0 + y1 / zoom)


def cropped(doc, pdf_page, folder):
    """Render the printed area of a page WIDTH pixels wide (once) -> (path, megapixels)."""
    page = doc[pdf_page - 1]
    clip = text_block(page)
    zoom = WIDTH / max(clip.width, 0.6 * page.rect.width)   # a nearly blank page is not blown up
    path = os.path.join(folder, "%04dc%d.png" % (pdf_page, WIDTH))
    w, h = int(round(clip.width * zoom)), int(round(clip.height * zoom))
    if not os.path.exists(path):
        page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip, alpha=False).save(path)
    return os.path.abspath(path).replace("\\", "/"), w * h / 1e6


def check_crop(root, volume, ranges):
    """Ink left outside the cut, page by page (the outer 2% of the page apart)."""
    doc = pymupdf.open(os.path.join(root, BOOKS[volume]["pdf"]))
    off, bad, n = BOOKS[volume]["offset"], 0, 0
    for rng in ranges:
        a, b = [int(x) for x in rng.split("-")]
        for printed in range(a, b + 1):
            page = doc[printed + off - 1]
            zoom, w, h, rows, cols = ink(page)
            clip = text_block(page)
            r = page.rect
            y0, y1 = int((clip.y0 - r.y0) * zoom), int((clip.y1 - r.y0) * zoom)
            x0, x1 = int((clip.x0 - r.x0) * zoom), int((clip.x1 - r.x0) * zoom)
            ex, ey = int(w * 0.02), int(h * 0.02)
            outside = sum(rows[y] for y in range(ey, h - ey) if not y0 <= y < y1) + sum(cols[x] for x in range(ex, w - ex) if not x0 <= x < x1)
            share = (clip.width * clip.height) / (r.width * r.height)
            n += 1
            if outside > 0 or share > 0.97 or share < 0.35:
                bad += 1
                print("printed %d (PDF %d): ink outside the cut %d dots | the cut is %.0f%% of the page" % (printed, printed + off, outside, 100 * share))
    print("pages checked %d | to look at %d" % (n, bad))


# ---------------------------------------------------------------- the full reading
def full_reading(argv):
    root, volume, prefix, per, per_part, first = argv[0], argv[1], argv[2], int(argv[3]), int(argv[4]), int(argv[5])
    book = BOOKS[volume]
    doc = pymupdf.open(os.path.join(root, book["pdf"]))
    img_dir = os.path.join(root, "evidence", "sound", "pages", volume)
    in_dir = os.path.join(root, "evidence", "sound", "in")
    os.makedirs(img_dir, exist_ok=True)
    os.makedirs(in_dir, exist_ok=True)
    printed = []
    for rng in argv[6:]:
        a, b = [int(x) for x in rng.split("-")]
        printed += list(range(a, b + 1))
    if len(set(printed)) != len(printed):
        sys.exit("a page is given twice")
    n = first
    for i in range(0, len(printed), per):
        own = printed[i:i + per]
        pages, mp = [], 0.0
        for j, p in enumerate(own):
            path, m = cropped(doc, p + book["offset"], img_dir)
            mp += m
            pages.append({"pdf_page": p + book["offset"], "printed_page": p, "tail": False, "part": j // per_part + 1, "image": path})
            nxt = p + 1
            last_of_run = j + 1 == len(own) or own[j + 1] != nxt
            if last_of_run and 1 <= nxt + book["offset"] <= doc.page_count:
                path, m = cropped(doc, nxt + book["offset"], img_dir)
                mp += m
                pages.append({"pdf_page": nxt + book["offset"], "printed_page": nxt, "tail": True, "part": j // per_part + 1, "image": path})
        parts = []
        for k in range(1, (len(own) - 1) // per_part + 2):
            mine = [p["printed_page"] for p in pages if p["part"] == k and not p["tail"]]
            parts.append({"part": k, "output_name": "%s%02d.p%d.jsonl" % (prefix, n, k), "own_printed_pages": mine})
        name = "%s%02d" % (prefix, n)
        path = os.path.join(in_dir, name + ".json")
        if os.path.exists(path):
            sys.exit("batch file exists already: " + path)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"batch": name, "volume": volume, "caliph_of_the_book": book["caliph"], "parts": parts, "pages": pages}, fh, ensure_ascii=False, indent=1)
        runs = sum(1 for p in pages if p["tail"])
        print("%s %s | own pages %d (printed %d to %d) | tail pages %d | parts %d | images %d, %.1f megapixels" % (
            name, volume, len(own), own[0], own[-1], runs, len(parts), len(pages), mp))
        n += 1


# ---------------------------------------------------------------- pilot forms
def render_halves(doc, pdf_page, folder):
    out = []
    page = doc[pdf_page - 1]
    r, zoom = page.rect, HALF_WIDTH / page.rect.width
    for tag, (y0, y1) in (("a", SPLIT[:2]), ("b", SPLIT[2:])):
        path = os.path.join(folder, "%04d%s.png" % (pdf_page, tag))
        if not os.path.exists(path):
            clip = pymupdf.Rect(r.x0, r.y0 + r.height * y0, r.x1, r.y0 + r.height * y1)
            page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip, alpha=False).save(path)
        out.append(path.replace("\\", "/"))
    return out


def halves(argv):
    root, volume, prefix, per, first = argv[0], argv[1], argv[2], int(argv[3]), int(argv[4])
    book = BOOKS[volume]
    doc = pymupdf.open(os.path.join(root, book["pdf"]))
    img_dir = os.path.join(root, "evidence", "sound", "pages", volume)
    in_dir = os.path.join(root, "evidence", "sound", "in")
    os.makedirs(img_dir, exist_ok=True)
    os.makedirs(in_dir, exist_ok=True)
    printed = []
    for rng in argv[5:]:
        a, b = [int(x) for x in rng.split("-")]
        printed += list(range(a, b + 1))
    n = first
    for i in range(0, len(printed), per):
        own = printed[i:i + per]
        pages = []
        for p in own + [own[-1] + 1]:
            pdf_page = p + book["offset"]
            if not 1 <= pdf_page <= doc.page_count:
                continue
            pages.append({"pdf_page": pdf_page, "printed_page": p, "tail": p == own[-1] + 1,
                          "images": [os.path.abspath(x).replace("\\", "/") for x in render_halves(doc, pdf_page, img_dir)]})
        name = "%s%02d" % (prefix, n)
        path = os.path.join(in_dir, name + ".json")
        if os.path.exists(path):
            sys.exit("batch file exists already: " + path)
        with open(path, "w", encoding="utf-8", newline="\n") as fh:
            json.dump({"batch": name, "volume": volume, "caliph_of_the_book": book["caliph"], "pages": pages}, fh, ensure_ascii=False, indent=1)
        print(name, volume, "printed", own[0], "-", own[-1], "| pages", len(own), "+ tail")
        n += 1


def full_variant(root, names):
    for name in names:
        src = os.path.join(root, "evidence", "sound", "in", name + ".json")
        batch = json.load(open(src, encoding="utf-8"))
        doc = pymupdf.open(os.path.join(root, BOOKS[batch["volume"]]["pdf"]))
        folder = os.path.join(root, "evidence", "sound", "pages", batch["volume"])
        for p in batch["pages"]:
            path = os.path.join(folder, "%04df.png" % p["pdf_page"])
            if not os.path.exists(path):
                page = doc[p["pdf_page"] - 1]
                zoom = 1300 / page.rect.width
                page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False).save(path)
            p["images"] = [os.path.abspath(path).replace("\\", "/")]
        out = os.path.join(root, "evidence", "sound", "in", name + ".full.json")
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(batch, fh, ensure_ascii=False, indent=1)
        print(name, "whole-page variant:", len(batch["pages"]), "images")


def first_text_block(page):
    """The first cropping rule (pilot, 28 Nov 2026). It dropped rows with fewer than three dark dots on a 300-pixel
    rendering and so cut a short last line of a footnote (Uthman volume, p. 309). Kept only to show what was tested."""
    zoom = 300 / page.rect.width
    pm = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), colorspace=pymupdf.csGRAY, alpha=False)
    w, h, s = pm.width, pm.height, pm.samples
    rows = [sum(1 for x in range(w) if s[y * w + x] < 128) for y in range(h)]
    cols = [sum(1 for y in range(h) if s[y * w + x] < 128) for x in range(w)]
    ys = [y for y, n in enumerate(rows) if n >= max(2, w // 100)]
    xs = [x for x, n in enumerate(cols) if n >= max(2, h // 100)]
    if not ys or not xs:
        return page.rect
    pad = 6
    x0, x1 = max(0, xs[0] - pad), min(w, xs[-1] + pad)
    y0, y1 = max(0, ys[0] - pad), min(h, ys[-1] + pad)
    r = page.rect
    return pymupdf.Rect(r.x0 + x0 / zoom, r.y0 + y0 / zoom, r.x0 + x1 / zoom, r.y0 + y1 / zoom)


def crop_variant(root, width, names):
    for name in names:
        src = os.path.join(root, "evidence", "sound", "in", name + ".json")
        batch = json.load(open(src, encoding="utf-8"))
        doc = pymupdf.open(os.path.join(root, BOOKS[batch["volume"]]["pdf"]))
        folder = os.path.join(root, "evidence", "sound", "pages", batch["volume"])
        px = 0
        for p in batch["pages"]:
            path = os.path.join(folder, "%04dc%d.png" % (p["pdf_page"], width))
            page = doc[p["pdf_page"] - 1]
            clip = first_text_block(page)
            zoom = width / clip.width
            pm = page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), clip=clip, alpha=False)
            if not os.path.exists(path):
                pm.save(path)
            px += pm.width * pm.height
            p["images"] = [os.path.abspath(path).replace("\\", "/")]
        out = os.path.join(root, "evidence", "sound", "in", name + ".crop.json")
        with open(out, "w", encoding="utf-8", newline="\n") as fh:
            json.dump(batch, fh, ensure_ascii=False, indent=1)
        print(name, "cropped variant:", len(batch["pages"]), "images,", round(px / 1e6, 2), "megapixels in all")


def main():
    a = sys.argv[1:]
    if a[0] == "--check-crop":
        return check_crop(a[1], a[2], a[3:])
    if a[0] == "--halves":
        return halves(a[1:])
    if a[0] == "--full-variant":
        return full_variant(a[1], a[2:])
    if a[0] == "--crop-variant":
        return crop_variant(a[1], int(a[2]), a[3:])
    return full_reading(a)


if __name__ == "__main__":
    main()
