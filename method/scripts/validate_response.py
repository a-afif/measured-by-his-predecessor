"""Check a reader's output for one batch of module R against the batch, and join its parts. No AI involved.

Usage:  python -I method/scripts/validate_response.py <in/Rnn.jsonl> <part file> [<part file> ...] [--merge <out.jsonl>]

An error fails the batch (exit 1): a line that is not JSON, an item missing, unknown, out of order or written twice, a
field missing, a value outside its list, a row that is not of the event. Nothing is written then.

A quotation is not an error of the batch. Each is looked for in the passage of the row it names, then in the other
rows of the event, and marked:
  exact       found word for word (vowel marks, hamzas and punctuation set aside)
  near        not found word for word, but a run of words of the passage is at least 85% the same; the words of the
              passage are kept beside it (quote_found) with the likeness (quote_similarity)
  not found   neither
With --merge, the checked lines are written as one file, each with its event id; a reader's own file is not changed.
"""
import difflib
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import corpus  # noqa: E402
from response_common import ENCOUNTER_FIELDS, MATTER, PERSON, RESPONSE  # noqa: E402

NEAR = 0.85
KEY = re.compile(r"^[a-z0-9]+(-[a-z0-9]+)*$")
PENALTY = "penalises or exiles"


def _words(text):
    """[(normalised word, index of the token it comes from)] and the tokens of the text."""
    tokens = text.split()
    out = []
    for i, t in enumerate(tokens):
        for w in corpus.norm(t).split():
            out.append((w, i))
    return out, tokens


def find_quote(quote, text):
    """-> (status, the words of the text, likeness). status: exact | near | not found."""
    q = corpus.norm(quote or "").split()
    if not q:
        return "not found", "", 0.0
    nw, tokens = _words(text)
    words = [w for w, _ in nw]
    n = len(q)
    span = lambda a, b: " ".join(tokens[nw[a][1]:nw[b - 1][1] + 1])
    for a in range(len(words) - n + 1):
        if words[a:a + n] == q:
            return "exact", span(a, a + n), 1.0
    best = (0.0, 0, 0)
    have = set(q)
    for size in (n, n - 1, n + 1, n - 2, n + 2):
        if size < 1 or size > len(words):
            continue
        for a in range(len(words) - size + 1):
            win = words[a:a + size]
            if len(have.intersection(win)) * 2 < n:        # cannot reach the mark
                continue
            r = difflib.SequenceMatcher(None, q, win, autojunk=False).ratio()
            if r > best[0]:
                best = (r, a, a + size)
    if best[0] >= NEAR:
        return "near", span(best[1], best[2]), round(best[0], 3)
    return "not found", "", round(best[0], 3)


