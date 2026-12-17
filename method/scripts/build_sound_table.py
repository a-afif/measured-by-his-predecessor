"""Join the first readings of module S into one table of reports, with the tier set by rule, and count.

Usage:  python -I method/scripts/build_sound_table.py <root> <prefixes> [<counts.md>]

  prefixes   the batch prefixes to take, e.g. U,T   (first readings: evidence/sound/read1/<batch>.jsonl)

Writes <root>/evidence/sound-leading.csv, one line per report as the reader logged it, with these columns added:
  tier, tier_note        by the rule in sound_common.py, from the footnote sentences the reader copied
  book_part, book_chapter  where the report stands in the book, from the transcribed table of contents
  also                   further acts the reader tagged (also: ...), separated by ;
  fixed_penalty, comparison   yes or no, from the tags in cautions
  objection_away         yes for a report that is not an act but records an objection made away from the caliph
  stage                  1 or 2: the stage of the reading its page belongs to (evidence/sound/page-plan.csv)
  as_read, lead_note     what the lead settled after reading the page (evidence/sound/lead-settled.csv, scopes report and
                         note): as_read holds, as JSON, the value the reader logged (or the tier the rule gave from the
                         reader's copy of the footnote) for every field settled; lead_note holds the reason, or a note
                         that changes no code. A reader's own file is never changed.
Checks, printed and written to the counts file: a batch with no merged reading; a report number met twice in a volume;
jumps in the running numbers inside a run of pages read; own pages on which no report begins.
Counts, printed and written to the counts file (default <root>/evidence/sound/counts-read1.md): reports and acts by
caliph, act and tier; responses by caliph, who the person is, what the matter is and the response.
A count here is of reports, not of occasions: several reports can tell one happening. Nothing here is a finding until
the reports the paper uses have been read again on the page (plan, task 3, step 7).
"""
import collections
import csv
import glob
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound_common import ACTS, BOOKS, FIELDS, MATTER, NOT_LEADING, PERSON, RESPONDING, RESPONSE, tier  # noqa: E402

ADDED = ["tier", "tier_note", "book_part", "book_chapter", "also", "fixed_penalty", "comparison", "objection_away", "stage",
         "as_read", "lead_note"]
TIERS = ["1", "2", "3", "weak", "none"]
# what the lead may settle on a report after reading the page (evidence/sound/lead-settled.csv, scope "report")
SETTLE_TEXT = ("source_named", "grading_text")            # the footnote as it stands on the page: the tier then follows by rule
SETTLE_CODE = {"tier": TIERS, "act": ACTS, "person_kind": PERSON, "matter": MATTER, "response": RESPONSE}


def settled(root):
    """-> ({(volume, report_no): [row, ...]}, problems) from evidence/sound/lead-settled.csv; rows of scope report and note."""
    path = os.path.join(root, "evidence", "sound", "lead-settled.csv")
    by_report, bad = collections.defaultdict(list), []
    if not os.path.exists(path):
        return by_report, bad
    for r in csv.DictReader(open(path, encoding="utf-8-sig")):
        where = "lead-settled.csv, %s %s %s" % (r["scope"], r["volume"], r["report_no"])
        if r["scope"] == "report":
            if r["field"] not in SETTLE_TEXT and r["field"] not in SETTLE_CODE:
                bad.append("%s: field %r cannot be settled" % (where, r["field"]))
            elif r["field"] in SETTLE_CODE and r["value"] not in SETTLE_CODE[r["field"]]:
                bad.append("%s: %r is not a value of %s" % (where, r["value"], r["field"]))
            if not r["reason"].strip() or not r["read_on"].strip():
                bad.append("%s: a reason and what was read are required" % where)
        elif r["scope"] == "note":
            if not r["value"].strip():
                bad.append("%s: empty note" % where)
        elif r["scope"] != "occasion":
            bad.append("%s: scope is not report, occasion or note" % where)
        if r["scope"] in ("report", "note"):
            by_report[(r["volume"], str(r["report_no"]))].append(r)
    return by_report, bad


def contents(root, volume):
    """-> list of (printed page, part, chapter) change points, in the order of the book."""
    points, part, chapter, pending = [], "", "", None
    for r in csv.DictReader(open(os.path.join(root, "evidence", "sound", "contents-%s.csv" % volume), encoding="utf-8")):
        page = int(r["printed_page"]) if r["printed_page"].strip().isdigit() else None
        if r["level"] == "part":
            pending = r["heading_english"]
            if page is None:
                continue
        if page is None:
            continue
        if pending is not None:
            part, chapter, pending = pending, "", None
        if r["level"] == "chapter":
            chapter = r["heading_english"]
        points.append((page, part, chapter))
    return points


def stages(root):
    """-> list of (volume, first printed page, last printed page, stage) from the page plan."""
    plan = csv.DictReader(open(os.path.join(root, "evidence", "sound", "page-plan.csv"), encoding="utf-8-sig"))
    return [(r["volume"], int(r["first_printed"]), int(r["last_printed"]), r["stage"]) for r in plan if r["stage"] in ("1", "2")]


