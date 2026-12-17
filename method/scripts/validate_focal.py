"""Check one output batch of the focal re-readings against its input. No AI involved.
  python -I validate_focal.py <in.jsonl> <out.jsonl>
The module is the first letter of the file name (D, C, X, G, S, P). Every Arabic quotation must be found, word for
word, in the paragraph of the row it names. Prints the errors; exits 1 if there are any.
A file of module R is handed to validate_response.py, which has that module's rules.
"""
import sys, os, json, re
sys.stdout.reconfigure(encoding="utf-8")
sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus

inp, outp = sys.argv[1], sys.argv[2]
mod = os.path.basename(inp)[0]
if mod == "R":      # module R (how each caliph responded) has its own check; it is run from here so one command serves every module
    import validate_response
    sys.argv = [sys.argv[0], inp, outp]
    validate_response.main()
    sys.exit(0)
HERE = os.path.dirname(os.path.abspath(__file__))
CARD = json.load(open(os.path.join(os.path.dirname(HERE), "chronology-card.json"), encoding="utf-8"))
KIDS = {c["id"] for c in CARD["landmarks"]}; BIDS = {t["id"] for t in CARD["tenures"]}

ENUM = {
 "C": {"initiated_by": ["caliph asks", "advice volunteered", "council convened by others", "unclear"],
       "forum": ["open assembly", "named group", "one person", "by letter", "unclear"],
       "place": ["Madinah", "on a journey", "province", "unclear"],
       "topic": ["war and expansion", "appointment or removal", "wealth and distribution", "legal or ritual ruling", "complaint or dissent",
                 "succession", "administration", "conduct of the caliph", "other"],
       "outcome": ["follows advice", "decides against advice", "advisers differ and the caliph chooses", "no decision reported"]},
 "X": {"speaker_side": ["Uthman himself", "Umar himself", "critic of Uthman", "supporter of Uthman", "later narrator", "unclear"],
       "when_said": ["in Umar's reign", "in Uthman's reign", "after Uthman's death", "unclear"],
       "theme": ["severity and gentleness", "kin and appointments", "wealth and gifts", "personal way of life", "control of governors",
                 "handling of critics", "ritual or legal practice", "campaigns and expansion", "the people's attitude",
                 "continuity of practice", "merit or rank", "other"],
       "direction": ["favours Umar", "favours Uthman", "treats them alike", "contrast without judgement"],
       "precedent_used_by": ["Uthman or his supporters", "his critics", "narrator", ""]},
 "G": {"decision": ["authorises", "authorises with conditions", "refuses", "orders a halt or withdrawal", "delays", "orders the advance himself"],
       "reason_type": ["safety of the troops", "distance or communication with Madinah", "the sea", "capacity to hold or administer",
                       "enough land or wealth already", "enemy threat", "commander's request", "outcome of consultation",
                       "religious duty or reward", "none given", "other"]},
 "S": {"aspect": ["undertaking or condition at the pledge", "first address or first letters",
                  "statement on following or departing from the predecessor", "predecessor's officials kept",
                  "predecessor's officials replaced", "predecessor's instruction to his successor",
                  "people compare the new caliph with the old", "procedure of the choice", "other"],
       "continuity_or_change": ["continuity affirmed", "change made or announced", "both", "neither"]},
 "P": {"act_type": ["reserved pasture", "land grant", "gift or stipend from public wealth", "wealth to the caliph's kin or himself",
                    "appointment of a kinsman", "keeping or removing a governor under complaint",
                    "enlarging a mosque or taking property for it", "change in ritual or legal practice",
                    "exile, beating or confinement of a named person", "restriction on leaving Madinah", "the Qur'an text", "none of these"],
       "reaction": ["none reported", "approval reported", "objection at the time", "objection later, among the charges",
                    "both approval and objection", "narrator's judgement only"],
       "result": ["act stands", "act reversed or amended", "not stated"]},
 "D": {"placement": ["stated", "at", "during", "between", "after", "before", "none"], "confidence": ["firm", "probable", "weak", ""]},
}
GATE = {"C": "is_consultation", "X": "is_comparison", "G": "is_expansion_decision", "S": "relevant"}
FIELDS = {
 "C": ["is_consultation", "initiated_by", "forum", "place", "topic", "advisers", "groups", "outcome"],
 "X": ["is_comparison", "speaker", "speaker_arabic", "speaker_side", "when_said", "theme", "about_umar", "about_uthman", "direction", "precedent_invoked", "precedent_used_by"],
 "G": ["is_expansion_decision", "proposer", "target", "decision", "reason_given", "reason_quote", "reason_type", "consulted"],
 "S": ["relevant", "aspect", "who", "what", "continuity_or_change"],
 "P": ["act_type", "act", "target", "reaction", "objectors", "objection_grounds", "justification", "appeals_to_predecessor", "result"],
 "D": ["placement", "refs", "stated_year_from", "stated_year_to", "cue_quote", "cue_row", "cue_explained", "confidence"],
}
SHARED = ["summary", "machine_summary_ok", "key_quote_arabic", "key_quote_row", "key_quote_translation", "cautions"]

