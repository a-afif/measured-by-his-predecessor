"""Split the test-O contexts into batches for blind readers, and validate their output.

Usage:
  python -I make_omission_batches.py split <contexts.txt> <out_dir> <hits_per_batch>
  python -I make_omission_batches.py check <contexts.txt> <batch_dir> <read_dir>

split: writes O01.txt, O02.txt ... Each passage keeps its id line (work and page mark).
check: for every batch with an output in <read_dir>, checks one line per passage, the allowed values,
and that the quote stands in the passage (after removing vowel marks and spaces). Prints problems.
"""
import json
import os
import re
import sys

KIND = {"report", "poetry_list", "rule", "not_omission"}
REASON = {"sensitivity", "length", "fame", "unreliability", "none", "other", "-"}
MATTER = {"prophet", "abu_bakr", "umar_reign", "uthman_reign", "ali_reign", "later", "other", "unclear"}
DIAC = re.compile(r"PageV\d+P\d+|ms\d+|~~|[#ً-ٰٟـ\s\.\,\:،؛؟\"«»\(\)\[\]⟦%~-]")


def passages(path):
    text = open(path, encoding="utf-8").read()
    out = []
    for block in text.split("\n### ")[0:]:
        block = block[4:] if block.startswith("### ") else block
        if not block.strip():
            continue
        head, _, body = block.partition("\n")
        hid = head.split("|")[0].strip()
        out.append((hid, head, body.strip()))
    return out


def split(ctx, out_dir, k):
    ps = passages(ctx)
    os.makedirs(out_dir, exist_ok=True)
    for i in range(0, len(ps), k):
        name = "O%02d.txt" % (i // k + 1)
        with open(os.path.join(out_dir, name), "w", encoding="utf-8") as fh:
            for hid, head, body in ps[i:i + k]:
                fh.write("### " + head + "\n" + body + "\n\n")
    print(len(ps), "passages in", (len(ps) + k - 1) // k, "batches")


def check(ctx, batch_dir, read_dir):
    bad = 0
    for name in sorted(os.listdir(batch_dir)):
        out = os.path.join(read_dir, name.replace(".txt", ".jsonl"))
        if not os.path.exists(out):
            continue
        ps = passages(os.path.join(batch_dir, name))
        want = {h: DIAC.sub("", b) for h, _, b in ps}
        got = []
        for ln in open(out, encoding="utf-8"):
            if ln.strip():
                try:
                    got.append(json.loads(ln))
                except ValueError:
                    print(name, "bad JSON line"); bad += 1
        ids = [g.get("hit") for g in got]
        if sorted(ids) != sorted(want):
            print(name, "ids differ: missing", sorted(set(want) - set(ids)), "extra", sorted(set(ids) - set(want))); bad += 1
        for g in got:
            for f, allowed in (("kind", KIND), ("reason", REASON), ("matter", MATTER)):
                if g.get(f) not in allowed:
                    print(name, g.get("hit"), "bad", f, g.get(f)); bad += 1
            q = DIAC.sub("", g.get("quote", ""))
            if g.get("hit") in want and q and q not in want[g["hit"]]:
                print(name, g.get("hit"), "quote not found"); bad += 1
        print(name, len(got), "lines")
    print("problems:", bad)


if __name__ == "__main__":
    if sys.argv[1] == "split":
        split(sys.argv[2], sys.argv[3], int(sys.argv[4]))
    else:
        check(sys.argv[2], sys.argv[3], sys.argv[4])
