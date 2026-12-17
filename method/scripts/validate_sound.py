"""Check a reader's output for module S against its batch, and join its parts into one file.

Usage:  python -I method/scripts/validate_sound.py <root> <batch file> <output file> [<output file> ...] [--merge <merged file>]
                                                    [--corrections <file>]   (default: <root>/evidence/sound/report-corrections.csv)

Give the part files in the order of the parts. With --merge the accepted lines are written to <merged file>, in the
order of the book, if there is no error.

Errors (the output is not accepted): a line that is not a JSON object with exactly the fields of the sheet; a value
outside a closed list; a page that is not in the batch; a report number given twice.
Dropped (reported, not an error): a line whose report begins on a tail page. The sheet forbids it; the report is read
with the batch that owns that page.
Put right in form (reported, not an error): an occasion key with capitals, apostrophes or spaces; a value of a closed
list written without its article or in another case ("petitioner" for "a petitioner"); a report number the book
misprints, where <root>/evidence/sound/report-corrections.csv gives the number it stands for (columns: batch,
printed_page, report_no_printed, occurrence, report_no, reason). Nothing else is altered.
Warnings (to look at again): a quotation of which no long run of letters is found in the OCR text of its page or the
next page (the OCR text is imperfect, so this is not proof of a mistake); a jump in the report numbers inside a run of
pages (a report may have been passed over); an own page on which no report begins.
"""
import collections
import csv
import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound_common import ACTS, FIELDS, MATTER, NOT_LEADING, PERSON, RESPONDING, RESPONSE, SHORT_FIELDS, letters, ocr_pages  # noqa: E402

REPORT_NO = re.compile(r"\d+(\.\d+)?\+*")
ARTICLE = re.compile(r"^(an?|the)\s+", re.I)


def repair(o, notes, tag):
    """Slips of form only, put right and reported: an occasion key with capitals, apostrophes or spaces; a value of
    a closed list written without its article or in another case. Nothing else is touched."""
    if o.get("act") != NOT_LEADING and isinstance(o.get("occasion_key"), str):
        key = re.sub(r"[^a-z0-9]+", "-", o["occasion_key"].lower().replace("'", "").replace("’", "").replace("‘", "")).strip("-")
        if key and key != o["occasion_key"]:
            notes.append("%s: occasion_key %r written as %r" % (tag, o["occasion_key"], key))
            o["occasion_key"] = key
    if o.get("act") == NOT_LEADING and o.get("objection_recorded") == "":
        o["objection_recorded"] = "no"      # left empty on the full line of a comparison: no objection is recorded
        notes.append("%s: objection_recorded was empty on a report that is not an act; read as 'no'" % tag)
    for field, allowed in (("act", ACTS), ("person_kind", PERSON), ("matter", MATTER), ("response", RESPONSE)):
        v = o.get(field)
        if isinstance(v, str) and v and v not in allowed:
            bare = ARTICLE.sub("", v.strip()).lower()
            hits = [a for a in allowed if ARTICLE.sub("", a).lower() == bare]
            if len(hits) == 1:
                notes.append("%s: %s %r written as %r" % (tag, field, v, hits[0]))
                o[field] = hits[0]


def matched(quote, hay):
    """True if a long run of the quotation's letters stands in the OCR letters."""
    q = letters(quote)
    if len(q) < 8:
        return True
    sm = difflib.SequenceMatcher(None, q, hay, autojunk=False)
    longest = sm.find_longest_match(0, len(q), 0, len(hay)).size
    if longest >= min(len(q), 14):
        return True
    return sum(b.size for b in sm.get_matching_blocks() if b.size >= 6) >= 0.5 * len(q)


