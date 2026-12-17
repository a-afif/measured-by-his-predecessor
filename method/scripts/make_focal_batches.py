"""Build the batches for the focal re-readings in Arabic. No AI involved.
  python -I make_focal_batches.py <evidence_dir> <analysis_dir> <method_dir> [--count]

Six modules, each a set of events chosen by the fixed rules below. An event may fall in several modules.
  D  dating      events without a usable year in which a caliph is involved (at least one in-scope report): all of
                 Uthman's; Umar's that carry an instrument of appointment, oversight, consultation or dissent, or
                 that sit in module C, X, G or S. Plus a calibration set:
                 events dated only by the annal they are filed in (60 per caliph, chosen by a hash of the id),
                 given to the reader without their year, to measure how well cue-based placement works.
  C  consultation   every event coded with the instrument "consultation"
  X  comparison     every event coded for both caliphs, and events of one caliph whose machine summary sets him
                    beside the other (pattern below)
  G  growth         events in which the caliph acts whose label or summary speaks of permitting, refusing or
                    halting an advance, a raid or a sea expedition (pattern below)
  S  succession     events on the choice of a caliph, the pledge, first addresses and letters, and the keeping or
                    replacing of the predecessor's officials (pattern below)
  P  paired acts    events in which the caliph acts that are coded "land grant or reserved pasture", or coded both
                    "removal" and "complaint heard", or whose label or summary matches the act patterns below
                    (mosque enlargement, change of ritual or legal practice, the Qur'an text, wealth to kin,
                    kinsmen appointed, exile or confinement, leaving Madinah), or whose label speaks of striking
The reader is given the Arabic, the event label and the machine summary of the event, never the row paraphrases;
in module D the reader is given the Arabic only.
The patterns over-select on purpose: the reader's first field says whether the event really belongs.

Writes <analysis_dir>/focal/in/<M>NN.jsonl and <analysis_dir>/focal/manifest.json. With --count, only prints sizes.
"""
import sys, os, re, csv, json, hashlib, collections
sys.stdout.reconfigure(encoding="utf-8")
ev, an, md = sys.argv[1], sys.argv[2], sys.argv[3]
COUNT = "--count" in sys.argv

rows = {r["id"]: r for r in csv.DictReader(open(os.path.join(ev, "evidence-table.csv"), encoding="utf-8-sig"))}
E = list(csv.DictReader(open(os.path.join(ev, "events.csv"), encoding="utf-8-sig")))
P = {p["event_id"]: p for p in csv.DictReader(open(os.path.join(an, "periods.csv"), encoding="utf-8-sig"))}

cache = {}
def arabic(r):
    stage = "stage1" if os.path.exists(os.path.join(ev, "stage1", "chunks", r["chunk"] + ".txt")) else "stage23"
    k = (stage, r["chunk"])
    if k not in cache:
        d = {}
        for line in open(os.path.join(ev, stage, "chunks", r["chunk"] + ".txt"), encoding="utf-8"):
            m = re.match(r"c?¶(\d+) \[[^\]]*\] (.*)", line.rstrip("\n"))
            if m: d[m.group(1)] = m.group(2)
        cache[k] = d
    return "\n".join(cache[k].get(p.strip(), "") for p in r["paras"].split(";"))

def ins(e): return {x.strip() for x in e["instruments"].split(";") if x.strip()}
def text(e): return e["label"] + " || " + e["summary"]
def rows_of(e): return [rows[i.strip()] for i in e["row_ids"].split(";") if i.strip() in rows]

CONTROL = {"appointment", "appointment terms", "removal", "rotation", "separation of military and fiscal posts", "inspection or envoy",
           "complaint heard", "summons to Madinah", "Hajj accountability session", "wealth recorded or audited",
           "confiscation or sharing of wealth", "letter of query or reprimand", "handling of a critic",
           "land grant or reserved pasture", "revenue target or remittance", "consultation"}

OTHER_UMAR = r"(?<![Ii]bn )(?<!ibn )(?<!bint )\bUmar\b(?! ibn (?!al-Khattab))"
RX_X_UTH = re.compile(OTHER_UMAR + r".{0,80}(practice|precedent|sunna|had (done|refused|forbidden|appointed|given|kept)|used to|before him|did not|never|harsh|sever|strict|gentle|lenient)|"
                      r"(practice|precedent|sunna|way|conduct|like|unlike|than|as|after|compared|contrast\w*|predecessors?|the two (before|shaykhs|elders))[^.|]{0,40}" + OTHER_UMAR + r"|Abu Bakr and Umar|his two (predecessors|companions)|two predecessors")
RX_X_UMA = re.compile(r"\bUthman\b.{0,100}(will (rule|govern|give|put|appoint)|if he (rules|governs|is given|takes)|Banu Umayya|Banu Abi Mu'ayt|necks of the people|kin|successor|after (him|me)|caliph after)|"
                      r"(successor|candidates?|after (him|me))[^.|]{0,80}\bUthman\b")