def stage_of(plan, volume, page):
    return next((st for v, a, b, st in plan if v == volume and a <= page <= b), "")


def place(points, page):
    part = chapter = ""
    for p, a, c in points:
        if p > page:
            break
        part, chapter = a, c
    return part, chapter


def tags(cautions):
    c = cautions or ""
    also = [a for a in ACTS if re.search(r"also:\s*[^.;|]*" + re.escape(a), c)]
    head = c[:160].lower()
    return ";".join(also), "yes" if "fixed penalty" in head else "no", "yes" if "comparison" in head else "no"


def table(rows, row_key, col_key, cols, title, out):
    count = collections.Counter((row_key(o), col_key(o)) for o in rows)
    names = sorted({k[0] for k in count}, key=lambda x: str(x))
    out.append("")
    out.append("**%s**" % title)
    out.append("")
    out.append("| | " + " | ".join(cols) + " | all |")
    out.append("|---|" + "---:|" * (len(cols) + 1))
    for n in names:
        vals = [count[(n, c)] for c in cols]
        out.append("| %s | %s | %d |" % (n, " | ".join(str(v) for v in vals), sum(vals)))


def main():
    root, prefixes = os.path.abspath(sys.argv[1]), sys.argv[2].split(",")
    counts_path = sys.argv[3] if len(sys.argv) > 3 else os.path.join(root, "evidence", "sound", "counts-read1.md")
    sys.stdout.reconfigure(encoding="utf-8")
    sound = os.path.join(root, "evidence", "sound")
    points = {v: contents(root, v) for v in BOOKS}
    plan = stages(root)
    rows, notes = [], []
    lead, lead_bad = settled(root)
    if lead_bad:
        sys.exit("\n".join(lead_bad))
    lead_used, lead_lines = set(), []
    for bf in sorted(glob.glob(os.path.join(sound, "in", "*.json"))):
        name = os.path.basename(bf)[:-5]
        if not re.fullmatch("(%s)\\d\\d" % "|".join(map(re.escape, prefixes)), name):
            continue
        b = json.load(open(bf, encoding="utf-8"))
        merged = os.path.join(sound, "read1", name + ".jsonl")
        if not os.path.exists(merged):
            notes.append("%s: no merged first reading" % name)
            continue
        own = sorted(p["printed_page"] for p in b["pages"] if not p["tail"])
        lines = [json.loads(l) for l in open(merged, encoding="utf-8") if l.strip()]
        seen_pages = {o["printed_page"] for o in lines}
        empty = [p for p in own if p not in seen_pages]
        if empty:
            notes.append("%s (%s): no report begins on printed page(s) %s" % (name, b["volume"], ", ".join(map(str, empty))))
        for o in lines:
            # what the lead settled on the page: the reader's own value is kept in as_read, the reader's file is never changed
            key = (o["volume"], str(o["report_no"]))
            mine, as_read, lead_notes = lead.get(key, []), {}, []
            if mine:
                lead_used.add(key)
            for r in mine:
                if r["scope"] == "report" and r["field"] != "tier":
                    as_read[r["field"]] = o.get(r["field"], "")
                    o[r["field"]] = r["value"]
            t, note = tier(o.get("source_named", ""), o.get("grading_text", "")) if (o["act"] != NOT_LEADING or o.get("grading_text")) else ("", "")
            rule_tier = tier(as_read.get("source_named", o.get("source_named", "")), as_read.get("grading_text", o.get("grading_text", "")))[0] \
                if (o["act"] != NOT_LEADING or o.get("grading_text")) else ""
            for r in mine:
                if r["scope"] == "report" and r["field"] == "tier":
                    t, note = r["value"], "settled by the lead on the page"
            if t != rule_tier:
                as_read["tier"] = rule_tier
            for r in mine:
                if r["scope"] == "report":
                    lead_notes.append("%s settled: %s (read: %s)" % (r["field"], r["reason"], r["read_on"]))
                    lead_lines.append("| %s %s | %s | %s | %s | %s |" % (
                        r["volume"], r["report_no"], r["field"], as_read.get(r["field"], "") or "(none)",
                        r["value"] if r["field"] not in SETTLE_TEXT else "the footnote as printed", r["reason"]))
                else:
                    lead_notes.append(r["value"])
            part, chapter = place(points[o["volume"]], o["printed_page"])
            also, fixed, comp = tags(o["cautions"])
            o.update(tier=t, tier_note=note, book_part=part, book_chapter=chapter, also=also, fixed_penalty=fixed, comparison=comp,
                     stage=stage_of(plan, o["volume"], o["printed_page"]),
                     objection_away="yes" if o["act"] == NOT_LEADING and o["objection_recorded"] == "yes" else "no",
                     as_read=json.dumps(as_read, ensure_ascii=False) if as_read else "", lead_note=" || ".join(lead_notes))
            rows.append(o)
    for key in sorted(set(lead) - lead_used):
        notes.append("lead-settled.csv names a report that is not in the table: %s %s" % key)
    # the same number twice in a volume; jumps in the running numbers
    for v in BOOKS:
        mine = [o for o in rows if o["volume"] == v]
        c = collections.Counter(str(o["report_no"]) for o in mine)
        for k, n in sorted(c.items()):
            if n > 1:
                notes.append("%s: report %s is logged %d times (batches %s)" % (v, k, n, ", ".join(o["batch"] for o in mine if str(o["report_no"]) == k)))
        plain = sorted((o["printed_page"], int(o["report_no"])) for o in mine if re.fullmatch(r"\d+", str(o["report_no"])))
        for (p1, a), (p2, b2) in zip(plain, plain[1:]):
            if b2 != a + 1 and p2 - p1 <= 1:
                notes.append("%s: the numbers jump from %d (p. %d) to %d (p. %d)" % (v, a, p1, b2, p2))
    with open(os.path.join(root, "evidence", "sound-leading.csv"), "w", encoding="utf-8-sig", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=FIELDS + ADDED)
        w.writeheader()
        for o in rows:
            w.writerow({f: o.get(f, "") for f in FIELDS + ADDED})
    acts = [o for o in rows if o["act"] != NOT_LEADING]
    ruling = [o for o in acts if o["while_caliph"] != "no"]
    out = ["# Module S, first reading: counts of reports", "",
           "Made by `method/scripts/build_sound_table.py` from `evidence/sound/read1/`. **Counts of reports, not of occasions, and not findings:** "
           "the reader's line has not yet been read again on the page, and several reports can tell one happening.", "",
           "Reports logged: %d (Umar volume %d, Uthman volume %d). Acts of leading: %d, of which while caliph or undated: %d. "
           "Objections made away from the caliph: %d. Reports tagged as a comparison: %d." % (
               len(rows), sum(o["volume"] == "umar" for o in rows), sum(o["volume"] == "uthman" for o in rows), len(acts), len(ruling),
               sum(o["objection_away"] == "yes" for o in rows), sum(o["comparison"] == "yes" for o in rows))]
    table(rows, lambda o: "%s volume, stage %s" % (o["volume"], o["stage"]), lambda o: "act" if o["act"] != NOT_LEADING else "not an act",
          ["act", "not an act"], "Reports logged, by volume and stage of the reading", out)
    table(ruling, lambda o: o["caliph"], lambda o: o["tier"], TIERS, "Acts of leading while caliph or undated, by caliph and tier", out)
    for st in ("1", "2"):
        table([o for o in ruling if o["stage"] == st], lambda o: o["caliph"], lambda o: o["tier"], TIERS,
              "The same, stage %s only" % st, out)
    for cal in ("Umar", "Uthman"):
        table([o for o in ruling if o["caliph"] == cal], lambda o: o["act"], lambda o: o["tier"], TIERS, "%s: act by tier" % cal, out)
    resp = [o for o in ruling if o["act"] == RESPONDING]
    for cal in ("Umar", "Uthman"):
        mine = [o for o in resp if o["caliph"] == cal]
        table(mine, lambda o: "%s / %s" % (o["person_kind"], o["matter"]), lambda o: o["response"], RESPONSE,
              "%s: responses, all tiers (%d; with a fixed penalty %d)" % (cal, len(mine), sum(o["fixed_penalty"] == "yes" for o in mine)), out)
        strong = [o for o in mine if o["tier"] in ("1", "2")]
        table(strong, lambda o: "%s / %s" % (o["person_kind"], o["matter"]), lambda o: o["response"], RESPONSE,
              "%s: responses, tiers 1 and 2 only (%d)" % (cal, len(strong)), out)
    table(ruling, lambda o: o["caliph"], lambda o: o["objection_recorded"], ["yes", "no"], "An objection is recorded in the report, by caliph (acts)", out)
    changed = [o for o in rows if o["as_read"]]
    was = collections.Counter((o["caliph"], json.loads(o["as_read"] or "{}").get("tier", o["tier"])) for o in ruling)
    now = collections.Counter((o["caliph"], o["tier"]) for o in ruling)
    out += ["", "## Settled by the lead on the page", "",
            "File: `evidence/sound/lead-settled.csv`. A reader's own file is never changed; the value the reader logged is kept in the column "
            "`as_read`, and the reason in `lead_note`. Reports with a value settled: %d. Reports that carry a note only: %d." % (
                len(changed), sum(bool(o["lead_note"]) and not o["as_read"] for o in rows)), "",
            "Acts of leading while caliph or undated, by tier, as the readers' copies gave it by rule and as settled:", "",
            "| | " + " | ".join(TIERS) + " |", "|---|" + "---:|" * len(TIERS)]
    for cal in ("Umar", "Uthman"):
        out.append("| %s, by rule | %s |" % (cal, " | ".join(str(was[(cal, t)]) for t in TIERS)))
        out.append("| %s, settled | %s |" % (cal, " | ".join(str(now[(cal, t)]) for t in TIERS)))
    out += ["", "| report | field | as read | settled | reason |", "|---|---|---|---|---|"] + lead_lines
    out += ["", "## To look at", ""] + (["- " + n for n in notes] or ["Nothing."])
    with open(counts_path, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(out) + "\n")
    print("\n".join(out))


if __name__ == "__main__":
    main()