def load(p):
    out = []
    for n, line in enumerate(open(p, encoding="utf-8-sig"), 1):
        line = line.strip()
        if not line: continue
        try: out.append(json.loads(line))
        except Exception as e: print("line %d is not valid JSON: %s" % (n, e)); sys.exit(1)
    return out

I, O = load(inp), load(outp)
errs = []
if [x["event_id"] for x in I] != [x.get("event_id") for x in O]:
    errs.append("event ids differ from the input or are out of order: input %d lines, output %d lines" % (len(I), len(O)))
    miss = [x["event_id"] for x in I if x["event_id"] not in {y.get("event_id") for y in O}]
    if miss: errs.append("missing: " + ", ".join(miss[:12]))
IN = {x["event_id"]: x for x in I}

def found(quote, ev, row, what, lo, hi, eid):
    if not isinstance(quote, str) or not quote.strip():
        errs.append("%s: %s is empty" % (eid, what)); return
    q = corpus.norm(quote); n = len(q.split())
    if n < lo or n > hi: errs.append("%s: %s has %d words (allowed %d-%d)" % (eid, what, n, lo, hi))
    reps = {r["row_id"]: r for r in ev["reports"]}
    if row not in reps:
        errs.append("%s: %s names row %r, which is not a report of this event (%s)" % (eid, what, row, ", ".join(reps))); return
    if q not in corpus.norm(reps[row]["arabic_text"]):
        other = [k for k, r in reps.items() if q in corpus.norm(r["arabic_text"])]
        errs.append("%s: %s not found word for word in %s%s: %s" % (eid, what, row, " (it is in %s)" % other[0] if other else "", quote[:70]))

