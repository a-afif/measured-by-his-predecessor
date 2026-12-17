"""Check on Figure 2 of drafts/paper-B.md: how many of the paragraphs that name a caliph name him only as the
narrator of a saying or act of the Prophet, and does leaving those out move Umar's lead in the law books?

Usage:  python -I method/scripts/paperB_narrator_check.py <project root>

Same paragraphs and the same name rule as method/scripts/thesis_b_test2.py (imported from it). A paragraph is marked
"narrator" if a Prophet-narration marker (عن النبي, عن رسول الله, سمعت رسول الله, رأيت رسول الله, قال رسول الله,
أن النبي ...) comes within 80 characters after a match of the caliph's name. This is a rough sort, not a reading:
it marks paragraphs in which the caliph narrates from the Prophet; such a paragraph may also hold his own ruling.
It also reports two sensitivity checks for the name rule: paragraphs that also name Umar ibn Abd al-Aziz (for Umar)
or Uthman ibn Hunayf / Uthman ibn Abi al-As (for Uthman), where a bare name could mean the other man.
Read only; prints its result.
"""
import collections
import csv
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import thesis_b_test2 as t2  # noqa: E402

MARK = re.compile("(?:عن|سمعت|رأيت|قال|أن|ان|حدثني|أخبرني)(?: ال)? ?(?:النبي|رسول الله)")
OTHER_UMAR = re.compile("عمر بن عبد العزيز")
OTHER_UTHMAN = re.compile("عثمان بن (?:حنيف|أبي العاص|ابي العاص|مظعون)")


def narrator(p, rx):
    for m in rx.finditer(p):
        if MARK.search(p[m.end():m.end() + 80]):
            return True
    return False


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root = sys.argv[1]
    corpus = os.path.join(root, "sources", "corpus-openiti")
    file_kind = {}
    for r in csv.DictReader(open(os.path.join(root, "evidence", "evidence-table.csv"), encoding="utf-8-sig")):
        if r["corpus_file"]:
            file_kind[r["corpus_file"]] = "law" if r["source_key"] in t2.LEGAL else "histories"
    c = collections.Counter()
    for fname, kind in sorted(file_kind.items()):
        path = os.path.join(corpus, fname)
        if not os.path.exists(path):
            path = os.path.join(corpus, [n for n in os.listdir(corpus) if n.startswith(fname)][0])
        for p in t2.paragraphs(path):
            p = t2.clean(p)
            for name, rx, other in (("Umar", t2.UMAR, OTHER_UMAR), ("Uthman", t2.UTHMAN, OTHER_UTHMAN)):
                if rx.search(p):
                    c[(kind, name, "all")] += 1
                    if narrator(p, rx):
                        c[(kind, name, "narrator")] += 1
                    if other.search(p):
                        c[(kind, name, "other man named too")] += 1
    for name in ("Umar", "Uthman"):
        for kind in ("law", "histories"):
            a, n, o = c[(kind, name, "all")], c[(kind, name, "narrator")], c[(kind, name, "other man named too")]
            print("%-7s %-9s paragraphs %6d | narrator-marked %5d (%4.1f%%) | other man of the name also named %4d (%4.1f%%)"
                  % (name, kind, a, n, 100.0 * n / a, o, 100.0 * o / a))
    print()
    for label, drop in (("as in Figure 2", ()), ("without narrator-marked paragraphs", ("narrator",)),
                        ("without paragraphs naming the other man too", ("other man named too",))):
        res = {}
        for name in ("Umar", "Uthman"):
            law = c[("law", name, "all")] - sum(c[("law", name, d)] for d in drop)
            his = c[("histories", name, "all")] - sum(c[("histories", name, d)] for d in drop)
            res[name] = (law, his)
        lu, hu = res["Umar"]
        lt, ht = res["Uthman"]
        print("%-46s Umar law %5d (%4.1f%%) | Uthman law %5d (%4.1f%%) | lead law %.2f : 1, histories %.2f : 1"
              % (label, lu, 100.0 * lu / (lu + hu), lt, 100.0 * lt / (lt + ht), lu / float(lt), hu / float(ht)))


if __name__ == "__main__":
    main()
