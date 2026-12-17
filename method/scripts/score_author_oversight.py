"""The two authors' own reading of the cases of oversight, scored. No AI involved.

Usage:  python -I -X utf8 method/scripts/score_author_oversight.py <root> <sheet 1> <sheet 2> [<out.md>]

Written 16 Dec 2026, with the sheets (make_author_oversight.py) and before either came back.

The sheets hold the 59 matters behind the counts of section 4.4 of the paper: the 31 cases of the official row in
which the blind readers named no one who brought the matter, the 17 cases found outside the selection, and the 11
doubtful matters of Umar's wider net. Each author marks, from lists, whether a fault of the official is taken up
(yes, doubtful, no), how the matter came before the caliph (the four answers), and what the caliph did (list D).

What is scored:
  0. the key first: counted as the tally counts, it must give the lines of analysis/unasked/recall-umar-results.json
     in all four units, for both counts, or nothing is scored;
  1. how far each sheet is filled, and any value that is not from its list;
  2. agreement (share alike, Cohen's kappa) of each author with the readings and of the two with each other: the
     class (yes / doubtful / no); how the matter came (four answers; a teller named or not; the caliph himself or
     not); the response (list D; its side);
  3. where each author puts the readings' matters;
  4. the three lines of the paper counted by each author's own coding, by both together (a matter is counted only if
     both count it) and by either, in the four units, with the one-sided binomial test against Uthman's share of the
     events in which a caliph acts;
  5. every matter on which an author differs from the readings, with his note.

How an author's coding is counted: a matter is a clear case if he chose "yes", a doubtful one if he chose
"doubtful", and it has no complainant named if his answer to "how" is 1, 2 or 4. A matter he marked "no" is in no
count. A matter with no class, or with a class other than "no" and no answer to "how", is not filled and is in no
count; the report names it.

Limits, printed in the report: the authors know the results, so this is not a blind coding; and they read the
matters the counts rest on, not the census, so their reading can take a matter out of a count or move it between
classes but cannot add one that the readings and the searches did not find.

No code of the readings is changed by this. Writes evidence/author-oversight/agreement.md and agreement.json, or the
file named and its .json beside it.
"""
import collections
import csv
import hashlib
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from paperE_oversight_units import binom_le, fmt_p, EVENTS            # noqa: E402
from score_response_second import agreement                           # noqa: E402
from sound_common import RESPONSE                                     # noqa: E402

CALIPHS = ("Umar", "Uthman")
UNITS = (("cases", "id"), ("reports", "report_unit"), ("stories", "story_unit"), ("officials", "official_unit"))
WIDTHS = (("No complainant named", ("1", "2", "4")), ("Seen or asked by the caliph himself", ("1",)))
LINES = ("clear cases only", "with the borderline and the doubtful on both sides",
         "least favourable: Umar's clear cases only, Uthman's with every borderline and doubtful one")
SIDE = {"accepts and changes": "gentler", "explains or persuades": "gentler", "lets pass or pardons": "gentler",
        "declines": "neither", "no response reported": "neither", "rebukes": "firmer", "penalises or exiles": "firmer",
        "removes from office": "firmer"}
READING_CLASS = {"case": "yes", "case, teller named": "yes", "borderline": "doubtful", "doubtful": "doubtful"}
A_OF = {"yes: a fault is taken up": "yes", "yes": "yes", "doubtful": "doubtful", "no": "no"}
HOW_WORDS = {"1": "himself", "2": "reached him", "3": "teller named", "4": "not said", "": "-"}
STATES = ("clear", "clear, teller named", "doubtful", "doubtful, teller named", "not a case", "not filled")
STATE_HEAD = {"clear": "a case, no complainant named", "clear, teller named": "a case, a teller named",
              "doubtful": "doubtful, no complainant named", "doubtful, teller named": "doubtful, a teller named",
              "not a case": "not a case", "not filled": "not filled"}


def sha256(path):
    with open(path, "rb") as fh:
        return hashlib.sha256(fh.read()).hexdigest()


def load_key(root):
    path = os.path.join(root, "evidence", "author-oversight", "key", "oversight-key.csv")
    with open(path, encoding="utf-8-sig", newline="") as fh:
        key = collections.OrderedDict((r["case"], r) for r in csv.DictReader(fh))
    if len(key) != 59:
        sys.exit("the key holds %d matters, not 59" % len(key))
    for case, k in key.items():
        if k["class"] not in READING_CLASS or k["answer"] not in ("1", "2", "3", "4") or k["response"] not in SIDE:
            sys.exit("the key's line %s is not well formed" % case)
    return path, key