def main():
    args = sys.argv[1:]
    merge = None
    if "--merge" in args:
        i = args.index("--merge")
        merge = args[i + 1]
        del args[i:i + 2]
    cpath = None
    if "--corrections" in args:
        i = args.index("--corrections")
        cpath = args[i + 1]
        del args[i:i + 2]
    root, batch_file, out_files = args[0], args[1], args[2:]
    sys.stdout.reconfigure(encoding="utf-8")
    batch = json.load(open(batch_file, encoding="utf-8"))
    own = {p["pdf_page"]: p["printed_page"] for p in batch["pages"] if not p.get("tail")}
    tails = {p["pdf_page"] for p in batch["pages"] if p.get("tail")}
    ocr = ocr_pages(root, batch["volume"])
    errors, warnings, dropped, repaired, seen, kept, n, lead, away = [], [], [], [], set(), [], 0, 0, 0
    corrections, met = {}, collections.Counter()
    cpath = cpath or os.path.join(root, "evidence", "sound", "report-corrections.csv")
    if os.path.exists(cpath):
        for r in csv.DictReader(open(cpath, encoding="utf-8-sig")):
            if r["batch"] == batch["batch"]:
                corrections[(r["printed_page"].strip(), r["report_no_printed"].strip(), int(r["occurrence"]))] = (r["report_no"].strip(), r["reason"])
    for out_file in out_files:
        for ln, line in enumerate(open(out_file, encoding="utf-8"), 1):
            if not line.strip():
                continue
            n += 1
            where = "%s line %d" % (os.path.basename(out_file), ln)
            try:
                o = json.loads(line)
            except ValueError as e:
                errors.append("%s: not JSON (%s)" % (where, e))
                continue
            tag = "%s (report %s)" % (where, o.get("report_no") if isinstance(o, dict) else "?")
            if isinstance(o, dict) and o.get("act") == NOT_LEADING and all(f in o for f in SHORT_FIELDS) and all(f in FIELDS for f in o):
                # the short line of a report that is not an act: the fields left out are empty
                for f in FIELDS:
                    o.setdefault(f, "no" if f == "objection_recorded" else "")
            if not isinstance(o, dict) or sorted(o) != sorted(FIELDS):
                miss = [f for f in FIELDS if f not in o] if isinstance(o, dict) else FIELDS
                extra = [f for f in o if f not in FIELDS] if isinstance(o, dict) else []
                errors.append("%s: fields differ from the sheet; missing %s, not expected %s" % (tag, miss, extra))
                continue
            if o["pdf_page"] in tails and o["pdf_page"] not in own:
                dropped.append("%s: begins on tail page %s" % (tag, o["pdf_page"]))
                continue
            repair(o, repaired, tag)
            printed = (str(o["printed_page"]).strip(), str(o["report_no"]).strip())
            met[printed] += 1
            fix = corrections.get(printed + (met[printed],))
            if fix:
                # a misprinted number, put right from the table of corrections
                repaired.append("%s: report-corrections.csv: read as %s (%s)" % (tag, fix[0], fix[1]))
                o["report_no"] = fix[0]
            if o["batch"] != batch["batch"] or o["volume"] != batch["volume"]:
                errors.append("%s: batch or volume is not that of the batch file" % tag)
            if o["pdf_page"] not in own:
                errors.append("%s: pdf_page %s is not one of the batch's own pages" % (tag, o["pdf_page"]))
            elif own[o["pdf_page"]] != o["printed_page"]:
                errors.append("%s: printed_page %s does not go with pdf_page %s" % (tag, o["printed_page"], o["pdf_page"]))
            no = str(o["report_no"])
            marked = re.fullmatch(r"(\d+)\s*(?:\([^)]*\)|[ء-ي](?:\s*-\s*\d+)?)", no)
            if marked:
                # the book prints a number a second time with a letter beside it, in brackets or not (an added report)
                no = marked.group(1) + "+"
                repaired.append("%s: the number is printed with a mark beside it; written as %s" % (tag, no))
                o["report_no"] = no
            if not REPORT_NO.fullmatch(no):
                errors.append("%s: report_no must be digits (277.1 for a chapter's own numbering, + for an unnumbered passage)" % tag)
            if no.endswith("+") and no in seen:
                # several unnumbered passages after one numbered report: told apart by a further +
                while no in seen:
                    no += "+"
                repaired.append("%s: a second unnumbered passage after the same report; numbered %s" % (tag, no))
                o["report_no"] = no
            if no in seen:
                errors.append("%s: report_no given twice" % tag)
            seen.add(no)
            if o["caliph"] not in ("Umar", "Uthman"):
                errors.append("%s: caliph" % tag)
            if o["act"] not in ACTS:
                errors.append("%s: act %r is not in list A" % (tag, o["act"]))
                continue
            if o["objection_recorded"] not in ("yes", "no"):
                errors.append("%s: objection_recorded" % tag)
            if not str(o["summary"]).strip():
                errors.append("%s: summary is empty" % tag)
            kept.append(o)
            if o["act"] == NOT_LEADING:
                if o["objection_recorded"] == "yes":
                    away += 1
                    if not str(o["objector"]).strip() or not str(o["quote_arabic"]).strip() or not str(o["grading_text"]).strip():
                        errors.append("%s: an objection made away from the caliph needs objector, quote_arabic and grading_text" % tag)
                continue
            lead += 1
            if o["while_caliph"] not in ("yes", "no", "unclear"):
                errors.append("%s: while_caliph" % tag)
            resp = o["act"] == RESPONDING
            for field, allowed in (("person_kind", PERSON), ("matter", MATTER), ("response", RESPONSE)):
                if resp and o[field] not in allowed:
                    errors.append("%s: %s %r is not in its list" % (tag, field, o[field]))
                if not resp and o[field] != "":
                    errors.append("%s: %s must be empty unless the act is the response to a person" % (tag, field))
            if o["objection_recorded"] == "yes" and not str(o["objector"]).strip():
                errors.append("%s: objector is empty" % tag)
            if not str(o["grading_text"]).strip():
                errors.append("%s: grading_text is empty (write none if the footnote gives no judgement)" % tag)
            if not re.fullmatch(r"[a-z0-9]+(-[a-z0-9]+)*", str(o["occasion_key"])):
                errors.append("%s: occasion_key must be lower-case words joined by hyphens" % tag)
            q = str(o["quote_arabic"])
            if not q.strip():
                errors.append("%s: quote_arabic is empty" % tag)
            elif len(q.split()) > 45:
                errors.append("%s: quote_arabic is longer than asked" % tag)
            elif o["pdf_page"] in own:
                hay = "".join(letters(ocr.get(p, "")) + "#" + letters("\n".join(x[::-1] for x in ocr.get(p, "").splitlines())) + "#"
                              for p in (o["pdf_page"], o["pdf_page"] + 1))
                if not matched(q, hay):
                    warnings.append("%s: the quotation was not matched in the OCR text of PDF page %s or the next" % (tag, o["pdf_page"]))
    # coverage: numbers that jump inside a run of consecutive pages, own pages with no report
    plain = sorted((o["pdf_page"], int(o["report_no"])) for o in kept if re.fullmatch(r"\d+", str(o["report_no"])) and isinstance(o["pdf_page"], int))
    for (p1, a), (p2, b) in zip(plain, plain[1:]):
        if b != a + 1 and all(p in own for p in range(p1, p2 + 1)):
            warnings.append("report numbers jump from %d (PDF p. %d) to %d (PDF p. %d)" % (a, p1, b, p2))
    with_report = {o["pdf_page"] for o in kept}
    empty = [p for p in sorted(own) if p not in with_report]
    if empty:
        warnings.append("no report begins on PDF page(s) %s: a long report may run across, or a page was passed over" % ", ".join(str(p) for p in empty))
    print("lines %d | kept %d | acts of leading %d | objections away from the caliph %d | errors %d | dropped %d | put right in form %d | warnings %d" % (
        n, len(kept), lead, away, len(errors), len(dropped), len(repaired), len(warnings)))
    for e in errors:
        print("ERROR  ", e)
    for d in dropped:
        print("DROPPED", d)
    for r in repaired:
        print("FORM   ", r)
    for w in warnings:
        print("WARNING", w)
    if merge and not errors:
        with open(merge, "w", encoding="utf-8", newline="\n") as fh:
            for o in kept:
                fh.write(json.dumps({f: o[f] for f in FIELDS}, ensure_ascii=False) + "\n")
        print("merged:", merge)
    sys.exit(1 if errors else 0)


if __name__ == "__main__":
    main()
