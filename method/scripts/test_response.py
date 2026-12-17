"""Checks of the scripts of module R (how each caliph responded to a person) on small made-up data. No AI involved.

Usage:  python -I method/scripts/test_response.py      (exits 1 if a case fails)

Covers response_common.py (which events are read, their order, parts and batches, the reader's text),
validate_response.py (the check of a reader's output and the search for a quotation) and
score_response_second.py (pairing the encounters of two readings).
"""
import hashlib
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

import response_common as RC          # noqa: E402
import validate_response as VR        # noqa: E402
import score_response_second as SR    # noqa: E402

CASES = []


def case(name, got, want):
    ok = got == want
    CASES.append(ok)
    print("%s %s%s" % ("ok  " if ok else "FAIL", name, "" if ok else " | want %r | got %r" % (want, got)))


def truth(name, cond):
    case(name, bool(cond), True)


# ------------------------------------------------------------------ which events are read
def ev(i, caliph="Umar", acted="true", n_in=1, ins="none"):
    return {"event_id": i, "caliph": caliph, "caliph_acted": acted, "n_in_rows": str(n_in), "instruments": ins}


EVENTS = [ev("E1", ins="handling of a critic; appointment"), ev("E2", "Uthman", ins="complaint heard"), ev("E3", ins="appointment"),
          ev("E4", "Uthman"), ev("E5"), ev("E6", ins="consultation"), ev("E7", "Uthman", ins="consultation"), ev("E8"),
          ev("E9", ins="appointment"), ev("E10", acted="false", ins="handling of a critic"), ev("E11", n_in=0, ins="handling of a critic"),
          ev("E12", caliph="Abu Bakr", ins="handling of a critic"), ev("E13", ins="consultation"), ev("E14"), ev("E15"),
          ev("E16", "both", ins="handling of a critic; complaint heard")]
PAIRED = [{"event_id": "E3", "reaction": "objection at the time"}, {"event_id": "E15", "reaction": "none reported"},
          {"event_id": "E16", "reaction": "objection later, among the charges"}]
OCCASIONS = [{"occasion": "T-x", "events": "E4; E16"}]
CHECKS = [{"event_id": "E5", "if_not_official": "dealing with a critic or opponent of the caliph"},
          {"event_id": "E9", "if_not_official": "legal penalty on a subject"},
          {"event_id": "E2", "if_not_official": "complaint against the caliph himself"}]
CONSULT = [{"event_id": "E6", "is_consultation": "True", "outcome": "decides against advice"},
           {"event_id": "E7", "is_consultation": "True", "outcome": "follows advice"},
           {"event_id": "E13", "is_consultation": "False", "outcome": "decides against advice"}]
ADVISERS = [{"event_id": "E7", "taken": "no"}, {"event_id": "E13", "taken": "no"}, {"event_id": "E9", "taken": "yes"}]
GROWTH = [{"event_id": "E8", "is_expansion_decision": "True", "proposer": "Mu'awiyah"},
          {"event_id": "E14", "is_expansion_decision": "True", "proposer": "the caliph"}]
sel = RC.selection(EVENTS, PAIRED, OCCASIONS, CHECKS, CONSULT, ADVISERS, GROWTH)
case("an event coded as the handling of a critic is read", sel.get("E1"), ["critic"])
case("an event coded as a complaint heard is read, and a second flag is listed after it", sel.get("E2"), ["complaint", "critic or complaint (oversight reading)"])
case("an act that drew an objection is read", sel.get("E3"), ["objection to an act"])
case("an event of an oversight occasion is read", sel.get("E4"), ["oversight occasion"])
case("an event the oversight reading called the handling of a critic is read", sel.get("E5"), ["critic or complaint (oversight reading)"])
case("a consultation decided against the advice is read", sel.get("E6"), ["contrary advice"])
case("a consultation with advice not taken is read", sel.get("E7"), ["contrary advice"])
case("a request to advance made by another is read", sel.get("E8"), ["request to advance"])
case("an event with several flags lists them in the fixed order", sel.get("E16"), ["critic", "complaint", "objection to an act", "oversight occasion"])
case("events with no flag, without an act of the caliph, without an in-scope row, or of another caliph are left out",
     sorted(sel), sorted(["E1", "E2", "E3", "E4", "E5", "E6", "E7", "E8", "E16"]))

# ------------------------------------------------------------------ order, parts, batches
ids = ["EV-%d" % k for k in range(30)]
want_order = sorted(ids, key=lambda i: hashlib.sha1(("R:" + i).encode("utf-8")).hexdigest())
case("the order of reading is the order of a hash of the event id", RC.ordered(ids), want_order)
truth("that order is not the order of the ids", RC.ordered(ids) != ids)
case("parts are filled in order up to the limits; an oversized item stands alone",
     RC.group([10, 10, 10, 50, 10], max_n=2, max_size=25), [[0, 1], [2], [3], [4]])
case("a part closes when the size limit would be passed", RC.group([10, 10, 10, 10], max_n=9, max_size=25), [[0, 1], [2, 3]])
case("nothing to group gives no part", RC.group([], max_n=9, max_size=25), [])

# ------------------------------------------------------------------ the reader's text
case("lines are broken at spaces within the width", RC.wrap("aaa bbb ccc ddd", 7), ["aaa bbb", "ccc ddd"])
case("a word longer than the width stays whole", RC.wrap("aa bbbbbbbbbb cc", 5), ["aa", "bbbbbbbbbb", "cc"])
long_text = "قال حدثنا فلان عن فلان قال قدم وفد اهل الكوفة على عمر فشكوا سعدا " * 12
truth("wrapping changes no word", " ".join(RC.wrap(long_text, 60)) == " ".join(long_text.split()))
truth("no wrapped line passes the width", all(len(x) <= 60 for x in RC.wrap(long_text, 60)))

ITEM = {"item": "R01-01", "event_id": "EV-UTH-DIS-Kufa-01-E07", "caliph": "Uthman",
        "reports": [{"row_id": "R00011", "arabic_text": "قدم وفد اهل مصر على عثمان فقالوا له انك حميت الحمى"},
                    {"row_id": "R00012", "arabic_text": "قدم وفد اهل مصر على عثمان فقالوا له انك حميت الحمى"},
                    {"row_id": "R00013", "arabic_text": "فقال عثمان ان عمر حمى الحمى قبلي لابل الصدقة"}]}
text = RC.render("R01", 1, [ITEM])
truth("the reader's text names the item", "R01-01" in text)
truth("the reader's text never shows the event id", "EV-UTH" not in text and "DIS" not in text)
truth("the reader's text names every row", all(r in text for r in ("R00011", "R00012", "R00013")))
case("a passage listed under two rows is printed once", text.count("انك حميت الحمى"), 1)
truth("the reader's text does not name the caliph of the event", "Uthman" not in text and "Umar" not in text)

# ------------------------------------------------------------------ finding a quotation
T = "حدثني محمد بن سعد قال: قَدِمَ وفدُ أهلِ الكوفة على عمر بن الخطاب فشكوا إليه سعد بن أبي وقاص، فبعث محمد بن مسلمة يسأل عنه أهل الكوفة"
st, found, sim = VR.find_quote("قدم وفد اهل الكوفة على عمر بن الخطاب فشكوا اليه سعد", T)
case("a quotation copied without vowel marks or hamzas is found exactly", st, "exact")
st, found, sim = VR.find_quote("قدم وفد أهل البصرة على عمر بن الخطاب فشكوا إليه سعد بن أبي وقاص", T)
case("a quotation with one word wrong is near", st, "near")
truth("the words of the text are returned for a near quotation", "الكوفة" in found and "البصرة" not in found)
truth("its similarity is between 0.85 and 1", 0.85 <= sim < 1)
st, found, sim = VR.find_quote("خرج عثمان إلى المسجد فخطب الناس وقال لهم قولا لينا", T)
case("a quotation that is not in the text is not found", st, "not found")
st, found, sim = VR.find_quote("", T)
case("an empty quotation is not found", st, "not found")

# ------------------------------------------------------------------ the check of a reader's output
BATCH = [ITEM, {"item": "R01-02", "event_id": "EV-UMA-OFF-Kufa-01-E02", "caliph": "Umar",
                "reports": [{"row_id": "R00020", "arabic_text": T}]}]


