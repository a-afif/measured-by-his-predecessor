"""Check of Figure 2 after a fault was found in the name rule of thesis_b_test2.py (29 Nov 2026). No AI involved.

Usage:  python -I method/scripts/paperC_boundary_check.py <root>

The rule of thesis_b_test2 leaves a name alone after بن/ابن/أبو/أبي/أم by look-behinds on the last letters, so it also
leaves «عمر» alone after any word that ends in those letters: «أيام عمر», «غلام عثمان», «الإمام عثمان», «أعرابي عمر».
This counts the paragraphs again with the words checked whole (as masking_common.py does) and prints both counts
beside each other. Read only.
"""
import collections
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thesis_b_test2 as T2  # noqa: E402

L = "ء-ي"
NOT_AFTER = {"بن", "ابن", "أبو", "أبي", "ابو", "ابي", "أم", "ام"}       # the words of thesis_b_test2, checked whole
PRO = re.compile("^(?:[وف])?(?:[بكل])?")
UMAR = re.compile("(?<![%s])عمر(?![%s])(?:(?= بن الخطاب)|(?! بن ))" % (L, L))
UTHMAN = re.compile("(?<![%s])عثمان(?![%s])(?:(?= بن عفان)|(?! بن ))" % (L, L))


def names(pat, p):
    for m in pat.finditer(p):
        w = p[:m.start()].rstrip().split(" ")[-1] if p[:m.start()].strip() else ""
        w = re.sub("[^%s]" % L, "", w)
        if not ({w, PRO.sub("", w)} & NOT_AFTER):
            return True
    return False


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root = sys.argv[1]
    corpus = os.path.join(root, "sources", "corpus-openiti")
    file_kind = {}
    for r in csv.DictReader(open(os.path.join(root, "evidence", "evidence-table.csv"), encoding="utf-8-sig")):
        if r["corpus_file"]:
            file_kind[r["corpus_file"]] = "law" if r["source_key"] in T2.LEGAL else "histories"
    old, new = collections.Counter(), collections.Counter()
    for fname, kind in sorted(file_kind.items()):
        path = os.path.join(corpus, fname)
        if not os.path.exists(path):
            path = os.path.join(corpus, [n for n in os.listdir(corpus) if n.startswith(fname)][0])
        for p in T2.paragraphs(path):
            p = T2.clean(p)
            old[(kind, "Umar")] += bool(T2.UMAR.search(p))
            old[(kind, "Uthman")] += bool(T2.UTHMAN.search(p))
            new[(kind, "Umar")] += names(UMAR, p)
            new[(kind, "Uthman")] += names(UTHMAN, p)
    for label, c in (("thesis_b_test2 (as in paper-B)", old), ("words checked whole", new)):
        lu, lt, hu, ht = c[("law", "Umar")], c[("law", "Uthman")], c[("histories", "Umar")], c[("histories", "Uthman")]
        print("%-32s law: Umar %5d Uthman %5d (%.2f : 1) | histories: Umar %5d Uthman %5d (%.2f : 1) | Umar in law %.0f%%, Uthman %.0f%% | lead ratio %.2f"
              % (label, lu, lt, lu / lt, hu, ht, hu / ht, 100.0 * lu / (lu + hu), 100.0 * lt / (lt + ht), (lu / lt) / (hu / ht)))


if __name__ == "__main__":
    main()
