"""Test S: make blind batches of al-Barzanji's units for the direction readers, and check their output.

Usage:
  python -I make_direction_batches.py split <texts.jsonl> <out_dir> <key_csv> <chars_per_batch>
  python -I make_direction_batches.py check <out_dir> <read_dir>

split: gives every unit a neutral id (R0001 ...) in an order shuffled with seed 20261129, so that neither
the id nor the order shows al-Barzanji's part (amendment 3, point 4). Writes S01.txt, S02.txt ... as
"### R0001" blocks, and the key (neutral id -> unit id) to <key_csv>, which readers never see.
check: one line per id, allowed values, and the quote found in the text (vowel marks and spaces removed).
"""
import csv
import json
import os
import random
import re
import sys

SEED = 20261129
ABOUT = {"Umar", "Uthman", "both", "neither"}
TARGET = {"caliph", "official", "both", "-"}
DIRECTION = {"critical", "favourable", "neutral", "-"}
NORM = re.compile(r"[ً-ٰٟـ\s\.\,\:،؛؟\"«»\(\)\[\]!\-–—;'`*]")


def blocks(path):
    out = {}
    for b in open(path, encoding="utf-8").read().split("### ")[1:]:
        rid, _, body = b.partition("\n")
        out[rid.strip()] = body.strip()
    return out


def split(texts, out_dir, key_csv, k):
    units = [json.loads(l) for l in open(texts, encoding="utf-8") if l.strip()]
    order = list(range(len(units)))
    random.Random(SEED).shuffle(order)
    os.makedirs(out_dir, exist_ok=True)
    key, batch, size, n = [], [], 0, 1

    def flush():
        nonlocal batch, size, n
        if batch:
            with open(os.path.join(out_dir, "S%02d.txt" % n), "w", encoding="utf-8") as fh:
                for nid, t in batch:
                    fh.write("### %s\n%s\n\n" % (nid, t))
            n += 1
            batch, size = [], 0

    for i, j in enumerate(order, 1):
        nid = "R%04d" % i
        u = units[j]
        key.append({"nid": nid, "rid": u["rid"], "batch": "S%02d" % n})
        batch.append((nid, u["text"]))
        size += len(u["text"])
        if size >= k:
            flush()
    flush()
    with open(key_csv, "w", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, fieldnames=["nid", "rid", "batch"])
        w.writeheader()
        w.writerows(key)
    print(len(units), "units in", n - 1, "batches")


def check(out_dir, read_dir):
    bad = 0
    for name in sorted(os.listdir(out_dir)):
        out = os.path.join(read_dir, name.replace(".txt", ".jsonl"))
        if not os.path.exists(out):
            continue
        want = {k: NORM.sub("", v) for k, v in blocks(os.path.join(out_dir, name)).items()}
        got = []
        for ln in open(out, encoding="utf-8"):
            if ln.strip():
                try:
                    got.append(json.loads(ln))
                except ValueError:
                    print(name, "bad JSON line"); bad += 1
        ids = [g.get("rid") for g in got]
        if sorted(ids) != sorted(want):
            print(name, "ids differ: missing", sorted(set(want) - set(ids))[:10], "extra", sorted(set(ids) - set(want))[:10]); bad += 1
        nq = 0
        for g in got:
            for f, allowed in (("about", ABOUT), ("target", TARGET), ("direction", DIRECTION)):
                if g.get(f) not in allowed:
                    print(name, g.get("rid"), "bad", f, g.get(f)); bad += 1
            if (g.get("about") == "neither") != (g.get("direction") == "-"):
                print(name, g.get("rid"), "about/direction mismatch"); bad += 1
            q = NORM.sub("", g.get("quote", ""))
            if g.get("rid") in want and q and q not in want[g["rid"]]:
                nq += 1
        print(name, len(got), "lines;", nq, "quotes not found word for word")
    print("problems:", bad)


if __name__ == "__main__":
    sys.stdout.reconfigure(encoding="utf-8")
    if sys.argv[1] == "split":
        split(sys.argv[2], sys.argv[3], sys.argv[4], int(sys.argv[5]))
    else:
        check(sys.argv[2], sys.argv[3])