def enc(**kw):
    e = {"caliph": "Uthman", "while_caliph": "yes", "person": "the delegation of Egypt", "person_kind": "a critic from the provinces",
         "matter": "a measure of the caliph", "response": "explains or persuades", "fixed_penalty": "no", "brought_by": "", "brought_by_kind": "",
         "rows": ["R00011", "R00013"],
         "summary": "The Egyptians ask about the reserved pasture; he answers that Umar reserved it before him.",
         "key_quote_arabic": "فقال عثمان ان عمر حمى الحمى قبلي لابل الصدقة", "key_quote_row": "R00013",
         "key_quote_translation": "Uthman said: Umar reserved the pasture before me for the alms camels.",
         "occasion_key": "uthman-egyptians-reserved-pasture"}
    e.update(kw)
    return e


def line2(**kw):
    o = {"item": "R01-02", "encounters": [], "why_none": "The governor is only named; nothing is put to the caliph.", "cautions": ""}
    o.update(kw)
    return o


def run(lines):
    return VR.check(BATCH, lines)


GOOD = [{"item": "R01-01", "encounters": [enc()], "why_none": "", "cautions": ""}, line2()]
errs, warns, merged = run(GOOD)
case("a sound output has no error", errs, [])
case("the merged line carries the event id", [m["event_id"] for m in merged], ["EV-UTH-DIS-Kufa-01-E07", "EV-UMA-OFF-Kufa-01-E02"])
case("an exact quotation is marked exact", merged[0]["encounters"][0]["quote_status"], "exact")


def has_error(lines, needle):
    errs, warns, merged = run(lines)
    return any(needle in e for e in errs)


truth("a missing item is an error", has_error(GOOD[:1], "R01-02"))
truth("items out of order are an error", has_error([GOOD[1], GOOD[0]], "order"))
truth("an item written twice is an error", has_error([GOOD[0], GOOD[0], GOOD[1]], "twice"))
truth("a kind of person outside the list is an error", has_error([dict(GOOD[0], encounters=[enc(person_kind="a critic")]), GOOD[1]], "person_kind"))
truth("a matter outside the list is an error", has_error([dict(GOOD[0], encounters=[enc(matter="his measure")]), GOOD[1]], "matter"))
truth("a response outside the list is an error", has_error([dict(GOOD[0], encounters=[enc(response="explains")]), GOOD[1]], "response"))
truth("a caliph other than the two is an error", has_error([dict(GOOD[0], encounters=[enc(caliph="Abu Bakr")]), GOOD[1]], "caliph"))
truth("a wrong value of while_caliph is an error", has_error([dict(GOOD[0], encounters=[enc(while_caliph="maybe")]), GOOD[1]], "while_caliph"))
truth("a wrong value of fixed_penalty is an error", has_error([dict(GOOD[0], encounters=[enc(fixed_penalty="true")]), GOOD[1]], "fixed_penalty"))
truth("a row that is not of the event is an error", has_error([dict(GOOD[0], encounters=[enc(rows=["R00011", "R00020"])]), GOOD[1]], "R00020"))
truth("a quotation row outside the rows of the encounter is an error", has_error([dict(GOOD[0], encounters=[enc(rows=["R00011"])]), GOOD[1]], "key_quote_row"))
truth("an encounter that lacks a field is an error",
      has_error([dict(GOOD[0], encounters=[{k: v for k, v in enc().items() if k != "matter"}]), GOOD[1]], "matter"))
truth("an occasion key with other signs is an error", has_error([dict(GOOD[0], encounters=[enc(occasion_key="Uthman pasture")]), GOOD[1]], "occasion_key"))
truth("a kind of bringer outside the list is an error",
      has_error([dict(GOOD[0], encounters=[enc(brought_by="the governor of Kufa", brought_by_kind="a governor")]), GOOD[1]], "brought_by_kind"))
truth("a kind of bringer without a bringer is an error",
      has_error([dict(GOOD[0], encounters=[enc(brought_by="", brought_by_kind="an official")]), GOOD[1]], "brought_by"))
truth("a bringer without his kind is an error",
      has_error([dict(GOOD[0], encounters=[enc(brought_by="the governor of Kufa", brought_by_kind="")]), GOOD[1]], "brought_by_kind"))
errs_b, warns_b, merged_b = run([dict(GOOD[0], encounters=[enc(brought_by="the governor of Kufa", brought_by_kind="an official")]), GOOD[1]])
case("a bringer with a kind from the list is accepted", errs_b, [])
truth("no encounter and no reason given is an error", has_error([GOOD[0], line2(why_none="")], "why_none"))
truth("encounters that are not a list are an error", has_error([dict(GOOD[0], encounters="none"), GOOD[1]], "encounters"))
truth("an unknown item is an error", has_error(GOOD + [line2(item="R09-01")], "R09-01"))

errs, warns, merged = run([dict(GOOD[0], encounters=[enc(key_quote_arabic="خرج عثمان الى المسجد فخطب الناس خطبة طويلة")]), GOOD[1]])
case("a quotation that is not found is not an error of the batch", errs, [])
case("it is marked not found", merged[0]["encounters"][0]["quote_status"], "not found")
errs, warns, merged = run([dict(GOOD[0], encounters=[enc(key_quote_arabic="فقال عثمان ان عمر حمى الحمى قبلي لنعم الصدقة")]), GOOD[1]])
case("a near quotation is marked near", merged[0]["encounters"][0]["quote_status"], "near")
case("and the words of the text are kept beside it", merged[0]["encounters"][0]["quote_found"], "فقال عثمان ان عمر حمى الحمى قبلي لابل الصدقة")
errs, warns, merged = run([dict(GOOD[0], encounters=[enc(key_quote_row="R00011", key_quote_arabic="فقال عثمان ان عمر حمى الحمى قبلي لابل الصدقة")]), GOOD[1]])
case("a quotation that stands in another row of the encounter is exact there", merged[0]["encounters"][0]["quote_status"], "exact")
case("and the row is put right", merged[0]["encounters"][0]["key_quote_row"], "R00013")
errs, warns, merged = run([dict(GOOD[0], encounters=[enc(summary=" ".join(["word"] * 50))]), GOOD[1]])
truth("a summary that is too long is a warning, not an error", not errs and any("summary" in w for w in warns))
errs, warns, merged = run([dict(GOOD[0], encounters=[enc(summary=" ".join(["word"] * 40))]), GOOD[1]])
truth("a summary of forty words is within the sheet's limit of forty-five", not errs and not any("summary" in w for w in warns))
errs, warns, merged = run([dict(GOOD[0], encounters=[enc(fixed_penalty="yes")]), GOOD[1]])
truth("a fixed penalty with a response that is no penalty is a warning", not errs and any("fixed" in w for w in warns))

# ------------------------------------------------------------------ pairing the encounters of two readings
A = [enc(person="Abu Dharr", rows=["R1", "R2"]), enc(person="the people of Kufa", rows=["R3"]), enc(person="a man", rows=["R4"])]
B = [enc(person="the Kufans", rows=["R3"]), enc(person="Abu Dharr al-Ghifari", rows=["R2"]), enc(person="a Bedouin", rows=["R4"]),
     enc(person="Ali ibn Abi Talib", rows=["R9"])]
pairs, only_a, only_b = SR.align(A, B)
case("encounters are paired by a shared row and the same name, then by a shared row alone", pairs, [(0, 1), (1, 0), (2, 2)])
case("what one reading alone has is listed", (only_a, only_b), ([], [3]))
pairs, only_a, only_b = SR.align([enc(person="Ali", rows=["R1"])], [enc(person="Ali", rows=["R2"])])
case("encounters that share no row are not paired", (pairs, only_a, only_b), ([], [0], [0]))
pairs, only_a, only_b = SR.align([enc(person="Ali", rows=["R1"], caliph="Umar")], [enc(person="Ali", rows=["R1"], caliph="Uthman")])
case("encounters of different caliphs are not paired", (pairs, only_a, only_b), ([], [0], [0]))
case("the latest response of the list is taken for an event",
     SR.latest([enc(response="explains or persuades"), enc(response="rebukes"), enc(response="no response reported")]), "rebukes")
case("an event without an encounter has none", SR.latest([]), "no encounter")
case("an answer that is not reported ranks below every answer",
     SR.latest([enc(response="no response reported"), enc(response="accepts and changes")]), "accepts and changes")
