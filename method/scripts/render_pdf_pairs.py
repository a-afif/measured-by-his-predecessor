"""Render the pages of a PDF as side-by-side pairs (PNG), for looking at the layout.

Usage: python -I -X utf8 method/scripts/render_pdf_pairs.py <pdf> <out dir> <prefix> [dpi]
"""
import os
import sys

import fitz  # PyMuPDF


def main():
    pdf, out, prefix = sys.argv[1:4]
    dpi = int(sys.argv[4]) if len(sys.argv) > 4 else 84
    os.makedirs(out, exist_ok=True)
    for f in os.listdir(out):
        if f.startswith(prefix + "-p") and f.endswith(".png"):
            os.remove(os.path.join(out, f))
    doc = fitz.open(pdf)
    n = doc.page_count
    for a in range(0, n, 2):
        pix = [doc[k].get_pixmap(dpi=dpi, alpha=False) for k in range(a, min(a + 2, n))]
        w = sum(p.width for p in pix)
        h = max(p.height for p in pix)
        sheet = fitz.Pixmap(fitz.csRGB, fitz.IRect(0, 0, w, h), False)
        sheet.clear_with(255)
        x = 0
        for p in pix:
            p.set_origin(x, 0)
            sheet.copy(p, p.irect)
            x += p.width
        sheet.save(os.path.join(out, "%s-p%02d.png" % (prefix, a + 1)))
    print("%s: %d pages" % (os.path.basename(pdf), n))


if __name__ == "__main__":
    main()
