"""The cases behind the counts of oversight, for the two authors to read themselves. No AI involved.

Usage:  python -I -X utf8 method/scripts/make_author_oversight.py <root> <seed> [--list]

Written 16 Dec 2026, after the searches outside the selection had been read whole for both caliphs. The cases with
no complainant named, and the cases found outside the selection, were read only by the analysing sessions, which
knew the argument. This tool puts every one of them before the two authors.

Which cases (59):
  S  the 31 cases of the official row in which the blind readers named no one who brought the matter
     (analysis/unasked/decisions.csv; Tables S12 of the supplement);
  F  the 17 cases found outside the selection in the two nets (Table S13b);
  D  the 11 doubtful matters of Umar's wider net (Table S13f).

What a coder is given: a case number, the caliph, the official, and the Arabic passages. For a case of S they are
the passages of every telling kept of the case, as the readers had them (analysis/focal/in/R*.jsonl), the row that
the reading of 1 December quoted first. For a case of F or D they are the census rows that the decision files name
for it, those of its further tellings included. A passage longer than MAX_CELL characters in all is cut to the rows
that fit, the quoted row first, and the rows left out are named in the sheet.

Three columns to fill, each from a list: whether a fault of the official is taken up (the three classes of
method/oversight-recall-wider-amendment-1.md, with the frozen sheet's definitions of an official and of an alleged
fault of an official, lists B and C of method/response-reading-instructions.md, so that a fault which is alleged
before the caliph and which he lets pass is a case, as it was for the readers), how the matter came before the
caliph (the four answers of method/unasked-reading-rule.md), and what the caliph did (list D of the frozen sheet).
The sheets do not say which group a case is from, and do not show the reading's codes. The authors know the results
of the study: this coding is not blind, and whatever is reported from it says so.

Writes, in evidence/author-oversight/:
  reading-sheet-author-1.xlsx, reading-sheet-author-2.xlsx   the same cases in two orders
  key/oversight-key.csv                                       the reading's codes: NOT to be opened before both are filled
  key/how-made.md                                             the rule and the counts
--list prints the counts and the sizes and writes nothing. It refuses to write twice.
"""
import collections
import csv
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import response_common as rc                                       # noqa: E402
import response_occasions as RO                                    # noqa: E402
from response_tables import occasions_of                           # noqa: E402
from make_author_sample import orders, sheet_parts                 # noqa: E402
from sound_common import RESPONSE                                  # noqa: E402

MAX_CELL = 30000          # Excel holds 32,767 characters in a cell
FAULT = ["yes: a fault is taken up", "doubtful", "no"]
HOW = ["1 saw or asked himself / official's own letter or sending", "2 reached him - no one named",
       "3 a named or described person told him", "4 not said"]
SIDE = {"accepts and changes": "gentler", "explains or persuades": "gentler", "lets pass or pardons": "gentler",
        "declines": "neither", "no response reported": "neither", "rebukes": "firmer", "penalises or exiles": "firmer",
        "removes from office": "firmer"}
UN = ("analysis", "unasked")
FOUND_FILES = (("Umar", "recall-umar-decisions.csv"), ("Uthman", "recall-uthman-decisions.csv"),
               ("Umar", "recall-umar-wider-decisions.csv"), ("Umar", "recall-umar-wider-rest-decisions.csv"),
               ("Uthman", "recall-uthman-wider-decisions.csv"))
CLASS_OF = {"new case": "case", "borderline": "borderline", "new case with a named teller": "case, teller named"}
TELLING = "a telling of a case found outside"