TELL = [enc(person="Khalid ibn al-Walid", rows=["R1"], response="penalises or exiles", occasion_key="k"),
        enc(person="Khalid ibn al-Walid", rows=["R2"], response="removes from office", occasion_key="k"),
        enc(person="Abu Ubaydah", rows=["R2"], response="explains or persuades", occasion_key="k"),
        enc(person="Khalid ibn al-Walid", rows=["R3"], response="rebukes", occasion_key="another-day")]
joined_t = SR.collapse(TELL)
case("tellings of one exchange with one person are joined; another person or another occasion stays apart", len(joined_t), 3)
case("the joined encounter lists the rows of every telling", joined_t[0]["rows"], ["R1", "R2"])
case("the joined encounter takes the response latest in the list", joined_t[0]["response"], "removes from office")
case("the joined encounter says how many tellings it holds", [j["tellings"] for j in joined_t], [2, 1, 1])
case("joining changes nothing where each exchange is told once", len(SR.collapse(A)), len(A))
case("a name word in common is not the same person: the people round a man are not the man",
     len(SR.collapse([enc(person="Kumayl ibn Ziyad", occasion_key="k"), enc(person="the people gathered round Kumayl", occasion_key="k")])), 2)
case("one person who raises two kinds of matter in one exchange is two encounters",
     len(SR.collapse([enc(person="Abu Dharr", occasion_key="k", matter="a criticism of the caliph himself"), enc(person="Abu Dharr", occasion_key="k", matter="a request")])), 2)
case("a shorter form of a name is not joined by script; it is left to the joining reading",
     len(SR.collapse([enc(person="Khalid ibn al-Walid", occasion_key="k"), enc(person="Khalid", occasion_key="k")])), 2)
case("a name written with other capitals or stops is the same name",
     len(SR.collapse([enc(person="Mu'awiya, governor of Syria", occasion_key="k"), enc(person="muawiya governor of Syria", occasion_key="k")])), 1)
case("persons without a name are one when they are described in the same words",
     len(SR.collapse([enc(person="a man", occasion_key="k"), enc(person="A man", occasion_key="k"), enc(person="a woman", occasion_key="k")])), 2)
case("the same value in every pair gives full agreement", SR.agreement([("a", "a"), ("b", "b")])[0], 1.0)
case("half the pairs alike gives one half", SR.agreement([("a", "a"), ("a", "b")])[0], 0.5)

# ------------------------------------------------------------------ what a reader is handed
import tempfile                        # noqa: E402
import run_response_reader as RR       # noqa: E402

src = tempfile.mkdtemp(prefix="rr-src-")
work = tempfile.mkdtemp(prefix="rr-work-")
for name, body in (("sheet.txt", "the sheet"), ("R01.part1.txt", "part one"), ("R01.part2.txt", "part two"), ("R01.jsonl", "the key")):
    with open(os.path.join(src, name), "w", encoding="utf-8") as fh:
        fh.write(body)
sheet, parts, outs = RR.stage(work, os.path.join(src, "sheet.txt"), [os.path.join(src, "R01.part1.txt"), os.path.join(src, "R01.part2.txt")])
case("the reader's folder holds the sheet and the parts and nothing else", sorted(os.listdir(work)), ["part1.txt", "part2.txt", "sheet.md"])
case("the output names do not say which reading it is", [os.path.basename(o) for o in outs], ["out-part1.jsonl", "out-part2.jsonl"])
pr = RR.prompt(sheet, parts, outs, [6, 7])
truth("the prompt names the sheet, every part and every output", all(x in pr for x in [sheet] + parts + outs))
truth("the prompt says how many events each part has", "part 1: 6" in pr and "part 2: 7" in pr)
truth("the prompt and the standing brief say nothing of the project's question, the caliphs, a pilot or a second reading",
      not any(w in (pr + RR.SYSTEM).lower() for w in ("umar", "uthman", "pilot", "second reading", "read2", "hypothes", "manner", "gentle", "firm")))

# ------------------------------------------------------------------ finishing a batch: check, join, log
sheet_file, mark = os.path.join(src, "sheet.txt"), os.path.join(src, "sheet.frozen")
digest = hashlib.sha256(b"the sheet").hexdigest()
case("a sheet with no mark beside it is not frozen", RR.sheet_state(sheet_file, mark), (digest, "not frozen"))
with open(mark, "w", encoding="utf-8") as fh:
    fh.write(digest + "  frozen 29 Nov 2026\n")
case("a sheet whose text is that of its mark is frozen", RR.sheet_state(sheet_file, mark), (digest, "frozen"))
with open(mark, "w", encoding="utf-8") as fh:
    fh.write(hashlib.sha256(b"another sheet").hexdigest() + "\n")
case("a sheet changed after its mark was written is told apart", RR.sheet_state(sheet_file, mark), (digest, "changed since it was frozen"))

import csv                             # noqa: E402
import json                            # noqa: E402
import finish_response_batch as FB     # noqa: E402

root = tempfile.mkdtemp(prefix="rr-root-")
focal = os.path.join(root, "analysis", "focal")
for d in ("in", os.path.join("pilotR", "raw", "read1"), os.path.join("pilotR", "logs")):
    os.makedirs(os.path.join(focal, d))
with open(os.path.join(focal, "in", "R01.jsonl"), "w", encoding="utf-8") as fh:
    for k, it in enumerate(BATCH, 1):
        fh.write(json.dumps(dict(it, part=k), ensure_ascii=False) + "\n")
for k, line in enumerate(GOOD, 1):
    with open(os.path.join(focal, "pilotR", "raw", "read1", "R01.part%d.jsonl" % k), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(line, ensure_ascii=False) + "\n")
with open(os.path.join(focal, "pilotR", "logs", "R01.read1.json"), "w", encoding="utf-8") as fh:
    json.dump({"context": 30000, "output_tokens": 5000, "cache_read_input_tokens": 70000, "turns": 5, "seconds": 90,
               "cost_usd_at_list_price": 0.4, "models": {"claude-sonnet-5-5": {}}}, fh)
case("a sound batch finishes without error", FB.finish(root, "pilot", "read1", "R01", quiet=True), 0)
joined = os.path.join(focal, "pilotR", "read1", "R01.jsonl")
truth("the joined output of the pilot is written in the pilot's folder", os.path.exists(joined))
case("the joined output holds every event of the batch", [json.loads(x)["event_id"] for x in open(joined, encoding="utf-8")],
     [it["event_id"] for it in BATCH])
FB.finish(root, "pilot", "read1", "R01", quiet=True)
log = list(csv.DictReader(open(os.path.join(focal, "run-log-R.csv"), encoding="utf-8-sig", newline="")))
case("finishing a batch twice leaves one line in the run log", len(log), 1)
case("the tokens of a run are its context and its output", log[0]["tokens"], "35000")
case("the run log names the batch, the stage and the reading", (log[0]["batch"], log[0]["stage"], log[0]["reading"]), ("R01", "pilot", "read1"))
with open(os.path.join(focal, "pilotR", "raw", "read1", "R01.part2.jsonl"), "w", encoding="utf-8") as fh:
    fh.write(json.dumps(line2(why_none=""), ensure_ascii=False) + "\n")
os.remove(joined)
case("a batch with an error does not finish", FB.finish(root, "pilot", "read1", "R01", quiet=True), 1)
truth("and nothing is joined for it", not os.path.exists(joined))
os.makedirs(os.path.join(focal, "runR", "raw", "read2"))
for k, line in enumerate(GOOD, 1):
    with open(os.path.join(focal, "runR", "raw", "read2", "R01.part%d.jsonl" % k), "w", encoding="utf-8") as fh:
        fh.write(json.dumps(line, ensure_ascii=False) + "\n")
FB.finish(root, "full", "read2", "R01", quiet=True)
truth("the second reading of the full run is joined in the folder out2", os.path.exists(os.path.join(focal, "out2", "R01.jsonl")))
import subprocess                      # noqa: E402

r = subprocess.run([sys.executable, "-I", os.path.join(os.path.dirname(os.path.abspath(__file__)), "validate_focal.py"),
                    os.path.join(focal, "in", "R01.jsonl"), os.path.join(focal, "out2", "R01.jsonl")],
                   capture_output=True, text=True, encoding="utf-8", errors="replace")
