"""File finished OCR texts in sources/ocr-text/ under the key of their source.

Usage:  python -I method/scripts/install_ocr_texts.py <folder with the OCR output> <short>=<key> [...]

Reads <folder>/<short>.ocr.txt (made by C:\\Users\\LENOVO\\tools\\ocr\\ocr_pdf.py) and writes
sources/ocr-text/<key>.ocr.txt. The "=== page N ===" markers are kept (N = PDF page).

Arabic only: the recogniser gives some lines back to front (the letters in the order the
eye meets them from the left). A line is judged to be back to front when its words show
it: words that end in "لا" (the article reversed) or begin with ta marbuta or alif
maqsura, which no Arabic word does, and more of these than of the forward signs. Such a
line is turned round; runs of digits and Latin letters inside it are kept in their own
order and brackets are mirrored. Short lines with fewer than two signs are left alone.

The result is a finding aid, as before: a passage found in it is read on the page image
before it is quoted.
"""
import io
import os
import re
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
ROOT = os.path.dirname(os.path.dirname(HERE))
OUT = os.path.join(ROOT, "sources", "ocr-text")

WORD = re.compile("[\u0621-\u064A]+")
LTR_RUN = re.compile("[0-9\u0660-\u0669A-Za-z][0-9\u0660-\u0669A-Za-z/.:,\\-]*[0-9\u0660-\u0669A-Za-z]|[0-9\u0660-\u0669A-Za-z]")
MIRROR = str.maketrans("()[]{}<>«»", ")(][}{><»«")


def is_reversed(line):
    words = WORD.findall(line)
    if len(words) < 3:
        return False
    back = sum(1 for w in words if len(w) > 3 and w.endswith("لا"))
    back += sum(1 for w in words if len(w) > 1 and w[0] in "ةى")
    fwd = sum(1 for w in words if len(w) > 3 and w.startswith("ال"))
    fwd += sum(1 for w in words if len(w) > 1 and w[-1] in "ةى")
    return back >= 2 and back > fwd


def turn_round(line):
    out = line[::-1].translate(MIRROR)
    return LTR_RUN.sub(lambda m: m.group(0)[::-1], out)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    folder = sys.argv[1]
    for pair in sys.argv[2:]:
        short, key = pair.split("=", 1)
        src = os.path.join(folder, short + ".ocr.txt")
        if not os.path.exists(src):
            print("MISSING   %s" % src)
            continue
        lines = io.open(src, encoding="utf-8").read().split("\n")
        arabic = "lang=ara" in lines[0]
        pages = sum(1 for ln in lines if ln.startswith("=== page "))
        turned = 0
        body = []
        for ln in lines[1:]:
            if arabic and not ln.startswith("===") and is_reversed(ln):
                ln = turn_round(ln)
                turned += 1
            body.append(ln)
        head = lines[0].rstrip()
        head = re.sub(r"^# OCR of .*?\|", "# OCR of %s.pdf |" % key, head, count=1)
        if arabic:
            head += " | %d lines given back to front were turned round by script" % turned
        dst = os.path.join(OUT, key + ".ocr.txt")
        io.open(dst, "w", encoding="utf-8", newline="\n").write(head + "\n" + "\n".join(body))
        print("filed     %-55s pages %4d | lines %6d | turned round %5d" % (key, pages, len(body), turned))


if __name__ == "__main__":
    main()
