"""Test O: the measures O1 and O2 and the outcomes fixed in advance (method/reception-tests-rule.md).

Usage: python -I omission_measures.py <project root> <out.md>

Codes: the first blind reading (analysis/reception/O-read1), with the main session's settled codes from
analysis/reception/O-decisions.csv applied on top. Unit: the affair. Hits on one sentence (same work,
within 200 characters) are one statement; statements given one key in the decisions file are one affair.
A later work's affair that copies an earlier one is marked as a copy (COPIES below, each read on the page).
Base: paragraphs naming each caliph in the same work (method/scripts/thesis_b_test2.py), where the work
was in the census.
"""
import collections
import csv
import json
import os
import sys

COPIES = {"ATH-ABUDHARR": "TAB-ABUDHARR", "ATH-LETTERS": "TAB-LETTERS", "ATH-MUNTASIR": "TAB-MUNTASIR"}
SHORT = {"0310Tabari.Tarikh": "al-Tabari", "0630IbnAthirCizzDin.Kamil": "Ibn al-Athir", "0774IbnKathir.Bidaya": "Ibn Kathir",
         "0240IbnKhayyatCusfuri.Tarikh": "Khalifah", "0463IbnCabdBarr.IsticabFiMacrifatAshab": "Ibn Abd al-Barr",
         "0346Mascudi.MurujDhahab": "al-Mas'udi", "0571IbnCasakir.TarikhDimashq": "Ibn Asakir"}


