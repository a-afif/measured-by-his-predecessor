"""Module J: joining the tellings of one exchange that stand in different events. Step 2 of
method/response-occasions-rule.md. The functions here make the lists the joining readers are given and check
what they write back. No AI involved.

A joining reader is given, for one caliph, every entry left after step 1: its id, the person, who brought the
matter, the first reader's key for the happening, the summary of each telling and the Arabic words quoted. It is
given no event, no row, no source and no code of the three lists. It writes the groups of entries that tell one
exchange.
"""
import itertools
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from score_response_second import STOP          # noqa: E402

VOWELS = set("aeiou")


def sort_key(person):
    """A key that brings together names written in more than one way: the name words in their order, without the
    words that say nothing, without vowels, a final -ah read as -a, doubled letters read once."""
    out = []
    for w in re.sub(r"[^a-z]+", " ", person.lower().replace("'", "").replace("’", "")).split():
        if w in STOP:
            continue
        if w.endswith("ah"):
            w = w[:-1]
        out.append("".join(c for c in w if c not in VOWELS))
    return re.sub(r"(.)\1+", r"\1", "".join(out))


def entry_text(entry, T):
    """The lines of one entry as the joining reader sees them. T: {telling id: telling}."""
    tl = [T[i] for i in entry["tellings"]]
    L = ["[%s] %s" % (entry["entry"], tl[0]["person"])]
    bringers = sorted({t["brought_by"] for t in tl if t["brought_by"]})
    if bringers:
        L.append("  brought to the caliph by: " + "; ".join(bringers))
    L.append("  key: " + tl[0]["occasion_key"])
    for k, t in enumerate(tl):
        L.append("  %s %s" % ("told:" if k == 0 else "told also:", t["summary"]))
    quotes = []
    for t in tl:
        if t["key_quote_arabic"] not in quotes:
            quotes.append(t["key_quote_arabic"])
    L.append("  words quoted: " + " | ".join("«%s»" % q for q in quotes))
    return "\n".join(L)


def occasion_text(occasion, T, max_tellings=4):
    """The lines of one occasion as a case reader sees them: its id, the person, who brought the matter, and what its
    tellings say (the first few, each once). No Arabic, no row, no code."""
    tl = [T[i] for i in occasion["tellings"]]
    L = ["[%s] %s" % (occasion["occasion"], tl[0]["person"])]
    bringers = sorted({t["brought_by"] for t in tl if t["brought_by"]})
    if bringers:
        L.append("  brought to the caliph by: " + "; ".join(bringers))
    said = []
    for t in tl:
        if t["summary"] not in said:
            said.append(t["summary"])
    for k, s in enumerate(said[:max_tellings]):
        L.append("  %s %s" % ("told:" if k == 0 else "told also:", s))
    if len(said) > max_tellings:
        L.append("  (and %d more tellings of the same exchange)" % (len(said) - max_tellings))
    return "\n".join(L)


def parts(blocks, max_size):
    """Cut a list of text blocks into parts of at most max_size characters; a block larger than that stands alone."""
    out, size = [], 0
    for b in blocks:
        if not out or size + len(b) > max_size:
            out.append([])
            size = 0
        out[-1].append(b)
        size += len(b)
    return out


def check_groups(ids, lines):
    """lines: the objects a joining reader wrote. -> (errors, groups). A line is {"person": ..., "group": [ids], "why": ...}
    for entries that tell one exchange with that one person, or {"maybe": [ids], "why": ...} for entries it thought of
    joining and did not."""
    known, seen, errors, groups = set(ids), {}, [], []
    for n, o in enumerate(lines, 1):
        if not isinstance(o, dict) or not (("group" in o) ^ ("maybe" in o)):
            errors.append("line %d: neither a group nor a doubt" % n)
            continue
        members = o.get("group", o.get("maybe"))
        if not isinstance(members, list) or len(members) < 2 or len(set(members)) != len(members):
            errors.append("line %d: a group needs two or more different ids" % n)
            continue
        for i in members:
            if i not in known:
                errors.append("line %d: %s is not in the list" % (n, i))
        if "group" in o:
            if not str(o.get("person") or "").strip():
                errors.append("line %d: the group does not name the one person it is about" % n)
            for i in members:
                if i in seen:
                    errors.append("line %d: %s is already in the group of line %d" % (n, i, seen[i]))
                seen[i] = n
            groups.append(list(members))
    return errors, groups


def pairs(groups):
    return {tuple(sorted(p)) for g in groups for p in itertools.combinations(g, 2)}


def components(pairs):
    """The groups that a set of pairs chains into, each sorted, in the order of their first member."""
    parent = {}

    def find(x):
        parent.setdefault(x, x)
        while parent[x] != x:
            parent[x] = parent[parent[x]]
            x = parent[x]
        return x
    for a, b in sorted(pairs):
        ra, rb = find(a), find(b)
        if ra != rb:
            parent[max(ra, rb)] = min(ra, rb)
    groups = {}
    for x in sorted(parent):
        groups.setdefault(find(x), []).append(x)
    return [groups[k] for k in sorted(groups)]


def agreement(first, second):
    """Two sets of joined pairs compared. share: the pairs both made over the pairs either made."""
    both, either = first & second, first | second
    return {"first": len(first), "second": len(second), "both": len(both), "only_first": len(first - second), "only_second": len(second - first),
            "share": 1.0 if not either else len(both) / len(either)}
