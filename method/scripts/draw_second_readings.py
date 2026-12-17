"""Draw the batches of module S that are read a second time.

Usage:  python -I method/scripts/draw_second_readings.py <root> <seed> <label> <share> <batch> [<batch> ...]

  seed    a whole number, written down before the draw (the date of the draw as YYYYMMDD is used)
  label   a name for the draw, e.g. stage1
  share   e.g. 0.2 for a fifth; the number drawn is the share of the batches, rounded up

The batches are sorted by name, then drawn without replacement by Python's random.Random(seed). The draw is written
to evidence/sound/second-reading-<label>.json with the seed and the full list, so that it can be made again.
It refuses to draw a label twice.
"""
import json
import math
import os
import random
import sys


def main():
    root, seed, label, share = sys.argv[1], int(sys.argv[2]), sys.argv[3], float(sys.argv[4])
    batches = sorted(set(sys.argv[5:]))
    path = os.path.join(root, "evidence", "sound", "second-reading-%s.json" % label)
    if os.path.exists(path):
        sys.exit("drawn already: " + path)
    n = math.ceil(share * len(batches))
    drawn = sorted(random.Random(seed).sample(batches, n))
    with open(path, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"label": label, "seed": seed, "share": share, "batches": batches, "drawn": drawn}, fh, indent=1)
    print("batches %d | drawn %d: %s" % (len(batches), n, " ".join(drawn)))


if __name__ == "__main__":
    main()
