"""The figures of paper-C that are computed rather than read off a table. No AI involved.

Usage:  python -I method/scripts/paperC_stats.py <root>

From analysis/response-counts.json (case level, the first joining and case readings, firmest telling unless said):
firm shares with Newcombe (hybrid Wilson score) 95% intervals for the difference Umar minus Uthman and Fisher's
exact test (two-sided); the three steps of firmness; the patrol baselines. Writes analysis/paperC/stats.md and
stats.json and prints them. Read only on its inputs.
"""
import json
import math
import os
import sys

Z = 1.959963984540054


def wilson(x, n):
    if n == 0:
        return (0.0, 1.0)
    p = x / n
    d = 1 + Z * Z / n
    c = (p + Z * Z / (2 * n)) / d
    h = Z * math.sqrt(p * (1 - p) / n + Z * Z / (4 * n * n)) / d
    return (c - h, c + h)


def newcombe(x1, n1, x2, n2):
    """95% interval for p1 - p2 (Newcombe 1998, method 10)."""
    p1, p2 = x1 / n1, x2 / n2
    l1, u1 = wilson(x1, n1)
    l2, u2 = wilson(x2, n2)
    d = p1 - p2
    lo = d - math.sqrt((p1 - l1) ** 2 + (u2 - p2) ** 2)
    hi = d + math.sqrt((u1 - p1) ** 2 + (p2 - l2) ** 2)
    return d, lo, hi


def fisher(a, b, c, d):
    n1, n2, m1, n = a + b, c + d, a + c, a + b + c + d
    def p(x):
        return math.comb(n1, x) * math.comb(n2, m1 - x) / math.comb(n, m1)
    obs = p(a)
    lo, hi = max(0, m1 - n2), min(n1, m1)
    return min(1.0, sum(p(x) for x in range(lo, hi + 1) if p(x) <= obs * (1 + 1e-9)))