for o in O:
    eid = o.get("event_id"); ev = IN.get(eid)
    if ev is None: continue
    for f in FIELDS[mod] + ([] if mod == "D" else SHARED):
        if f not in o: errs.append("%s: field %s missing" % (eid, f))
    if any(f not in o for f in FIELDS[mod]): continue
    if mod == "D":
        pl = o["placement"]
        if pl not in ENUM["D"]["placement"]: errs.append("%s: placement %r" % (eid, pl)); continue
        refs = o["refs"] if isinstance(o["refs"], list) else None
        if refs is None: errs.append("%s: refs must be a list" % eid); continue
        want = {"stated": 0, "none": 0, "at": 1, "after": 1, "before": 1, "during": 1, "between": 2}[pl]
        if len(refs) != want: errs.append("%s: placement %s needs %d card id(s), got %s" % (eid, pl, want, refs))
        for r in refs:
            if (pl == "during" and r not in BIDS) or (pl != "during" and r not in KIDS): errs.append("%s: %r is not a %s id on the card" % (eid, r, "tenure (B)" if pl == "during" else "landmark (K)"))
        if pl == "stated":
            a, b = o["stated_year_from"], o["stated_year_to"]
            if not (isinstance(a, int) and isinstance(b, int) and 11 <= a <= b <= 37): errs.append("%s: stated years %r-%r" % (eid, a, b))
        elif o["stated_year_from"] is not None or o["stated_year_to"] is not None: errs.append("%s: stated years must be null unless placement is stated" % eid)
        if pl == "none":
            if o["cue_quote"] or o["cue_row"] or o["confidence"]: errs.append("%s: cue fields and confidence must be empty for none" % eid)
        else:
            if o["confidence"] not in ("firm", "probable", "weak"): errs.append("%s: confidence %r" % (eid, o["confidence"]))
            found(o["cue_quote"], ev, o["cue_row"], "cue_quote", 3, 30, eid)
        continue
    for f, allowed in ENUM[mod].items():
        gate_off = (mod in GATE and o[GATE[mod]] is False) or (mod == "P" and o["act_type"] == "none of these")
        if o[f] not in allowed and not (gate_off and o[f] == ""): errs.append("%s: %s = %r is not an allowed value" % (eid, f, o[f]))
    if mod in GATE and not isinstance(o[GATE[mod]], bool): errs.append("%s: %s must be true or false" % (eid, GATE[mod]))
    off = (mod in GATE and o[GATE[mod]] is False) or (mod == "P" and o["act_type"] == "none of these")
    if o.get("machine_summary_ok") not in ("yes", "wrong in a detail", "wrong"): errs.append("%s: machine_summary_ok = %r" % (eid, o.get("machine_summary_ok")))
    if not str(o.get("summary", "")).strip(): errs.append("%s: summary is empty" % eid)
    if off: continue
    found(o.get("key_quote_arabic"), ev, o.get("key_quote_row"), "key_quote_arabic", 4, 30, eid)
    if not str(o.get("key_quote_translation", "")).strip(): errs.append("%s: key_quote_translation is empty" % eid)
    if mod == "C":
        if not isinstance(o["advisers"], list) or not isinstance(o["groups"], list): errs.append("%s: advisers and groups must be lists" % eid); continue
        if not o["advisers"] and not o["groups"]: errs.append("%s: a consultation needs at least one adviser or group" % eid)
        for a in o["advisers"]:
            if not all(k in a for k in ("name", "name_arabic", "row", "how", "advice", "taken")): errs.append("%s: adviser object lacks a field: %s" % (eid, a)); continue
            if a["how"] not in ("asked by the caliph", "volunteered", "present in the group"): errs.append("%s: adviser how = %r" % (eid, a["how"]))
            if a["taken"] not in ("yes", "no", "partly", "not stated"): errs.append("%s: adviser taken = %r" % (eid, a["taken"]))
            found(a["name_arabic"], ev, a["row"], "name_arabic of %s" % a["name"], 1, 8, eid)
    if mod == "X" and o["speaker"] != "narrator":
        found(o["speaker_arabic"], ev, o["key_quote_row"] if o["speaker_arabic"] and corpus.norm(o["speaker_arabic"]) in corpus.norm({r["row_id"]: r for r in ev["reports"]}.get(o["key_quote_row"], {"arabic_text": ""})["arabic_text"]) else next((r["row_id"] for r in ev["reports"] if o["speaker_arabic"] and corpus.norm(o["speaker_arabic"]) in corpus.norm(r["arabic_text"])), o["key_quote_row"]), "speaker_arabic", 1, 8, eid)
    if mod == "G" and o["reason_quote"]:
        row = next((r["row_id"] for r in ev["reports"] if corpus.norm(o["reason_quote"]) in corpus.norm(r["arabic_text"])), o["key_quote_row"])
        found(o["reason_quote"], ev, row, "reason_quote", 3, 30, eid)
    if mod == "G" and bool(o["reason_quote"]) != bool(o["reason_given"]): errs.append("%s: reason_given and reason_quote must both be filled or both empty" % eid)
    if mod == "P" and not isinstance(o["objectors"], list): errs.append("%s: objectors must be a list" % eid)

if errs:
    print("%d problem(s):" % len(errs))
    for e in errs[:80]: print(" -", e)
    sys.exit(1)
print("OK: %d events, module %s" % (len(O), mod))
