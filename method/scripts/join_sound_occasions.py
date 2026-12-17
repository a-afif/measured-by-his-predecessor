"""Join the reports of module S into occasions, and count by occasion. Rule: method/sound-occasions-rule.md.

Usage:
  python -I method/scripts/join_sound_occasions.py <root> --keys
      Lists the groups the script forms by itself: reports of one caliph in one batch with the same occasion key.
  python -I method/scripts/join_sound_occasions.py <root> --candidates [<how many>] [--min <score>] [--low <0.30>] [--short]
      Lists pairs of reports that may tell one happening and are not yet decided, most alike first. --low sets how
      alike the summaries or the quotations must be for a pair to be listed.
  python -I method/scripts/join_sound_occasions.py <root> --list <Umar|Uthman>
      Lists every occasion of a caliph as it now stands, in the order of the books, for a read-through.
  python -I method/scripts/join_sound_occasions.py <root>
      Writes <root>/evidence/sound-occasions.csv (one line per occasion) and <root>/evidence/sound/counts-occasions.md.

Decisions are read from <root>/evidence/sound/:
  occasion-joins.csv       relation, volume_a, report_a, volume_b, report_b, reason
                           relation "same": one happening, one occasion. "about": A (an exchange with an objector, or an
                           objection made away from the caliph) concerns the decision told in B; two occasions, linked.
  occasion-not-joined.csv  volume_a, report_a, volume_b, report_b, reason     looked at and kept apart
  occasion-key-splits.csv  volume, report_no, reason     a report taken out of the group its reader's key put it in
  lead-settled.csv         rows of scope "occasion": who the person is, the matter, the response, the tier or the act of the
                           occasion that holds the report named, settled by the lead on the page with a reason. The value
                           built by rule is kept in the column as_built. (Rows of scope "report" and "note" are applied
                           by build_sound_table.py and arrive here in the columns as_read and lead_note.)
The counts file ends with the same occasions built from the readers' own values by the first rule, beside the counts as
they now stand, and with every occasion whose tier or codes differ.
Only reports that are acts of leading, or that record an objection made away from the caliph, enter. A report with
while_caliph "no" does not.
"""
import collections
import csv
import json
import math
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound_common import ACTS, MATTER, NOT_LEADING, PERSON, RESPONDING, RESPONSE, letters, light  # noqa: E402

TIER_ORDER = ["1", "2", "3", "weak", "none", ""]
TIERS = ["1", "2", "3", "weak", "none"]
AWAY = "an objection made away from the caliph"
DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩", "0123456789")


def rid(o):
    return "%s:%s" % (o["volume"], o["report_no"])


def sort_key(i):
    v, n = i.split(":", 1)
    m = re.match(r"(\d+)(?:\.(\d+))?", n)
    return (v, int(m.group(1)) if m else 0, int(m.group(2) or 0) if m else 0, n)


def read_csv(path):
    return list(csv.DictReader(open(path, encoding="utf-8-sig"))) if os.path.exists(path) else []


def grams(s, n=4):
    s = re.sub(r"[^a-z0-9 ]", "", s.lower().replace("-", " "))
    s = re.sub(r"\b(ibn|bin|al|the|a|an|of|to|and|his|him|he|that|in|on|for|with|by|is|was|as|it)\b", " ", s)
    s = re.sub(r"\s+", " ", s).strip()
    return collections.Counter(s[i:i + n] for i in range(max(0, len(s) - n + 1)))


def cosine(a, b, idf):
    num = sum(a[k] * b[k] * idf[k] ** 2 for k in a if k in b)
    if not num:
        return 0.0
    na = math.sqrt(sum((v * idf[k]) ** 2 for k, v in a.items()))
    nb = math.sqrt(sum((v * idf[k]) ** 2 for k, v in b.items()))
    return num / (na * nb)


def shingles(s, n=7):
    s = letters(s)
    return {s[i:i + n] for i in range(max(0, len(s) - n + 1))}


def source_refs(s):
    """-> set of (book word, number) pairs named in a source line, for an exact-reference match."""
    s = light(s).translate(DIGITS)
    out = set()
    for m in re.finditer(r"([ء-ي]+)\s*(?:في\s+[ء-ي ]{0,40}?)?\(\s*(?:\d+\s*/\s*)?(?:\d+\s*[-–]\s*)?(\d{2,6})\s*\)", s):
        out.add((re.sub("^[وف]", "", m.group(1)), m.group(2)))
    return out