def check(batch_items, lines, caliphs=("Umar", "Uthman")):
    """-> (errors, warnings, merged lines in the order of the batch). `caliphs`: the values allowed in the field caliph
    (the two tokens' letters in the masking test)."""
    errs, warns = [], []
    want = [it["item"] for it in batch_items]
    by_item = {it["item"]: it for it in batch_items}
    seen, order = {}, []
    for o in lines:
        item = o.get("item") if isinstance(o, dict) else None
        if item not in by_item:
            errs.append("unknown item %r" % (item,))
            continue
        if item in seen:
            errs.append("%s is written twice" % item)
            continue
        seen[item] = o
        order.append(item)
    missing = [i for i in want if i not in seen]
    if missing:
        errs.append("missing: " + ", ".join(missing))
    if order != [i for i in want if i in seen]:
        errs.append("the items are out of order")
    merged = []
    for item in want:
        o = seen.get(item)
        if o is None:
            continue
        it = by_item[item]
        text = {r["row_id"]: r["arabic_text"] for r in it["reports"]}
        encs = o.get("encounters")
        if not isinstance(encs, list):
            errs.append("%s: encounters must be a list" % item)
            continue
        if not isinstance(o.get("cautions"), str):
            errs.append("%s: cautions must be a text (it may be empty)" % item)
        if not encs and not str(o.get("why_none") or "").strip():
            errs.append("%s: no encounter and no reason in why_none" % item)
        out_encs = []
        for k, e in enumerate(encs, 1):
            tag = "%s, encounter %d" % (item, k)
            if not isinstance(e, dict):
                errs.append("%s: is not an object" % tag)
                continue
            lack = [f for f in ENCOUNTER_FIELDS if f not in e]
            if lack:
                errs.append("%s: field missing: %s" % (tag, ", ".join(lack)))
                continue
            for f, allowed in (("caliph", tuple(caliphs)), ("while_caliph", ("yes", "no", "unclear")), ("person_kind", PERSON),
                               ("matter", MATTER), ("response", RESPONSE), ("fixed_penalty", ("yes", "no"))):
                if e[f] not in allowed:
                    errs.append("%s: %s = %r is not an allowed value" % (tag, f, e[f]))
            for f in ("person", "summary", "key_quote_translation", "key_quote_arabic"):
                if not isinstance(e[f], str) or not e[f].strip():
                    errs.append("%s: %s is empty" % (tag, f))
            by, kind = e["brought_by"], e["brought_by_kind"]
            if not isinstance(by, str) or kind not in PERSON + [""]:
                errs.append("%s: brought_by_kind = %r is not an allowed value" % (tag, kind))
            elif bool(by.strip()) != bool(kind):
                errs.append("%s: brought_by and brought_by_kind must both be filled or both be empty" % tag)
            rows = e["rows"]
            if not isinstance(rows, list) or not rows or not all(isinstance(r, str) for r in rows):
                errs.append("%s: rows must be a list of row ids, at least one" % tag)
                continue
            bad = [r for r in rows if r not in text]
            if bad:
                errs.append("%s: not a row of this event: %s (its rows: %s)" % (tag, ", ".join(bad), ", ".join(text)))
                continue
            if e["key_quote_row"] not in rows:
                errs.append("%s: key_quote_row %r is not among the rows of the encounter" % (tag, e["key_quote_row"]))
                continue
            if not isinstance(e["occasion_key"], str) or not KEY.match(e["occasion_key"]):
                errs.append("%s: occasion_key %r must be lower-case words joined by hyphens" % (tag, e["occasion_key"]))
            d = dict(e)
            quote = e["key_quote_arabic"] if isinstance(e["key_quote_arabic"], str) else ""
            tries = [e["key_quote_row"]] + [r for r in rows if r != e["key_quote_row"]] + [r for r in text if r not in rows]
            results = [(r,) + find_quote(quote, text[r]) for r in tries]
            hit = next((x for x in results if x[1] == "exact"), None) or max(results, key=lambda x: (x[1] == "near", x[3]))
            d["quote_status"] = hit[1]
            if hit[1] != "not found":
                if hit[0] != e["key_quote_row"]:
                    d["key_quote_row_as_read"] = e["key_quote_row"]
                    d["key_quote_row"] = hit[0]
                    if hit[0] not in rows:
                        warns.append("%s: the quotation stands in %s, which the encounter does not list" % (tag, hit[0]))
                if hit[1] == "near":
                    d["quote_found"], d["quote_similarity"] = hit[2], hit[3]
            n = len(corpus.norm(quote).split())
            if not 4 <= n <= 30:
                warns.append("%s: the quotation has %d words (the sheet asks for 6 to 30)" % (tag, n))
            if len(str(e["summary"]).split()) > 45:
                warns.append("%s: the summary has %d words (the sheet allows 45)" % (tag, len(str(e["summary"]).split())))
            if e["fixed_penalty"] == "yes" and e["response"] != PENALTY:
                warns.append("%s: fixed penalty marked, but the response is %r" % (tag, e["response"]))
            if e["while_caliph"] == "no":
                warns.append("%s: listed although not while caliph" % tag)
            out_encs.append(d)
        merged.append({"item": item, "event_id": it["event_id"], "encounters": out_encs,
                       "why_none": str(o.get("why_none") or ""), "cautions": o.get("cautions") if isinstance(o.get("cautions"), str) else ""})
    return errs, warns, merged


def load(path):
    out = []
    with open(path, encoding="utf-8-sig") as fh:
        for n, line in enumerate(fh, 1):
            line = line.strip()
            if not line:
                continue
            try:
                out.append(json.loads(line))
            except ValueError as e:
                sys.exit("%s, line %d is not valid JSON: %s" % (os.path.basename(path), n, e))
    return out


def tally(merged):
    c = {"exact": 0, "near": 0, "not found": 0}
    for m in merged:
        for e in m["encounters"]:
            c[e["quote_status"]] += 1
    return c


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    args = sys.argv[1:]
    merge = None
    if "--merge" in args:
        i = args.index("--merge")
        merge = args[i + 1]
        args = args[:i] + args[i + 2:]
    if len(args) < 2:
        sys.exit(__doc__)
    batch = load(args[0])
    lines = [o for p in args[1:] for o in load(p)]
    errs, warns, merged = check(batch, lines)
    for w in warns:
        print(" ~", w)
    if errs:
        print("%d error(s):" % len(errs))
        for e in errs[:80]:
            print(" -", e)
        sys.exit(1)
    c = tally(merged)
    n_enc = sum(len(m["encounters"]) for m in merged)
    if merge:
        os.makedirs(os.path.dirname(os.path.abspath(merge)), exist_ok=True)
        with open(merge, "w", encoding="utf-8", newline="\n") as fh:
            for m in merged:
                fh.write(json.dumps(m, ensure_ascii=False) + "\n")
    print("OK: %d events | with an encounter %d | encounters %d | quotations exact %d, near %d, not found %d | warnings %d" % (
        len(merged), sum(1 for m in merged if m["encounters"]), n_enc, c["exact"], c["near"], c["not found"], len(warns)))


if __name__ == "__main__":
    main()
