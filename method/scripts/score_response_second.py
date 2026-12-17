"""Compare two readings of the same batches of module R. No AI involved.

Usage:  python -I method/scripts/score_response_second.py <folder of first readings> <folder of second readings> <report.md> [<batch> ...]

Both folders hold checked, joined outputs (Rnn.jsonl, written by validate_response.py --merge). Every batch of
module R present in both is compared, or only the batches named. The report gives, for the events read twice:
  - whether an event holds an encounter at all (share agreeing, Cohen's kappa);
  - the encounters each reading found, and how many could be paired;
  - on the paired encounters: the kind of person, the matter, the response, the fixed penalty, who brought the matter;
  - for each event, the response that stands latest in the list (needs no pairing);
  - the quotations found exactly, nearly, or not at all;
  - every disagreement, listed for reading.
All of it twice: on the encounters as the readers wrote them, and with the tellings of one exchange joined, which
is the unit the tables count (the occasion).
It draws up no count by caliph: it measures the readers, not the two men.

Pairing. Two encounters of one event, one from each reading, are paired when they are of the same caliph and share a
row and name the same person (a name word in common); then, among what is left, when they are of the same caliph and
share a row. Pairs that share more rows are made first.

Joining the tellings (collapse). Within one event and one reading, encounters of the same caliph that carry the same
occasion key, name the same person in the same words and have the same kind of matter are one exchange told more
than once: they are joined, with the rows of all of them and the codes of the telling whose response stands latest
in the list. (Until 29 Nov 2026 a name word in common was enough, and the kind of matter was not asked for; the trial
of the settled sheet showed that this joined a man with the people round him. The pilot's report was made with the
earlier rule.)
"""
import collections
import json
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from response_common import RESPONSE  # noqa: E402

STOP = {"the", "of", "a", "an", "ibn", "bin", "bint", "abu", "abi", "umm", "al", "people", "men", "man", "group", "delegation",
        "some", "and", "from", "his", "their", "who", "one", "certain", "other", "others"}
RANK = {r: i for i, r in enumerate(RESPONSE)}
RANK["no response reported"] = -1
GENTLER = ("accepts and changes", "explains or persuades", "lets pass or pardons")
FIRMER = ("rebukes", "penalises or exiles", "removes from office")
FIELDS = ("person_kind", "matter", "response", "fixed_penalty", "while_caliph", "brought_by_kind")


def name_words(s):
    return {w for w in re.sub(r"[^a-z]+", " ", s.lower().replace("'", "")).split() if w not in STOP and len(w) >= 3}


def same_name(a, b):
    return any(min(len(x), len(y)) >= 4 and (x.startswith(y) or y.startswith(x)) for x in name_words(a) for y in name_words(b))


def same_person(a, b):
    """The same person inside one reading: the two names are the same words (capitals and stops apart), or reduce to the
    same name words. A name word in common is not enough: 'the people gathered round Kumayl' are not Kumayl."""
    plain = lambda s: re.sub(r"[^a-z]+", " ", s.lower().replace("'", "")).split()
    wa, wb = name_words(a), name_words(b)
    return plain(a) == plain(b) or (bool(wa) and wa == wb)


def same_exchange(e, x):
    """Two encounters of one event and one reading that are tellings of one exchange: step 1 of
    method/response-occasions-rule.md. Same caliph, same occasion key, same person, same kind of matter."""
    return e["caliph"] == x["caliph"] and e["occasion_key"] == x["occasion_key"] and e["matter"] == x["matter"] and same_person(e["person"], x["person"])


def align(A, B):
    """-> (pairs [(index in A, index in B)], indices only in A, indices only in B)"""
    pairs, used_a, used_b = [], set(), set()
    shared = lambda i, j: len(set(A[i]["rows"]) & set(B[j]["rows"])) if A[i]["caliph"] == B[j]["caliph"] else 0
    for named in (True, False):
        cand = sorted((-shared(i, j), i, j) for i in range(len(A)) for j in range(len(B))
                      if i not in used_a and j not in used_b and shared(i, j) and (not named or same_name(A[i]["person"], B[j]["person"])))
        for _, i, j in cand:
            if i not in used_a and j not in used_b:
                pairs.append((i, j))
                used_a.add(i)
                used_b.add(j)
    return sorted(pairs), [i for i in range(len(A)) if i not in used_a], [j for j in range(len(B)) if j not in used_b]


def collapse(encs):
    """Join the tellings of one exchange: same caliph, same occasion key, same person, same kind of matter. Order of first appearance."""
    clusters = []
    for e in encs:
        for c in clusters:
            if any(same_exchange(e, x) for x in c):
                c.append(e)
                break
        else:
            clusters.append([e])
    out = []
    for c in clusters:
        top = max(c, key=lambda e: RANK[e["response"]])      # the first of equals: order of the reader's lines
        d = dict(top)
        d["rows"] = sorted({r for e in c for r in e["rows"]})
        d["tellings"] = len(c)
        out.append(d)
    return out


def latest(encs):
    """The response of an event that stands latest in the list; an answer not reported ranks below every answer."""
    if not encs:
        return "no encounter"
    return max((e["response"] for e in encs), key=lambda r: RANK[r])


def agreement(pairs):
    """-> (share of pairs alike, Cohen's kappa or None)"""
    n = len(pairs)
    if not n:
        return None, None
    po = sum(a == b for a, b in pairs) / n
    ca, cb = collections.Counter(a for a, _ in pairs), collections.Counter(b for _, b in pairs)
    pe = sum(ca[k] * cb[k] for k in set(ca) | set(cb)) / (n * n)
    return po, (None if pe >= 1 else (po - pe) / (1 - pe))


def group(response):
    return "gentler" if response in GENTLER else "firmer" if response in FIRMER else "apart"


