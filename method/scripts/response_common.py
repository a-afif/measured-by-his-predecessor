"""Shared by the scripts of module R: how each caliph responded to a person (round 4, plan task 4). No AI involved.

The three lists are those of the frozen sheet of module S (method/sound-leading-instructions.md), taken from
sound_common.py, so that what is told (module R) and what is established (module S) are coded on the same lists.

Which events are read (fixed 29 Nov 2026, before any reading): an event of Umar, of Uthman or of both, in which the
caliph acts and which has at least one in-scope report, enters if an earlier coding or reading marked that a person
puts something to the caliph, or that an official's conduct comes before him:
  critic                                   first coding: instrument "handling of a critic"
  complaint                                first coding: instrument "complaint heard"
  objection to an act                      module P: the reaction reports an objection (any kind of act)
  oversight occasion                       module M: the event belongs to an occasion of oversight
  critic or complaint (oversight reading)  module M: the reader found no official concerned and called the event
                                           the handling of a critic, or a complaint against the caliph himself
  contrary advice                          module C: a confirmed consultation decided against the advice, or in which
                                           the advice of a named adviser was not taken or only partly taken
  request to advance                       module G: a confirmed decision on expansion proposed by someone other than
                                           the caliph
The rules over-select on purpose: the reader says whether the event holds an encounter.
"""
import csv
import hashlib
import os
import re
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from sound_common import MATTER, PERSON, RESPONSE  # noqa: E402,F401

csv.field_size_limit(10 ** 9)

SOURCES = ["critic", "complaint", "objection to an act", "oversight occasion", "critic or complaint (oversight reading)",
           "contrary advice", "request to advance"]
OBJECTION = ("objection at the time", "both approval and objection", "objection later, among the charges")
M_FLAGS = ("dealing with a critic or opponent of the caliph", "complaint against the caliph himself")
CALIPHS = ("Umar", "Uthman", "both")
ENCOUNTER_FIELDS = ["caliph", "while_caliph", "person", "person_kind", "matter", "response", "fixed_penalty", "brought_by",
                    "brought_by_kind", "rows", "summary", "key_quote_arabic", "key_quote_row", "key_quote_translation", "occasion_key"]
LINE_FIELDS = ["item", "encounters", "why_none", "cautions"]
WIDTH = 150            # longest line of the reader's text
PART_EVENTS = 9        # events in one part
PART_CHARS = 20000     # Arabic characters in one part (a larger event stands alone)
BATCH_PARTS = 2        # parts in one batch


def read_csv(path):
    with open(path, encoding="utf-8-sig", newline="") as fh:
        return list(csv.DictReader(fh))


def split(s):
    return [x.strip() for x in re.split(r"[;|]", s) if x.strip()]


def selection(events, paired, occasions, checks, consultations, advisers, growth):
    """-> {event_id: [the sources that mark it, in the order of SOURCES]}"""
    marks = {s: set() for s in SOURCES}
    for e in events:
        ins = set(split(e["instruments"]))
        if "handling of a critic" in ins:
            marks["critic"].add(e["event_id"])
        if "complaint heard" in ins:
            marks["complaint"].add(e["event_id"])
    marks["objection to an act"] = {r["event_id"] for r in paired if r["reaction"] in OBJECTION}
    marks["oversight occasion"] = {i for o in occasions for i in re.split(r"[;|, ]+", o["events"]) if i}
    marks["critic or complaint (oversight reading)"] = {r["event_id"] for r in checks if r["if_not_official"] in M_FLAGS}
    confirmed = {r["event_id"] for r in consultations if r["is_consultation"] == "True"}
    marks["contrary advice"] = ({r["event_id"] for r in consultations if r["is_consultation"] == "True" and r["outcome"] == "decides against advice"}
                                | {r["event_id"] for r in advisers if r["taken"] in ("no", "partly") and r["event_id"] in confirmed})
    marks["request to advance"] = {r["event_id"] for r in growth if r["is_expansion_decision"] == "True"
                                   and r["proposer"].strip().lower() not in ("", "the caliph")}
    out = {}
    for e in events:
        if e["caliph"] not in CALIPHS or e["caliph_acted"] != "true" or int(e["n_in_rows"] or 0) < 1:
            continue
        by = [s for s in SOURCES if e["event_id"] in marks[s]]
        if by:
            out[e["event_id"]] = by
    return out


def ordered(event_ids):
    """The order of reading: by a hash of the id, so that every batch mixes the two caliphs and the sources."""
    return sorted(event_ids, key=lambda i: hashlib.sha1(("R:" + i).encode("utf-8")).hexdigest())


def group(sizes, max_n, max_size):
    """Fill groups in order: at most max_n items and max_size in all; an item larger than max_size stands alone."""
    out, cur, n = [], [], 0
    for i, s in enumerate(sizes):
        if cur and (len(cur) >= max_n or n + s > max_size):
            out.append(cur)
            cur, n = [], 0
        cur.append(i)
        n += s
    if cur:
        out.append(cur)
    return out


def wrap(text, width=WIDTH):
    """Break a passage into lines at spaces. No word is changed; a word longer than the width stays whole."""
    lines, cur = [], ""
    for w in text.split():
        if cur and len(cur) + 1 + len(w) > width:
            lines.append(cur)
            cur = w
        else:
            cur = w if not cur else cur + " " + w
    if cur:
        lines.append(cur)
    return lines


def passages(item):
    """The reports of an item with identical passages joined: [([row ids], text)] in the order of the event."""
    out, at = [], {}
    for r in item["reports"]:
        t = " ".join(r["arabic_text"].split())
        if t in at:
            out[at[t]][0].append(r["row_id"])
        else:
            at[t] = len(out)
            out.append(([r["row_id"]], t))
    return out


def render(batch, part, items):
    """The text a reader is given for one part: codes, row ids and Arabic. No event id, no label, no caliph, no source."""
    L = ["MODULE R | BATCH %s | PART %d | %d event%s" % (batch, part, len(items), "" if len(items) == 1 else "s"),
         "",
         "Each event has a code. Under it stand its passages, copied from early books; each passage is headed by the id",
         "of its row (or rows). The lines are broken for reading only.",
         ""]
    for it in items:
        ps = passages(it)
        L += ["=" * 100, "EVENT %s | %d passage%s" % (it["item"], len(ps), "" if len(ps) == 1 else "s"), "=" * 100]
        for rows, text in ps:
            head = "ROW " + rows[0] if len(rows) == 1 else "ROWS " + " and ".join(rows) + " (one passage, listed under each)"
            L += ["", "--- " + head + " ---"] + wrap(text)
        L.append("")
    return "\n".join(L) + "\n"


_CHUNKS = {}


def arabic(evidence_dir, row):
    """The Arabic paragraphs of a row of the evidence table, from the chunk files of the census."""
    stage = "stage1" if os.path.exists(os.path.join(evidence_dir, "stage1", "chunks", row["chunk"] + ".txt")) else "stage23"
    k = (stage, row["chunk"])
    if k not in _CHUNKS:
        d = {}
        with open(os.path.join(evidence_dir, stage, "chunks", row["chunk"] + ".txt"), encoding="utf-8") as fh:
            for line in fh:
                m = re.match(r"c?¶(\d+) \[[^\]]*\] (.*)", line.rstrip("\n"))
                if m:
                    d[m.group(1)] = m.group(2)
        _CHUNKS[k] = d
    return "\n".join(_CHUNKS[k].get(p.strip(), "") for p in row["paras"].split(";"))