RX_G = re.compile(r"(permi\w+|permission|authori[sz]\w+|allow\w*|forb\w+|refus\w+|declin\w+|halt\w*|stop\w*|hold\w* back|restrain\w*|withdraw\w*|not to (advance|cross|go|raid|pursue|penetrate)|asks? (leave|permission)|request\w* (to|for)|consult\w*|urg\w+|order\w* (the|an|him|them)? ?(advance|march|conquest|raid|expedition))"
                  r"[^|]{0,120}(advance|sea|naval|ship|sail|raid|expedition|conquest|campaign|invad\w+|cross\w*|penetrat\w+|pursu\w+|Ifriqiya|Cyprus|Andalus|Khurasan|Persia|Egypt|Nubia|Makran|Sind|Hind|India|Constantinople|Armenia|beyond)|"
                  r"(advance|sea|naval|sail|raid|expedition|conquest|campaign|Ifriqiya|Cyprus|Andalus|Makran|Sind|Hind|India)[^|]{0,80}(permi\w+|permission|authori[sz]\w+|forb\w+|refus\w+|declin\w+|halt\w*|hold\w* back|withdraw\w*)", re.I)
KIN = r"(his (own )?(kin|kinsmen|relatives|family|sons?|daughter|son-in-law|brother|uncle|cousin|clan)|kinsm[ae]n|relatives?|Banu Umayya|Banu Adi|Banu Abi Mu'ayt|Marwan ibn al-Hakam|\bMarwan\b|family of al-Hakam|al-Hakam ibn Abi al-As|Hafsa|Abd Allah ibn Umar)"
MONEY = r"(gifts?|gave|gives|given|grant\w*|stipends?|money|dirhams|dinars|fifth|share|allowance|loan|borrow\w*|treasury|public (money|wealth|funds))"
RX_S = re.compile(r"accession|acceded|became caliph|becomes caliph|taking office|took office|first (address|sermon|speech|letter|act)s?|pledge to (Umar|Uthman)|pledges? (allegiance )?to (Umar|Uthman)|undertak\w+|"
                  r"condition\w*[^|]{0,50}(pledge|Book|sunna|practice|two)|bequest|testament|wasiyy|advice to (his successor|the caliph after)|caliph after him|"
                  r"(keep|kept|keeps|retain\w*|confirm\w*|left|leaves)[^|]{0,60}(governors?|commanders?|officials?)[^|]{0,80}(Abu Bakr|Umar|predecessor|a year|in place|in their posts)|for a year|"
                  r"practice of (Abu Bakr|Umar|his predecessors|his two predecessors|the two)|Abu Bakr'?s? (designat\w+|appoint\w+|nominat\w+|choice|commanders|governors)|after Abu Bakr|"
                  r"Abd al-Rahman[^|]{0,80}(pledge|condition|undertak)", re.I)
RX_P = re.compile(r"reserved pasture|\bhima\b|land grant|grant\w* (of )?(land|estates?)|"
                  r"enlarg\w+[^|]{0,30}(mosque|Sacred|Haram)|(mosque|Haram)[^|]{0,30}enlarg\w+|houses?[^|]{0,30}(bought|demolish\w*|taken)[^|]{0,40}mosque|"
                  r"tarawih|second (call|adhan)|call to prayer|\badhan\b|full prayer|prayer in full|at Mina|triple divorce|three divorces|mut'a|eighty lashes|"
                  r"mushaf|codex|codices|Qur'an cop\w+|cop\w+ of the Qur'an|collect\w+ (of )?the Qur'an|"
                  + MONEY + r"[^|]{0,80}" + KIN + r"|" + KIN + r"[^|]{0,80}" + MONEY + r"|treasurer|keys of the treasury|Ibn (al-)?Arqam|"
                  r"(appoint\w*|governor\w*|office|post)[^|]{0,60}(kin\b|kinsm[ae]n|relatives?|his (own )?(son|brother|cousin|uncle|clan|family)|Banu Umayya|Banu Adi|Banu Abi Mu'ayt|young men)|"
                  r"(kin\b|kinsm[ae]n|relatives?|Banu Umayya|Banu Adi|Banu Abi Mu'ayt)[^|]{0,60}(appoint\w*|governor\w*|office|post)|"
                  r"exil\w+|banish\w+|expel\w*|sent away|confin\w+|(leav\w+|left|go out of|depart\w* from) Madinah|permission to (go|leave|travel|settle)|"
                  r"(Quraysh|Companions|Emigrants)[^|]{0,50}(leave|go out|disperse|settle|scatter)", re.I)
RX_P_LABEL = re.compile(r"\b(strikes?|struck|beats?|beaten|beating|whips?|hits?)\b", re.I)

