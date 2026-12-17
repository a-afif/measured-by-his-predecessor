"""Draw the sample of encounters that the two authors code themselves, and write their sheets. No AI involved.

Usage:  python -I method/scripts/make_author_sample.py <root> <seed> [--per-caliph 30] [--max-chars 6000]

Reads the tellings of the first reading (analysis/focal/join/tellings.jsonl) and the Arabic passages of the batches
(analysis/focal/in/Rnn.jsonl). Writes, in evidence/author-sample/:

  coding-sheet-author-1.xlsx    the cases in one order: the caliph, the person, the Arabic passages, empty columns
  coding-sheet-author-2.xlsx    the same cases in another order
  key/sample-key.csv            which telling each case is, and what the reading coded: NOT to be opened before coding
  key/how-drawn.md              how the sample was drawn, and what was left out of the frame

The frame: every telling that is counted, except those whose passages run to more than --max-chars characters, and
those for which a coder could not tell which exchange is meant (another encounter of the same person in the same
passage). The draw, for each caliph: one telling from each situation (kind of person by matter) that the frame holds,
taken at random, as far as there is room; the rest at random from all that remain. The reading's code for the
response plays no part in the draw. It refuses to draw twice.

A coder is given what the readers were given and no more: the Arabic passages and, to say which exchange is meant,
the caliph and the person. The first tab of each sheet carries the parts of the frozen instruction sheet that define
the three lists.
"""
import collections
import csv
import json
import os
import random
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score_response_second import same_person            # noqa: E402
from sound_common import MATTER, PERSON, RESPONSE         # noqa: E402

CALIPHS = ("Umar", "Uthman")
SECTIONS = ("### What an encounter is", "### Whom the encounter is with", "## List B", "## List C", "## List D")
INTRO = """How to fill this sheet

1. Work alone. Do not look at the other author's sheet, and do not open the folder "key" until both sheets are filled.
2. Each row of the tab "Cases" is one exchange between a caliph and a person. Read the Arabic passage. Find what the person named puts to the caliph (or how his conduct is taken up before the caliph) and what the caliph does or says in answer.
3. Choose one value in each of the three columns: the kind of person (list B), the matter (list C), the response (list D). The lists are defined below, exactly as the readers had them. Take the first value that fits.
4. In "Fixed penalty" choose yes only if the response is a penalty the law fixes (for example the lashes for drinking wine), carried out as such.
5. Work only from the passage. If you think the passage shows no exchange between this caliph and this person, write "none" in the note and leave the three columns empty.
6. A note is welcome wherever you were in doubt.
"""


def frame(tellings, texts, max_chars):
    """-> (the tellings that can be put to a coder, {telling id: why another cannot})"""
    by_event = collections.defaultdict(list)
    for t in tellings:
        by_event[t["event_id"]].append(t)
    why = {}
    for t in tellings:
        if sum(len(texts.get(r, "")) for r in t["rows"]) > max_chars:
            why[t["id"]] = "passages too long"
        elif any(x is not t and same_person(x["person"], t["person"]) and set(x["rows"]) & set(t["rows"]) for x in by_event[t["event_id"]]):
            why[t["id"]] = "another encounter of the same person in the same passage"
    return [t for t in tellings if t["id"] not in why], why


def draw(tellings, seed, per_caliph):
    """-> the ids drawn, sorted. For each caliph: one from each situation as far as there is room, then at random."""
    rnd, out = random.Random(seed), []
    for c in CALIPHS:
        mine = sorted((t for t in tellings if t["caliph"] == c), key=lambda t: t["id"])
        cells = collections.defaultdict(list)
        for t in mine:
            cells[(t["person_kind"], t["matter"])].append(t["id"])
        keys = sorted(cells)
        rnd.shuffle(keys)
        chosen = [rnd.choice(cells[k]) for k in keys[:per_caliph]]
        rest = [t["id"] for t in mine if t["id"] not in chosen]
        rnd.shuffle(rest)
        out += chosen + rest[:max(0, per_caliph - len(chosen))]
    return sorted(out)


def orders(ids, seed):
    """Two different orders of the same cases, one for each coder."""
    a, b = list(ids), list(ids)
    random.Random(seed + 1).shuffle(a)
    k = 2
    while True:
        random.Random(seed + k).shuffle(b)
        if b != a or len(ids) < 2:
            return a, b
        k += 1


def label(person):
    """The person as a coder is shown him: the name, without what the reader added after a comma or in brackets,
    since that often says what kind of person he is."""
    for stop in (",", ";", "("):
        person = person.split(stop)[0]
    return person.strip()


