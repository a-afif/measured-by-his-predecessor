"""Compare the two authors' own coding of the sample with each other and with the reading. No AI involved.

Usage:  python -I method/scripts/score_author_sample.py <root> [<sheet of author 1> <sheet of author 2>]

Reads the two coding sheets as they came back (by default evidence/author-sample/coding-sheet-author-1.xlsx and
-2.xlsx; or the two files named, which are read where they lie and not changed) and key/sample-key.csv.
Writes evidence/author-sample/agreement.md: the files read, with their SHA-256; for each pair (author 1 and author 2;
each author and the reading) the share of cases alike and Cohen's kappa on the kind of person, the matter, the
response, the side of the response (gentler, firmer, apart) and the fixed penalty; the three codings of each case
taken together; and every case on which they differ. It draws up no count by caliph.
"""
import csv
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score_response_second import agreement, group    # noqa: E402

FIELDS = ("person_kind", "matter", "response", "fixed_penalty")
THREE = ("all three alike", "the two coders alike, the reading differs", "one coder with the reading", "all three differ")


def coded(c):
    return bool(c.get("response"))


def compare(first, second):
    """first, second: {case: {field: value}}. -> agreement on the cases both coded, and the differences."""
    both = [k for k in sorted(first) if k in second and coded(first[k]) and coded(second[k])]
    out = {"cases": len(both), "empty_first": sum(1 for k in first if not coded(first[k])), "empty_second": sum(1 for k in second if not coded(second[k]))}
    for f in FIELDS:
        out[f] = agreement([(first[k][f], second[k][f]) for k in both])
    out["side"] = agreement([(group(first[k]["response"]), group(second[k]["response"])) for k in both])
    out["differences"] = [{"case": k, "field": f, "first": first[k][f], "second": second[k][f]} for k in both for f in FIELDS if first[k][f] != second[k][f]]
    return out


def _all_coded(first, second, reading):
    return [k for k in sorted(first) if k in second and k in reading and coded(first[k]) and coded(second[k]) and coded(reading[k])]


def together_against(first, second, reading):
    """The cases on which the two coders gave the same value and the reading another."""
    return [{"case": k, "field": f, "coders": first[k][f], "reading": reading[k][f]} for k in _all_coded(first, second, reading)
            for f in FIELDS if first[k][f] == second[k][f] != reading[k][f]]


def three_way(first, second, reading, fields=FIELDS + ("side",)):
    """For each field: on how many cases the three codings are all alike, the two coders alike against the
    reading, one coder with the reading against the other, or all three different."""
    val = lambda c, f: group(c["response"]) if f == "side" else c[f]
    out = {}
    for f in fields:
        n = dict.fromkeys(THREE, 0)
        for k in _all_coded(first, second, reading):
            a, b, r = val(first[k], f), val(second[k], f), val(reading[k], f)
            n[THREE[0] if a == b == r else THREE[1] if a == b else THREE[2] if r in (a, b) else THREE[3]] += 1
        out[f] = n
    return out


def other_encounters(t, tellings):
    """The other encounters of the first reading told in the rows of this one (same event, a row in common)."""
    rows = set(t["rows"])
    return [x for x in tellings if x["id"] != t["id"] and x["event_id"] == t["event_id"] and rows & set(x["rows"])]


def sides_by_caliph(coding, caliph_of):
    """{case: codes}, {case: caliph} -> {caliph: {gentler, firmer, apart}} over the cases coded."""
    out = {}
    for k in sorted(coding):
        if coded(coding[k]):
            out.setdefault(caliph_of[k], {"gentler": 0, "firmer": 0, "apart": 0})[group(coding[k]["response"])] += 1
    return out


def read_sheet(path):
    import openpyxl
    ws = openpyxl.load_workbook(path, read_only=True)["Cases"]
    out = {}
    for r in ws.iter_rows(min_row=2, values_only=True):
        if r and r[0]:
            v = [("" if x is None else str(x).strip()) for x in r[4:9]] + [""] * 5
            out[str(r[0])] = {"person_kind": v[0], "matter": v[1], "response": v[2], "fixed_penalty": (v[3] or "no") if v[2] else "", "note": v[4]}
    return out


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def fmt(a):
    po, k = a
    return "no cases" if po is None else "%.0f%%%s" % (100 * po, "" if k is None else " (kappa %.2f)" % k)