truth("the checker of the earlier modules also checks a batch of module R", r.returncode == 0 and "OK" in r.stdout)

# ------------------------------------------------------------------ which batches are compared, and which jobs are run
d1, d2 = tempfile.mkdtemp(prefix="rr-d1-"), tempfile.mkdtemp(prefix="rr-d2-")
for d, names in ((d1, ["R01.jsonl", "R02.jsonl", "C05.jsonl", "R03.jsonl"]), (d2, ["R02.jsonl", "C05.jsonl", "R03.jsonl", "R09.jsonl"])):
    for nme in names:
        open(os.path.join(d, nme), "w").close()
case("only batches of module R present in both folders are compared", SR.batches_in(d1, d2), ["R02", "R03"])
case("a list of batches narrows the comparison", SR.batches_in(d1, d2, ["R03", "R07"]), ["R03"])

import run_response_queue as RQ        # noqa: E402

case("a job is written as batch and reading", RQ.parse(["R04:read1", "R05:read2"]), [("R04", "read1"), ("R05", "read2")])
case("a job whose joined output exists is not run again", RQ.pending(root, "full", [("R01", "read2"), ("R01", "read1")]), [("R01", "read1")])

# ------------------------------------------------------------------ the three ways of counting, taken at the encounter
import ways as W                       # noqa: E402


def row(transmitter, chain="", source="al-Tabari, Tarikh"):
    return {"transmitter": transmitter, "chain": chain, "source_key": source}


case("an encounter told by Sayf alone is kept only in the full count", W.ways([row("Sayf ibn Umar")]), ["all"])
case("an encounter told by Sayf and by al-Waqidi is kept without Sayf, not in the strict count",
     W.ways([row("Sayf ibn Umar"), row("al-Waqidi")]), ["all", "no_sayf"])
case("an encounter with a named transmitter outside the three is kept in all three", W.ways([row("Ibn Shihab al-Zuhri", "حدثنا يونس عن ابن شهاب")]),
     ["all", "no_sayf", "strict"])
case("a report with no chain is not Sayf's but is set aside in the strict count", W.ways([row("none")]), ["all", "no_sayf"])
case("a named transmitter whose chain runs through Sayf is set aside in the strict count",
     W.ways([row("al-Sari ibn Yahya", "كتب إلي السري عن شعيب عن سيف عن محمد وطلحة")]), ["all", "no_sayf"])
case("a man called Abu Sayf in a chain is not Sayf ibn Umar", W.ways([row("Yunus", "حدثنا يونس عن أبي سيف عن الزهري")]), ["all", "no_sayf", "strict"])
case("a work of Sayf's own, whoever is named, is Sayf's", W.ways([row("Shu'ayb", source="Sayf ibn Umar, al-Futuh")]), ["all"])
case("one sound route among weak ones is enough for the strict count", W.ways([row("Abu Mikhnaf"), row("none"), row("Qatadah", "عن قتادة")]),
     ["all", "no_sayf", "strict"])
case("an encounter with no row is kept only in the full count", W.ways([]), ["all"])

import draw_response_second as DR      # noqa: E402

pool = ["R%02d" % k for k in range(4, 36)]
drawn = DR.draw(pool, 20261129, 5)
case("the draw gives the number asked for, from the pool, in order", (len(drawn), set(drawn) <= set(pool), drawn == sorted(drawn)), (5, True, True))
case("the same seed gives the same draw", DR.draw(list(reversed(pool)), 20261129, 5), drawn)
truth("another seed gives another draw", DR.draw(pool, 20261130, 5) != drawn)

# ------------------------------------------------------------------ from encounters to occasions
import response_occasions as RO        # noqa: E402

ROWS = {"A1": row("Sayf ibn Umar"), "A2": row("al-Zuhri", "عن الزهري"), "A3": row("al-Waqidi"), "B1": row("Qatadah", "عن قتادة"), "C1": row("none")}
LINES = [
    {"item": "R01-01", "event_id": "EV-1", "encounters": [
        dict(enc(person="Abu Dharr", rows=["A1"], response="penalises or exiles", occasion_key="abu-dharr-rabadha"), quote_status="exact"),
        dict(enc(person="Abu Dharr", rows=["A2"], response="lets pass or pardons", occasion_key="abu-dharr-rabadha"), quote_status="exact"),
        dict(enc(person="Muawiya", rows=["A3"], response="accepts and changes", occasion_key="muawiya-sea"), quote_status="near"),
        dict(enc(person="a man", rows=["A3"], response="rebukes", occasion_key="a-man"), quote_status="not found"),
        dict(enc(person="Ali", rows=["A2"], response="rebukes", occasion_key="before", while_caliph="no"), quote_status="exact")]},
    {"item": "R01-02", "event_id": "EV-2", "encounters": [
        dict(enc(person="Abu Dharr", rows=["B1"], response="explains or persuades", occasion_key="abu-dharr-rabadha"), quote_status="exact"),
        dict(enc(person="the people of Kufa", rows=["C1"], response="no response reported", occasion_key="kufa", caliph="Umar"), quote_status="exact")]},
]
tl = RO.tellings(LINES, ROWS)
case("an encounter not while caliph, or whose quotation was not found, is left out", [t["id"] for t in tl], ["T0001", "T0002", "T0003", "T0006", "T0007"])
case("a telling carries the ways of counting of its own rows", [t["ways"] for t in tl],
     [["all"], ["all", "no_sayf", "strict"], ["all", "no_sayf"], ["all", "no_sayf", "strict"], ["all", "no_sayf"]])
case("what is left out is listed with its reason", [(x["event_id"], x["k"], x["reason"]) for x in RO.left_out(LINES)],
     [("EV-1", 4, "the quotation was not found in the passage"), ("EV-1", 5, "not while caliph")])
case("an encounter the lead has settled is not listed as left out",
     [(x["event_id"], x["k"]) for x in RO.left_out(LINES, settled={("EV-1", 4): "read"})], [("EV-1", 5)])
tl2 = RO.tellings(LINES, ROWS, settled={("EV-1", 4): "the passage was read: the man is rebuked"})
truth("an encounter the lead has settled is kept although its quotation was not found", "T0004" in [t["id"] for t in tl2])
ent = RO.within_event(tl)
case("tellings of one exchange inside one event are one entry; the same person in another event is another",
     [e["tellings"] for e in ent], [["T0001", "T0002"], ["T0003"], ["T0006"], ["T0007"]])
case("entries are numbered by caliph", [e["entry"] for e in ent], ["JT001", "JT002", "JT003", "JU001"])
KUM = [{"item": "R02-14", "event_id": "EV-9", "encounters": [
    dict(enc(person="Kumayl ibn Ziyad", rows=["A2"], response="lets pass or pardons", occasion_key="kumayl", matter="a criticism of the caliph himself"), quote_status="exact"),
    dict(enc(person="the people gathered round Kumayl", rows=["A2"], response="declines", occasion_key="kumayl"), quote_status="exact"),
    dict(enc(person="Kumayl ibn Ziyad", rows=["B1"], response="penalises or exiles", occasion_key="kumayl", matter="a criticism of the caliph himself"), quote_status="exact")]}]
case("inside an event two persons under one key stay two entries, and the tellings of each are joined",
     [e["tellings"] for e in RO.within_event(RO.tellings(KUM, ROWS))], [["T0001", "T0003"], ["T0002"]])
occ = RO.close(ent, [("JT001", "JT003")])
case("entries joined across events make one occasion", [o["entries"] for o in occ], [["JT001", "JT003"], ["JT002"], ["JU001"]])
case("joining is closed over its pairs", [o["entries"] for o in RO.close(ent, [("JT001", "JT002"), ("JT002", "JT003")])], [["JT001", "JT002", "JT003"], ["JU001"]])
truth("entries of the two caliphs are never joined", RO.close(ent, [("JT001", "JU001")]) == RO.close(ent, []))
GT = {"x1": {"id": "x1", "matter": "a measure of the caliph"}, "x2": {"id": "x2", "matter": "a request"}, "x3": {"id": "x3", "matter": "a request"}}
GE = [{"entry": "JT001", "caliph": "Uthman", "event_id": "EV-1", "tellings": ["x1"]}, {"entry": "JT002", "caliph": "Uthman", "event_id": "EV-1", "tellings": ["x2"]},
      {"entry": "JT003", "caliph": "Uthman", "event_id": "EV-2", "tellings": ["x3"]}]
