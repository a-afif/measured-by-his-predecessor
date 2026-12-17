"""Thesis B, test 2 (fixed in analysis/thesis-b-design.md section 5 before it was run):
does the keyword filter on the works of law and public finance explain why Umar is kept as law?

Usage:  python -I method/scripts/thesis_b_test2.py <project root>

For every OpenITI text the census used, the script counts the paragraphs that name each caliph,
whether or not the keyword filter selected them. A paragraph names Umar if it has the word
"عمر" not preceded by بن/ابن/أبو/أبي/أم and either followed by "بن الخطاب" or not followed by
"بن" at all (so Umar ibn Abd al-Aziz and the narrators called "Umar ibn X" are left out); the
same rule for "عثمان" with "بن عفان". The rule is the same for both names, so its errors fall on
both. Paragraphs are OpenITI paragraphs ("# " begins one, "~~" continues it).

Rule fixed in advance: if Umar's lead (Umar : Uthman paragraphs) in the law works is less than
twice his lead in the histories, the "law and dispute" figures are not quoted.
Read only; prints its result.
"""
import collections
import csv
import os
import re
import sys
import unicodedata

LEGAL = {"Abd al-Razzaq, al-Musannaf", "Ibn Abi Shaybah, al-Musannaf", "Abu Ubayd, Kitab al-Amwal",
         "Ibn Zanjawayh, Kitab al-Amwal", "Abu Yusuf, Kitab al-Kharaj", "Yahya ibn Adam, Kitab al-Kharaj",
         "Waki', Akhbar al-Qudat"}
MARKS = re.compile("[ً-ْٰـ]")
PRE = "(?<![ء-ي])(?<!بن )(?<!ابن )(?<!أبو )(?<!أبي )(?<!ابو )(?<!ابي )(?<!أم )(?<!ام )"
UMAR = re.compile(PRE + "عمر(?![ء-ي])(?:(?= بن الخطاب)|(?! بن ))")
UTHMAN = re.compile(PRE + "عثمان(?![ء-ي])(?:(?= بن عفان)|(?! بن ))")


def paragraphs(path):
    para = []
    with open(path, encoding="utf-8", errors="replace") as f:
        body = False
        for line in f:
            if not body:
                body = line.startswith("#META#Header#End#")
                continue
            if line.startswith("# ") or line.startswith("### "):
                if para:
                    yield " ".join(para)
                para = [line[2:]]
            else:
                para.append(line.lstrip("~").strip())
    if para:
        yield " ".join(para)


def clean(t):
    t = unicodedata.normalize("NFKC", t)
    t = MARKS.sub("", t)
    t = re.sub(r"PageV\d+P\d+|ms\d+", " ", t)
    return re.sub(r"\s+", " ", t)


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root = sys.argv[1]
    corpus = os.path.join(root, "sources", "corpus-openiti")
    file_kind, rows = {}, collections.Counter()
    for r in csv.DictReader(open(os.path.join(root, "evidence", "evidence-table.csv"), encoding="utf-8-sig")):
        kind = "law" if r["source_key"] in LEGAL else "histories"
        if r["corpus_file"]:
            file_kind[r["corpus_file"]] = kind
        if r["scope"] == "in" and r["caliph"] in ("Umar", "Uthman"):
            rows[(kind, r["caliph"])] += 1
    paras = collections.Counter()
    per_file = []
    for fname, kind in sorted(file_kind.items()):
        path = os.path.join(corpus, fname)
        if not os.path.exists(path):
            cands = [n for n in os.listdir(corpus) if n.startswith(fname)]
            path = os.path.join(corpus, cands[0])
        u = t = both = 0
        for p in paragraphs(path):
            p = clean(p)
            a, b = bool(UMAR.search(p)), bool(UTHMAN.search(p))
            u += a
            t += b
            both += a and b
        paras[(kind, "Umar")] += u
        paras[(kind, "Uthman")] += t
        per_file.append((kind, fname.split("-ara")[0], u, t, both))
    print("Paragraphs naming each caliph, by work:")
    for kind, f, u, t, both in per_file:
        print("  %-9s %-52s Umar %6d  Uthman %6d  both %5d" % (kind, f[:52], u, t, both))
    print()
    res = {}
    for kind in ("law", "histories"):
        pu, pt = paras[(kind, "Umar")], paras[(kind, "Uthman")]
        ru, rt = rows[(kind, "Umar")], rows[(kind, "Uthman")]
        res[kind] = pu / float(pt)
        print("%-9s naming paragraphs Umar %6d Uthman %6d ratio %5.2f : 1 | rows in scope Umar %5d Uthman %5d ratio %5.2f : 1 | rows per naming paragraph Umar %.3f Uthman %.3f"
              % (kind, pu, pt, pu / float(pt), ru, rt, ru / float(rt), ru / float(pu), rt / float(pt)))
    lead = res["law"] / res["histories"]
    print("\nUmar's lead in the law works divided by his lead in the histories (naming paragraphs): %.2f" % lead)
    print("RULE (fixed in advance): the law-and-dispute figures may be quoted only if this is at least 2.0 ->",
          "PASSES" if lead >= 2.0 else "FAILS")


if __name__ == "__main__":
    main()
