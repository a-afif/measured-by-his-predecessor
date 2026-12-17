"""Test S: join the blind direction readings to al-Barzanji's verdicts and compute the measures fixed in
method/reception-tests-rule.md and amendments 2 and 3.

Usage: python -I score_direction.py <reports.csv> <key.csv> <read1_dir> <read2_dir> <out.md> <out.json>

Unit of count: one numbered unit of al-Barzanji (a report of al-Tabari). A unit counts for a caliph if the
first reading codes `about` as that caliph; `both` units are counted with the caliph of al-Barzanji's
section and also reported apart. Verdict class `none_other` is left out of S1 and S2, as amendment 2 says.
Measures:
  S1   share left `weak` (neither a sound chain nor content upheld), critical against favourable,
       within each chain class and pooled;
  S1p  share placed in the weak part (the rule's first S1, kept for comparison);
  S2   among weak chains (weak + weak_content_upheld), share with content upheld, critical against favourable;
  S2b  share flagged content_rejected, critical against favourable;
  S3   units whose chain class would predict the other part, with direction.
Fisher's exact test, two-sided. Outcome rule fixed in advance: a difference under 10 points, or one not
clear by Fisher's test, means the grading follows the chain.
"""
import collections
import csv
import json
import math
import os
import sys

WEAK_CLASSES = ("Sayf", "al-Waqidi", "Abu Mikhnaf")


def fisher(a, b, c, d):
    """Two-sided Fisher exact p for [[a, b], [c, d]]."""
    n1, n2, m1, n = a + b, c + d, a + c, a + b + c + d
    if n == 0 or n1 == 0 or n2 == 0 or m1 == 0 or m1 == n:
        return 1.0

    def p(x):
        return math.comb(n1, x) * math.comb(n2, m1 - x) / math.comb(n, m1)
    p0 = p(a)
    lo, hi = max(0, m1 - n2), min(n1, m1)
    return min(1.0, sum(p(x) for x in range(lo, hi + 1) if p(x) <= p0 * (1 + 1e-9)))


def load_reads(d):
    out = {}
    if not os.path.isdir(d):
        return out
    for n in sorted(os.listdir(d)):
        if n.endswith(".jsonl"):
            for ln in open(os.path.join(d, n), encoding="utf-8"):
                if ln.strip():
                    g = json.loads(ln)
                    out[g["rid"]] = g
    return out


def kappa(pairs):
    n = len(pairs)
    if not n:
        return 0, 0
    po = sum(a == b for a, b in pairs) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return po, ((po - pe) / (1 - pe) if pe < 1 else 1.0)


def share(xs, pred):
    return (sum(1 for x in xs if pred(x)), len(xs))


