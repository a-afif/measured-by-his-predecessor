"""Check one output batch of the re-reading of the instruments of oversight (module M) against its input.

Usage:  python -I validate_oversight.py <in.jsonl> <out.jsonl>

Every event of the input must be present once, every field must hold an allowed value, the fields must
agree with one another, and every Arabic quotation must be found word for word in the text of the row
it names. Prints the errors and "OK" when there are none; exits 1 otherwise.
"""
import json
import os
import sys

sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus  # noqa: E402

ACTS = ["complaint against him heard", "inspector or envoy sent", "summoned to answer", "removed", "punished"]
GROUND = ["complaint or fault alleged", "he asked to be relieved", "no fault stated: policy, transfer or another man preferred", "not stated"]
FROM = ["people of his province", "another official or a Companion", "not stated"]
NOT = ["legal penalty on a subject", "dealing with a critic or opponent of the caliph", "complaint against the caliph himself",
       "envoy or message not about an official", "other"]
FIELDS = ["event_id", "concerns_official", "official", "post", "kinship_stated", "acts", "removal_ground", "complaint_from",
          "if_not_official", "occasion", "chain_first_names", "key_quote_arabic", "key_quote_row", "key_quote_translation",
          "machine_summary_ok", "cautions"]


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
    co = o.get("concerns_official")
    acts = o.get("acts")
    if co not in ("yes", "no"):
        errs.append("%s: concerns_official must be yes or no" % eid)
    if not isinstance(acts, list) or any(a not in ACTS for a in acts):
        errs.append("%s: acts must be a list drawn from the five allowed acts" % eid)
        acts = []
    if co == "yes":
        if not o.get("official") or ":" not in (o.get("occasion") or ""):
            errs.append("%s: an official and an occasion of the form 'name: matter' are needed" % eid)
        if o.get("if_not_official"):
            errs.append("%s: if_not_official must be empty when concerns_official is yes" % eid)
    if co == "no":
        if o.get("if_not_official") not in NOT:
            errs.append("%s: if_not_official %r not allowed" % (eid, o.get("if_not_official")))
        if acts or o.get("official") or o.get("occasion"):
            errs.append("%s: official, acts and occasion must be empty when concerns_official is no" % eid)
    if "removed" in acts and o.get("removal_ground") not in GROUND:
        errs.append("%s: removal_ground %r not allowed" % (eid, o.get("removal_ground")))
    if "removed" not in acts and o.get("removal_ground"):
        errs.append("%s: removal_ground given without a removal" % eid)
    if "complaint against him heard" in acts and o.get("complaint_from") not in FROM:
        errs.append("%s: complaint_from %r not allowed" % (eid, o.get("complaint_from")))
    if "complaint against him heard" not in acts and o.get("complaint_from"):
        errs.append("%s: complaint_from given without a complaint" % eid)
    if not isinstance(o.get("machine_summary_ok"), bool):
        errs.append("%s: machine_summary_ok must be true or false" % eid)
    q, row = o.get("key_quote_arabic", ""), o.get("key_quote_row", "")
    if (eid, row) not in text:
        errs.append("%s: key_quote_row %r is not a row of this event" % (eid, row))
    elif not q or corpus.norm(q) not in text[(eid, row)]:
        errs.append("%s: quotation not found word for word in %s" % (eid, row))
    elif len(q.split()) < 5:
        errs.append("%s: quotation too short" % eid)
for e in errs:
    print(e)
print("OK" if not errs else "%d errors" % len(errs))
sys.exit(1 if errs else 0)
