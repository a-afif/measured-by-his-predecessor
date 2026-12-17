"""Draw the samples fixed in method/reception-tests-amendment-1.md, with seed 20261129, and write them down.

Usage: python -I draw_reception_samples.py <O-in dir> <O-read1 dir> <out_txt>
  - two test-O batches for a second blind reading;
  - 10% of the hits not coded report + sensitivity in the first reading, for the main session to read.
The draw uses only the batch names and hit ids in sorted order, so it can be repeated exactly.
"""
import json
import os
import random
import sys

SEED = 20261129


def main():
    in_dir, read_dir, out = sys.argv[1:4]
    batches = sorted(n[:-4] for n in os.listdir(in_dir) if n.endswith(".txt"))
    second = sorted(random.Random(SEED).sample(batches, 2))
    others = []
    for n in sorted(os.listdir(read_dir)):
        if n.endswith(".jsonl"):
            for ln in open(os.path.join(read_dir, n), encoding="utf-8"):
                if ln.strip():
                    g = json.loads(ln)
                    if not (g["kind"] == "report" and g["reason"] == "sensitivity"):
                        others.append(g["hit"])
    others.sort()
    k = round(len(others) / 10)
    sample = sorted(random.Random(SEED + 1).sample(others, k))
    with open(out, "w", encoding="utf-8") as fh:
        fh.write("seed %d; batches %d; second reading: %s\n" % (SEED, len(batches), " ".join(second)))
        fh.write("hits not report+sensitivity: %d; sample (seed %d) of %d:\n" % (len(others), SEED + 1, k))
        fh.write(" ".join(sample) + "\n")
    print(open(out, encoding="utf-8").read())


if __name__ == "__main__":
    main()
