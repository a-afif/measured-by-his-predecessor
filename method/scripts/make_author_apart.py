"""The cases the reading left on neither side, for the two authors to code themselves. No AI involved.

Usage:  python -I method/scripts/make_author_apart.py <root> <seed> [--list]

Written 30 Nov 2026, after two reviews of paper-C asked that the answers on neither side be coded by people.

Which cases: every case of Table 2 of paper-C (cases: the first joining reading, then the first case reading; all
reports; the firmest telling) whose response is "declines" or "no response reported", leaving out a case any of
whose tellings ends in a penalty fixed by the law. Paper-C counts them as Umar 14 + 16 and Uthman 22 + 46; the tool
stops if the numbers differ.

A case already in the authors' sixty (one of its tellings was coded there) is left out of the new sheets, because
the authors have since opened that key; its earlier code is used when the two codings are scored.

What a coder is given is what the sixty gave: the caliph, the person (without the reader's description of him), and
the Arabic passages of every telling of the case, and the three columns to fill (list B, list C, list D) with the
fixed-penalty column and a note. The sheets do not say why a case was chosen and do not show the reading's codes.

Writes, in evidence/author-apart/:
  coding-sheet-author-1.xlsx, coding-sheet-author-2.xlsx   the same cases in two orders
  key/apart-key.csv                                         the reading's codes: NOT to be opened before both are filled
  key/how-drawn.md                                          the rule and the counts
--list prints the counts and the overlap with the sixty and writes nothing.
"""
import collections
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import response_occasions as RO                                  # noqa: E402
from response_tables import occasions_of                          # noqa: E402
from make_author_sample import label, orders, sheet_parts, write_sheet, INTRO as INTRO60   # noqa: E402

APART = ("declines", "no response reported")
EXPECTED = {("Umar", "declines"): 14, ("Umar", "no response reported"): 16,
            ("Uthman", "declines"): 22, ("Uthman", "no response reported"): 46}
INTRO = INTRO60.replace("How to fill this sheet", "How to fill this sheet (further cases)", 1) + (
    "7. These are further cases from the same reading as the sixty you coded before, and are filled in exactly the same way.\n")


def apart_cases(root):
    T, _, _, occ, _ = occasions_of(root)
    out = []
    for o in occ["case_first"]:
        c = RO.codes(o, T, "all", "firmest")
        if c is None:
            continue
        kept = [T[i] for i in o["tellings"] if "all" in T[i]["ways"]]
        if any(t["fixed_penalty"] == "yes" for t in kept):
            continue
        if c["response"] in APART:
            out.append((o, c, kept))
    n = collections.Counter((o["caliph"], c["response"]) for o, c, _ in out)
    if dict(n) != EXPECTED:
        sys.exit("counts differ from paper-C: %s" % dict(n))
    return T, out


def texts_of(root):
    texts, d = {}, os.path.join(root, "analysis", "focal", "in")
    for name in sorted(os.listdir(d)):
        if name.startswith("R") and name.endswith(".jsonl"):
            with open(os.path.join(d, name), encoding="utf-8") as fh:
                for x in fh:
                    if x.strip():
                        for r in json.loads(x)["reports"]:
                            texts[r["row_id"]] = r["arabic_text"]
    return texts


