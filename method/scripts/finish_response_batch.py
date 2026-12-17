"""Check, join and log a finished batch of module R. No AI involved.

Usage:  python -I method/scripts/finish_response_batch.py <root> <pilot|full> <read1|read2> <batch> [<batch> ...]

For each batch: the reader's part files (<stage>/raw/<read1|read2>/<batch>.partK.jsonl) are checked against the batch
(validate_response.check). If there is no error, the lines are joined into one file:
    pilot        <root>/analysis/focal/pilotR/<read1|read2>/<batch>.jsonl
    full, read1  <root>/analysis/focal/out/<batch>.jsonl
    full, read2  <root>/analysis/focal/out2/<batch>.jsonl
and a line is written to <root>/analysis/focal/run-log-R.csv from the record the runner kept of the reader
(a second finishing of the same batch replaces its line). A reader's own files are never changed.
"""
import csv
import json
import os
import sys
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import validate_response as VR  # noqa: E402

LOG_FIELDS = ["batch", "stage", "reading", "model", "date", "tokens", "context", "output", "cache_read", "turns", "seconds",
              "list_price_usd", "events", "with_encounter", "encounters", "quotes_exact", "quotes_near", "quotes_not_found", "warnings"]
MODEL_NOTE = " (claude -p, a session of its own)"


STAGE_DIRS = {"pilot": "pilotR", "full": "runR", "mask": "maskR"}
MASK_LETTERS = ("س", "ص")


def joined_path(root, stage_name, folder, batch):
    focal = os.path.join(root, "analysis", "focal")
    if stage_name == "pilot":
        return os.path.join(focal, "pilotR", folder, batch + ".jsonl")
    if stage_name == "mask":
        return os.path.join(focal, "maskR", "out", batch + ".jsonl")
    return os.path.join(focal, "out" if folder == "read1" else "out2", batch + ".jsonl")


def mask_letter(value):
    """The masked reader's caliph field set to its letter: «س», «(س)», «الخليفة (س)» are one value. Else unchanged."""
    v = str(value).replace("الخليفة", "").replace("(", "").replace(")", "").strip()
    return v if v in MASK_LETTERS else value


def finish(root, stage_name, folder, batch, quiet=False):
    """-> 0 if the batch is sound and joined, 1 if it has an error.
    Stage mask: the batch is read from maskR/in, the caliph field must hold a token's letter, and after the check each
    encounter's caliph is taken back from the event's draw (the letter is kept as caliph_as_read)."""
    say = (lambda *a: None) if quiet else print
    focal = os.path.join(root, "analysis", "focal")
    sd = os.path.join(focal, STAGE_DIRS[stage_name])
    items = VR.load(os.path.join(sd if stage_name == "mask" else focal, "in", batch + ".jsonl"))
    n_parts = max(it["part"] for it in items)
    parts = [os.path.join(sd, "raw", folder, "%s.part%d.jsonl" % (batch, k)) for k in range(1, n_parts + 1)]
    missing = [p for p in parts if not os.path.exists(p)]
    if missing:
        say("%s %s: part file missing: %s" % (batch, folder, ", ".join(os.path.basename(p) for p in missing)))
        return 1
    lines = [o for p in parts for o in VR.load(p)]
    if stage_name == "mask":
        for o in lines:
            for e in (o.get("encounters") or []) if isinstance(o, dict) else []:
                if isinstance(e, dict) and "caliph" in e:
                    e["caliph"] = mask_letter(e["caliph"])
        errs, warns, merged = VR.check(items, lines, caliphs=MASK_LETTERS)
        by_item = {it["item"]: it for it in items}
        for m in ([] if errs else merged):
            back = by_item[m["item"]]["mask_letters"]
            for e in m["encounters"]:
                e["caliph_as_read"] = e["caliph"]
                e["caliph"] = back[e["caliph"]]
    else:
        errs, warns, merged = VR.check(items, lines)
    for w in warns:
        say(" ~", w)
    if errs:
        say("%s %s: %d error(s):" % (batch, folder, len(errs)))
        for e in errs[:60]:
            say(" -", e)
        return 1
    out = joined_path(root, stage_name, folder, batch)
    os.makedirs(os.path.dirname(out), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        for m in merged:
            fh.write(json.dumps(m, ensure_ascii=False) + "\n")
    c = VR.tally(merged)
    n_enc = sum(len(m["encounters"]) for m in merged)
    with_enc = sum(1 for m in merged if m["encounters"])
    say("%s %s: OK | events %d | with an encounter %d | encounters %d | quotations exact %d, near %d, not found %d | warnings %d" % (
        batch, folder, len(merged), with_enc, n_enc, c["exact"], c["near"], c["not found"], len(warns)))
    rec_path = os.path.join(sd, "logs", "%s.%s.json" % (batch, folder))
    if os.path.exists(rec_path):
        r = json.load(open(rec_path, encoding="utf-8"))
        models = [m for m in (r.get("models") or {}) if "haiku" not in m] or list(r.get("models") or {})
        row = {"batch": batch, "stage": stage_name, "reading": folder, "model": ", ".join(models) + MODEL_NOTE,
               "date": r.get("date") or time.strftime("%Y-%m-%d"), "tokens": (r.get("context") or 0) + (r.get("output_tokens") or 0),
               "context": r.get("context"), "output": r.get("output_tokens"), "cache_read": r.get("cache_read_input_tokens"),
               "turns": r.get("turns"), "seconds": r.get("seconds"), "list_price_usd": r.get("cost_usd_at_list_price"),
               "events": len(merged), "with_encounter": with_enc, "encounters": n_enc, "quotes_exact": c["exact"],
               "quotes_near": c["near"], "quotes_not_found": c["not found"], "warnings": len(warns)}
        log = os.path.join(focal, "run-log-R.csv")
        rows = []
        if os.path.exists(log):
            with open(log, encoding="utf-8-sig", newline="") as fh:
                rows = [x for x in csv.DictReader(fh) if (x["batch"], x["stage"], x["reading"]) != (batch, stage_name, folder)]
        rows.append({k: "" if v is None else str(v) for k, v in row.items()})
        with open(log, "w", encoding="utf-8-sig", newline="") as fh:
            w = csv.DictWriter(fh, fieldnames=LOG_FIELDS)
            w.writeheader()
            w.writerows(rows)
    return 0


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root, stage_name, folder = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
    if not ((stage_name in ("pilot", "full") and folder in ("read1", "read2")) or (stage_name == "mask" and folder == "mask")):
        sys.exit(__doc__)
    sys.exit(max(finish(root, stage_name, folder, b) for b in sys.argv[4:]))


if __name__ == "__main__":
    main()