INTRO = """How to fill this sheet (the cases of oversight)

1. What this is. Section 4.4 of the paper counts the cases in which a caliph takes up the conduct of one of his officials, and asks of each how the matter came before him. This sheet holds every case behind those counts: 59 matters, in a random order. Some come from the exchange reading and some from the later searches of the rest of the census; the sheet does not say which, and it does not show how any of them was coded.
2. Work alone. Do not look at the other author's sheet, at Tables S12, S13b and S13f of the supplement, or at the folder "key", until both sheets are filled.
3. You know the results of the study, so this reading is not blind, and the paper will say so. Code what the passage says.
4. Each row of the tab "Cases" is one matter between the caliph and the official named. Read the Arabic. Where there are several passages (each headed by the number of its census row) they are tellings of the same matter: judge by all of them together, and say in the note where they differ. A passage may tell other things as well; code only the matter of the official named.
5. Column "A. Is a fault taken up?" The question is whether the passage has the conduct in office of a man who holds an office under the caliph at the time (governor, commander, judge, collector of taxes or alms, treasurer, envoy) taken up as a fault before the caliph. Choose one:
   - "yes: a fault is taken up": the caliph himself finds fault with something the official did in his office: he uses words of blame or warning, or penalises or removes him for it. Or the fault reaches the caliph, or is alleged before him, and he answers it, whatever his answer: he may accept the official's account or let the matter pass.
   - "doubtful": the caliph undoes, forbids for the future or queries something the official himself chose to do in his office, with no word that a fault was done; or he blames a proposal and not an act; or the conduct is doubtfully conduct in office, or the man doubtfully the holder of an office at the time; or the reproach is to many and to none as the holder of an office.
   - "no": an order or instruction, a ruling on a point of law or of shares that the official referred, an appointment, a question answered, a letter to the people, and the like; or the man plainly holds no office at the time.
6. Column "B. How did it come before the caliph?" Choose one:
   - "1 saw or asked himself / official's own letter or sending": the passage has the caliph see it, go to the official, find it, or ask about it on his own; or the official, or his messenger, brings the matter itself before him (money, a gift, booty, a letter of his own, his own words spoken to the caliph).
   - "2 reached him - no one named": the passage says it reached him, he heard, he learned, it was told him, or it was written to him, and names or describes no one who told him.
   - "3 a named or described person told him": the passage names or describes who told him or complained (a person, a group, the people of a place, the writer of a letter), in any of the tellings.
   - "4 not said": the passage does not say how the matter came before him.
   Where the tellings differ: a named teller in any telling makes the case 3; otherwise a telling in which the caliph sees or asks himself makes it 1.
7. Column "C. What did the caliph do?" Choose one value of list D, which is defined below exactly as the readers had it. Where the tellings differ, take the one that stands latest in list D, and choose "no response reported" only if no telling reports what he did. Where list D speaks of `summary` or `cautions`, which were fields of the readers, use the column "Note".
8. If you choose "no" in column A, leave B and C empty and say why in the note. A note is welcome wherever you were in doubt.
"""