case("a pair inside one event whose entries differ in the kind of matter is not applied: the first reader wrote them apart by the sheet's rule",
     RO.allowed({("JT001", "JT002"), ("JT001", "JT003"), ("JT002", "JT003")}, GE, GT), ({("JT001", "JT003"), ("JT002", "JT003")}, {("JT001", "JT002")}))
CO = [{"occasion": "OT001", "caliph": "Uthman", "entries": ["JT001"], "tellings": ["x1"]}, {"occasion": "OT002", "caliph": "Uthman", "entries": ["JT002"], "tellings": ["x2"]},
      {"occasion": "OT003", "caliph": "Uthman", "entries": ["JT003"], "tellings": ["x3"]}, {"occasion": "OU001", "caliph": "Umar", "entries": ["JU001"], "tellings": ["x4"]}]
GE4 = GE + [{"entry": "JU001", "caliph": "Umar", "event_id": "EV-3", "tellings": ["x4"]}]
GT4 = dict(GT, x4={"id": "x4", "matter": "a request"})
cases_m, blocked_m = RO.merge_cases(CO, [["OT002", "OT003"]], GE4, GT4)
case("occasions that a case reading joins become one case, the others stay as they are",
     ([c["tellings"] for c in cases_m], blocked_m), ([["x1"], ["x2", "x3"], ["x4"]], []))
cases_m, blocked_m = RO.merge_cases(CO, [["OT001", "OT002", "OT003"]], GE4, GT4)
case("two occasions that hold entries of one event under two kinds of matter are not made one case",
     ([c["tellings"] for c in cases_m], blocked_m), ([["x1", "x3"], ["x2"], ["x4"]], [("OT001", "OT002")]))
case("occasions of the two caliphs are never made one case", [c["tellings"] for c in RO.merge_cases(CO, [["OT003", "OU001"]], GE4, GT4)[0]], [["x1"], ["x2"], ["x3"], ["x4"]])
case("a case keeps the id of its first occasion and names the occasions in it",
     [(c["occasion"], c["occasions"]) for c in RO.merge_cases(CO, [["OT002", "OT003"]], GE4, GT4)[0]][1], ("OT002", ["OT002", "OT003"]))
import response_join as RJ             # noqa: E402

TXT = {"x1": dict(enc(person="al-Walid ibn Uqba, governor of Kufa", brought_by="men of Kufa", summary="Men of Kufa testify that he drank."), id="x1"),
       "x9": dict(enc(person="al-Walid ibn Uqba", summary="Uthman has him flogged and removes him."), id="x9")}
blk = RJ.occasion_text({"occasion": "OT007", "tellings": ["x1", "x9"]}, TXT)
truth("an occasion is shown to a case reader with its id, its person, who brought the matter and what each telling says",
      blk.startswith("[OT007] al-Walid ibn Uqba, governor of Kufa") and "men of Kufa" in blk and "testify that he drank" in blk and "flogged and removes" in blk)
truth("it shows no Arabic, no row and no code of the three lists", not any(x in blk for x in ("فقال", "R00011", "explains or persuades", "a critic from the provinces")))
long_o = {"occasion": "OT008", "tellings": ["y%d" % k for k in range(7)]}
LT = {"y%d" % k: dict(enc(summary="Telling number %d of the exchange." % k), id="y%d" % k) for k in range(7)}
truth("an occasion told many times shows its first tellings and says how many more there are",
      RJ.occasion_text(long_o, LT, 4).count("Telling number") == 4 and "3 more" in RJ.occasion_text(long_o, LT, 4))
case("pairs are gathered into the groups they chain into", RJ.components({("a", "b"), ("b", "c"), ("d", "e")}), [["a", "b", "c"], ["d", "e"]])
case("occasions without the events named keep their other tellings, and an occasion left empty is gone",
     [(o["occasion"], o["tellings"]) for o in RO.without([{"occasion": "O1", "caliph": "Uthman", "tellings": ["p", "q"]}, {"occasion": "O2", "caliph": "Uthman", "tellings": ["r"]}],
                                                          {"p": {"event_id": "EV-1"}, "q": {"event_id": "EV-2"}, "r": {"event_id": "EV-2"}}, {"EV-2"})], [("O1", ["p"])])
T = {t["id"]: t for t in tl}
big = occ[0]
case("in the full count an occasion takes the response latest in the list among its tellings", RO.codes(big, T, "all")["response"], "penalises or exiles")
case("in the strict count the telling through Sayf is set aside and the next latest response stands", RO.codes(big, T, "strict")["response"], "lets pass or pardons")
case("the kind of person and the matter come from the telling that gives the response", RO.codes(big, T, "strict")["telling"], "T0002")
case("an occasion says how many of its tellings a way keeps", (RO.codes(big, T, "all")["tellings_kept"], RO.codes(big, T, "strict")["tellings_kept"]), (3, 2))
case("an occasion with no telling kept in a way is not counted in it", RO.codes(occ[1], T, "strict"), None)
case("an answer not reported stands only when no telling gives an answer", RO.codes(occ[2], T, "all")["response"], "no response reported")
case("by the gentlest telling an occasion takes the response earliest in the list", RO.codes(big, T, "all", by="gentlest")["response"], "explains or persuades")
case("and its other codes come from that telling", RO.codes(big, T, "all", by="gentlest")["telling"], "T0006")
case("an occasion says on which sides its tellings fall", RO.codes(big, T, "all")["sides_told"], ["firmer", "gentler"])
case("where every telling kept is on one side, one side is told", RO.codes(big, T, "strict")["sides_told"], ["gentler"])
SIL = {"a": dict(enc(response="no response reported"), id="a", ways=["all"]), "b": dict(enc(response="rebukes"), id="b", ways=["all"]),
       "c": dict(enc(response="declines"), id="c", ways=["all"])}
case("by the gentlest telling an answer not reported still stands only when no telling gives an answer",
     RO.codes({"tellings": ["a", "b"]}, SIL, "all", by="gentlest")["response"], "rebukes")
case("a plain refusal and an answer not reported are on neither side", RO.codes({"tellings": ["a", "c"]}, SIL, "all")["sides_told"], [])
try:
    RO.codes(big, T, "all", by="mildest")
    truth("an unknown way of taking the telling is refused", False)
except ValueError:
    truth("an unknown way of taking the telling is refused", True)

# ------------------------------------------------------------------ joining across events: the lists and the readers' groups
import response_join as RJ             # noqa: E402

case("names written in two ways sort together", RJ.sort_key("Mu'awiya ibn Abi Sufyan")[:2], RJ.sort_key("Muawiyah, governor of Syria")[:2])
case("the words of a name that say nothing are left out of the order", RJ.sort_key("the delegation of Egypt"), RJ.sort_key("Egypt"))
case("Abdullah, Abdallah and Abd Allah sort together", {RJ.sort_key("Abdullah ibn Mas'ud")[:3], RJ.sort_key("Abdallah ibn Masud")[:3], RJ.sort_key("Abd Allah ibn Mas'ud")[:3]}, {"bdl"})
JT = {t["id"]: t for t in RO.tellings(KUM, ROWS)}
JE = RO.within_event(list(JT.values()))
block = RJ.entry_text(JE[0], JT)
truth("an entry of the list shows its id, the person, each telling's summary and the words quoted",
      "[JT001]" in block and "Kumayl ibn Ziyad" in block and block.count("The Egyptians ask about the reserved pasture") == 2 and "فقال عثمان" in block)
truth("an entry of the list shows no event, no item, no row and no code of the three lists",
      not any(x in block for x in ("EV-9", "R02-14", "A2", "B1", "a criticism of the caliph himself", "a critic from the provinces",
                                   "lets pass or pardons", "penalises or exiles")))
truth("an entry shows the reader's key for the happening", "kumayl" in block)
case("blocks are cut into parts that keep to the size and lose nothing", RJ.parts(["a" * 40, "b" * 40, "c" * 40, "d" * 10], 100),
     [["a" * 40, "b" * 40], ["c" * 40, "d" * 10]])
