"""From the encounters of module R to occasions: the rule of method/response-occasions-rule.md, as code. No AI involved.

  tellings      the encounters of the first reading that are counted at all, each with the ways of counting of its rows
  within_event  step 1: tellings of one exchange inside one event make one entry
  close         step 2: entries that a joining reading says tell one exchange make one occasion
  codes         step 3: the response and the situation of an occasion in one way of counting

Ids. A telling is T0001, T0002 ... over every encounter of the first reading in the order of the batches, kept or not,
so that an id never changes when an encounter is settled. An entry is JU001 ... (Umar) or JT001 ... (Uthman).
An occasion is OU001 ... or OT001 ....
"""
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from response_common import RESPONSE            # noqa: E402
from score_response_second import group, same_exchange  # noqa: E402
from ways import ways as ways_of                 # noqa: E402

RANK = {r: i for i, r in enumerate(RESPONSE)}
RANK["no response reported"] = -1
LETTER = {"Umar": "U", "Uthman": "T"}
FOUND = ("exact", "near")


def load(root, partial=False):
    """-> (the joined lines of the first reading in the order of the batches, {row id: row of the evidence table},
    {(event id, k): reason} settled by the lead). Every batch of the manifest must have been read, unless partial."""
    import csv
    import json
    focal = os.path.join(root, "analysis", "focal")
    with open(os.path.join(focal, "manifest-R.json"), encoding="utf-8") as fh:
        batches = [b["batch"] for b in json.load(fh)["batches"]]
    lines, missing = [], []
    for b in batches:
        p = os.path.join(focal, "out", b + ".jsonl")
        if not os.path.exists(p):
            missing.append(b)
            continue
        with open(p, encoding="utf-8") as fh:
            lines += [json.loads(x) for x in fh if x.strip()]
    if missing and not partial:
        sys.exit("not read yet: " + " ".join(missing))
    csv.field_size_limit(10 ** 9)
    with open(os.path.join(root, "evidence", "evidence-table.csv"), encoding="utf-8-sig", newline="") as fh:
        rows = {r["id"]: {"transmitter": r["transmitter"], "chain": r["chain"], "source_key": r["source_key"]} for r in csv.DictReader(fh)}
    settled, p = {}, os.path.join(focal, "response-settled.csv")
    if os.path.exists(p):
        with open(p, encoding="utf-8-sig", newline="") as fh:
            settled = {(r["event_id"], int(r["k"])): r["reason"] for r in csv.DictReader(fh) if r["decision"] == "keep"}
    return lines, rows, settled


def why_out(event_id, k, e, settled):
    """'' if the encounter is counted; otherwise the reason it is left out."""
    if e["while_caliph"] == "no":
        return "not while caliph"
    if e.get("quote_status") not in FOUND and (event_id, k) not in settled:
        return "the quotation was not found in the passage"
    return ""


def left_out(lines, settled=None):
    """The encounters of the first reading that are not counted, each with its reason."""
    settled = settled or {}
    return [{"item": o["item"], "event_id": o["event_id"], "k": k, "caliph": e["caliph"], "person": e["person"], "reason": why_out(o["event_id"], k, e, settled),
             "summary": e["summary"]}
            for o in lines for k, e in enumerate(o["encounters"], 1) if why_out(o["event_id"], k, e, settled)]


def tellings(lines, rows_by_id, settled=None):
    """lines: the joined lines of the first reading, in the order of the batches.
    settled: {(event id, number of the encounter in its event): reason} for encounters the lead has read and kept."""
    settled = settled or {}
    out, n = [], 0
    for o in lines:
        for k, e in enumerate(o["encounters"], 1):
            n += 1
            if why_out(o["event_id"], k, e, settled):
                continue
            t = dict(e)
            t.update({"id": "T%04d" % n, "item": o["item"], "event_id": o["event_id"], "k": k,
                      "ways": ways_of([rows_by_id[r] for r in e["rows"] if r in rows_by_id]),
                      "settled": settled.get((o["event_id"], k), "")})
            out.append(t)
    return out


def within_event(tl):
    """Step 1. -> [{"entry", "caliph", "event_id", "tellings": [ids]}] in the order of the first telling."""
    groups = []
    for t in tl:
        for g in groups:
            if g[0]["event_id"] == t["event_id"] and any(same_exchange(t, x) for x in g):
                g.append(t)
                break
        else:
            groups.append([t])
    count, out = {"U": 0, "T": 0}, []
    for g in groups:
        c = LETTER[g[0]["caliph"]]
        count[c] += 1
        out.append({"entry": "J%s%03d" % (c, count[c]), "caliph": g[0]["caliph"], "event_id": g[0]["event_id"], "tellings": [t["id"] for t in g]})
    return out


def allowed(pairs, entries, T):
    """-> (the pairs that are applied, the pairs that are not). A pair made by a joining reading is not applied if its two
    entries stand in one event and differ in the kind of matter: the first reader had both passages before him and
    wrote two encounters, as the sheet asks for each kind of matter in one exchange."""
    by = {e["entry"]: e for e in entries}
    matter = lambda i: T[by[i]["tellings"][0]]["matter"]
    out = {p for p in pairs if p[0] in by and p[1] in by and by[p[0]]["event_id"] == by[p[1]]["event_id"] and matter(p[0]) != matter(p[1])}
    return set(pairs) - out, out


