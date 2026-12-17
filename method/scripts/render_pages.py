"""Render chosen pages of a PDF side by side into one PNG (read-only on the PDF).

Usage: python -I render_pages.py <pdf> <out.png> <width_per_page> <page> [<page> ...]
Pages are 1-based PDF page numbers.
"""
import sys

import pymupdf


def main():
    pdf, out, width = sys.argv[1], sys.argv[2], int(sys.argv[3])
    pages = [int(x) for x in sys.argv[4:]]
    doc = pymupdf.open(pdf)
    pix = []
    for p in pages:
        if 1 <= p <= doc.page_count:
            page = doc[p - 1]
            zoom = width / page.rect.width
            pix.append(page.get_pixmap(matrix=pymupdf.Matrix(zoom, zoom), alpha=False))
    total_w = sum(p.width for p in pix)
    max_h = max(p.height for p in pix)
    sheet = pymupdf.Pixmap(pymupdf.csRGB, pymupdf.IRect(0, 0, total_w, max_h), False)
    sheet.clear_with(255)
    x = 0
    for p in pix:
        if p.colorspace is None or p.colorspace.n != 3:
            p = pymupdf.Pixmap(pymupdf.csRGB, p)
        p.set_origin(x, 0)
        sheet.copy(p, pymupdf.IRect(x, 0, x + p.width, p.height))
        x += p.width
    sheet.save(out)
    print(out, total_w, max_h)


if __name__ == "__main__":
    main()
