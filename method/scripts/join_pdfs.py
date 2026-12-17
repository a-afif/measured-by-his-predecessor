"""Join PDF files into one, with a bookmark at the first page of each.

Usage:  python -I -X utf8 method/scripts/join_pdfs.py <out.pdf> <title 1>=<in 1.pdf> <title 2>=<in 2.pdf> ...

The files are copied page for page, in the order given; nothing in them is changed, so each part keeps its own page
numbers. Used to give the paper and its supplement to a reader as one file.
"""
import os
import sys

import pymupdf


def main():
    args = sys.argv[1:]
    if len(args) < 3 or any("=" not in a for a in args[1:]):
        sys.exit(__doc__)
    out = pymupdf.open()
    toc, said = [], []
    for a in args[1:]:
        title, path = a.split("=", 1)
        part = pymupdf.open(path)
        toc.append([1, title, out.page_count + 1])
        said.append("%s: %d pages from page %d" % (title, part.page_count, out.page_count + 1))
        out.insert_pdf(part)
        part.close()
    out.set_toc(toc)
    tmp = args[0] + ".tmp"
    out.save(tmp, garbage=3, deflate=True)
    n = out.page_count
    out.close()
    os.replace(tmp, args[0])
    print("%s: %d pages | %s" % (args[0], n, " | ".join(said)))


if __name__ == "__main__":
    main()