class Groups:
    def __init__(self, ids):
        self.p = {i: i for i in ids}

    def find(self, a):
        while self.p[a] != a:
            self.p[a] = self.p[self.p[a]]
            a = self.p[a]
        return a

    def join(self, a, b):
        ra, rb = self.find(a), self.find(b)
        if ra != rb:
            keep, drop = sorted((ra, rb), key=sort_key)
            self.p[drop] = keep


def table(rows, row_key, col_key, cols, title, out):
    count = collections.Counter((row_key(o), col_key(o)) for o in rows)
    out += ["", "**%s**" % title, "", "| | " + " | ".join(cols) + " | all |", "|---|" + "---:|" * (len(cols) + 1)]
    for n in sorted({k[0] for k in count}, key=str):
        vals = [count[(n, c)] for c in cols]
        out.append("| %s | %s | %d |" % (n, " | ".join(str(v) for v in vals), sum(vals)))


def load(root, as_read=False):
    """as_read: every value the lead settled on a report is put back to what the reader logged (column as_read)."""
    sound = os.path.join(root, "evidence", "sound")
    table_rows = read_csv(os.path.join(root, "evidence", "sound-leading.csv"))
    if as_read:
        for o in table_rows:
            if o.get("as_read"):
                o.update({k: v for k, v in json.loads(o["as_read"]).items() if k in o})
    rows = [o for o in table_rows
            if (o["act"] != NOT_LEADING or o["objection_away"] == "yes") and o["while_caliph"] != "no"]
    by_id = {rid(o): o for o in rows}
    if len(by_id) != len(rows):
        seen = collections.Counter(rid(o) for o in rows)
        sys.exit("a report number is met twice in a volume: %s" % ", ".join(k for k, n in seen.items() if n > 1))
    g = Groups(by_id)
    split = {"%s:%s" % (r["volume"], r["report_no"]) for r in read_csv(os.path.join(sound, "occasion-key-splits.csv"))}
    keyed = collections.defaultdict(list)
    for o in rows:
        if o["occasion_key"] and rid(o) not in split:
            keyed[(o["caliph"], o["batch"], o["occasion_key"])].append(rid(o))
    key_groups = [ids for ids in keyed.values() if len(ids) > 1]
    for ids in key_groups:
        for i in ids[1:]:
            g.join(ids[0], i)
    same, about, bad = [], [], []
    for r in read_csv(os.path.join(sound, "occasion-joins.csv")):
        a, b = "%s:%s" % (r["volume_a"], r["report_a"]), "%s:%s" % (r["volume_b"], r["report_b"])
        if a not in by_id or b not in by_id:
            bad.append("occasion-joins.csv names a report that does not enter: %s, %s" % (a, b))
        elif r["relation"] == "same":
            same.append((a, b))
            g.join(a, b)
        elif r["relation"] == "about":
            about.append((a, b))
        else:
            bad.append("occasion-joins.csv: relation is neither same nor about: %s, %s" % (a, b))
    apart = set()
    for r in read_csv(os.path.join(sound, "occasion-not-joined.csv")):
        apart.add(frozenset(("%s:%s" % (r["volume_a"], r["report_a"]), "%s:%s" % (r["volume_b"], r["report_b"]))))
    for a, b in about:
        if g.find(a) == g.find(b):
            bad.append("an 'about' pair lies inside one occasion: %s, %s" % (a, b))
    for pair in apart:
        a, b = tuple(pair) if len(pair) == 2 else (list(pair)[0], list(pair)[0])
        if a in by_id and b in by_id and g.find(a) == g.find(b) and a != b:
            bad.append("a pair kept apart lies inside one occasion: %s, %s" % (a, b))
    for line in bad:
        print("CHECK:", line)
    return rows, by_id, g, key_groups, same, about, apart, bad


def occasion_settlements(root):
    """-> list of rows of scope "occasion" from evidence/sound/lead-settled.csv, checked."""
    out = []
    allowed = {"person_kind": PERSON, "matter": MATTER, "response": RESPONSE, "tier": TIERS, "act": ACTS}
    for r in read_csv(os.path.join(root, "evidence", "sound", "lead-settled.csv")):
        if r["scope"] != "occasion":
            continue
        if r["field"] not in allowed or r["value"] not in allowed[r["field"]] or not r["reason"].strip() or not r["read_on"].strip():
            sys.exit("lead-settled.csv, occasion %s %s: a field of the occasion, one of its values, a reason and what was read are required"
                     % (r["volume"], r["report_no"]))
        out.append(r)
    return out