def main():
    args = sys.argv[1:]
    root, seed, listing = os.path.abspath(args[0]), int(args[1]), "--list" in args
    out_dir = os.path.join(root, "evidence", "author-apart")
    key_path = os.path.join(out_dir, "key", "apart-key.csv")
    if not listing and os.path.exists(key_path):
        sys.exit("made already: " + key_path)
    T, cases = apart_cases(root)
    with open(os.path.join(root, "evidence", "author-sample", "key", "sample-key.csv"), encoding="utf-8-sig", newline="") as fh:
        sixty = {r["telling"]: r["case"] for r in csv.DictReader(fh)}
    seen = {o["occasion"]: sorted(sixty[i] for i in o["tellings"] if i in sixty) for o, _, _ in cases}
    seen = {k: v for k, v in seen.items() if v}
    todo = [(o, c, kept) for o, c, kept in cases if o["occasion"] not in seen]
    texts = texts_of(root)
    size = lambda kept: sum(len(texts.get(r, "")) for r in dict.fromkeys(r for t in kept for r in t["rows"]))
    print("cases on neither side: %d (Umar %d, Uthman %d) | already in the sixty: %d (%s) | for the new sheets: %d | Arabic characters: %d"
          % (len(cases), sum(o["caliph"] == "Umar" for o, _, _ in cases), sum(o["caliph"] == "Uthman" for o, _, _ in cases),
             len(seen), ", ".join("%s=%s" % (k, "+".join(v)) for k, v in sorted(seen.items())), len(todo), sum(size(k) for _, _, k in todo)))
    if listing:
        big = sorted(((size(k), o["occasion"], len(k)) for o, _, k in todo), reverse=True)[:8]
        print("longest:", "; ".join("%s %d chars, %d tellings" % (b[1], b[0], b[2]) for b in big))
        return
    ids = sorted(o["occasion"] for o, _, _ in todo)
    o1, o2 = orders(ids, seed)
    by = {o["occasion"]: (o, c, kept) for o, c, kept in todo}
    rows = {}
    for n, i in enumerate(o1, 1):
        o, c, kept = by[i]
        pick = T[c["telling"]]
        order = list(dict.fromkeys(r for t in kept for r in t["rows"]))
        rows[i] = {"case": "A%02d" % n, "caliph": o["caliph"], "person": label(pick["person"]),
                   "text": "\n\n".join("[%s]\n%s" % (r, texts[r]) for r in order)}
    os.makedirs(os.path.join(out_dir, "key"), exist_ok=True)
    instructions = sheet_parts(os.path.join(root, "method", "response-reading-instructions.md"))
    import make_author_sample as MAS
    MAS.INTRO = INTRO
    write_sheet(os.path.join(out_dir, "coding-sheet-author-1.xlsx"), rows, o1, instructions)
    write_sheet(os.path.join(out_dir, "coding-sheet-author-2.xlsx"), rows, o2, instructions)
    with open(key_path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["case", "occasion", "caliph", "person", "tellings", "rows", "person_kind", "matter", "response", "responses_told",
                    "brought_by", "place_in_sheet_1", "place_in_sheet_2"])
        for i in o1:
            o, c, kept = by[i]
            pick = T[c["telling"]]
            w.writerow([rows[i]["case"], i, o["caliph"], pick["person"], " ".join(t["id"] for t in kept),
                        " ".join(dict.fromkeys(r for t in kept for r in t["rows"])), c["person_kind"], c["matter"], c["response"],
                        "; ".join(c["responses_told"]), pick["brought_by"], o1.index(i) + 1, o2.index(i) + 1])
    with open(os.path.join(out_dir, "key", "how-drawn.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# The cases on neither side: how chosen\n\nBuilt by `method/scripts/make_author_apart.py`, seed %d, on 30 Nov 2026. "
                 "The rule is at the head of the script.\n\n- Cases on neither side in Table 2 of paper-C: %d (Umar %d, Uthman %d).\n"
                 "- Already among the authors' sixty, left out of these sheets: %d (%s).\n- In the sheets: %d. Characters of Arabic: %d.\n"
                 % (seed, len(cases), sum(o["caliph"] == "Umar" for o, _, _ in cases), sum(o["caliph"] == "Uthman" for o, _, _ in cases),
                    len(seen), ", ".join("%s (sixty: %s)" % (k, ", ".join(v)) for k, v in sorted(seen.items())) or "none",
                    len(todo), sum(size(k) for _, _, k in todo)))
    print("sheets and key written in evidence/author-apart/")


if __name__ == "__main__":
    main()