case("a block larger than a part stands alone", RJ.parts(["a" * 300, "b" * 10], 100), [["a" * 300], ["b" * 10]])
ids = ["JT001", "JT002", "JT003", "JT004"]
errs_j, groups_j = RJ.check_groups(ids, [{"person": "Abu Dharr", "group": ["JT001", "JT003"], "why": "same exchange"}, {"maybe": ["JT002", "JT004"], "why": "unsure"}])
case("a sound list of groups has no error", (errs_j, groups_j), ([], [["JT001", "JT003"]]))
truth("a group that does not name its one person is an error", RJ.check_groups(ids, [{"group": ["JT001", "JT003"], "why": "x"}])[0])
truth("an id that is not in the list is an error", RJ.check_groups(ids, [{"person": "p", "group": ["JT001", "JT009"], "why": "x"}])[0])
truth("an id in two groups is an error", RJ.check_groups(ids, [{"person": "p", "group": ["JT001", "JT002"], "why": "x"}, {"person": "p", "group": ["JT002", "JT003"], "why": "x"}])[0])
truth("a group of one is an error", RJ.check_groups(ids, [{"person": "p", "group": ["JT001"], "why": "x"}])[0])
truth("a line that is neither a group nor a doubt is an error", RJ.check_groups(ids, [{"pairs": ["JT001", "JT002"]}])[0])
case("a group of three makes three pairs", RJ.pairs([["JT001", "JT002", "JT003"]]), {("JT001", "JT002"), ("JT001", "JT003"), ("JT002", "JT003")})
ag = RJ.agreement({("a", "b"), ("a", "c")}, {("a", "b"), ("d", "e")})
case("two joinings are compared by the pairs they share", (ag["both"], ag["only_first"], ag["only_second"], round(ag["share"], 2)), (1, 1, 1, 0.33))
case("two joinings that join nothing agree fully", RJ.agreement(set(), set())["share"], 1.0)

# ------------------------------------------------------------------ the tables by caliph
import response_tables as RTB          # noqa: E402

case("responses 1 to 3 are the gentler side", [RTB.side(r) for r in ("accepts and changes", "explains or persuades", "lets pass or pardons")], ["gentler"] * 3)
case("responses 4 to 6 are the firmer side", [RTB.side(r) for r in ("rebukes", "penalises or exiles", "removes from office")], ["firmer"] * 3)
case("a plain refusal and an answer not reported are each apart", [RTB.side("declines"), RTB.side("no response reported")], ["declines", "none"])
case("Fisher's exact test, two-sided, on the lady tasting tea", round(RTB.fisher(3, 1, 1, 3), 4), 0.4857)
case("Fisher's exact test on a table with a strong difference", round(RTB.fisher(1, 9, 11, 3), 6), 0.002759)
case("a table with an empty margin gives no test", RTB.fisher(0, 0, 3, 4), None)


def tel(i, caliph, response, kind="a critic from the provinces", matter="a measure of the caliph", ways=("all", "no_sayf", "strict"), fixed="no"):
    return dict(enc(caliph=caliph, response=response, person_kind=kind, matter=matter, fixed_penalty=fixed), id=i, ways=list(ways))


TT = [tel("t1", "Umar", "rebukes"), tel("t2", "Umar", "explains or persuades", ways=("all",)), tel("t3", "Umar", "penalises or exiles", fixed="yes"),
      tel("t4", "Uthman", "explains or persuades"), tel("t5", "Uthman", "rebukes", ways=("all",)), tel("t6", "Uthman", "declines"),
      tel("t7", "Uthman", "no response reported", kind="a petitioner", matter="a request")]
TD = {t["id"]: t for t in TT}
OCC = [{"occasion": "OU001", "caliph": "Umar", "tellings": ["t1"]}, {"occasion": "OU002", "caliph": "Umar", "tellings": ["t2"]},
       {"occasion": "OU003", "caliph": "Umar", "tellings": ["t3"]}, {"occasion": "OT001", "caliph": "Uthman", "tellings": ["t4", "t5"]},
       {"occasion": "OT002", "caliph": "Uthman", "tellings": ["t6"]}, {"occasion": "OT003", "caliph": "Uthman", "tellings": ["t7"]}]
CELL = ("a critic from the provinces", "a measure of the caliph")
ta = RTB.tally(OCC, TD, "all", "firmest")
case("an occasion is counted once, in the situation and on the side of the telling taken",
     (dict(ta["cells"][CELL]["Umar"]), dict(ta["cells"][CELL]["Uthman"])), ({"firmer": 1, "gentler": 1}, {"firmer": 1, "declines": 1}))
case("a fixed penalty is set apart from the sides", ta["fixed"], {"Umar": 1, "Uthman": 0})
case("by the gentlest telling the same occasion can fall on the other side", dict(RTB.tally(OCC, TD, "all", "gentlest")["cells"][CELL]["Uthman"]), {"gentler": 1, "declines": 1})
ts = RTB.tally(OCC, TD, "strict", "firmest")
case("in the strict way an occasion with no telling kept is not counted, and the others take the tellings kept",
     (dict(ts["cells"][CELL]["Umar"]), dict(ts["cells"][CELL]["Uthman"])), ({"firmer": 1}, {"gentler": 1, "declines": 1}))
case("occasions of which both sides are told are counted for each caliph", ta["both_sides"], {"Umar": 0, "Uthman": 1})
case("the number of occasions and of tellings kept is given for each caliph", (ta["occasions"], ta["tellings"]), ({"Umar": 3, "Uthman": 3}, {"Umar": 3, "Uthman": 4}))
case("the margins add the situations up by the kind of person", dict(ta["by_kind"]["a petitioner"]["Uthman"]), {"none": 1})
truth("a situation with fewer than eight on the two sides for either caliph is too few to compare", not RTB.comparable(ta["cells"][CELL]))
import collections                     # noqa: E402
truth("eight on the two sides for each caliph can be compared",
      RTB.comparable({"Umar": collections.Counter(gentler=5, firmer=3, none=9), "Uthman": collections.Counter(gentler=8, declines=2)}))
truth("refusals and answers not reported do not count towards the eight",
      not RTB.comparable({"Umar": collections.Counter(gentler=5, firmer=2, none=9), "Uthman": collections.Counter(gentler=8)}))

# ------------------------------------------------------------------ the authors' own coding of a sample
import make_author_sample as MS        # noqa: E402


def st(i, caliph, kind, matter, rows, event="EV-1", person="Abu Dharr"):
    return dict(enc(caliph=caliph, person_kind=kind, matter=matter, rows=rows, person=person), id=i, event_id=event, ways=["all"])


KINDS = ["an official", "a Companion who objects or advises", "a critic from the provinces", "a petitioner", "other"]
POP = [st("T%04d" % n, "Umar" if n % 2 else "Uthman", KINDS[n % 5], "a request" if n % 3 else "a measure of the caliph", ["X%d" % n], event="EV-%d" % n,
          person="person %d" % n) for n in range(1, 81)]
TEXT = {"X%d" % n: "ن" * (100 if n != 7 else 9000) for n in range(1, 81)}
ok_f, why_f = MS.frame(POP + [st("T0900", "Umar", KINDS[0], "a request", ["X1"], event="EV-1", person="person 1")], TEXT, 6000)
truth("a telling whose passages are longer than the limit is not in the frame", "T0007" not in [t["id"] for t in ok_f] and why_f["T0007"] == "passages too long")
truth("two tellings of one person in the same passage are not in the frame, since the coder could not tell which is meant",
      not {"T0001", "T0900"} & {t["id"] for t in ok_f} and why_f["T0001"] == "another encounter of the same person in the same passage")
frame_ok, _ = MS.frame(POP, TEXT, 6000)
pick = MS.draw(frame_ok, 20261129, 10)
by_c = collections.Counter(t["caliph"] for t in frame_ok if t["id"] in pick)
case("the sample has the number asked for from each caliph", (by_c["Umar"], by_c["Uthman"], len(set(pick))), (10, 10, 20))
sits = lambda c: {(t["person_kind"], t["matter"]) for t in frame_ok if t["caliph"] == c}
truth("every situation of the frame is in the sample when there is room for it",
      all({(t["person_kind"], t["matter"]) for t in frame_ok if t["id"] in pick and t["caliph"] == c} == sits(c) for c in ("Umar", "Uthman")))