def build(by_id, g, about, later_in_d=True, settle=()):
    """later_in_d: where the best-tier responding reports of one occasion give different responses, the occasion takes the
    one that stands later in list D (the sheet's own rule for a report in which the caliph does two things); a report that
    gives no response comes first. With later_in_d False the first such report in the order of the book that gives a
    response is taken, as in the first build of 29 Nov 2026."""
    rank = {r: i for i, r in enumerate(RESPONSE)}
    rank["no response reported"] = -1
    groups = collections.defaultdict(list)
    for i in by_id:
        groups[g.find(i)].append(by_id[i])
    occ = {}
    for root_id, members in groups.items():
        members.sort(key=lambda o: (TIER_ORDER.index(o["tier"]), ACTS.index(o["act"]), sort_key(rid(o))))
        acts = [o for o in members if o["act"] != NOT_LEADING]
        best = (acts or members)[0]
        is_resp = bool(acts) and best["act"] == RESPONDING
        resp = None
        if is_resp:
            # among the responding reports of the best tier, one that reports the response comes before one that is silent
            top = [o for o in acts if o["act"] == RESPONDING and o["tier"] == best["tier"]]
            if later_in_d:
                resp = max(top, key=lambda o: rank[o["response"]])        # max keeps the first of equals: the order of the book
            else:
                resp = next((o for o in top if o["response"] != "no response reported"), top[0])
        first = sorted((rid(o) for o in members), key=sort_key)[0]
        occ[root_id] = {
            "occasion_id": first.replace("umar:", "U").replace("uthman:", "T"), "caliph": best["caliph"], "reports": len(members),
            "report_ids": " ".join(sorted((rid(o) for o in members), key=sort_key)), "tier": best["tier"] or "none",
            "act": best["act"] if acts else AWAY, "acts_in_reports": "; ".join(sorted({o["act"] for o in acts}, key=ACTS.index)),
            "also": "; ".join(sorted({a for o in members for a in o["also"].split(";") if a})),
            "person_kind": resp["person_kind"] if resp else "", "matter": resp["matter"] if resp else "",
            "response": resp["response"] if resp else "",
            "objection_own": "yes" if any(o["objection_recorded"] == "yes" for o in members) else "no", "objection_linked": "no",
            "objection": "", "about_occasion": "",
            "fixed_penalty": "yes" if any(o["fixed_penalty"] == "yes" for o in members) else "no",
            "comparison": "yes" if any(o["comparison"] == "yes" for o in members) else "no",
            "while_caliph": "; ".join(sorted({o["while_caliph"] for o in members})),
            "book_part": "; ".join(sorted({o["book_part"] for o in members}))[:200], "summary": best["summary"],
            "as_built": "", "lead_note": " || ".join(o["lead_note"] for o in members if o.get("lead_note"))}
    for r in settle:
        i = "%s:%s" % (r["volume"], r["report_no"])
        if i not in by_id:
            sys.exit("lead-settled.csv names a report that does not enter an occasion: %s" % i)
        o = occ[g.find(i)]
        was = json.loads(o["as_built"]) if o["as_built"] else {}
        was.setdefault(r["field"], o[r["field"]])
        o[r["field"]] = r["value"]
        o["as_built"] = json.dumps(was, ensure_ascii=False)
        o["lead_note"] = " || ".join(x for x in (o["lead_note"], "%s settled for the occasion: %s (read: %s)" % (r["field"], r["reason"], r["read_on"])) if x)
    for a, b in about:
        oa, ob = occ[g.find(a)], occ[g.find(b)]
        ids = set(oa["about_occasion"].split()) | {ob["occasion_id"]}
        oa["about_occasion"] = " ".join(sorted(ids))
        if oa["objection_own"] == "yes" or oa["act"] == AWAY:
            ob["objection_linked"] = "yes"
    for o in occ.values():
        o["objection"] = "yes" if "yes" in (o["objection_own"], o["objection_linked"]) else "no"
    return sorted(occ.values(), key=lambda o: sort_key(o["occasion_id"].replace("U", "umar:", 1).replace("T", "uthman:", 1)))