def main():
    root, out = sys.argv[1], sys.argv[2]
    sys.path.insert(0, os.path.join(root, "method", "scripts"))
    import thesis_b_test2 as t2
    rd = os.path.join(root, "analysis", "reception")
    meta = {r["hit"]: r for r in csv.DictReader(open(os.path.join(rd, "omission-hits.csv"), encoding="utf-8"))}
    codes = {}
    for n in sorted(os.listdir(os.path.join(rd, "O-read1"))):
        for ln in open(os.path.join(rd, "O-read1", n), encoding="utf-8"):
            if ln.strip():
                g = json.loads(ln)
                codes[g["hit"]] = dict(g)
    affair = {}
    for d in csv.DictReader(open(os.path.join(rd, "O-decisions.csv"), encoding="utf-8")):
        h = d["hit"]
        if d["field"] in ("kind", "reason", "matter") and d["settled"] and not d["settled"].startswith("("):
            codes[h][d["field"]] = d["settled"].split(" ")[0]
        if d["field"] == "kind" and d["settled"].startswith("("):
            codes[h]["kind"] = "duplicate"
        if d["statement"] and d["statement"] != "-":
            affair[h] = d["statement"]
    sens = [h for h, g in codes.items() if g["kind"] == "report" and g["reason"] == "sensitivity"]
    # one sentence = same work within 200 characters
    sentences = []
    for h in sorted(sens, key=lambda h: (meta[h]["work"], int(meta[h]["offset"]))):
        w, o = meta[h]["work"], int(meta[h]["offset"])
        if sentences and sentences[-1]["work"] == w and o - sentences[-1]["offset"] < 200:
            sentences[-1]["hits"].append(h)
            continue
        sentences.append({"work": w, "offset": o, "hits": [h], "matter": codes[h]["matter"],
                          "affair": affair.get(h, h)})
    affairs = collections.OrderedDict()
    for s in sentences:
        a = affairs.setdefault(s["affair"], {"work": s["work"], "matter": s["matter"], "sentences": 0, "hits": []})
        a["sentences"] += 1
        a["hits"] += s["hits"]
    base = {}
    corpus = os.path.join(root, "sources", "corpus-openiti")
    for fn in os.listdir(corpus):
        for w in set(meta[h]["work"] for h in sens):
            if fn.startswith(w) and not fn.endswith(".md"):
                u = t = 0
                for p in t2.paragraphs(os.path.join(corpus, fn)):
                    p = t2.clean(p)
                    u += bool(t2.UMAR.search(p))
                    t += bool(t2.UTHMAN.search(p))
                base[w] = (u, t)
    L = ["# Test O: the compilers' own statements that they left things out\n",
         "Built by `method/scripts/omission_measures.py` from the blind first reading and `analysis/reception/O-decisions.csv`.\n",
         "Omissions of report matter for sensitivity (dislike, ugliness, 'reasons that called for it'): %d hits, %d sentences, %d affairs.\n"
         % (len(sens), len(sentences), len(affairs)),
         "| Affair | Work | Matter | Sentences | Hits | Copy of |", "|---|---|---|---|---|---|"]
    for k, a in affairs.items():
        L.append("| %s | %s | %s | %d | %s | %s |" % (k, SHORT.get(a["work"], a["work"]), a["matter"], a["sentences"], " ".join(a["hits"]), COPIES.get(k, "")))
    by = collections.Counter()
    for k, a in affairs.items():
        by[(a["matter"], "copy" if k in COPIES else "own")] += 1
    L.append("\nAffairs by matter (own / copies): " + "; ".join("%s %d / %d" % (m, by[(m, "own")], by[(m, "copy")])
                                                          for m in ("prophet", "abu_bakr", "umar_reign", "uthman_reign", "ali_reign", "later", "other")) + ".\n")
    L.append("## O1 and O2, by work (base: paragraphs naming each caliph)\n")
    L.append("| Work | Umar's reign | Uthman's reign | Ali's reign | Paragraphs naming Umar | naming Uthman |\n|---|---|---|---|---|---|")
    works = sorted(set(a["work"] for a in affairs.values()))
    for w in works:
        c = collections.Counter(a["matter"] for k, a in affairs.items() if a["work"] == w)
        b = base.get(w)
        L.append("| %s | %d | %d | %d | %s | %s |" % (SHORT.get(w, w), c["umar_reign"], c["uthman_reign"], c["ali_reign"],
                                                     b[0] if b else "not in census", b[1] if b else "-"))
    um = sum(1 for a in affairs.values() if a["matter"] == "umar_reign")
    ut = sum(1 for a in affairs.values() if a["matter"] == "uthman_reign")
    ut_out = sum(1 for k, a in affairs.items() if a["matter"] == "uthman_reign" and a["work"] != "0310Tabari.Tarikh")
    ut_out_own = sum(1 for k, a in affairs.items() if a["matter"] == "uthman_reign" and a["work"] != "0310Tabari.Tarikh" and k not in COPIES)
    tb = base.get("0310Tabari.Tarikh", (0, 0))
    tab_ut = sum(1 for a in affairs.values() if a["matter"] == "uthman_reign" and a["work"] == "0310Tabari.Tarikh")
    tab_um = sum(1 for a in affairs.values() if a["matter"] == "umar_reign" and a["work"] == "0310Tabari.Tarikh")
    share_ut = tb[1] / float(tb[0] + tb[1]) if sum(tb) else 0
    p_all = share_ut ** tab_ut if tab_ut and not tab_um else None
    L.append("\nIn al-Tabari, if an omission were as likely in a paragraph naming either caliph, the chance that all %d fall on Uthman's side is %.3f (a rough guide only: paragraphs are not the unit an author omits from).\n"
             % (tab_ut, p_all if p_all is not None else float("nan")))
    L.append("## Outcomes fixed in advance\n")
    L.append("1. Umar's reign %d against Uthman's reign %d (raw count of affairs). %s" % (
        um, ut, "Umar's is not as many or more: the rule allows the claim that the stated restraint fell on Uthman's reign, subject to rule 2." if um < ut
        else "The paper does NOT claim that the compilers' restraint fell on Uthman's reign."))
    L.append("2. Affairs about Uthman's reign outside al-Tabari: %d (of which own, not copies: %d). %s" % (
        ut_out, ut_out_own, "Fewer than three: the paper says the stated omissions are al-Tabari's (and whoever copies him), not a general practice." if ut_out < 3
        else "Three or more: the stated omissions are not al-Tabari's alone."))
    L.append("3. Whatever the result: an omission shows that harsher accounts circulated and were judged unfit to repeat, not that they were true.\n")
    open(out, "w", encoding="utf-8").write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    main()