case("the same seed draws the same sample", MS.draw(list(reversed(frame_ok)), 20261129, 10), pick)
truth("another seed draws another", MS.draw(frame_ok, 20261130, 10) != pick)
o1, o2 = MS.orders(pick, 20261129)
truth("the two coders get the same cases in two different orders", sorted(o1) == sorted(o2) == sorted(pick) and o1 != o2)
case("a coder is shown the person's name without the reader's description of him",
     [MS.label("Mu'awiya, governor of Syria"), MS.label("Niyar ibn Iyad (an old Companion)"), MS.label("the delegation of Egypt")],
     ["Mu'awiya", "Niyar ibn Iyad", "the delegation of Egypt"])
case("a caliph with fewer tellings than asked for gives all he has", len(MS.draw([t for t in frame_ok if t["caliph"] == "Umar"][:4], 1, 10)), 4)

import score_join as SJ                # noqa: E402

M_OCC = {"U-sad": {"official": "Sa'd ibn Abi Waqqas", "events": ["EV-1", "EV-2", "EV-3"]}, "U-one": {"official": "Ammar", "events": ["EV-1"]},
         "U-gone": {"official": "Khalid", "events": ["EV-7", "EV-8"]}}
SJ_T = {"a": {"id": "a", "person": "Sad ibn Abi Waqqas", "event_id": "EV-1"}, "b": {"id": "b", "person": "the people of Kufa", "event_id": "EV-1"},
        "c": {"id": "c", "person": "Sa'd", "event_id": "EV-2"}, "d": {"id": "d", "person": "Sa'd ibn Abi Waqqas", "event_id": "EV-3"}}
SJ_OCC = [{"occasion": "OU001", "tellings": ["a", "c"]}, {"occasion": "OU002", "tellings": ["b"]}, {"occasion": "OU003", "tellings": ["d"]}]
mc = SJ.m_check(M_OCC, SJ_T, SJ_OCC)
case("an oversight occasion told in several events is looked for among the joined occasions by the official's name",
     [(x["key"], x["events_with_him"], x["occasions"]) for x in mc], [("U-sad", 3, 2)])
case("the joinings are summed up: how many such occasions fell into one, and how many were left in pieces", SJ.m_summary(mc), {"looked_for": 1, "in_one": 0, "in_pieces": 1})

PER = [{"event_id": "a", "year_from": "35", "year_to": "35"}, {"event_id": "b", "year_from": "35", "year_to": ""},
       {"event_id": "c", "year_from": "34", "year_to": "35"}, {"event_id": "d", "year_from": "", "year_to": ""}]
case("the events of the siege year are those dated to year 35 and to no other", RTB.siege_year(PER), {"a", "b"})

import score_author_sample as SA       # noqa: E402


def code(kind="an official", matter="a request", response="declines", fixed="no"):
    return {"person_kind": kind, "matter": matter, "response": response, "fixed_penalty": fixed}


CA = {"C01": code(), "C02": code(response="rebukes"), "C03": code(response="explains or persuades")}
CB = {"C01": code(), "C02": code(response="penalises or exiles"), "C03": code(kind="", matter="", response="", fixed="")}
cmp_ab = SA.compare(CA, CB)
case("two coders are compared on the cases both coded", cmp_ab["cases"], 2)
case("agreement on a field is the share of those cases alike", (cmp_ab["person_kind"][0], cmp_ab["response"][0]), (1.0, 0.5))
case("a rebuke and a penalty are on one side", cmp_ab["side"][0], 1.0)
case("a case one coder left empty is counted as left empty by him", (cmp_ab["empty_first"], cmp_ab["empty_second"]), (0, 1))
case("the cases on which two coders differ are listed", [(d["case"], d["field"]) for d in cmp_ab["differences"]], [("C02", "response")])
CR = {"C01": code(response="rebukes"), "C02": code(response="rebukes"), "C03": code(response="rebukes")}
CA2 = {"C01": code(), "C02": code(response="penalises or exiles"), "C03": code(response="rebukes")}
CB2 = {"C01": code(), "C02": code(response="lets pass or pardons"), "C03": code(response="rebukes")}
case("where the two coders are alike and the reading differs, the case is listed with both values",
     SA.together_against(CA2, CB2, CR), [{"case": "C01", "field": "response", "coders": "declines", "reading": "rebukes"}])
TT = [{"id": "a", "event_id": "E1", "rows": ["r1", "r2"]}, {"id": "b", "event_id": "E1", "rows": ["r2"]}, {"id": "c", "event_id": "E1", "rows": ["r3"]},
      {"id": "d", "event_id": "E2", "rows": ["r1"]}]
case("the other encounters told in a case's passage are those of the same event that share a row with it", [x["id"] for x in SA.other_encounters(TT[0], TT)], ["b"])
case("on the same cases, a coding's answers are counted by caliph and by side",
     SA.sides_by_caliph(CA2, {"C01": "Umar", "C02": "Umar", "C03": "Uthman"}),
     {"Umar": {"gentler": 0, "firmer": 1, "apart": 1}, "Uthman": {"gentler": 0, "firmer": 1, "apart": 0}})
case("the three codings of a case are alike, two alike, or all different",
     SA.three_way(CA2, CB2, CR)["response"], {"all three alike": 1, "the two coders alike, the reading differs": 1, "one coder with the reading": 0, "all three differ": 1})

# ------------------------------------------------------------------ the cost of the full reading, from the runs made
import response_pilot_tables as RT     # noqa: E402

est = RT.estimate([{"tokens": 40000, "characters": 20000, "events": 10}, {"tokens": 60000, "characters": 30000, "events": 20}],
                  total_chars=100000, total_events=60, share=0.2)
case("tokens for a thousand characters are the tokens of the runs over their characters", est["per_1000_chars"], 2000.0)
case("the full reading by characters is every character once and a share of them twice", est["by_chars"], 240000)
case("the full reading by events is every event once and a share of them twice", est["by_events"], 240000)
case("no run gives no estimate", RT.estimate([], total_chars=100000, total_events=60, share=0.2), None)

# ------------------------------------------------------------------ from a made-up first reading to the tables, each tool run as it will be run
import shutil                          # noqa: E402

HERE = os.path.dirname(os.path.abspath(__file__))
e2e = tempfile.mkdtemp(prefix="rr-e2e-")
ef = os.path.join(e2e, "analysis", "focal")
for d in (os.path.join(ef, "in"), os.path.join(ef, "out"), os.path.join(e2e, "evidence"), os.path.join(e2e, "method")):
    os.makedirs(d)
shutil.copyfile(os.path.join(HERE, "..", "response-reading-instructions.md"), os.path.join(e2e, "method", "response-reading-instructions.md"))


def made(item, event, caliph, encounters):
    return {"item": item, "event_id": event, "caliph": caliph, "encounters": [dict(e, quote_status="exact") for e in encounters], "why_none": "", "cautions": ""}


E2E = {"R01": [made("R01-01", "EV-A", "Uthman", [enc(person="Abu Dharr", rows=["A1"], response="penalises or exiles", occasion_key="abu-dharr"),
                                                  enc(person="the delegation of Egypt", rows=["A2"], occasion_key="egypt")]),
               made("R01-02", "EV-B", "Umar", [enc(caliph="Umar", person="Sa'd", rows=["B1"], response="removes from office", person_kind="an official",
                                                   matter="an alleged fault of an official", occasion_key="sad")])],
       "R02": [made("R02-01", "EV-C", "Uthman", [enc(person="Abu Dharr al-Ghifari", rows=["C1"], response="explains or persuades", occasion_key="abu-dharr-syria")]),
               made("R02-02", "EV-D", "Umar", [enc(caliph="Umar", person="a man of Kufa", rows=["D1"], response="rebukes", occasion_key="kufa-man")])]}
with open(os.path.join(ef, "manifest-R.json"), "w", encoding="utf-8") as fh:
    json.dump({"batches": [{"batch": b} for b in E2E]}, fh)
