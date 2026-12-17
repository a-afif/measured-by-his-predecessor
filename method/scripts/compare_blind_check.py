"""Compare the blind check of module S with the first reading of the same reports.

Usage:  python -I method/scripts/compare_blind_check.py <root> <report.md>

The blind check (evidence/sound/blind-check/PD01.jsonl) is a reading of twenty pages of the Uthman volume by a reader
that was given nothing but the instruction sheet and the page images: not the project's brief, which the readers of the
first reading are handed by the working session. The first reading of the same reports is taken from
evidence/sound/read1/T*.jsonl. Both used the frozen sheet. Agreement here shows whether knowing the project's brief
changes what a reader codes.
"""
import collections
import glob
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound_common import NOT_LEADING, RESPONDING, tier  # noqa: E402


def kappa(pairs):
    n = len(pairs)
    if not n:
        return None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return None if pe >= 1 else (po - pe) / (1 - pe)


def main():
    root, report = sys.argv[1], sys.argv[2]
    sys.stdout.reconfigure(encoding="utf-8")
    sound = os.path.join(root, "evidence", "sound")
    first = {}
    for f in sorted(glob.glob(os.path.join(sound, "read1", "T[0-9][0-9].jsonl"))):
        for l in open(f, encoding="utf-8"):
            if l.strip():
                o = json.loads(l)
                first[str(o["report_no"])] = o
    blind = [json.loads(l) for l in open(os.path.join(sound, "blind-check", "PD01.jsonl"), encoding="utf-8") if l.strip()]
    stats, diffs, missing = collections.OrderedDict(), [], []

    def add(field, a, b, key):
        stats.setdefault(field, []).append((a, b))
        if a != b:
            diffs.append("- report %s | %s | first reading: %s | blind check: %s" % (key, field, a, b))

    for y in blind:
        k = str(y["report_no"])
        x = first.get(k)
        if not x:
            missing.append(k)
            continue
        l1, l2 = x["act"] != NOT_LEADING, y["act"] != NOT_LEADING
        add("an act of leading or not", "leading" if l1 else "not", "leading" if l2 else "not", k)
        add("act (all pairs)", x["act"], y["act"], k)
        if l1 and l2:
            add("act (both say leading)", x["act"], y["act"], k)
            add("objection recorded", x["objection_recorded"], y["objection_recorded"], k)
            add("tier (by rule from what each copied)", tier(x["source_named"], x["grading_text"])[0], tier(y["source_named"], y["grading_text"])[0], k)
            if x["act"] == RESPONDING and y["act"] == RESPONDING:
                add("who the person is", x["person_kind"], y["person_kind"], k)
                add("what the matter is", x["matter"], y["matter"], k)
                add("the response", x["response"], y["response"], k)
    out = ["# Module S: the blind check against the first reading", "",
           "Twenty pages of the Uthman volume (printed 119-128 and 305-314), frozen sheet. First reading: readers of the working session, "
           "which hands them the project's brief. Blind check: a reader given only the sheet and the page images.", "",
           "Reports in the blind check: %d. Matched in the first reading: %d. Not matched: %s." % (
               len(blind), len(blind) - len(missing), ", ".join(missing) or "none"), "",
           "| Field | Pairs | Agree | Share | Kappa |", "|---|---:|---:|---:|---:|"]
    for field, pairs in stats.items():
        n, a = len(pairs), sum(p == q for p, q in pairs)
        k = kappa(pairs)
        out.append("| %s | %d | %d | %d%% | %s |" % (field, n, a, round(100.0 * a / n), ("%.2f" % k) if k is not None else ""))
    out += ["", "## Where they differ", ""] + (diffs or ["Nowhere."])
    with open(report, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out[:14 + len(stats)]))
    print("... written:", report, "| differences listed:", len(diffs))


if __name__ == "__main__":
    main()