def main():
    root = os.path.abspath(sys.argv[1])
    d = os.path.join(root, "evidence", "author-sample")
    if len(sys.argv) not in (2, 4):
        sys.exit("name both sheets or neither")
    paths = [os.path.abspath(p) for p in sys.argv[2:4]] or [os.path.join(d, "coding-sheet-author-%d.xlsx" % n) for n in (1, 2)]
    with open(os.path.join(d, "key", "sample-key.csv"), encoding="utf-8-sig", newline="") as fh:
        key = {r["case"]: r for r in csv.DictReader(fh)}
    sheets = []
    for p in paths:
        try:
            s = read_sheet(p)
        except Exception as e:      # not a workbook, or no tab "Cases"
            sys.exit("cannot read %s as a coding sheet: %s" % (p, e))
        if set(s) != set(key):
            sys.exit("%s does not hold the cases of the key (%d cases against %d)" % (p, len(s), len(key)))
        sheets.append(s)
    a1, a2 = sheets
    reading = {c: {f: r[f] for f in FIELDS} for c, r in key.items()}
    L = ["# The authors' own coding of the sample, compared", "", "Built by `method/scripts/score_author_sample.py`. It measures agreement; it holds no count by caliph.", "",
         "Sheets read (not changed):", ""]
    L += ["- author %d: `%s`, SHA-256 `%s`" % (n + 1, os.path.basename(p), sha256(p)) for n, p in enumerate(paths)] + [""]
    L += ["| Pair | Cases both coded | Kind of person | Matter | Response | Side of the response | Fixed penalty |", "|---|---|---|---|---|---|---|"]
    pairs = (("author 1 and author 2", a1, a2), ("author 1 and the reading", a1, reading), ("author 2 and the reading", a2, reading))
    res = {}
    for name, x, y in pairs:
        res[name] = c = compare(x, y)
        L.append("| %s | %d | %s | %s | %s | %s | %s |" % (name, c["cases"], fmt(c["person_kind"]), fmt(c["matter"]), fmt(c["response"]), fmt(c["side"]), fmt(c["fixed_penalty"])))
    L += ["", "Cases an author left without a response (among them those marked \"none\"): author 1, %d; author 2, %d." % (
        sum(1 for k in a1 if not coded(a1[k])), sum(1 for k in a2 if not coded(a2[k]))), ""]
    tw = three_way(a1, a2, reading)
    L += ["## The three codings of each case taken together", "", "| Field | " + " | ".join(THREE) + " |", "|---|" + "---|" * len(THREE)]
    names = {"person_kind": "Kind of person", "matter": "Matter", "response": "Response", "fixed_penalty": "Fixed penalty", "side": "Side of the response"}
    L += ["| %s | %s |" % (names[f], " | ".join(str(tw[f][t]) for t in THREE)) for f in ("person_kind", "matter", "response", "side", "fixed_penalty")] + [""]
    L += ["## Where the two authors are alike and the reading differs", "", "| Case | Field | The two authors | The reading |", "|---|---|---|---|"]
    L += ["| %s | %s | %s | %s |" % (x["case"], x["field"], x["coders"], x["reading"]) for x in together_against(a1, a2, reading)] + [""]
    caliph_of = {c: r["caliph"] for c, r in key.items()}
    caliphs = sorted(set(caliph_of.values()))
    L += ["## The same cases under each coding, by caliph", "",
          "Added on 29 Nov 2026, after the tables by caliph had been seen. The sample is drawn to spread over the situations, so these shares say "
          "nothing about the two reigns. The table shows only whether another coder's reading of the same cases would move the comparison.", "",
          "| Coding | " + " | ".join("%s: gentler | firmer | apart | firmer share of the two sides" % c for c in caliphs) + " |", "|---|" + "---|---|---|---|" * len(caliphs)]
    for name, s in (("the reading", reading), ("author 1", a1), ("author 2", a2)):
        sb = sides_by_caliph(s, caliph_of)
        cells = []
        for c in caliphs:
            n = sb.get(c, {"gentler": 0, "firmer": 0, "apart": 0})
            two = n["gentler"] + n["firmer"]
            cells.append("%d | %d | %d | %s" % (n["gentler"], n["firmer"], n["apart"], "--" if not two else "%d of %d (%.0f%%)" % (n["firmer"], two, 100 * n["firmer"] / two)))
        L.append("| %s | %s |" % (name, " | ".join(cells)))
    L.append("")
    tpath = os.path.join(root, "analysis", "focal", "join", "tellings.jsonl")
    if os.path.exists(tpath) and all(r.get("telling") for r in key.values()):
        with open(tpath, encoding="utf-8") as fh:
            tellings = [json.loads(x) for x in fh if x.strip()]
        by_id = {t["id"]: t for t in tellings}
        more = sorted(c for c, r in key.items() if r["telling"] in by_id and other_encounters(by_id[r["telling"]], tellings))
        one = sorted(set(key) - set(more))
        L += ["## Cases whose passage tells more than one encounter", "",
              "A coder is given the passage and the person's name. In %d of the %d cases the first reading logged another encounter in the same rows "
              "of the same event, so the passage tells more than one encounter and the coder has to pick out the one meant." % (len(more), len(key)), "",
              "| Pair | Passage tells one encounter: cases | response alike | side alike | Passage tells more than one encounter: cases | response alike | side alike |", "|---|---|---|---|---|---|---|"]
        for name, x, y in pairs:
            cs = [compare({k: x[k] for k in ks}, {k: y[k] for k in ks}) for ks in (one, more)]
            L.append("| %s | %s |" % (name, " | ".join("%d | %s | %s" % (c["cases"], fmt(c["response"]), fmt(c["side"])) for c in cs)))
        L += ["", "Cases whose passage tells more than one encounter: %s." % ", ".join(more), ""]
    for name, _, _ in pairs:
        L += ["## Where %s differ" % name, "", "| Case | Field | First | Second |", "|---|---|---|---|"]
        L += ["| %s | %s | %s | %s |" % (x["case"], x["field"], x["first"], x["second"]) for x in res[name]["differences"]] + [""]
    notes = [(k, who, s[k]["note"]) for who, s in (("author 1", a1), ("author 2", a2)) for k in sorted(s) if s[k]["note"]]
    L += ["## The authors' notes", ""] + ["- %s, %s: %s" % n for n in notes] + [""]
    with open(os.path.join(d, "agreement.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L))
    print("cases in the key %d | written: evidence/author-sample/agreement.md" % len(key))


if __name__ == "__main__":
    main()