def read_sheet(path, key):
    """A filled sheet: -> ({case: {"fault", "how", "response", "note"}}, [what is wrong with it])."""
    import openpyxl
    wb = openpyxl.load_workbook(path, read_only=True)
    if "Cases" not in wb.sheetnames:
        sys.exit("%s has no tab named Cases" % path)
    out, bad = {}, []
    for r in wb["Cases"].iter_rows(min_row=2, values_only=True):
        if not r or not r[0]:
            continue
        v = [("" if x is None else " ".join(str(x).split())) for x in r] + [""] * 8
        case = v[0]
        if case in out:
            sys.exit("%s: %s stands twice" % (path, case))
        if case not in key:
            sys.exit("%s: %s is not a case of the key" % (path, case))
        if v[1] != key[case]["caliph"]:
            sys.exit("%s: %s is %s's in the key and %r in the sheet" % (path, case, key[case]["caliph"], v[1]))
        a = A_OF.get(v[4].lower())
        b = v[5][:1] if v[5][:1] in ("1", "2", "3", "4") else None
        c = v[6].lower() if v[6].lower() in RESPONSE else None
        for name, raw, val in (("A", v[4], a), ("B", v[5], b), ("C", v[6], c)):
            if raw and val is None:
                bad.append("%s: column %s holds %r, which is not in its list; taken as empty" % (case, name, raw))
        if a == "no" and (b or c):
            bad.append("%s: marked \"no\" with an answer in column B or C; the answer is left aside" % case)
            b = c = None
        out[case] = {"fault": a or "", "how": b or "", "response": c or "", "note": v[7]}
    missing = [c for c in key if c not in out]
    if missing:
        sys.exit("%s lacks the cases %s" % (path, ", ".join(missing)))
    return out, bad


def state(x):
    """Where a coding puts a matter: one of STATES."""
    if not x["fault"] or (x["fault"] != "no" and not x["how"]):
        return "not filled"
    if x["fault"] == "no":
        return "not a case"
    return ("clear" if x["fault"] == "yes" else "doubtful") + (", teller named" if x["how"] == "3" else "")


def counted(key, coding, ans, classes):
    """The matters a coding counts: -> {caliph: set of case numbers}."""
    out = {c: set() for c in CALIPHS}
    for case, k in key.items():
        x = coding[case]
        if x["fault"] in classes and x["how"] in ans:
            out[k["caliph"]].add(case)
    return out


def units_of(key, cases):
    return {u: {key[c][col] for c in cases} for u, col in UNITS}


def pair(key, a, b):
    """Two sets of cases, Umar's and Uthman's: -> {unit: (Umar, Uthman)}."""
    ua, ub = units_of(key, a), units_of(key, b)
    return {u: (len(ua[u]), len(ub[u])) for u, _ in UNITS}


def three_lines(key, clear, mid):
    """clear, mid: {caliph: set of cases} -> {line: {unit: (Umar, Uthman)}}."""
    return collections.OrderedDict((
        (LINES[0], pair(key, clear["Umar"], clear["Uthman"])),
        (LINES[1], pair(key, mid["Umar"], mid["Uthman"])),
        (LINES[2], pair(key, clear["Umar"], mid["Uthman"]))))


def lines_of(key, coding, ans):
    return three_lines(key, counted(key, coding, ans, ("yes",)), counted(key, coding, ans, ("yes", "doubtful")))


def joined(key, c1, c2, ans, how):
    """The three lines by the two authors together: how is 'both' (counted by both) or 'either'."""
    op = (lambda a, b: a & b) if how == "both" else (lambda a, b: a | b)
    out = []
    for classes in (("yes",), ("yes", "doubtful")):
        x, y = counted(key, c1, ans, classes), counted(key, c2, ans, classes)
        out.append({c: op(x[c], y[c]) for c in CALIPHS})
    return three_lines(key, out[0], out[1])


