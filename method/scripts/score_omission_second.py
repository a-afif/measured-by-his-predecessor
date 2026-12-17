"""Test O: agreement of two blind readings of the same batches (kind, reason, matter, and the
combined code that the measures use: report + sensitivity + matter).

Usage: python -I score_omission_second.py <read1_dir> <read2_dir> <out_md> <batch> [<batch> ...]
Cohen's kappa is computed on each field. Read only on the inputs; writes <out_md>.
"""
import collections
import json
import os
import sys


def load(d, b):
    out = {}
    for ln in open(os.path.join(d, b + ".jsonl"), encoding="utf-8"):
        if ln.strip():
            g = json.loads(ln)
            out[g["hit"]] = g
    return out


def kappa(pairs):
    n = len(pairs)
    po = sum(a == b for a, b in pairs) / n
    ca = collections.Counter(a for a, _ in pairs)
    cb = collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return po, (po - pe) / (1 - pe) if pe < 1 else 1.0


def main():
    r1, r2, out = sys.argv[1:4]
    batches = sys.argv[4:]
    pairs = collections.defaultdict(list)
    diffs = []
    for b in batches:
        a, c = load(r1, b), load(r2, b)
        for h in sorted(a):
            x, y = a[h], c[h]
            for f in ("kind", "reason", "matter"):
                pairs[f].append((x[f], y[f]))
            sx = "%s|%s" % (x["matter"], x["kind"] == "report" and x["reason"] == "sensitivity")
            sy = "%s|%s" % (y["matter"], y["kind"] == "report" and y["reason"] == "sensitivity")
            pairs["omission_or_not"].append((x["kind"] != "not_omission", y["kind"] != "not_omission"))
            pairs["sensitive_report"].append((x["kind"] == "report" and x["reason"] == "sensitivity",
                                              y["kind"] == "report" and y["reason"] == "sensitivity"))
            if any(x[f] != y[f] for f in ("kind", "reason")) or (x["kind"] != "not_omission" and x["matter"] != y["matter"]):
                diffs.append((h, x["kind"], x["reason"], x["matter"], y["kind"], y["reason"], y["matter"]))
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("# Test O: agreement of two blind readings\n\nBatches: %s (drawn by seed 20261129, `analysis/reception/O-samples.txt`). %d passages.\n\n"
                 % (", ".join(batches), len(pairs["kind"])))
        fh.write("| Field | Share alike | Cohen's kappa |\n|---|---|---|\n")
        for f in ("omission_or_not", "kind", "reason", "matter", "sensitive_report"):
            po, k = kappa(pairs[f])
            fh.write("| %s | %.0f%% | %.2f |\n" % (f, 100 * po, k))
        fh.write("\n`matter` is compared on all passages (a false hit still gets a matter). Passages where kind or reason differ, or matter differs on an omission:\n\n")
        fh.write("| Hit | Reading 1 | Reading 2 |\n|---|---|---|\n")
        for d in diffs:
            fh.write("| %s | %s / %s / %s | %s / %s / %s |\n" % d)
    print(open(out, encoding="utf-8").read())


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
