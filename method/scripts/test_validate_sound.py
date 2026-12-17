"""Checks of validate_sound.py on small made-up outputs.

Usage:  python -I method/scripts/test_validate_sound.py <root>      (exits 1 if a case fails)

Each case writes a batch file and an output file to a temporary folder, runs the checker on them and looks at the
exit code and at what it printed. The batch uses two real pages of the Uthman volume (the OCR text is read from
<root>), with made-up lines.
"""
import json
import os
import subprocess
import sys
import tempfile

HERE = os.path.dirname(os.path.abspath(__file__))
BATCH = {"batch": "ZZ01", "volume": "uthman", "caliph_of_the_book": "Uthman",
         "parts": [{"part": 1, "output_name": "ZZ01.p1.jsonl", "own_printed_pages": [119, 120]}],
         "pages": [{"pdf_page": 119, "printed_page": 119, "tail": False, "part": 1, "image": "x"},
                   {"pdf_page": 120, "printed_page": 120, "tail": False, "part": 1, "image": "x"},
                   {"pdf_page": 121, "printed_page": 121, "tail": True, "part": 1, "image": "x"}]}
FULL = {"batch": "ZZ01", "volume": "uthman", "pdf_page": 119, "printed_page": 119, "report_no": "108", "caliph": "Uthman",
        "while_caliph": "yes", "act": "consulting", "person_kind": "", "matter": "", "response": "", "objection_recorded": "no",
        "objector": "", "summary": "He asks the Companions.", "quote_arabic": "قال", "source_named": "", "grading_text": "none",
        "occasion_key": "a-key", "cautions": ""}
SHORT = {"batch": "ZZ01", "volume": "uthman", "pdf_page": 120, "printed_page": 120, "report_no": "109", "caliph": "Uthman",
         "act": "not an act of leading", "summary": "A ruling on ablution."}


def line(base, **change):
    o = dict(base)
    o.update(change)
    return o


CASES = [
    # name, lines, expected exit code, text that must appear in the output
    ("a full line and a short line", [FULL, SHORT], 0, "kept 2 | acts of leading 1"),
    ("a short line for an act is refused", [line(SHORT, act="consulting")], 1, "fields differ from the sheet"),
    ("an unknown field is refused", [line(SHORT, note="x")], 1, "fields differ from the sheet"),
    ("a list value without its article is put right", [line(FULL, act="responding to a person", person_kind="petitioner", matter="a request", response="declines")], 0, "written as 'a petitioner'"),
    ("a value outside the list is refused", [line(FULL, act="responding to a person", person_kind="a rebel", matter="a request", response="declines")], 1, "is not in its list"),
    ("an occasion key with an apostrophe is put right", [line(FULL, occasion_key="Qur'an-copies")], 0, "written as 'quran-copies'"),
    ("the new act is accepted", [line(FULL, act="seeing to the people himself")], 0, "acts of leading 1"),
    ("a chapter's own number and an unnumbered passage are accepted", [line(FULL, report_no="277.1"), line(FULL, report_no="108+")], 0, "kept 2"),
    ("a bad report number is refused", [line(FULL, report_no="108a")], 1, "report_no must be digits"),
    ("a number given twice is refused", [FULL, FULL], 1, "report_no given twice"),
    ("a report that begins on a tail page is dropped", [FULL, line(FULL, pdf_page=121, printed_page=121, report_no="110")], 0, "begins on tail page 121"),
    ("a page outside the batch is refused", [line(FULL, pdf_page=300, printed_page=300)], 1, "is not one of the batch's own pages"),
    ("an objection away from the caliph needs its fields", [line(SHORT, objection_recorded="yes")], 1, "needs objector, quote_arabic and grading_text"),
    ("an objection away from the caliph is counted", [line(SHORT, objection_recorded="yes", objector="the people of Kufa (not stated to be Companions)", quote_arabic="قال", grading_text="none", while_caliph="yes")], 0, "objections away from the caliph 1"),
    ("an empty objection field on a comparison line is read as no", [line(FULL, act="not an act of leading", objection_recorded="", cautions="comparison")], 0, "read as 'no'"),
    ("two unnumbered passages after one report are told apart", [FULL, line(FULL, report_no="108+"), line(FULL, report_no="108+", pdf_page=120, printed_page=120)], 0, "numbered 108++"),
    ("a number printed with a mark in brackets is written with a plus", [FULL, line(FULL, report_no="108 (ز)")], 0, "written as 108+"),
    ("a number printed with a bare letter mark is written with a plus", [FULL, line(FULL, report_no="108 ز")], 0, "written as 108+"),
    ("a jump in the numbers is pointed out", [FULL, line(FULL, report_no="111", pdf_page=120, printed_page=120)], 0, "report numbers jump from 108"),
    ("a number printed twice is put right from the table of corrections", [FULL, line(FULL, report_no="110"), line(FULL, report_no="110")], 0, "read as 109"),
    ("a misprinted number is put right from the table of corrections", [FULL, line(FULL, report_no="901", pdf_page=120, printed_page=120)], 0, "read as 111"),
]
CORRECTIONS = """batch,printed_page,report_no_printed,occurrence,report_no,reason
ZZ01,119,110,1,109,printed twice
ZZ01,120,901,1,111,a misprint
YY01,119,108,1,999,another batch
"""


def main():
    root = sys.argv[1]
    bad = 0
    with tempfile.TemporaryDirectory() as tmp:
        bf = os.path.join(tmp, "ZZ01.json")
        json.dump(BATCH, open(bf, "w", encoding="utf-8"), ensure_ascii=False)
        cf = os.path.join(tmp, "corrections.csv")
        with open(cf, "w", encoding="utf-8", newline="") as fh:
            fh.write(CORRECTIONS)
        for name, lines, want_code, want_text in CASES:
            of = os.path.join(tmp, "out.jsonl")
            with open(of, "w", encoding="utf-8", newline="\n") as fh:
                for o in lines:
                    fh.write(json.dumps(o, ensure_ascii=False) + "\n")
            p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "validate_sound.py"), root, bf, of, "--corrections", cf],
                               capture_output=True, text=True, encoding="utf-8")
            ok = p.returncode == want_code and want_text in p.stdout
            bad += not ok
            print("ok  " if ok else "FAIL", name, "" if ok else "| exit %d | %s" % (p.returncode, p.stdout.strip()[:300]))
    print("cases %d | failed %d" % (len(CASES), bad))
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