def check_key(root, key, R):
    """The key, counted as the tally counts, must give the tally's lines."""
    with open(os.path.join(root, "analysis", "unasked", "recall-umar-results.json"), encoding="utf-8") as fh:
        tally = {(x["group"], x["line"]): (x["umar"], x["uthman"]) for x in json.load(fh)["lines"]}
    empty = {"fault": "", "how": "", "response": ""}
    sel = {c: (R[c] if key[c]["group"] == "S" else empty) for c in key}
    n = 0
    for label, ans in WIDTHS:
        group = "Both nets, " + label[0].lower() + label[1:]
        mine = lines_of(key, R, ans)
        s = counted(key, sel, ans, ("yes",))
        mine["selected"] = pair(key, s["Umar"], s["Uthman"])
        for line, by_unit in mine.items():
            for u, got in by_unit.items():
                want = tally.get((group, "%s, %s" % (u, line)))
                if want != got:
                    sys.exit("the key does not give the tally's line (%s; %s, %s): the key %s, the tally %s"
                             % (label, u, line, got, want))
                n += 1
    return n


def fmt_ag(pairs):
    po, k = agreement(pairs)
    if po is None:
        return "no pairs"
    return "%d of %d (%.0f%%)%s" % (sum(a == b for a, b in pairs), len(pairs), 100 * po,
                                   "" if k is None else ", kappa %.2f" % k)


def cell(ab, ps):
    a, b = ab
    return "%d : %d%s" % (a, b, "" if a + b == 0 else " (%s)" % fmt_p(binom_le(b, a + b, ps)))


def code_words(x):
    if not x["fault"]:
        return "not filled"
    if x["fault"] == "no":
        return "no"
    return "%s; %s; %s" % (x["fault"], HOW_WORDS[x["how"]], x["response"] or "-")