def row(label, x1, n1, x2, n2):
    d, lo, hi = newcombe(x1, n1, x2, n2)
    return {"label": label, "umar": [x1, n1], "uthman": [x2, n2], "diff_points": round(100 * d, 1),
            "ci": [round(100 * lo, 1), round(100 * hi, 1)], "p": round(fisher(x1, n1 - x1, x2, n2 - x2), 3)}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root = os.path.abspath(sys.argv[1])
    j = json.load(open(os.path.join(root, "analysis", "response-counts.json"), encoding="utf-8"))["counts"]
    out = {"rows": [], "steps": {}, "patrol": {}, "totals": {}}
    for way in ("all", "strict"):
        for tell in ("firmest", "gentlest"):
            c = j["case_first | %s | %s" % (way, tell)]
            A = c["all"]
            fu, gu = A["Umar"].get("firmer", 0), A["Umar"].get("gentler", 0)
            ft, gt = A["Uthman"].get("firmer", 0), A["Uthman"].get("gentler", 0)
            crit = c["by_matter"]["a criticism of the caliph himself"]
            off = c["cells"]["an official / an alleged fault of an official"]
            comp = c["cells"]["a Companion who objects or advises / a measure of the caliph"]
            tag = "%s, %s" % (way, tell)
            out["rows"].append(row("pooled (%s)" % tag, fu, fu + gu, ft, ft + gt))
            if comp:
                out["rows"].append(row("Companion / measure (%s)" % tag, comp["Umar"].get("firmer", 0),
                                       comp["Umar"].get("firmer", 0) + comp["Umar"].get("gentler", 0),
                                       comp["Uthman"].get("firmer", 0), comp["Uthman"].get("firmer", 0) + comp["Uthman"].get("gentler", 0)))
            out["rows"].append(row("official / fault (%s)" % tag, off["Umar"].get("firmer", 0),
                                   off["Umar"].get("firmer", 0) + off["Umar"].get("gentler", 0),
                                   off["Uthman"].get("firmer", 0), off["Uthman"].get("firmer", 0) + off["Uthman"].get("gentler", 0)))
            cu, cgu = crit["Umar"].get("firmer", 0), crit["Umar"].get("gentler", 0)
            ct, cgt = crit["Uthman"].get("firmer", 0), crit["Uthman"].get("gentler", 0)
            out["rows"].append(row("without the caliph faulted (%s)" % tag, fu - cu, fu + gu - cu - cgu, ft - ct, ft + gt - ct - cgt))
            ou, ogu = off["Umar"].get("firmer", 0), off["Umar"].get("gentler", 0)
            ot, ogt = off["Uthman"].get("firmer", 0), off["Uthman"].get("gentler", 0)
            out["rows"].append(row("without the caliph faulted and the officials (%s)" % tag,
                                   fu - cu - ou, fu + gu - cu - cgu - ou - ogu, ft - ct - ot, ft + gt - ct - cgt - ot - ogt))
            if tell == "firmest":
                out["totals"][way] = {cal: {"cases_in_counts": sum(A[cal].values()), "occasions": c["occasions"][cal],
                                            "fixed_penalty": c["fixed"][cal], "faulted": sum(crit[cal].values())}
                                      for cal in ("Umar", "Uthman")}
                out["steps"][way] = {cal: {k: c["responses"][cal].get(k, 0) for k in ("rebukes", "penalises or exiles", "removes from office")}
                                     for cal in ("Umar", "Uthman")}
                for cal in ("Umar", "Uthman"):
                    out["steps"][way][cal]["sided"] = A[cal].get("firmer", 0) + A[cal].get("gentler", 0)
    acts = {"Umar": 1666, "Uthman": 633}
    years = {"Umar": 10.5, "Uthman": 12.0}
    n = 28 + 3
    out["patrol"] = {"unasked": {"Umar": 28, "Uthman": 3}, "uthman_share_of_acts": round(acts["Uthman"] / sum(acts.values()), 3),
                     "expected_by_share_of_acts": round(n * acts["Uthman"] / sum(acts.values()), 1),
                     "expected_by_years": round(n * years["Uthman"] / sum(years.values()), 1)}
    os.makedirs(os.path.join(root, "analysis", "paperC"), exist_ok=True)
    with open(os.path.join(root, "analysis", "paperC", "stats.json"), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(out, fh, ensure_ascii=False, indent=1)
    L = ["# Paper-C: computed figures", "", "Built by `method/scripts/paperC_stats.py` from `analysis/response-counts.json` (cases). "
         "Intervals: Newcombe's hybrid score method, 95%, for Umar's firm share minus Uthman's, in points. Fisher's exact test, two-sided.", "",
         "| Comparison | Umar firm | Uthman firm | Difference (points) | 95% interval | p |", "|---|---|---|---|---|---|"]
    for r in out["rows"]:
        L.append("| %s | %d/%d (%.1f%%) | %d/%d (%.1f%%) | %+.1f | %+.1f to %+.1f | %.3f |" % (
            r["label"], r["umar"][0], r["umar"][1], 100.0 * r["umar"][0] / r["umar"][1], r["uthman"][0], r["uthman"][1],
            100.0 * r["uthman"][0] / r["uthman"][1], r["diff_points"], r["ci"][0], r["ci"][1], r["p"]))
    L += ["", "## Three steps of firmness (all situations; share of answers on a side)", "", "| Way | Caliph | Rebukes | Penalises or exiles | Removes from office | Answers on a side |", "|---|---|---|---|---|---|"]
    for way, d in out["steps"].items():
        for cal, s in d.items():
            L.append("| %s | %s | %d (%.0f%%) | %d (%.0f%%) | %d (%.0f%%) | %d |" % (
                way, cal, s["rebukes"], 100.0 * s["rebukes"] / s["sided"], s["penalises or exiles"], 100.0 * s["penalises or exiles"] / s["sided"],
                s["removes from office"], 100.0 * s["removes from office"] / s["sided"], s["sided"]))
    L += ["", "## Cases in the counts", ""]
    for way, d in out["totals"].items():
        for cal, s in d.items():
            L.append("- %s, %s: %d cases; %d in the counts of manner (the %d ending in a fixed penalty are left out); the caliph himself faulted in %d." % (
                way, cal, s["occasions"], s["cases_in_counts"], s["fixed_penalty"], s["faulted"]))
    p = out["patrol"]
    L += ["", "## Patrol baselines", "", "- Taken up unasked: Umar 28, Uthman 3 (31).",
          "- Uthman's share of the events in which a caliph acts: %.1f%%; expected for Uthman by that share: %.1f." % (100 * p["uthman_share_of_acts"], p["expected_by_share_of_acts"]),
          "- Expected for Uthman by years of rule (10.5 and 12): %.1f." % p["expected_by_years"]]
    with open(os.path.join(root, "analysis", "paperC", "stats.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
