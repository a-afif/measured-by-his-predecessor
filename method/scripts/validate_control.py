"""Check one output batch of the re-reading of checks on officials (module K) against its input.

Usage:  python -I validate_control.py <in.jsonl> <out.jsonl>

Every event of the input must be present once, every field must hold an allowed value, and every
Arabic quotation must be found word for word in the text of the row it names. Prints the errors and
"OK" when there are none; exits 1 otherwise.
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus  # noqa: E402

KIND = ["wealth of a named official", "query or reprimand to a named official", "general rule for officials", "not a check on an official"]
TRIG = ["complaint or report from others", "caliph's own initiative", "not stated"]
OUTC = ["wealth taken or shared", "wealth returned or official cleared", "official removed", "official rebuked only", "no outcome reported", "not applicable"]
FIELDS = ["event_id", "kind", "official", "post", "kinship_stated", "what", "trigger", "outcome", "chain_first_names",
          "key_quote_arabic", "key_quote_row", "key_quote_translation", "machine_summary_ok", "cautions"]


def load(p):
    out = []
    with open(p, encoding="utf-8") as fh:
        for n, line in enumerate(fh, 1):
            if line.strip():
                try:
                    out.append(json.loads(line))
                except Exception as e:
                    print("line %d: not JSON (%s)" % (n, e))
    return out


inp, outp = load(sys.argv[1]), load(sys.argv[2])
text = {}
for it in inp:
    for r in it["reports"]:
        text[(it["event_id"], r["row_id"])] = corpus.norm(r["arabic_text"])
want = [it["event_id"] for it in inp]
got = [o.get("event_id") for o in outp]
errs = []
for eid in want:
    if got.count(eid) != 1:
        errs.append("%s: appears %d times in the output" % (eid, got.count(eid)))
for o in outp:
    eid = o.get("event_id")
    if eid not in want:
        errs.append("%s: not in the input" % eid)
        continue
    for f in FIELDS:
        if f not in o:
            errs.append("%s: field %s missing" % (eid, f))
    if o.get("kind") not in KIND:
        errs.append("%s: kind %r not allowed" % (eid, o.get("kind")))
    if o.get("trigger") not in TRIG:
        errs.append("%s: trigger %r not allowed" % (eid, o.get("trigger")))
    if o.get("outcome") not in OUTC:
        errs.append("%s: outcome %r not allowed" % (eid, o.get("outcome")))
    if not isinstance(o.get("machine_summary_ok"), bool):
        errs.append("%s: machine_summary_ok must be true or false" % eid)
    q, row = o.get("key_quote_arabic", ""), o.get("key_quote_row", "")
    if (eid, row) not in text:
        errs.append("%s: key_quote_row %r is not a row of this event" % (eid, row))
    elif not q or corpus.norm(q) not in text[(eid, row)]:
        errs.append("%s: quotation not found word for word in %s" % (eid, row))
    elif len(q.split()) < 6:
        errs.append("%s: quotation too short" % eid)
for e in errs:
    print(e)
print("OK" if not errs else "%d errors" % len(errs))
sys.exit(1 if errs else 0)