def sheet_parts(path):
    """The parts of the frozen instruction sheet that define an encounter and the three lists, word for word."""
    with open(path, encoding="utf-8") as fh:
        lines = fh.read().split("\n")
    out, on = [], False
    for ln in lines:
        if ln.startswith("#"):
            on = ln.startswith(SECTIONS)
        if on:
            out.append(ln)
    return "\n".join(out).strip()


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
    head = ["Case", "Caliph", "Person", "Arabic passage", "Kind of person (list B)", "Matter (list C)", "Response (list D)", "Fixed penalty", "Note"]
    ws.append(head)
    for c in ws[1]:
        c.font = Font(bold=True)
        c.alignment = Alignment(wrap_text=True, vertical="top")
    for i in order:
        k = cases[i]
        ws.append([k["case"], k["caliph"], k["person"], k["text"], "", "", "", "", ""])
    for r in ws.iter_rows(min_row=2):
        for c in r:
            c.alignment = Alignment(wrap_text=True, vertical="top", horizontal="right" if c.column == 4 else "left", readingOrder=2 if c.column == 4 else 0)
    for col, w in zip("ABCDEFGHI", (8, 10, 28, 110, 30, 30, 26, 10, 40)):
        ws.column_dimensions[col].width = w
    ws.freeze_panes = "E2"
    last = len(order) + 1
    for col, values in (("E", PERSON), ("F", MATTER), ("G", RESPONSE), ("H", ["yes", "no"])):
        dv = DataValidation(type="list", formula1='"%s"' % ",".join(values), allow_blank=True)
        ws.add_data_validation(dv)
        dv.add("%s2:%s%d" % (col, col, last))
    wb.save(path)


def main():
    args = sys.argv[1:]
    opt = lambda name, default: int(args[args.index(name) + 1]) if name in args else default
    per, max_chars = opt("--per-caliph", 30), opt("--max-chars", 6000)
    root, seed = os.path.abspath(args[0]), int(args[1])
    out = os.path.join(root, "evidence", "author-sample")
    key_path = os.path.join(out, "key", "sample-key.csv")
    if os.path.exists(key_path):
        sys.exit("drawn already: " + key_path)
    focal = os.path.join(root, "analysis", "focal")
    with open(os.path.join(focal, "join", "manifest-J.json"), encoding="utf-8") as fh:
        if json.load(fh).get("partial"):
            sys.exit("the tellings were made from a partial reading")
    with open(os.path.join(focal, "join", "tellings.jsonl"), encoding="utf-8") as fh:
        tellings = [json.loads(x) for x in fh if x.strip()]
    texts = {}
    for name in sorted(os.listdir(os.path.join(focal, "in"))):
        if name.startswith("R") and name.endswith(".jsonl"):
            with open(os.path.join(focal, "in", name), encoding="utf-8") as fh:
                for x in fh:
                    if x.strip():
                        for r in json.loads(x)["reports"]:
                            texts[r["row_id"]] = r["arabic_text"]
    ok, why = frame(tellings, texts, max_chars)
    ids = draw(ok, seed, per)
    T = {t["id"]: t for t in tellings}
    o1, o2 = orders(ids, seed)
    cases = {}
    for n, i in enumerate(o1, 1):
        t = T[i]
        cases[i] = {"case": "C%02d" % n, "caliph": t["caliph"], "person": label(t["person"]),
                    "text": "\n\n".join("[%s]\n%s" % (r, texts[r]) for r in t["rows"])}
    os.makedirs(os.path.join(out, "key"), exist_ok=True)
    instructions = sheet_parts(os.path.join(root, "method", "response-reading-instructions.md"))
    write_sheet(os.path.join(out, "coding-sheet-author-1.xlsx"), cases, o1, instructions)
    write_sheet(os.path.join(out, "coding-sheet-author-2.xlsx"), cases, o2, instructions)
    with open(key_path, "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.writer(fh)
        w.writerow(["case", "telling", "item", "event_id", "caliph", "person", "rows", "person_kind", "matter", "response", "fixed_penalty",
                    "place_in_sheet_1", "place_in_sheet_2"])
        for i in o1:
            t = T[i]
            w.writerow([cases[i]["case"], i, t["item"], t["event_id"], t["caliph"], t["person"], " ".join(t["rows"]), t["person_kind"], t["matter"],
                        t["response"], t["fixed_penalty"], o1.index(i) + 1, o2.index(i) + 1])
    reasons = collections.Counter(why.values())
    with open(os.path.join(out, "key", "how-drawn.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("# How the authors' sample was drawn\n\nBuilt by `method/scripts/make_author_sample.py`, seed %d.\n\n"
                 "- Tellings counted in the first reading: %d.\n- In the frame: %d. Left out of the frame: %s.\n"
                 "- Drawn: %d (%s), by the rule at the head of the script.\n- Characters of Arabic in the sample: %d.\n"
                 % (seed, len(tellings), len(ok), "; ".join("%s, %d" % kv for kv in sorted(reasons.items())) or "none", len(ids),
                    ", ".join("%s %d" % (c, sum(1 for i in ids if T[i]["caliph"] == c)) for c in CALIPHS), sum(len(c["text"]) for c in cases.values())))
    print("tellings %d | in the frame %d | drawn %d | sheets and key written in evidence/author-sample/" % (len(tellings), len(ok), len(ids)))


if __name__ == "__main__":
    main()