def read(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def focal_texts(root):
    texts, d = {}, os.path.join(root, "analysis", "focal", "in")
    for name in sorted(os.listdir(d)):
        if name.startswith("R") and name.endswith(".jsonl"):
            with open(os.path.join(d, name), encoding="utf-8") as fh:
                for x in fh:
                    if x.strip():
                        for r in json.loads(x)["reports"]:
                            texts[r["row_id"]] = r["arabic_text"]
    return texts


def selected_cases(root, texts):
    """The 31 cases of the official row read on 1 December: -> [case dict]."""
    T, _, _, occ, _ = occasions_of(root)
    by = {o["occasion"]: o for o in occ["case_first"]}
    # units.csv holds the cases with no complainant named. A case with a named teller is in no count and has no
    # line there: its report and story are the row the reading quoted (as in every line of units.csv), and its
    # official is the one that official-row-officials.csv gives every case of the row.
    units = {r["occasion"]: r for r in read(os.path.join(root, *UN, "units.csv"))}
    offs = {r["occasion"]: r["official"] for r in read(os.path.join(root, *UN, "official-row-officials.csv"))}
    out = []
    for d in read(os.path.join(root, *UN, "decisions.csv")):
        o = by[d["occasion"]]
        u = units.get(d["occasion"]) or {"report": d["row"], "story": d["row"], "official": offs[d["occasion"]]}
        if u["official"] != offs[d["occasion"]] or (d["occasion"] in units) != (d["answer"] != "3"):
            sys.exit("%s: its units do not agree with the files of the units rule" % d["occasion"])
        kept = [T[i] for i in o["tellings"] if "all" in T[i]["ways"]]
        rows = list(dict.fromkeys([d["row"]] + [r for t in kept for r in t["rows"]]))
        resp = RO.codes(o, T, "all", "firmest")["response"]        # the reading's own code of the case
        out.append({"group": "S", "id": d["occasion"], "caliph": d["caliph"], "official": d["official"], "rows": rows,
                    "class": "case" if d["answer"] != "3" else "case, teller named", "answer": d["answer"],
                    "response": resp, "note": "borderline between answers" if d["borderline"] == "yes" else "",
                    "report_unit": u["report"], "story_unit": u["story"], "official_unit": u["official"],
                    "text_of": lambda r: texts[r]})
    if len(out) != 31:
        sys.exit("the selected cases are %d, not 31" % len(out))
    return out


def found_cases(root, census):
    """The cases found outside the selection and the doubtful matters of Umar's wider net: -> [case dict]."""
    ev = os.path.join(root, "evidence")
    cases, tell = collections.OrderedDict(), collections.defaultdict(list)
    for caliph, fname in FOUND_FILES:
        for d in read(os.path.join(root, *UN, fname)):
            cid = d.get("case_id", "")
            if not cid:
                continue
            if d["decision"] == TELLING:
                tell[cid].append(d["row"])
                continue
            doubt = d["decision"] == "not a case" and d.get("doubt") == "yes"
            if d["decision"] not in CLASS_OF and not doubt:
                sys.exit("%s: a case id on a line that is %r" % (d["event_id"], d["decision"]))
            c = cases.setdefault(cid, {"group": "D" if doubt else "F", "id": cid, "caliph": caliph, "official": d["official"],
                                       "rows": [], "class": "doubtful" if doubt else CLASS_OF[d["decision"]],
                                       "answer": d["answer"], "responses": [], "note": "",
                                       "report_unit": d["report_unit"], "story_unit": d["story_unit"],
                                       "official_unit": d["official_unit"]})
            c["rows"].append(d["row"])
            c["responses"].append(d["response"])
    for d in read(os.path.join(root, *UN, "recall-umar-wider-doubt-units.csv")):     # the sample's three doubtful events
        c = cases.setdefault(d["case_id"], {"group": "D", "id": d["case_id"], "caliph": "Umar", "official": d["official"],
                                            "rows": [], "class": "doubtful", "answer": d["answer"], "responses": [], "note": "",
                                            "report_unit": d["report_unit"], "story_unit": d["story_unit"],
                                            "official_unit": d["official_unit"]})
        if d["row"] not in c["rows"]:
            c["rows"].insert(0, d["row"])
        c["responses"].append(d["response"])
    out = []
    for cid, c in cases.items():
        c["rows"] = list(dict.fromkeys(c["rows"] + tell.get(cid, [])))
        told = [r for r in c.pop("responses") if r != "no response reported"]
        c["response"] = max(told, key=RESPONSE.index) if told else "no response reported"   # the later in list D, as the tally
        c["text_of"] = lambda r: rc.arabic(ev, census[r])
        out.append(c)
    n = collections.Counter(c["group"] for c in out)
    if n != {"F": 17, "D": 11}:
        sys.exit("found outside: %s, not 17 cases and 11 doubtful matters" % dict(n))
    return out


def passage(c):
    """The Arabic of a case, row by row, cut to what a cell holds: -> (text, rows shown, rows left out)."""
    parts, shown, left, size = [], [], [], 0
    for r in c["rows"]:
        t = "[%s]\n%s" % (r, c["text_of"](r).strip())
        if shown and size + len(t) + 2 > MAX_CELL:
            left.append(r)
            continue
        parts.append(t[:MAX_CELL])
        shown.append(r)
        size += len(t) + 2
    return "\n\n".join(parts), shown, left


def write_sheet(path, cases, order, instructions):
    import openpyxl
    from openpyxl.styles import Alignment, Font
    from openpyxl.worksheet.datavalidation import DataValidation
    wb = openpyxl.Workbook()
    ws = wb.active
    ws.title = "Read me first"
    for n, ln in enumerate((INTRO + "\n" + instructions).split("\n"), 1):
        c = ws.cell(row=n, column=1, value=ln)
        c.alignment = Alignment(wrap_text=True, vertical="top")
        if ln.startswith("#") or n == 1:
            c.font = Font(bold=True)
    ws.column_dimensions["A"].width = 150
    ws = wb.create_sheet("Cases")
    ws.append(["Case", "Caliph", "Official", "Arabic passage", "A. Is a fault taken up?", "B. How did it come before the caliph?",
               "C. What did the caliph do? (list D)", "Note"])
    for c in ws[1]:
        c.font = Font(bold=True)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for i in order:
        k = cases[i]
        ws.append([k["case"], k["caliph"], k["official"], k["text"], "", "", "", k["left_note"]])
    for r in ws.iter_rows(min_row=2):
        for c in r:
            c.alignment = Alignment(wrap_text=True, vertical="top", horizontal="right" if c.column == 4 else "left",
                                    readingOrder=2 if c.column == 4 else 0)
    for col, w in zip("ABCDEFGH", (8, 10, 30, 110, 26, 44, 26, 40)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "E2"
    last = len(order) + 1
    for col, values in (("E", FAULT), ("F", HOW), ("G", RESPONSE)):
        if any("," in v for v in values) or len(",".join(values)) > 255:
            sys.exit("a list cannot be put in a cell: %s" % values)
        dv = DataValidation(type="list", formula1='"%s"' % ",".join(values), allow_blank=True)
        ws.add_data_validation(dv)
        dv.add("%s2:%s%d" % (col, col, last))
    wb.save(path)


def main():
    args = sys.argv[1:]
    root, seed, listing = os.path.abspath(args[0]), int(args[1]), "--list" in args
    out_dir = os.path.join(root, "evidence", "author-oversight")
    key_path = os.path.join(out_dir, "key", "oversight-key.csv")
    if not listing and os.path.exists(key_path):
        sys.exit("made already: " + key_path)
    csv.field_size_limit(10 ** 9)
    census = {r["id"]: r for r in read(os.path.join(root, "evidence", "evidence-table.csv"))}
    cases = selected_cases(root, focal_texts(root)) + found_cases(root, census)
    if len({c["id"] for c in cases}) != len(cases) or len(cases) != 59:
        sys.exit("cases: %d, not 59 distinct" % len(cases))
    for c in cases:
        c["text"], c["shown"], c["left"] = passage(c)
        c["left_note"] = "" if not c["left"] else "Further tellings not shown for length (census rows): " + ", ".join(c["left"])
        c["side"] = SIDE[c["response"]]
    n = collections.Counter((c["group"], c["caliph"]) for c in cases)
    chars = sum(len(c["text"]) for c in cases)
    print("cases %d | by group and caliph: %s | Arabic characters %d | longest: %s | cut for length: %s"
          % (len(cases), ", ".join("%s %s %d" % (g, k, v) for (g, k), v in sorted(n.items())), chars,
             "; ".join("%s %d" % (c["id"], len(c["text"])) for c in sorted(cases, key=lambda c: -len(c["text"]))[:6]),
             ", ".join("%s (%d rows left out)" % (c["id"], len(c["left"])) for c in cases if c["left"]) or "none"))
    if listing:
        return
    ids = sorted(c["id"] for c in cases)
    o1, o2 = orders(ids, seed)
    by = {c["id"]: c for c in cases}
    for k, i in enumerate(o1, 1):
        by[i]["case"] = "V%02d" % k
    os.makedirs(os.path.join(out_dir, "key"), exist_ok=True)
    import make_author_sample as MAS
    MAS.SECTIONS = ("## List D",)
    instructions = sheet_parts(os.path.join(root, "method", "response-reading-instructions.md"))
    write_sheet(os.path.join(out_dir, "reading-sheet-author-1.xlsx"), by, o1, instructions)
    write_sheet(os.path.join(out_dir, "reading-sheet-author-2.xlsx"), by, o2, instructions)
    with open(key_path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["case", "group", "id", "caliph", "official", "class", "answer", "response", "side", "report_unit", "story_unit",
                    "official_unit", "rows_shown", "rows_left_out", "note", "place_in_sheet_1", "place_in_sheet_2"])
        for i in o1:
            c = by[i]
            if not (c["report_unit"] and c["story_unit"] and c["official_unit"]):
                sys.exit("%s has no report, story or official unit" % i)
            w.writerow([c["case"], c["group"], c["id"], c["caliph"], c["official"], c["class"], c["answer"], c["response"], c["side"],
                        c["report_unit"], c["story_unit"], c["official_unit"],
                        " ".join(c["shown"]), " ".join(c["left"]), c["note"], o1.index(i) + 1, o2.index(i) + 1])
    with open(os.path.join(out_dir, "key", "how-made.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# The cases of oversight for the authors' own reading: how made\n\n"
                 "Built by `method/scripts/make_author_oversight.py`, seed %d, on 16 Dec 2026. The rule is at the head of the script.\n\n"
                 "- Cases: %d. Selected cases of the official row with no one named by the readers (S): %d (Umar %d, Uthman %d). "
                 "Found outside the selection (F): %d (Umar %d, Uthman %d). Doubtful matters of Umar's wider net (D): %d.\n"
                 "- Characters of Arabic: %d. Cases cut for length: %s.\n"
                 "- The authors know the results of the study; the coding is not blind.\n"
                 % (seed, len(cases), n[("S", "Umar")] + n[("S", "Uthman")], n[("S", "Umar")], n[("S", "Uthman")],
                    n[("F", "Umar")] + n[("F", "Uthman")], n[("F", "Umar")], n[("F", "Uthman")], n[("D", "Umar")], chars,
                    ", ".join("%s (%s left out)" % (c["id"], " ".join(c["left"])) for c in cases if c["left"]) or "none"))
    print("sheets and key written in evidence/author-oversight/")


if __name__ == "__main__":
    main()
