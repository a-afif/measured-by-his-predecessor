"""Tables on the readings of module R made so far: what was read, what was found, what it cost. No AI involved.

Usage:  python -I method/scripts/response_pilot_tables.py <root> <pilot|full> <out.md>

Reads   <root>/analysis/focal/response-selection.csv   (every event, its batch, what marked it, its size)
        the joined outputs of the stage (pilot: analysis/focal/pilotR/read1 and read2; full: analysis/focal/out and out2)
        <root>/analysis/focal/run-log-R.csv
Writes  the tables as Markdown.

It measures the reading, not the two men: it gives no count of responses, and nothing by caliph except how many
events of each the batches hold (which is known before any reading).
"""
import collections
import json
import os
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import response_common as RC          # noqa: E402
from finish_response_batch import joined_path  # noqa: E402


def estimate(runs, total_chars, total_events, share):
    """What reading everything once, and a share of it twice, would take, scaled from the runs made."""
    if not runs:
        return None
    tok = sum(r["tokens"] for r in runs)
    per_char = tok / sum(r["characters"] for r in runs)
    per_event = tok / sum(r["events"] for r in runs)
    return {"per_1000_chars": round(1000 * per_char, 1), "per_event": round(per_event, 1),
            "by_chars": round(per_char * total_chars * (1 + share)), "by_events": round(per_event * total_events * (1 + share))}


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root, stage, out = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
    focal = os.path.join(root, "analysis", "focal")
    sel = RC.read_csv(os.path.join(focal, "response-selection.csv"))
    by_batch = collections.defaultdict(list)
    for s in sel:
        by_batch[s["batch"]].append(s)
    log = [r for r in RC.read_csv(os.path.join(focal, "run-log-R.csv")) if r["stage"] == stage]
    read = {}
    for folder in ("read1", "read2"):
        for b in sorted(by_batch):
            p = joined_path(root, stage, folder, b)
            if os.path.exists(p):
                read[(b, folder)] = {o["event_id"]: o for o in (json.loads(x) for x in open(p, encoding="utf-8") if x.strip())}
    batches = sorted({b for b, _ in read})
    L = ["# Module R: the readings made so far (%s)" % stage, "",
         "Built by `method/scripts/response_pilot_tables.py`. It measures the reading. It holds no count of responses and nothing by caliph except the make-up of the batches.", "",
         "## What was read", "", "| Batch | Events | of Umar | of Uthman | of both | Arabic characters | Readings |", "|---|---:|---:|---:|---:|---:|---|"]
    for b in batches:
        c = collections.Counter(s["caliph"] for s in by_batch[b])
        L.append("| %s | %d | %d | %d | %d | %s | %s |" % (b, len(by_batch[b]), c["Umar"], c["Uthman"], c["both"],
                                                    format(sum(int(s["characters"]) for s in by_batch[b]), ","),
                                                    ", ".join(f for f in ("read1", "read2") if (b, f) in read)))
    L += ["", "## What each reading found", "",
          "| Batch | Reading | Events | With an encounter | Encounters | Quotations exact | near | not found |", "|---|---|---:|---:|---:|---:|---:|---:|"]
    for (b, f), evs in sorted(read.items()):
        q = collections.Counter(e["quote_status"] for o in evs.values() for e in o["encounters"])
        L.append("| %s | %s | %d | %d | %d | %d | %d | %d |" % (b, f, len(evs), sum(1 for o in evs.values() if o["encounters"]),
                                                          sum(len(o["encounters"]) for o in evs.values()), q["exact"], q["near"], q["not found"]))
    L += ["", "## Events with an encounter, by what marked the event", "",
          "An event may be marked by several sources. The share is of the events of that source that were read.", "",
          "| Marked by | Events read | With an encounter, reading 1 | reading 2 |", "|---|---:|---:|---:|"]
    for src in RC.SOURCES + ["(all events)"]:
        cells = []
        n = 0
        for f in ("read1", "read2"):
            ids = [s["event_id"] for b in batches if (b, f) in read for s in by_batch[b] if src == "(all events)" or src in RC.split(s["selected_by"])]
            hit = sum(1 for b in batches if (b, f) in read for s in by_batch[b]
                      if (src == "(all events)" or src in RC.split(s["selected_by"])) and read[(b, f)][s["event_id"]]["encounters"])
            n = max(n, len(ids))
            cells.append("%d of %d (%.0f%%)" % (hit, len(ids), 100 * hit / len(ids)) if ids else "not read")
        L.append("| %s | %d | %s | %s |" % (src, n, cells[0], cells[1]))
    L += ["", "## What the runs took", "",
          "Tokens of a run: what the reader held at the end (everything it was sent, counted once) plus what it wrote. Cache reads are the same material read again on later turns and are listed apart.", "",
          "| Batch | Reading | Model | Tokens | of which written | Cache reads | Turns | Seconds | List price, USD |", "|---|---|---|---:|---:|---:|---:|---:|---:|"]
    runs = []
    for r in sorted(log, key=lambda r: (r["batch"], r["reading"])):
        L.append("| %s | %s | %s | %s | %s | %s | %s | %s | %.2f |" % (r["batch"], r["reading"], r["model"], format(int(r["tokens"]), ","), format(int(r["output"]), ","),
                                                                format(int(r["cache_read"] or 0), ","), r["turns"], r["seconds"], float(r["list_price_usd"] or 0)))
        runs.append({"tokens": int(r["tokens"]), "characters": sum(int(s["characters"]) for s in by_batch[r["batch"]]), "events": len(by_batch[r["batch"]]),
                     "price": float(r["list_price_usd"] or 0), "cache": int(r["cache_read"] or 0)})
    if runs:
        tot = sum(r["tokens"] for r in runs)
        L.append("| **all %d runs** | | | **%s** | | %s | | | %.2f |" % (len(runs), format(tot, ","), format(sum(r["cache"] for r in runs), ","), sum(r["price"] for r in runs)))
        total_chars, total_events = sum(int(s["characters"]) for s in sel), len(sel)
        est = estimate(runs, total_chars, total_events, 0.2)
        L += ["", "## What the full reading would take, scaled from these runs", "",
              "The whole of module R: %d events, %s Arabic characters, %d batches. Read once, and a fifth of the batches read a second time." % (total_events, format(total_chars, ","), len(by_batch)), "",
              "| | |", "|---|---:|",
              "| Tokens for 1,000 Arabic characters | %s |" % format(est["per_1000_chars"], ","),
              "| Tokens for one event | %s |" % format(est["per_event"], ","),
              "| The full reading, scaled by characters | %s |" % format(est["by_chars"], ","),
              "| The full reading, scaled by events | %s |" % format(est["by_events"], ","),
              "| List price of these runs for 1,000 characters, USD | %.3f |" % (1000 * sum(r["price"] for r in runs) / sum(r["characters"] for r in runs)),
              "| List price of the full reading, scaled by characters, USD | %.0f |" % (1.2 * total_chars * sum(r["price"] for r in runs) / sum(r["characters"] for r in runs))]
    os.makedirs(os.path.dirname(os.path.abspath(out)), exist_ok=True)
    with open(out, "w", encoding="utf-8", newline="\n") as fh:
        fh.write("\n".join(L) + "\n")
    print("\n".join(L))


if __name__ == "__main__":
    main()
