"""Compare the first and the second reading of batches of module S, field by field.

Usage:  python -I method/scripts/compare_sound.py [--dirs read1 read2] <root> <report.md> <batch> [<batch> ...]

Reads evidence/sound/out/<batch>.jsonl and evidence/sound/out2/<batch>.jsonl (the pilot), or the two folders named
after --dirs (the full reading: read1 and read2). Reports are paired by their printed
number. For each field: how many pairs, how many agree, and Cohen's kappa where the field is a choice from a list.
The tier is not a field the readers fill: it is set by rule (sound_common.tier) from the footnote sentences each
reader copied, so agreement on the tier measures whether two readers copy the same judgement from the page.
Every disagreement is listed, so that the instruction sheet can be settled.
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound_common import NOT_LEADING, RESPONDING, tier  # noqa: E402


def load(path):
    rows = {}
    for line in open(path, encoding="utf-8"):
        if line.strip():
            o = json.loads(line)
            rows[str(o["report_no"])] = o
    return rows


def kappa(pairs):
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return None if pe >= 1 else (po - pe) / (1 - pe)


def main():
    dirs = ["out", "out2"]                       # the pilot's folders; the full reading uses --dirs read1 read2
    if "--dirs" in sys.argv:
        i = sys.argv.index("--dirs")
        dirs = sys.argv[i + 1:i + 3]
        del sys.argv[i:i + 3]
    root, report = sys.argv[1], sys.argv[2]
    sys.stdout.reconfigure(encoding="utf-8")
    stats = collections.OrderedDict()
    diffs, lines = [], []
    counts = collections.Counter()

    def add(field, a, b, key):
        stats.setdefault(field, []).append((a, b))
        if a != b:
            diffs.append((key, field, a, b))

    for b in sys.argv[3:]:
        r1 = load(os.path.join(root, "evidence", "sound", dirs[0], b + ".jsonl"))
        r2 = load(os.path.join(root, "evidence", "sound", dirs[1], b + ".jsonl"))
        both = [k for k in r1 if k in r2]
        counts["first reading: reports"] += len(r1)
        counts["second reading: reports"] += len(r2)
        counts["paired"] += len(both)
        counts["only in the first"] += len(set(r1) - set(r2))
        counts["only in the second"] += len(set(r2) - set(r1))
        for k in sorted(set(r1) ^ set(r2), key=lambda x: (len(x), x)):
            o = r1.get(k) or r2[k]
            lines.append("- %s report %s (PDF p. %s): only in the %s reading; act: %s" % (b, k, o["pdf_page"], "first" if k in r1 else "second", o["act"]))
        for k in both:
            x, y = r1[k], r2[k]
            key = "%s report %s (PDF p. %s)" % (b, k, x["pdf_page"])
            l1, l2 = x["act"] != NOT_LEADING, y["act"] != NOT_LEADING
            counts["first reading: acts of leading"] += l1
            counts["second reading: acts of leading"] += l2
            add("page", x["pdf_page"], y["pdf_page"], key)
            add("an act of leading or not", "leading" if l1 else "not", "leading" if l2 else "not", key)
            add("act (all pairs)", x["act"], y["act"], key)
            if l1 and l2:
                add("act (both say leading)", x["act"], y["act"], key)
                add("caliph", x["caliph"], y["caliph"], key)
                add("while caliph", x["while_caliph"], y["while_caliph"], key)
                add("objection recorded", x["objection_recorded"], y["objection_recorded"], key)
                t1, t2 = tier(x["source_named"], x["grading_text"])[0], tier(y["source_named"], y["grading_text"])[0]
                add("tier (by rule from what each copied)", t1, t2, key)
                counts["tier %s, first reading" % t1] += 1
                counts["tier %s, second reading" % t2] += 1
                if x["act"] == RESPONDING and y["act"] == RESPONDING:
                    add("who the person is", x["person_kind"], y["person_kind"], key)
                    add("what the matter is", x["matter"], y["matter"], key)
                    add("the response", x["response"], y["response"], key)
    out = ["# Module S: first and second reading compared", "", "Batches: " + ", ".join(sys.argv[3:]) + ".", ""]
    out += ["| Count | |", "|---|---:|"] + ["| %s | %d |" % (k, v) for k, v in sorted(counts.items())] + [""]
    out += ["| Field | Pairs | Agree | Share | Kappa |", "|---|---:|---:|---:|---:|"]
    for field, pairs in stats.items():
        n, a = len(pairs), sum(p == q for p, q in pairs)
        k = kappa(pairs)
        out.append("| %s | %d | %d | %s | %s |" % (field, n, a, ("%d%%" % round(100.0 * a / n)) if n else "", ("%.2f" % k) if k is not None else ""))
    out += ["", "## Reports found by one reader only", ""] + (lines or ["None."])
    out += ["", "## Disagreements", ""]
    for key, field, a, b in diffs:
        out.append("- %s | %s | first: %s | second: %s" % (key, field, a, b))
    if not diffs:
        out.append("None.")
    with open(report, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out[:12 + len(counts) + len(stats)]))
    print("... written:", report, "| disagreements listed:", len(diffs))


if __name__ == "__main__":
    main()