def main():
    rep_csv, key_csv, r1, r2, out_md, out_json = sys.argv[1:7]
    reps = {r["rid"]: r for r in csv.DictReader(open(rep_csv, encoding="utf-8"))}
    mended = sys.argv[7] if len(sys.argv) > 7 else None      # optional: chain classes mended AFTER results (labelled)
    if mended:
        for m in csv.DictReader(open(mended, encoding="utf-8")):
            reps[m["rid"]]["chain_class"] = m["chain_class_mended"]
    key = {k["nid"]: k for k in csv.DictReader(open(key_csv, encoding="utf-8"))}
    read1, read2 = load_reads(r1), load_reads(r2)
    units = []
    for nid, g in read1.items():
        r = reps[key[nid]["rid"]]
        cal = g["about"] if g["about"] in ("Umar", "Uthman") else (r["caliph_section"] if g["about"] == "both" else None)
        units.append({"nid": nid, "rid": r["rid"], "part": r["part"], "section": r["caliph_section"], "about": g["about"],
                      "caliph": cal, "direction": g["direction"], "target": g["target"], "verdict": r["verdict_class"],
                      "content_rejected": r["content_rejected"] == "True", "chain": r["chain_class"],
                      "inherited": r["chain_inherited"] == "True", "tabari_ref": r["tabari_ref"], "quote": g.get("quote", "")})
    res = {"n_units": len(units), "n_reports": len(reps), "about": collections.Counter(u["about"] for u in units)}
    L = []
    L.append("# Test S: does al-Barzanji's grading follow the chain or the direction of the report?%s\n"
             % (" (SECOND COUNT: chain classes mended after the results were seen, `%s`)" % os.path.basename(mended) if mended else ""))
    L.append("Built by `method/scripts/score_direction.py`. Units read: %d of %d. Direction coded blind (`method/direction-reading-sheet.md`, frozen); verdict and chain class by script (`parse_barzanji.py`, amendments 2 and 3).\n"
             % (len(units), len(reps)))
    L.append("`about` (first reading): " + ", ".join("%s %d" % kv for kv in sorted(res["about"].items())) + ".\n")
    for cal in ("Uthman", "Umar"):
        us = [u for u in units if u["caliph"] == cal and u["direction"] in ("critical", "favourable")]
        L.append("\n## %s\n" % cal)
        L.append("Units about %s coded critical or favourable: %d (critical %d, favourable %d); neutral %d. Of them `both`: %d.\n"
                 % (cal, len(us), sum(u["direction"] == "critical" for u in us), sum(u["direction"] == "favourable" for u in us),
                    sum(1 for u in units if u["caliph"] == cal and u["direction"] == "neutral"), sum(u["about"] == "both" for u in us)))
        L.append("| Chain class | Critical: left weak | Favourable: left weak | Diff. (points) | Fisher p | Critical: in weak part | Favourable: in weak part | Critical: content upheld among weak chains | Favourable: same | Critical: content rejected | Favourable: same |")
        L.append("|---|---|---|---|---|---|---|---|---|---|---|")
        classes = ["Sayf", "al-Waqidi", "Abu Mikhnaf", "Ibn al-Kalbi", "al-Mada'ini", "Ibn Ishaq", "other named", "no chain", "ALL"]
        res[cal] = {}
        for cc in classes:
            grp = [u for u in us if (cc == "ALL" or u["chain"] == cc)]
            graded = [u for u in grp if u["verdict"] != "none_other"]
            C = [u for u in graded if u["direction"] == "critical"]
            F = [u for u in graded if u["direction"] == "favourable"]
            if not C and not F:
                continue
            cw, fw = share(C, lambda u: u["verdict"] == "weak"), share(F, lambda u: u["verdict"] == "weak")
            p1 = fisher(cw[0], cw[1] - cw[0], fw[0], fw[1] - fw[0])
            diff = (100.0 * cw[0] / cw[1] if cw[1] else float("nan")) - (100.0 * fw[0] / fw[1] if fw[1] else float("nan"))
            Cp, Fp = [u for u in grp if u["direction"] == "critical"], [u for u in grp if u["direction"] == "favourable"]
            cpw, fpw = share(Cp, lambda u: u["part"] == "weak"), share(Fp, lambda u: u["part"] == "weak")
            Cw = [u for u in C if u["verdict"] in ("weak", "weak_content_upheld")]
            Fw = [u for u in F if u["verdict"] in ("weak", "weak_content_upheld")]
            cu, fu = share(Cw, lambda u: u["verdict"] == "weak_content_upheld"), share(Fw, lambda u: u["verdict"] == "weak_content_upheld")
            cr, fr = share(Cp, lambda u: u["content_rejected"]), share(Fp, lambda u: u["content_rejected"])
            fmt = lambda s: "%d/%d (%.0f%%)" % (s[0], s[1], 100.0 * s[0] / s[1]) if s[1] else "0/0"
            L.append("| %s | %s | %s | %s | %.3f | %s | %s | %s | %s | %s | %s |" % (
                cc, fmt(cw), fmt(fw), ("%+.0f" % diff) if cw[1] and fw[1] else "-", p1, fmt(cpw), fmt(fpw), fmt(cu), fmt(fu), fmt(cr), fmt(fr)))
            res[cal][cc] = {"crit_left_weak": cw, "fav_left_weak": fw, "fisher_p": p1, "crit_weak_part": cpw, "fav_weak_part": fpw,
                            "crit_upheld": cu, "fav_upheld": fu, "crit_rejected": cr, "fav_rejected": fr,
                            "p_part": fisher(cpw[0], cpw[1] - cpw[0], fpw[0], fpw[1] - fpw[0]),
                            "p_upheld": fisher(cu[0], cu[1] - cu[0], fu[0], fu[1] - fu[0]),
                            "p_rejected": fisher(cr[0], cr[1] - cr[0], fr[0], fr[1] - fr[0])}
        L.append("\nFisher p for the other columns (ALL): weak part %.3f; content upheld %.3f; content rejected %.3f.\n"
                 % (res[cal]["ALL"]["p_part"], res[cal]["ALL"]["p_upheld"], res[cal]["ALL"]["p_rejected"]) if "ALL" in res[cal] else "")
    L.append("\n## S3: units whose chain class would predict the other part\n")
    L.append("| Unit | Caliph | Direction | Chain | Part | Verdict | al-Tabari |\n|---|---|---|---|---|---|---|")
    s3 = []
    for u in sorted(units, key=lambda u: u["rid"]):
        if u["caliph"] is None:
            continue
        odd = (u["chain"] == "other named" and u["part"] == "weak" and u["verdict"] == "weak") or \
              (u["chain"] in WEAK_CLASSES and u["part"] == "sound")
        if odd:
            s3.append(u)
            L.append("| %s | %s | %s | %s | %s | %s | %s |" % (u["rid"], u["caliph"], u["direction"], u["chain"], u["part"], u["verdict"], u["tabari_ref"]))
    res["S3"] = collections.Counter((u["caliph"], u["chain"] in WEAK_CLASSES and "weak transmitter placed sound" or "named chain left weak", u["direction"]) for u in s3)
    L.append("\nS3 by kind: " + "; ".join("%s / %s / %s: %d" % (k[0], k[1], k[2], v) for k, v in sorted(res["S3"].items())) + ".\n")
    res["S3"] = {" / ".join(k): v for k, v in res["S3"].items()}
    # agreement
    pairs = collections.defaultdict(list)
    for nid, g2 in read2.items():
        g1 = read1.get(nid)
        if not g1:
            continue
        pairs["about"].append((g1["about"], g2["about"]))
        pairs["direction"].append((g1["direction"], g2["direction"]))
        pairs["about+direction"].append((g1["about"] + "/" + g1["direction"], g2["about"] + "/" + g2["direction"]))
        both = g1["about"] == g2["about"] and g1["about"] != "neither"
        if both:
            pairs["direction where about agrees"].append((g1["direction"], g2["direction"]))
    if pairs:
        L.append("\n## Agreement of two blind readings (%d units; batches in `analysis/reception/S-samples.txt`)\n" % len(pairs["about"]))
        L.append("| Field | Share alike | Cohen's kappa |\n|---|---|---|")
        res["agreement"] = {}
        for f in ("about", "direction", "about+direction", "direction where about agrees"):
            po, k = kappa(pairs[f])
            res["agreement"][f] = (po, k, len(pairs[f]))
            L.append("| %s | %.0f%% | %.2f |" % (f, 100 * po, k))
    open(out_md, "w", encoding="utf-8").write("\n".join(L) + "\n")
    json.dump(res, open(out_json, "w", encoding="utf-8"), ensure_ascii=False, indent=1, default=list)
    print("\n".join(L))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
