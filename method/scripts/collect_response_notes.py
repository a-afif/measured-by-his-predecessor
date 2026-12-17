"""Gather what the readers of module R said about their own doubts. A viewing aid for the lead; no AI involved.

Usage:  python -I method/scripts/collect_response_notes.py <root> <pilot|full> <out.md>

For every run of the stage: the reader's closing report (the cases it could not place with confidence), from the
run's log; and every `cautions` note of the first reading, with its item. It holds no count by caliph.
"""
import json
import os
import sys


def main():
    root, stage, out = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
    focal = os.path.join(root, "analysis", "focal")
    sd = os.path.join(focal, "pilotR" if stage == "pilot" else "runR")
    first = os.path.join(sd, "read1") if stage == "pilot" else os.path.join(focal, "out")
    L = ["# Module R, %s stage: the readers' own notes" % stage, ""]
    logs = sorted(n for n in os.listdir(os.path.join(sd, "logs")) if n.endswith(".json"))
    L += ["## Closing reports (%d runs)" % len(logs), ""]
    for n in logs:
        with open(os.path.join(sd, "logs", n), encoding="utf-8") as fh:
            rec = json.load(fh)
        L += ["### %s %s" % (rec["batch"], rec["reading"]), "", (rec.get("reply") or "(no reply)").strip(), ""]
    L += ["## Cautions of the first reading", ""]
    n_lines = n_caut = 0
    for name in sorted(os.listdir(first)):
        if not (name.startswith("R") and name.endswith(".jsonl")):
            continue
        with open(os.path.join(first, name), encoding="utf-8") as fh:
            for x in fh:
                if x.strip():
                    o = json.loads(x)
                    n_lines += 1
                    if o.get("cautions"):
                        n_caut += 1
                        L.append("- %s (%d encounter(s)): %s" % (o["item"], len(o["encounters"]), o["cautions"]))
    L += ["", "Lines of the first reading: %d; with a caution: %d." % (n_lines, n_caut), ""]
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L))
    print("runs %d | lines %d | with a caution %d | written: %s" % (len(logs), n_lines, n_caut, out))


if __name__ == "__main__":
    main()