def load(path):
    with open(path, encoding="utf-8-sig") as fh:
        return {o["item"]: o for o in (json.loads(x) for x in fh if x.strip())}


def fmt(pairs):
    po, k = agreement(pairs)
    if po is None:
        return "no pairs"
    return "%d of %d (%.0f%%)%s" % (sum(a == b for a, b in pairs), len(pairs), 100 * po, "" if k is None else ", kappa %.2f" % k)


def measure(events, change=lambda encs: encs):
    """events: [(item, event id, encounters of reading 1, of reading 2)] -> (pairs by field, counts, differences)"""
    P, n, diffs = collections.defaultdict(list), collections.Counter(), []
    for item, eid, a, c in events:
        a, c = change(a), change(c)
        n["events"] += 1
        n["encounters 1"] += len(a)
        n["encounters 2"] += len(c)
        P["event holds an encounter"].append((bool(a), bool(c)))
        P["latest response of the event"].append((latest(a), latest(c)))
        if latest(a) != latest(c):
            diffs.append((item, eid, "latest response of the event", latest(a), latest(c), ""))
        pairs, oa, ob = align(a, c)
        n["paired"] += len(pairs)
        n["only 1"] += len(oa)
        n["only 2"] += len(ob)
        for i in oa:
            diffs.append((item, eid, "only in reading 1", a[i]["person"], "", a[i]["summary"]))
        for j in ob:
            diffs.append((item, eid, "only in reading 2", "", c[j]["person"], c[j]["summary"]))
        for i, j in pairs:
            for f in FIELDS:
                P[f].append((a[i][f], c[j][f]))
                if a[i][f] != c[j][f]:
                    diffs.append((item, eid, f, a[i][f], c[j][f], a[i]["person"] + " / " + a[i]["summary"]))
            P["response, in three groups"].append((group(a[i]["response"]), group(c[j]["response"])))
            P["situation"].append((a[i]["person_kind"] + " / " + a[i]["matter"], c[j]["person_kind"] + " / " + c[j]["matter"]))
    return P, n, diffs


def block(P, n):
    L = ["| Measure | Agreement |", "|---|---|",
         "| Events read by both | %d |" % n["events"],
         "| An event holds an encounter or not | %s |" % fmt(P["event holds an encounter"]),
         "| Encounters found: reading 1, reading 2 | %d, %d |" % (n["encounters 1"], n["encounters 2"]),
         "| Encounters paired | %d (%.0f%% of reading 1, %.0f%% of reading 2) |" % (
             n["paired"], 100 * n["paired"] / max(1, n["encounters 1"]), 100 * n["paired"] / max(1, n["encounters 2"])),
         "| Only in reading 1, only in reading 2 | %d, %d |" % (n["only 1"], n["only 2"])]
    for f, label in (("person_kind", "Paired: the kind of person"), ("matter", "Paired: the matter"),
                     ("situation", "Paired: the situation (kind of person and matter together)"),
                     ("response", "Paired: the response"), ("response, in three groups", "Paired: the response in three groups (gentler, firmer, apart)"),
                     ("fixed_penalty", "Paired: fixed penalty or not"), ("while_caliph", "Paired: while caliph"),
                     ("brought_by_kind", "Paired: who brought the matter (kind, or none)"),
                     ("latest response of the event", "Per event: the response latest in the list (no pairing needed)")):
        L.append("| %s | %s |" % (label, fmt(P[f])))
    return L


def batches_in(d1, d2, only=None):
    """The batches of module R (Rnn.jsonl) present in both folders; `only` narrows them to a given list."""
    found = sorted(f[:-6] for f in os.listdir(d1) if re.match(r"^R\d+\.jsonl$", f) and os.path.exists(os.path.join(d2, f)))
    return [b for b in found if not only or b in only]


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    d1, d2, report = sys.argv[1], sys.argv[2], sys.argv[3]
    batches = batches_in(d1, d2, sys.argv[4:])
    if not batches:
        sys.exit("no batch is present in both folders")
    events, quotes = [], [collections.Counter(), collections.Counter()]
    for b in batches:
        r1, r2 = load(os.path.join(d1, b + ".jsonl")), load(os.path.join(d2, b + ".jsonl"))
        for item in r1:
            if item in r2:
                events.append((item, r1[item]["event_id"], r1[item]["encounters"], r2[item]["encounters"]))
                for k, encs in enumerate((r1[item]["encounters"], r2[item]["encounters"])):
                    for e in encs:
                        quotes[k][e["quote_status"]] += 1
    P, n, diffs = measure(events)
    Pj, nj, diffs_j = measure(events, collapse)
    L = ["# Module R: two readings of the same batches compared", "",
         "Built by `method/scripts/score_response_second.py`. Batches: %s. This measures the readers; it holds no count by caliph." % ", ".join(batches), "",
         "## With the tellings of one exchange joined (the unit the tables count)", ""] + block(Pj, nj)
    L += ["", "## On the encounters as the readers wrote them", ""] + block(P, n)
    for k in (0, 1):
        q = quotes[k]
        L.append("| Quotations, reading %d: exact, near, not found | %d, %d, %d |" % (k + 1, q["exact"], q["near"], q["not found"]))
    L += ["", "## Where the two readings differ (tellings joined)", "", "| Item | Event | Field | Reading 1 | Reading 2 | The encounter |", "|---|---|---|---|---|---|"]
    for d in diffs_j:
        L.append("| " + " | ".join(str(x).replace("|", "/") for x in d) + " |")
    os.makedirs(os.path.dirname(os.path.abspath(report)), exist_ok=True)
    with open(report, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L[4:4 + 2 * 18 + 6]))
    print("differences listed: %d | written: %s" % (len(diffs_j), report))


if __name__ == "__main__":
    main()
