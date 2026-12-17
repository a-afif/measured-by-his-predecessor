# -*- coding: utf-8 -*-
"""The wider net of the search for cases the selection missed (16 Dec 2026; exploratory).

Rule: method/oversight-recall-wider-rule.md. The events in which a caliph acts, outside the 555 of the exchange
reading, that name one of his own officials, are coded with "letter of instruction" in the first coding, and are
not among the candidates of method/scripts/oversight_recall.py (which need an instrument of oversight or a penalty).

Usage:
  python -I -X utf8 method/scripts/oversight_recall_wider.py <root> count
  python -I -X utf8 method/scripts/oversight_recall_wider.py <root> dump <Uthman|Umar> <out dir> <events per batch>
  python -I -X utf8 method/scripts/oversight_recall_wider.py <root> sample <Umar|Uthman> <n> <seed> <out dir> <events per batch>
  python -I -X utf8 method/scripts/oversight_recall_wider.py <root> rest <Umar|Uthman> <n> <seed> <out dir> <characters per batch>

It reads the project only; `dump` and `sample` write text files for reading into <out dir>.
"""
import os
import random
import sys

HERE = os.path.dirname(os.path.abspath(__file__))
sys.path.insert(0, HERE)
import oversight_recall as R  # noqa: E402

LETTER = "letter of instruction"


def wider(ev, sel, off, caliph):
    """Named-official events outside the selection, coded with a letter of instruction, not among the candidates."""
    acts, outside, named, cand = R.candidates(ev, sel, off, caliph)
    cids = {e["event_id"] for e in cand}
    rest = [e for e in named if e["event_id"] not in cids]
    return sorted((e for e in rest if LETTER in R.split(e["instruments"])), key=lambda e: e["event_id"]), rest


def write_batches(root, rows, events, outdir, per):
    os.makedirs(outdir, exist_ok=True)
    total = 0
    for b in range(0, len(events), per):
        part = events[b:b + per]
        name = os.path.join(outdir, "batch-%02d.txt" % (b // per + 1))
        with open(name, "w", encoding="utf-8") as fh:
            for k, e in enumerate(part):
                fh.write("##### %d. %s\n" % (b + k + 1, e["event_id"]))
                fh.write("label: %s\n" % e.get("label", ""))
                fh.write("year: %s | instruments: %s\n" % (e.get("year_AH", ""), e.get("instruments", "")))
                fh.write("persons: %s\n" % e.get("persons", ""))
                for rid, src, vp, tr, t in R.arabic(root, e, rows, 10 ** 9):
                    fh.write("--- %s | %s %s | scope %s | tr: %s\n" % (rid, src, vp, rows[rid]["scope"], tr))
                    fh.write(t + "\n")
                    total += len(t)
                fh.write("\n")
        print(name, len(part), "events")
    print("total Arabic characters:", total)


def main():
    root, cmd = sys.argv[1], sys.argv[2]
    ev, rows, sel, off = R.load(root)
    if cmd == "count":
        for c in ("Uthman", "Umar"):
            w, rest = wider(ev, sel, off, c)
            chars = sum(len(t) for e in w for _, _, _, _, t in R.arabic(root, e, rows, 10 ** 9))
            print("%s: naming one of his officials, outside the 555, not candidates %d | of which coded with a letter of "
                  "instruction %d | Arabic characters of those %d" % (c, len(rest), len(w), chars))
        return
    if cmd == "dump":
        w, _ = wider(ev, sel, off, sys.argv[3])
        write_batches(root, rows, w, sys.argv[4], int(sys.argv[5]))
        return
    if cmd == "sample":
        w, _ = wider(ev, sel, off, sys.argv[3])
        n, seed = int(sys.argv[4]), int(sys.argv[5])
        pick = sorted(random.Random(seed).sample(w, n), key=lambda e: e["event_id"])
        write_batches(root, rows, pick, sys.argv[6], int(sys.argv[7]))
        return
    if cmd == "rest":
        # the events of the net that the seeded sample did not draw (amendment 1), in batches packed by length
        w, _ = wider(ev, sel, off, sys.argv[3])
        n, seed = int(sys.argv[4]), int(sys.argv[5])
        drawn = {e["event_id"] for e in random.Random(seed).sample(w, n)}
        left = [e for e in w if e["event_id"] not in drawn]
        outdir, limit = sys.argv[6], int(sys.argv[7])
        os.makedirs(outdir, exist_ok=True)
        size = lambda e: sum(len(t) for _, _, _, _, t in R.arabic(root, e, rows, 10 ** 9))  # noqa: E731
        batches, cur, cur_n = [], [], 0
        for e in left:
            s = size(e)
            if cur and cur_n + s > limit:
                batches.append(cur)
                cur, cur_n = [], 0
            cur.append(e)
            cur_n += s
        if cur:
            batches.append(cur)
        k, total = 0, 0
        for b, part in enumerate(batches):
            name = os.path.join(outdir, "rest-%02d.txt" % (b + 1))
            chars = 0
            with open(name, "w", encoding="utf-8") as fh:
                for e in part:
                    k += 1
                    fh.write("##### %d. %s\n" % (k, e["event_id"]))
                    fh.write("label: %s\n" % e.get("label", ""))
                    fh.write("year: %s | instruments: %s\n" % (e.get("year_AH", ""), e.get("instruments", "")))
                    fh.write("persons: %s\n" % e.get("persons", ""))
                    for rid, src, vp, tr, t in R.arabic(root, e, rows, 10 ** 9):
                        fh.write("--- %s | %s %s | scope %s | tr: %s\n" % (rid, src, vp, rows[rid]["scope"], tr))
                        fh.write(t + "\n")
                        chars += len(t)
                    fh.write("\n")
            total += chars
            print("%s: %d events, %d Arabic characters" % (os.path.basename(name), len(part), chars))
        with open(os.path.join(outdir, "rest-events.txt"), "w", encoding="utf-8") as fh:
            fh.write("\n".join(e["event_id"] for e in left) + "\n")
        print("events not drawn by the sample: %d; Arabic characters: %d" % (len(left), total))
        return
    sys.exit(__doc__)


if __name__ == "__main__":
    main()
