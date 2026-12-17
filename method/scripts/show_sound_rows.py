"""Print lines of evidence/sound-leading.csv in full, for a decision by the lead.

Usage:  python -I method/scripts/show_sound_rows.py <root> <volume:report_no> [...]
"""
import csv
import os
import sys

root = os.path.abspath(sys.argv[1])
sys.stdout.reconfigure(encoding="utf-8")
want = sys.argv[2:]
rows = {"%s:%s" % (r["volume"], r["report_no"]): r for r in csv.DictReader(open(os.path.join(root, "evidence", "sound-leading.csv"), encoding="utf-8-sig"))}
for k in want:
    r = rows.get(k)
    if not r:
        print("==", k, "NOT IN THE TABLE")
        continue
    print("== %s | %s p.%s | %s | caliph %s (%s) | tier %s (%s)" % (k, r["batch"], r["printed_page"], r["act"], r["caliph"], r["while_caliph"], r["tier"], r["tier_note"]))
    print("   person: %s | matter: %s | response: %s | objection: %s (%s)" % (r["person_kind"], r["matter"], r["response"], r["objection_recorded"], r["objector"]))
    print("   summary:", r["summary"])
    print("   quote:", r["quote_arabic"])
    print("   source:", r["source_named"])
    print("   grading:", r["grading_text"])
    print("   key: %s | cautions: %s" % (r["occasion_key"], r["cautions"]))
