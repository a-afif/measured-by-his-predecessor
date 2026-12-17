"""Set a third reading of a batch of module S beside the first two, report by report.

Usage:  python -I method/scripts/compare_sound_three.py <root> <third reading .jsonl> <batch> [<batch> ...]

The first two readings are evidence/sound/out/<batch>.jsonl and evidence/sound/out2/<batch>.jsonl. The third file may
hold the reports of several batches (it is matched by report number). For each report it prints the act and the tier
(set by rule from what each reader copied) in the three readings, and says how closely the third reader's copy of the
footnote matches the others: the share of the letters of its grading text that stand in the same order in the nearer of
the two earlier copies, and whether the digits of the sources agree. Used to see whether a smaller page image, a longer
batch or a changed sheet alters what a reader copies.
"""
import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound_common import NOT_LEADING, letters, tier  # noqa: E402

EAST = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def load(path):
    rows = {}
    if os.path.exists(path):
        for line in open(path, encoding="utf-8"):
            if line.strip():
                o = json.loads(line)
                rows[str(o["report_no"])] = o
    return rows


def ratio(a, b):
    a, b = letters(a), letters(b)
    if not a and not b:
        return 1.0
    if not a or not b:
        return 0.0
    return difflib.SequenceMatcher(None, a, b, autojunk=False).ratio()


def digits(s):
    return re.findall(r"\d+", (s or "").translate(EAST))


def main():
    root, third_file = sys.argv[1], sys.argv[2]
    sys.stdout.reconfigure(encoding="utf-8")
    r3 = load(third_file)
    n = same_act12 = same_act3 = lead_same = tiers = tier_same = 0
    low, digit_diff, only = [], [], []
    seen = set()
    for b in sys.argv[3:]:
        r1 = load(os.path.join(root, "evidence", "sound", "out", b + ".jsonl"))
        r2 = load(os.path.join(root, "evidence", "sound", "out2", b + ".jsonl"))
        for k in sorted(set(r1) | set(r2), key=lambda x: (len(x), x)):
            x, y, z = r1.get(k), r2.get(k), r3.get(k)
            seen.add(k)
            if not (x and y and z):
                only.append("%s report %s: first %s | second %s | third %s" % (
                    b, k, x["act"] if x else "-", y["act"] if y else "-", z["act"] if z else "-"))
                continue
            n += 1
            l = [o["act"] != NOT_LEADING for o in (x, y, z)]
            lead_same += l[2] == l[0] or l[2] == l[1]
            same_act12 += x["act"] == y["act"]
            same_act3 += z["act"] in (x["act"], y["act"])
            t = [tier(o["source_named"], o["grading_text"])[0] if o["act"] != NOT_LEADING else "" for o in (x, y, z)]
            mark = ""
            if all(l):
                tiers += 1
                tier_same += t[2] in (t[0], t[1])
                g = max(ratio(z["grading_text"], x["grading_text"]), ratio(z["grading_text"], y["grading_text"]))
                d3, d1, d2 = digits(z["source_named"]), digits(x["source_named"]), digits(y["source_named"])
                if g < 0.6:
                    low.append("%s report %s: grading copy matches %.0f%% | third: %s | first: %s" % (b, k, 100 * g, z["grading_text"][:160], x["grading_text"][:160]))
                if d1 == d2 and d3 != d1:
                    digit_diff.append("%s report %s: source digits | third %s | first and second %s" % (b, k, " ".join(d3), " ".join(d1)))
                mark = " | grading copy %.0f%%" % (100 * g)
            print("%s %-6s | %-26s | %-26s | %-26s | tiers %s/%s/%s%s" % (b, k, x["act"][:26], y["act"][:26], z["act"][:26], t[0] or "-", t[1] or "-", t[2] or "-", mark))
    extra = sorted(set(r3) - seen, key=lambda x: (len(x), x))
    print()
    print("reports in all three readings: %d" % n)
    print("first and second agree on the act: %d" % same_act12)
    print("third agrees with the first or the second on leading or not: %d" % lead_same)
    print("third agrees with the first or the second on the act: %d" % same_act3)
    print("acts of leading in all three: %d | third reader's tier equals the first's or the second's: %d" % (tiers, tier_same))
    print("reports not in all three:", len(only))
    for s in only:
        print("  ", s)
    print("reports only in the third file:", ", ".join(extra) or "none")
    print("grading copies under 60%:", len(low))
    for s in low:
        print("  ", s)
    print("source digits that differ where the first two agree:", len(digit_diff))
    for s in digit_diff:
        print("  ", s)


if __name__ == "__main__":
    main()