def main():
    args = sys.argv[1:]
    if len(args) not in (3, 4):
        sys.exit(__doc__)
    root, s1, s2 = os.path.abspath(args[0]), args[1], args[2]
    out_md = args[3] if len(args) == 4 else os.path.join(root, "evidence", "author-oversight", "agreement.md")
    key_path, key = load_key(root)
    R = {c: {"fault": READING_CLASS[k["class"]], "how": k["answer"], "response": k["response"], "note": k["note"]}
         for c, k in key.items()}
    checked = check_key(root, key, R)
    A, bad = [], []
    for p in (s1, s2):
        x, b = read_sheet(p, key)
        A.append(x)
        bad.append(b)
    ps = EVENTS["Uthman"] / float(sum(EVENTS.values()))
    names = ("Author 1", "Author 2")
    J = {"matters": len(key), "key_lines_checked": checked, "sheets": [sha256(s1), sha256(s2)], "key": sha256(key_path),
         "filled": {}, "agreement": {}, "placing": {}, "lines": {}, "differences": []}
    L = []
    w = L.append
    n_group = collections.Counter((k["group"], k["caliph"]) for k in key.values())
    w("# The cases of oversight: the two authors' own reading")
    w("")
    w("Built by `method/scripts/score_author_oversight.py` (what is scored is set out at its head, written with the sheets")
    w("and before either came back). %d matters: the cases of the official row in which the readers named no one who"
      % len(key))
    w("brought the matter (Umar %d, Uthman %d), the cases found outside the selection (Umar %d, Uthman %d) and the"
      % (n_group[("S", "Umar")], n_group[("S", "Uthman")], n_group[("F", "Umar")], n_group[("F", "Uthman")]))
    w("doubtful matters of Umar's wider net (%d). \"The readings\" below are the codes of the key: for the selected cases"
      % n_group[("D", "Umar")])
    w("the reading of 1 December and the response of the exchange reading; for the others the searches of 16 December.")
    w("")
    w("**What this is and is not.**")
    w("")
    w("- The authors know the results of the study, and the sheets were made after every count had been seen. This is")
    w("  not a blind coding.")
    w("- The sheets hold the matters the counts rest on, not the census. An author's reading can take a matter out of a")
    w("  count or move it between classes; it cannot add a matter that the readings and the searches did not find.")
    w("- The sheets do not say which group a matter is from and do not show the readings' codes. Case numbers follow the")
    w("  order of sheet 1; sheet 2 has the same matters in another order.")
    w("- No code of the readings is changed by this.")
    w("")
    w("Checked before anything was scored: counted as the tally counts, the key gives all %d lines of" % checked)
    w("`analysis/unasked/recall-umar-results.json` (both counts, four units, the selected cases and the three lines).")
    w("")
    w("| File | SHA-256 |")
    w("| --- | --- |")
    w("| sheet 1: `%s` | `%s` |" % (os.path.basename(s1), J["sheets"][0]))
    w("| sheet 2: `%s` | `%s` |" % (os.path.basename(s2), J["sheets"][1]))
    w("| key | `%s` |" % J["key"])
    w("")

    # 1. how far filled
    w("## 1. How far each sheet is filled")
    w("")
    w("| | Author 1 | Author 2 |")
    w("| --- | --- | --- |")
    st = [{c: state(a[c]) for c in key} for a in A]
    cnt = [collections.Counter(s.values()) for s in st]
    w("| Matters filled | %d of %d | %d of %d |" % (len(key) - cnt[0]["not filled"], len(key), len(key) - cnt[1]["not filled"], len(key)))
    for name, f in (("marked yes", "yes"), ("marked doubtful", "doubtful"), ("marked no", "no")):
        w("| %s | %d | %d |" % (name, sum(a[c]["fault"] == f for c in key for a in A[:1]), sum(a[c]["fault"] == f for c in key for a in A[1:])))
    w("| With a note | %d | %d |" % tuple(sum(1 for c in key if a[c]["note"]) for a in A))
    w("")
    for i in (0, 1):
        unf = [c for c in key if st[i][c] == "not filled"]
        J["filled"][names[i]] = {"filled": len(key) - len(unf), "not_filled": unf, "problems": bad[i]}
        if unf:
            w("%s, not filled (in no count below): %s." % (names[i], ", ".join(unf)))
        for b in bad[i]:
            w("%s, %s." % (names[i], b))
    if any(cnt[i]["not filled"] or bad[i] for i in (0, 1)):
        w("")

    # 2. agreement
    w("## 2. Agreement")
    w("")
    w("Share alike and Cohen's kappa. A pair is counted where both sides give a value. The readings class every matter of")
    w("the sheet as a case or as doubtful, so an author's \"no\" is always a difference from them.")
    w("")
    w("| | Author 1 with the readings | Author 2 with the readings | The two authors |")
    w("| --- | --- | --- | --- |")
    measures = (
        ("Class (yes / doubtful / no)", lambda x: x["fault"]),
        ("How it came (four answers)", lambda x: x["how"]),
        ("A teller named or not", lambda x: "" if not x["how"] else ("named" if x["how"] == "3" else "not named")),
        ("The caliph himself or not", lambda x: "" if not x["how"] else ("himself" if x["how"] == "1" else "other")),
        ("Response (list D)", lambda x: x["response"]),
        ("Side of the response", lambda x: "" if not x["response"] else SIDE[x["response"]]),
    )
    for name, f in measures:
        row = []
        for x, y in ((A[0], R), (A[1], R), (A[0], A[1])):
            pairs = [(f(x[c]), f(y[c])) for c in key if f(x[c]) and f(y[c])]
            row.append(fmt_ag(pairs))
            po, k = agreement(pairs)
            J["agreement"].setdefault(name, []).append({"pairs": len(pairs), "alike": None if po is None else round(po, 3),
                                                        "kappa": None if k is None else round(k, 3)})
        w("| %s | %s | %s | %s |" % (name, row[0], row[1], row[2]))
    w("")

    # 3. where each author puts the readings' matters
    w("## 3. Where each author puts the readings' matters")
    w("")
    w("Each cell: Umar's matters / Uthman's.")
    w("")
    rs = {c: state(R[c]) for c in key}
    rows3 = [s for s in STATES if any(v == s for v in rs.values())]
    for i in (0, 1):
        w("**%s**" % names[i])
        w("")
        w("| The readings | Matters | %s |" % " | ".join(STATE_HEAD[s] for s in STATES))
        w("| --- | --- | %s |" % " | ".join("---" for _ in STATES))
        J["placing"][names[i]] = {}
        for r in rows3:
            ids = [c for c in key if rs[c] == r]
            cells = []
            for s in STATES:
                u = sum(1 for c in ids if st[i][c] == s and key[c]["caliph"] == "Umar")
                t = sum(1 for c in ids if st[i][c] == s and key[c]["caliph"] == "Uthman")
                cells.append("%d / %d" % (u, t))
                J["placing"][names[i]]["%s -> %s" % (r, s)] = [u, t]
            w("| %s | %d / %d | %s |" % (STATE_HEAD[r], sum(key[c]["caliph"] == "Umar" for c in ids),
                                         sum(key[c]["caliph"] == "Uthman" for c in ids), " | ".join(cells)))
        w("")

    # 4. the three lines
    w("## 4. The three lines by each author's own coding")
    w("")
    w("Umar : Uthman, with the one-sided binomial p against Uthman's share of the events in which a caliph acts (%.1f%%)."
      % (100 * ps))
    w("\"Both\": a matter is counted only if both authors count it. \"Either\": if at least one does. The lines are those of")
    w("the paper: clear cases only; with the borderline and the doubtful on both sides; least favourable to a difference")
    w("(Umar's clear cases only, Uthman's with every borderline and doubtful one).")
    w("")
    for label, ans in WIDTHS:
        cols = collections.OrderedDict((
            ("The readings", lines_of(key, R, ans)), ("Author 1", lines_of(key, A[0], ans)),
            ("Author 2", lines_of(key, A[1], ans)), ("Both", joined(key, A[0], A[1], ans, "both")),
            ("Either", joined(key, A[0], A[1], ans, "either"))))
        J["lines"][label] = {}
        w("**%s**" % label)
        w("")
        w("| Count | %s |" % " | ".join(cols))
        w("| --- | %s |" % " | ".join("---" for _ in cols))
        for u, _ in UNITS:
            for n, line in enumerate(LINES):
                short = ("clear cases only", "with the borderline and the doubtful", "least favourable")[n]
                w("| %s, %s | %s |" % (u, short, " | ".join(cell(cols[k][line][u], ps) for k in cols)))
                for k in cols:
                    a, b = cols[k][line][u]
                    J["lines"][label].setdefault(k, {})["%s, %s" % (u, short)] = {
                        "umar": a, "uthman": b, "p": None if a + b == 0 else binom_le(b, a + b, ps)}
        w("")

    # 5. differences
    w("## 5. The matters on which an author differs from the readings")
    w("")
    w("A matter is listed if an author's class, his answer on a teller (named or not), his answer on the caliph himself")
    w("(answer 1 or not) or the side of his response differs from the readings', or if he left it unfilled. Each code is")
    w("given as class; how it came; response.")
    w("")
    w("| Case | Matter | Caliph | Official | The readings | Author 1 | Author 2 | Notes |")
    w("| --- | --- | --- | --- | --- | --- | --- | --- |")

    def differs(x, y):
        if state(x) != state(y):
            return True
        if x["fault"] == "no":
            return False
        return (x["how"] == "1") != (y["how"] == "1") or (x["response"] and y["response"] and SIDE[x["response"]] != SIDE[y["response"]])

    for c, k in key.items():
        d = [differs(A[0][c], R[c]), differs(A[1][c], R[c])]
        if not any(d):
            continue
        notes = "; ".join("%s: %s" % (names[i], A[i][c]["note"].replace("|", "/")) for i in (0, 1) if A[i][c]["note"])
        w("| %s | %s | %s | %s | %s | %s%s | %s%s | %s |"
          % (c, k["id"], k["caliph"], k["official"], code_words(R[c]), code_words(A[0][c]), "" if d[0] else " (as the readings)",
             code_words(A[1][c]), "" if d[1] else " (as the readings)", notes))
        J["differences"].append({"case": c, "id": k["id"], "caliph": k["caliph"], "official": k["official"],
                                 "readings": code_words(R[c]), "author_1": code_words(A[0][c]), "author_2": code_words(A[1][c]),
                                 "differs": d, "note_1": A[0][c]["note"], "note_2": A[1][c]["note"]})
    n_d = [sum(1 for x in J["differences"] if x["differs"][i]) for i in (0, 1)]
    w("")
    w("Matters on which an author differs from the readings: author 1 %d of %d, author 2 %d of %d; on %d both differ."
      % (n_d[0], len(key), n_d[1], len(key), sum(1 for x in J["differences"] if all(x["differs"]))))
    J["n_differences"] = n_d
    os.makedirs(os.path.dirname(os.path.abspath(out_md)), exist_ok=True)
    with open(out_md, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    with open(os.path.splitext(out_md)[0] + ".json", "w", encoding="utf-8", newline="\n") as fh:
        json.dump(J, fh, ensure_ascii=False, indent=1)
    print("written %s | filled %d and %d of %d | differ from the readings on %d and %d matters"
          % (out_md, len(key) - cnt[0]["not filled"], len(key) - cnt[1]["not filled"], len(key), n_d[0], n_d[1]))


if __name__ == "__main__":
    main()