def tier(e): return P[e["event_id"]]["tier"]
sets = collections.OrderedDict()
sets["C"] = [e for e in E if "consultation" in ins(e)]
sets["X"] = [e for e in E if e["caliph"] == "both" or (e["caliph"] == "Uthman" and RX_X_UTH.search(text(e))) or (e["caliph"] == "Umar" and RX_X_UMA.search(text(e)))]
sets["G"] = [e for e in E if e["caliph"] in ("Umar", "Uthman") and e["caliph_acted"] == "true" and RX_G.search(text(e))]
sets["S"] = [e for e in E if e["caliph"] in ("Umar", "Uthman", "both") and RX_S.search(text(e)) and int(e["n_in_rows"] or 0) > 0]
sets["P"] = [e for e in E if e["caliph"] in ("Umar", "Uthman") and e["caliph_acted"] == "true" and int(e["n_in_rows"] or 0) > 0
             and ("land grant or reserved pasture" in ins(e) or {"removal", "complaint heard"} <= ins(e) or RX_P.search(text(e)) or RX_P_LABEL.search(e["label"]))]
focal_ids = {e["event_id"] for k in "CXGSP" for e in sets[k]}
def h(e): return hashlib.sha1(e["event_id"].encode()).hexdigest()
def no_stated_year(e): return not any(re.match(r"\d", r["year_AH"].strip() or "x") for r in rows_of(e))
calib = []
for cal in ("Umar", "Uthman"):
    pool = sorted([e for e in E if e["caliph"] == cal and tier(e) == "annal" and no_stated_year(e) and int(e["n_in_rows"] or 0) > 0], key=h)
    calib += pool[:60]
calib_ids = {e["event_id"] for e in calib}
focal_ids = {e["event_id"] for k in "CXGS" for e in sets[k]}
sets["D"] = [e for e in E if tier(e) == "none" and int(e["n_in_rows"] or 0) > 0 and e["caliph"] in ("Umar", "Uthman")
             and (e["caliph"] == "Uthman" or (ins(e) & CONTROL) or e["event_id"] in focal_ids)] + calib

def item(e, module):
    rs = rows_of(e)[:12]
    reps = []
    for r in rs:
        d = {"row_id": r["id"], "source": r["source_key"], "transmitter": r["transmitter"], "arabic_text": arabic(r)[:5000]}
        reps.append(d)
    it = {"event_id": e["event_id"], "caliph": e["caliph"]}
    if module != "D":
        it.update({"label": e["label"], "machine_summary": e["summary"], "persons_coded": e["persons"]})
    it["reports"] = reps
    return it

LIMIT = {"D": (60000, 50), "C": (40000, 18), "X": (36000, 24), "G": (36000, 20), "S": (36000, 20), "P": (40000, 24)}
manifest = []
print("module  events  chars    batches")
for mod, S in sets.items():
    seen, items = set(), []
    for e in S:
        if e["event_id"] in seen: continue
        seen.add(e["event_id"]); items.append(item(e, mod))
    if mod == "D":   # mix the calibration events in, so the reader cannot tell them apart
        items.sort(key=lambda it: hashlib.sha1(("mix" + it["event_id"]).encode()).hexdigest())
        items.sort(key=lambda it: it["caliph"])
    size = lambda it: sum(len(r["arabic_text"]) + len(r.get("machine_paraphrase", "")) for r in it["reports"])
    maxc, maxn = LIMIT[mod]
    batches, cur, n = [], [], 0
    for it in items:
        s = size(it)
        if cur and (n + s > maxc or len(cur) >= maxn): batches.append(cur); cur, n = [], 0
        cur.append(it); n += s
    if cur: batches.append(cur)
    print("%-6s  %5d  %7d  %d   | by caliph %s" % (mod, len(items), sum(size(it) for it in items), len(batches), dict(collections.Counter(it["caliph"] for it in items))))
    if COUNT:
        if mod in "XGSP" and "--labels" in sys.argv:
            for e in S[:400]: print("    %s|%s|%s" % (e["caliph"][:3], e["event_id"].replace("EV-", ""), e["label"][:110]))
        continue
    d = os.path.join(an, "focal", "in"); os.makedirs(d, exist_ok=True); os.makedirs(os.path.join(an, "focal", "out"), exist_ok=True)
    for f in os.listdir(d):
        if f.startswith(mod) and f.endswith(".jsonl"): os.remove(os.path.join(d, f))
    for i, b in enumerate(batches, 1):
        name = "%s%02d" % (mod, i)
        with open(os.path.join(d, name + ".jsonl"), "w", encoding="utf-8") as fh:
            for it in b: fh.write(json.dumps(it, ensure_ascii=False) + "\n")
        manifest.append({"batch": name, "module": mod, "events": len(b), "chars": sum(size(it) for it in b)})
if not COUNT:
    json.dump({"batches": manifest, "calibration_events": sorted(calib_ids)}, open(os.path.join(an, "focal", "manifest.json"), "w", encoding="utf-8"), indent=1)
    print("batches written:", len(manifest))