def close(entries, pairs):
    """Step 2. pairs: [(entry, entry)] from a joining reading. Entries of different caliphs are never joined.
    -> [{"occasion", "caliph", "entries": [...], "tellings": [...]}] in the order of the first entry."""
    by = {e["entry"]: e for e in entries}
    parent = {e["entry"]: e["entry"] for e in entries}

    def find(x):
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x

    order = {e["entry"]: i for i, e in enumerate(entries)}
    for a, b in pairs:
        if a in by and b in by and by[a]["caliph"] == by[b]["caliph"]:
            ra, rb = find(a), find(b)
            if ra != rb:
                lo, hi = sorted((ra, rb), key=lambda x: order[x])
                parent[hi] = lo
    groups = {}
    for e in entries:
        groups.setdefault(find(e["entry"]), []).append(e)
    count, out = {"U": 0, "T": 0}, []
    for root in sorted(groups, key=lambda x: order[x]):
        g = groups[root]
        c = LETTER[g[0]["caliph"]]
        count[c] += 1
        out.append({"occasion": "O%s%03d" % (c, count[c]), "caliph": g[0]["caliph"], "entries": [e["entry"] for e in g],
                    "tellings": [t for e in g for t in e["tellings"]]})
    return out


def merge_cases(occasions, groups, entries, T):
    """Step 2b. groups: [[occasion ids]] from a case reading. -> (cases, merges not made).
    Occasions that a case reading puts in one group become one case. Two things are never merged: occasions of the two
    caliphs, and occasions that hold entries of one event under two kinds of matter (the first reader wrote those
    apart by the sheet's rule). A case keeps the id of its first occasion."""
    by_entry = {e["entry"]: e for e in entries}
    order = {o["occasion"]: i for i, o in enumerate(occasions)}
    member = {o["occasion"]: [o["occasion"]] for o in occasions}       # root -> occasions of its case
    root = {o["occasion"]: o["occasion"] for o in occasions}
    occ = {o["occasion"]: o for o in occasions}
    sig = lambda oid: {(by_entry[e]["event_id"], T[by_entry[e]["tellings"][0]]["matter"]) for e in occ[oid]["entries"]}
    blocked = []
    for g in groups:
        g = [x for x in g if x in occ]
        for other in g[1:]:
            a, b = root[g[0]], root[other]
            if a == b:
                continue
            sa = {s for x in member[a] for s in sig(x)}
            sb = {s for x in member[b] for s in sig(x)}
            if occ[a]["caliph"] != occ[b]["caliph"] or any(ea == eb and ma != mb for ea, ma in sa for eb, mb in sb):
                blocked.append((g[0], other))
                continue
            lo, hi = sorted((a, b), key=lambda x: order[x])
            for x in member[hi]:
                root[x] = lo
            member[lo] = sorted(member[lo] + member.pop(hi), key=lambda x: order[x])
    out = []
    for o in occasions:
        if root[o["occasion"]] != o["occasion"]:
            continue
        ms = member[o["occasion"]]
        out.append({"occasion": o["occasion"], "caliph": o["caliph"], "occasions": ms, "entries": [e for m in ms for e in occ[m]["entries"]],
                    "tellings": [t for m in ms for t in occ[m]["tellings"]]})
    return out, blocked


def without(occasions, T, drop_events):
    """The occasions without the tellings of the events named; an occasion left with no telling is dropped."""
    out = []
    for o in occasions:
        keep = [i for i in o["tellings"] if T[i]["event_id"] not in drop_events]
        if keep:
            out.append(dict(o, tellings=keep))
    return out


def codes(occasion, T, way, by="firmest"):
    """Step 3. T: {telling id: telling}. -> the codes of the occasion in this way of counting, or None if no telling is kept.
    by: "firmest" takes the telling whose response stands latest in list D, "gentlest" the one that stands earliest.
    In both, an answer not reported stands only when no telling kept gives an answer."""
    if by not in ("firmest", "gentlest"):
        raise ValueError("by must be firmest or gentlest: %r" % by)
    kept = [T[i] for i in occasion["tellings"] if way in T[i]["ways"]]
    if not kept:
        return None
    answered = [t for t in kept if t["response"] != "no response reported"] or kept
    pick = max if by == "firmest" else min
    top = pick(answered, key=lambda t: RANK[t["response"]])    # the first of equals: the order of the readers' lines
    return {"response": top["response"], "person_kind": top["person_kind"], "matter": top["matter"], "fixed_penalty": top["fixed_penalty"],
            "brought_by_kind": top["brought_by_kind"], "telling": top["id"], "tellings_kept": len(kept),
            "responses_told": sorted({t["response"] for t in kept}, key=lambda r: RANK[r]),
            "sides_told": sorted({group(t["response"]) for t in kept} - {"apart"})}