def main():
    root = os.path.abspath(sys.argv[1])
    sys.stdout.reconfigure(encoding="utf-8")
    sound = os.path.join(root, "evidence", "sound")
    rows, by_id, g, key_groups, same, about, apart, bad = load(root)

    if "--keys" in sys.argv:
        print("groups formed from the readers' keys inside a batch: %d" % len(key_groups))
        for ids in sorted(key_groups, key=lambda x: sort_key(x[0])):
            o = by_id[ids[0]]
            print("\n%s | %s | key %s" % (o["caliph"], o["batch"], o["occasion_key"]))
            for i in ids:
                x = by_id[i]
                print("   %s (p.%s, %s, tier %s): %s" % (i, x["printed_page"], x["act"][:22], x["tier"], x["summary"][:230]))
        return

    if "--candidates" in sys.argv:
        i = sys.argv.index("--candidates")
        top = int(sys.argv[i + 1]) if len(sys.argv) > i + 1 and sys.argv[i + 1].isdigit() else 80
        floor = float(sys.argv[sys.argv.index("--min") + 1]) if "--min" in sys.argv else 0.0
        low = float(sys.argv[sys.argv.index("--low") + 1]) if "--low" in sys.argv else 0.30     # how alike a pair must be to be listed
        short = "--short" in sys.argv
        linked = {frozenset((g.find(a), g.find(b))) for a, b in about}        # occasions already linked or kept apart
        linked |= {frozenset(g.find(i) for i in pair) for pair in apart if all(i in by_id for i in pair)}
        ids = sorted(by_id, key=sort_key)
        gr = {i: grams(by_id[i]["summary"] + " " + by_id[i]["occasion_key"].replace("-", " ")) for i in ids}
        df = collections.Counter(k for i in ids for k in gr[i])
        idf = {k: math.log(len(ids) / n) + 0.2 for k, n in df.items()}
        sh = {i: shingles(by_id[i]["quote_arabic"]) for i in ids}
        refs = {i: source_refs(by_id[i]["source_named"]) for i in ids}
        cand = []
        for x in range(len(ids)):
            a = ids[x]
            for y in range(x + 1, len(ids)):
                b = ids[y]
                if by_id[a]["caliph"] != by_id[b]["caliph"] or g.find(a) == g.find(b):
                    continue
                if frozenset((g.find(a), g.find(b))) in linked:
                    continue
                cs = cosine(gr[a], gr[b], idf)
                q = len(sh[a] & sh[b]) / max(1, min(len(sh[a]), len(sh[b]))) if sh[a] and sh[b] else 0.0
                r = 1.0 if refs[a] & refs[b] else 0.0
                key = 1.0 if by_id[a]["occasion_key"] and by_id[a]["occasion_key"] == by_id[b]["occasion_key"] else 0.0
                score = max(cs, q) + 0.25 * min(cs, q) + 0.3 * r + 0.3 * key
                if cs >= low or q >= low or (r and cs >= low / 2) or key:
                    cand.append((score, a, b, cs, q, r))
        cand = [c for c in cand if c[0] >= floor]
        cand.sort(reverse=True)
        seen_groups, one_each = set(), []          # one line for each pair of occasions: its most alike pair of reports
        for c in cand:
            pair = frozenset((g.find(c[1]), g.find(c[2])))
            if pair not in seen_groups:
                seen_groups.add(pair)
                one_each.append(c)
        cand = one_each
        print("candidates: %d (showing %d)" % (len(cand), min(top, len(cand))))
        for score, a, b, cs, q, r in cand[:top]:
            x, y = by_id[a], by_id[b]
            if short:
                tag = lambda i, o: "%s[t%s %s]" % (i.replace("umar:", "U").replace("uthman:", "T"), o["tier"], o["act"][:5])
                print("%.2f %s %s || %s %s" % (score, tag(a, x), x["summary"][:100], tag(b, y), y["summary"][:100]))
            else:
                print("%.2f | %s (%s p.%s %s t%s) || %s (%s p.%s %s t%s) | summary %.0f%% quote %.0f%%%s" % (
                    score, a, x["batch"], x["printed_page"], x["act"][:12], x["tier"], b, y["batch"], y["printed_page"], y["act"][:12], y["tier"],
                    100 * cs, 100 * q, " same-ref" if r else ""))
            if short:
                continue
            print("      A: " + x["summary"][:210])
            print("      B: " + y["summary"][:210])
        return

    settle = occasion_settlements(root)
    occ = build(by_id, g, about, later_in_d=True, settle=settle)

    if "--list" in sys.argv:
        # every occasion of a caliph in the order of the books, for a read-through by the lead
        cal = sys.argv[sys.argv.index("--list") + 1]
        mine = [o for o in occ if o["caliph"] == cal]
        print("%s: %d occasions" % (cal, len(mine)))
        for o in mine:
            ids = o["report_ids"].replace("umar:", "U").replace("uthman:", "T")
            flags = "".join([" OBJ" if o["objection_own"] == "yes" else "", " obj-linked" if o["objection_linked"] == "yes" else "",
                             " FIXED" if o["fixed_penalty"] == "yes" else "", " CMP" if o["comparison"] == "yes" else "",
                             (" about " + o["about_occasion"]) if o["about_occasion"] else ""])
            resp = (" <%s / %s -> %s>" % (o["person_kind"], o["matter"], o["response"])) if o["response"] else ""
            print("[%s] t%s %s%s%s | %s" % (ids, o["tier"], o["act"][:9], resp, flags, o["summary"][:185]))
        return

    if bad:
        sys.exit("put the checks above right first")
    fields = list(occ[0].keys())
    with open(os.path.join(root, "evidence", "sound-occasions.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=fields)
        w.writeheader()
        w.writerows(occ)
    acts_only = [o for o in occ if o["act"] != AWAY]
    away = [o for o in occ if o["act"] == AWAY]
    out = ["# Module S: counts by occasion", "",
           "Made by `method/scripts/join_sound_occasions.py` from `evidence/sound-leading.csv`, by the rule in `method/sound-occasions-rule.md`. "
           "Joined: %d groups from the readers' keys inside a batch, %d pairs judged the same happening, %d links of an objection to the decision "
           "it is about; %d pairs looked at and kept apart. **Not findings** until the reports used have been read again on the page." % (
               len(key_groups), len(same), len(about), len(apart)), "",
           "Reports that enter: %d. Occasions: %d, of which acts of leading %d and objections made away from the caliph %d (%d of them linked to "
           "a decision the collection tells). Occasions told by more than one report: %d." % (
               len(rows), len(occ), len(acts_only), len(away), sum(bool(o["about_occasion"]) for o in away), sum(o["reports"] > 1 for o in occ))]
    table(acts_only, lambda o: o["caliph"], lambda o: o["tier"], TIERS, "Occasions that are acts of leading, by caliph and best tier", out)
    for cal in ("Umar", "Uthman"):
        table([o for o in acts_only if o["caliph"] == cal], lambda o: o["act"], lambda o: o["tier"], TIERS, "%s: act by best tier" % cal, out)
    for cal in ("Umar", "Uthman"):
        mine = [o for o in acts_only if o["caliph"] == cal and o["act"] == RESPONDING]
        for label, sel in (("all tiers", mine), ("tiers 1 and 2", [o for o in mine if o["tier"] in ("1", "2")])):
            free = [o for o in sel if o["fixed_penalty"] == "no"]
            table(free, lambda o: "%s / %s" % (o["person_kind"], o["matter"]), lambda o: o["response"], RESPONSE,
                  "%s: responses, %s, fixed penalties left out (%d; fixed penalties %d)" % (cal, label, len(free), len(sel) - len(free)), out)
    # the responses pooled over who and what, and the cells that can be compared like for like (design: at least 8 for each caliph)
    resp_all = [o for o in acts_only if o["act"] == RESPONDING and o["fixed_penalty"] == "no"]
    for label, sel in (("all tiers", resp_all), ("tiers 1 and 2", [o for o in resp_all if o["tier"] in ("1", "2")])):
        table(sel, lambda o: o["caliph"], lambda o: o["response"], RESPONSE,
              "Responses pooled over who the person is and what the matter is, %s, fixed penalties left out" % label, out)
        cells = collections.Counter((o["caliph"], o["person_kind"], o["matter"]) for o in sel)
        both = sorted({(k[1], k[2]) for k in cells if cells[("Umar", k[1], k[2])] >= 8 and cells[("Uthman", k[1], k[2])] >= 8})
        out += ["", "Cells (who the person is / what the matter is) with at least 8 occasions for each caliph, %s: %s" % (
            label, "; ".join("%s / %s (Umar %d, Uthman %d)" % (a, b, cells[("Umar", a, b)], cells[("Uthman", a, b)]) for a, b in both) or "none")]
    for label, sel in (("all tiers", acts_only), ("tiers 1 and 2", [o for o in acts_only if o["tier"] in ("1", "2")])):
        for cal in ("Umar", "Uthman"):
            table([o for o in sel if o["caliph"] == cal], lambda o: o["act"],
                  lambda o: "own" if o["objection_own"] == "yes" else ("linked" if o["objection_linked"] == "yes" else "none"),
                  ["own", "linked", "none"], "%s: an objection is recorded, by act (%s)" % (cal, label), out)
    table(away, lambda o: o["caliph"], lambda o: "linked to a decision" if o["about_occasion"] else "stands alone",
          ["linked to a decision", "stands alone"], "Objections made away from the caliph, by caliph", out)

    # what step 7 changed: the same occasions built from the readers' own values, by the first rule, with nothing settled
    _, by_id0, g0, _, _, about0, _, _ = load(root, as_read=True)
    occ0 = [o for o in build(by_id0, g0, about0, later_in_d=False) if o["act"] != AWAY]
    first = {o["occasion_id"]: o for o in occ0}
    out += ["", "## What the reading on the page changed (step 7)", "",
            "Three things differ from the first build of 29 Nov 2026, all made after the first counts by occasion had been seen, and all "
            "listed here so that both counts can be given:", "",
            "1. **Reports settled by the lead on the page** (`evidence/sound/lead-settled.csv`, scope report; listed in `counts-read1.md`): "
            "a tier that the footnote's wording gave too high or too low, and two footnotes read where the reader had none or the wrong one. "
            "The rule that reads a Sahih out of a footnote was also mended in two places (the title of a commentary on a Sahih; a book title "
            "that holds the word for the two shaykhs), and every tier-1 report was set beside the text of the Sahih its footnote names "
            "(`evidence/sound/sahih-match.csv`).",
            "2. **One rule of the occasion** (`method/sound-occasions-rule.md`, amendment of 29 Nov 2026): where the best-tier reports of one "
            "exchange give different responses, the occasion takes the one that stands later in list D, as the coding sheet rules for a "
            "single report in which the caliph does two things. Before, it took the first report in the order of the book.",
            "3. **Occasions settled by the lead** (the same file, scope occasion): %d." % len(settle), "",
            "The column \"first build\" is made from the readers' own values with the first rule of the occasion and nothing settled, but with "
            "the tier rule as it now stands. With the tier rule as it first stood, Umar had 62 occasions of tier 1 and 174 in tiers 1 and 2 "
            "(no. 799 had tier 1 through a book's title, and its occasion U459 was filed as instructing), and Uthman's occasion T382+ took the "
            "act consulting from an unnumbered passage that had tier 1 through the title of a commentary; that passage now has tier 2 and the "
            "occasion takes its act from no. 383.", "",
            "| | Umar, first build | Umar, now | Uthman, first build | Uthman, now |", "|---|---:|---:|---:|---:|"]

    def line(label, test):
        out.append("| %s | %d | %d | %d | %d |" % (
            label, sum(test(o) for o in occ0 if o["caliph"] == "Umar"), sum(test(o) for o in acts_only if o["caliph"] == "Umar"),
            sum(test(o) for o in occ0 if o["caliph"] == "Uthman"), sum(test(o) for o in acts_only if o["caliph"] == "Uthman")))

    line("occasions that are acts of leading", lambda o: True)
    for t in TIERS:
        line("best tier %s" % t, lambda o, t=t: o["tier"] == t)
    line("tiers 1 and 2", lambda o: o["tier"] in ("1", "2"))
    strong = lambda o: o["act"] == RESPONDING and o["tier"] in ("1", "2") and o["fixed_penalty"] == "no"
    line("responses in tiers 1 and 2, fixed penalties left out", strong)
    for r in RESPONSE:
        line("&nbsp;&nbsp;%s" % r, lambda o, r=r: strong(o) and o["response"] == r)
    out += ["", "Occasions whose tier, act or codes differ from the first build:", "",
            "| occasion | what | first build | now |", "|---|---|---|---|"]
    for o in acts_only:
        b = first.get(o["occasion_id"])
        if not b:
            out.append("| %s | (not in the first build) | | |" % o["occasion_id"])
            continue
        for f in ("tier", "act", "person_kind", "matter", "response"):
            if b[f] != o[f]:
                out.append("| %s | %s | %s | %s |" % (o["occasion_id"], f, b[f] or "(none)", o[f] or "(none)"))
    with open(os.path.join(sound, "counts-occasions.md"), "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out[:16]))
    print("... written: evidence/sound-occasions.csv and evidence/sound/counts-occasions.md")


if __name__ == "__main__":
    main()
