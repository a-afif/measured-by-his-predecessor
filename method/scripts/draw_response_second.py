"""Draw the batches of module R that are read a second time. No AI involved.

Usage:  python -I method/scripts/draw_response_second.py <root> <seed> <number> [<batch left out of the draw> ...]

  seed    a whole number written down before the draw (the date of the draw as YYYYMMDD)
  number  how many batches to draw

The batches of analysis/focal/manifest-R.json, without those left out, are sorted by name and drawn without
replacement by Python's random.Random(seed). The draw is written to analysis/focal/second-reading-R.json with the
seed, the pool and what was left out, so that it can be made again. It refuses to draw twice.
"""
import json
import os
import random
import sys


def draw(pool, seed, n):
    return sorted(random.Random(seed).sample(sorted(pool), n))


def main():
    root, seed, n, left_out = os.path.abspath(sys.argv[1]), int(sys.argv[2]), int(sys.argv[3]), sorted(set(sys.argv[4:]))
    focal = os.path.join(root, "analysis", "focal")
    path = os.path.join(focal, "second-reading-R.json")
    if os.path.exists(path):
        sys.exit("drawn already: " + path)
    batches = [b["batch"] for b in json.load(open(os.path.join(focal, "manifest-R.json"), encoding="utf-8"))["batches"]]
    pool = sorted(b for b in batches if b not in left_out)
    drawn = draw(pool, seed, n)
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"seed": seed, "number": n, "left_out_of_the_draw": left_out, "pool": pool, "drawn": drawn}, fh, indent=1)
    print("batches %d | pool %d | drawn %d: %s" % (len(batches), len(pool), n, " ".join(drawn)))


if __name__ == "__main__":
    main()