for b, lines_b in E2E.items():
    with open(os.path.join(ef, "out", b + ".jsonl"), "w", encoding="utf-8") as fh:
        fh.write("".join(json.dumps(o, ensure_ascii=False) + "\n" for o in lines_b))
    with open(os.path.join(ef, "in", b + ".jsonl"), "w", encoding="utf-8") as fh:
        for o in lines_b:
            fh.write(json.dumps({"item": o["item"], "event_id": o["event_id"], "caliph": o["caliph"], "selected_by": ["critic"], "part": 1,
                                 "reports": [{"row_id": r, "arabic_text": T} for e in o["encounters"] for r in e["rows"]]}, ensure_ascii=False) + "\n")
with open(os.path.join(e2e, "evidence", "evidence-table.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["id", "transmitter", "chain", "source_key"])
    w.writerows([["A1", "Sayf ibn Umar", "", "al-Tabari, Tarikh"], ["A2", "al-Zuhri", "", "Ibn Shabba"], ["B1", "Qatadah", "", "Ibn Sa'd"],
                 ["C1", "Ibn Sirin", "", "Ibn Sa'd"], ["D1", "none", "", "al-Baladhuri"]])
with open(os.path.join(e2e, "analysis", "periods.csv"), "w", encoding="utf-8-sig", newline="") as fh:
    w = csv.writer(fh)
    w.writerow(["event_id", "year_from", "year_to"])
    w.writerows([["EV-A", "30", "30"], ["EV-B", "", ""], ["EV-C", "35", "35"], ["EV-D", "17", "17"]])
with open(os.path.join(e2e, "analysis", "oversight-occasions.json"), "w", encoding="utf-8") as fh:
    json.dump({"occasions": {}}, fh)


def tool(name, *args):
    return subprocess.run([sys.executable, "-I", os.path.join(HERE, name)] + list(args), capture_output=True, text=True, encoding="utf-8", errors="replace")


r = tool("make_join_lists.py", e2e)
jd = os.path.join(ef, "join")
man_j = json.load(open(os.path.join(jd, "manifest-J.json"), encoding="utf-8")) if r.returncode == 0 else {}
case("the lists for the joining readers are made from the whole first reading", (r.returncode, man_j.get("entries"), man_j.get("lists", {}).get("uthman", {}).get("entries")), (0, 5, 3))
truth("a list names its caliph and holds its entries", "Uthman ibn Affan" in open(os.path.join(jd, "J-uthman.part1.txt"), encoding="utf-8").read())
ids_t = [i for part in man_j["lists"]["uthman"]["ids"] for i in part]
for reading, groups_r in (("read1", [{"person": "Abu Dharr", "group": ids_t[:2], "why": "the same exchange"}]), ("read2", [])):
    os.makedirs(os.path.join(jd, reading))
    for c in ("umar", "uthman"):
        with open(os.path.join(jd, reading, c + ".json"), "w", encoding="utf-8") as fh:
            json.dump({"caliph": c, "reading": reading, "groups": groups_r if c == "uthman" else [], "maybe": []}, fh)
r = tool("make_case_lists.py", e2e)
cd = os.path.join(jd, "case")
man_k = json.load(open(os.path.join(cd, "manifest-J.json"), encoding="utf-8")) if r.returncode == 0 else {}
case("the lists for the case readers hold the occasions of the first joining reading", (r.returncode, man_k.get("occasions"), man_k.get("lists", {}).get("umar", {}).get("entries")), (0, 4, 2))
ids_k = [i for part in man_k["lists"]["uthman"]["ids"] for i in part]
for reading, groups_r in (("read1", [{"person": "p", "group": ids_k, "why": "one case"}]), ("read2", [])):
    os.makedirs(os.path.join(cd, reading))
    for c in ("umar", "uthman"):
        with open(os.path.join(cd, reading, c + ".json"), "w", encoding="utf-8") as fh:
            json.dump({"caliph": c, "reading": reading, "groups": groups_r if c == "uthman" else [], "maybe": []}, fh)
r = tool("response_tables.py", e2e, "--check")
truth("a trial of the tables on the real files prints totals and writes nothing",
      r.returncode == 0 and "Nothing written" in r.stdout and not os.path.exists(os.path.join(e2e, "analysis", "response-counts.md")))
truth("the trial prints nothing split by caliph", "Umar" not in r.stdout and "Uthman" not in r.stdout)
r = tool("response_tables.py", e2e)
md = open(os.path.join(e2e, "analysis", "response-counts.md"), encoding="utf-8").read() if r.returncode == 0 else ""
truth("the tables are written, and a thin situation is not compared", r.returncode == 0 and "too few to compare" in md and "without the events dated to year 35" in md)
counts_j = json.load(open(os.path.join(e2e, "analysis", "response-counts.json"), encoding="utf-8"))["counts"] if r.returncode == 0 else {}
case("joined by the first joining reading, the two tellings of Abu Dharr are one occasion of Uthman", counts_j["first | all | firmest"]["occasions"], {"Umar": 2, "Uthman": 2})
case("with no joining across events they are two", counts_j["none | all | firmest"]["occasions"]["Uthman"], 3)
case("at the level of the case, the first case reading makes one case of the two occasions of Uthman", counts_j["case_first | all | firmest"]["occasions"], {"Umar": 2, "Uthman": 1})
case("with only the pairs both case readings made, nothing is merged", counts_j["case_both | all | firmest"]["occasions"]["Uthman"], 2)
case("without the siege year the joined occasion keeps only its other telling",
     (counts_j["first_no35 | all | firmest"]["occasions"]["Uthman"], counts_j["first_no35 | all | firmest"]["tellings"]["Uthman"]), (2, 2))
case("in the strict way the telling through Sayf is gone and the occasion takes the other answer",
     counts_j["first | strict | firmest"]["responses"]["Uthman"].get("penalises or exiles", 0), 0)
with open(os.path.join(e2e, "analysis", "response-counts.md"), "w", encoding="utf-8") as fh:
    fh.write(md.replace("(no reading written yet)", "The lead's reading of the tables."))
tool("response_tables.py", e2e)
truth("a reading written by hand at the head of the tables is kept when they are built again",
      "The lead's reading of the tables." in open(os.path.join(e2e, "analysis", "response-counts.md"), encoding="utf-8").read())
r = tool("score_join.py", e2e, os.path.join(e2e, "join-report.md"))
truth("the two joining readings are compared", r.returncode == 0 and "share 0.00" in r.stdout)
r = tool("make_author_sample.py", e2e, "7", "--per-caliph", "2")
sd = os.path.join(e2e, "evidence", "author-sample")
truth("the authors' sheets and the key are written", r.returncode == 0 and all(os.path.exists(os.path.join(sd, n)) for n in
      ("coding-sheet-author-1.xlsx", "coding-sheet-author-2.xlsx", os.path.join("key", "sample-key.csv"), os.path.join("key", "how-drawn.md"))))
truth("the sample is not drawn a second time", tool("make_author_sample.py", e2e, "8", "--per-caliph", "2").returncode != 0)
r = tool("score_author_sample.py", e2e)
truth("the authors' sheets are scored, empty or filled", r.returncode == 0 and os.path.exists(os.path.join(sd, "agreement.md")))
import openpyxl                        # noqa: E402
filled = []
for n, resp in (("1", "rebukes"), ("2", "penalises or exiles")):
    wb = openpyxl.load_workbook(os.path.join(sd, "coding-sheet-author-%s.xlsx" % n))
    for row in wb["Cases"].iter_rows(min_row=2):
        if row[0].value == "C01":
            row[4].value, row[5].value, row[6].value, row[7].value = "an official", "a request", resp, "no"
    filled.append(os.path.join(e2e, "filled-by-author-%s.xlsx" % n))
    wb.save(filled[-1])
r = tool("score_author_sample.py", e2e, filled[0], filled[1])
ag = open(os.path.join(sd, "agreement.md"), encoding="utf-8").read() if r.returncode == 0 else ""
truth("sheets saved under other names are scored where they lie, and the report names the files it read",
      r.returncode == 0 and "| author 1 and author 2 | 1 |" in ag and "filled-by-author-1.xlsx" in ag and "SHA-256" in ag)
truth("the report says in how many cases the passage tells more than one encounter", "tells more than one encounter" in ag)
truth("a sheet that does not hold the cases of the key is refused",
      tool("score_author_sample.py", e2e, filled[0], os.path.join(e2e, "analysis", "periods.csv")).returncode != 0)

print("cases %d | failed %d" % (len(CASES), CASES.count(False)))
sys.exit(1 if False in CASES else 0)
