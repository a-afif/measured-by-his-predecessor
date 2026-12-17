"""After a reader of module S has finished: check its part files, join them, and write the run into the log.

Usage:  python -I method/scripts/finish_sound_batch.py <root> <job> <read1|read2> <batch>[:<tokens>:<tool uses>:<seconds>] ...

  job   a few words for the log, e.g. "full reading, stage 1"

For each batch it runs validate_sound.py on the part files named in the batch file, with --merge, prints what the
checker says, and adds one line to evidence/sound/run-log.csv.
- A reader started with the Agent tool (the ordinary reader): give the three figures of its task notification after
  the batch name, e.g. U01:187654:27:402.
- A reader started with run_sound_reader.py: give the batch name alone; the figures are taken from the record that
  script left in evidence/sound/logs/. The token figure logged is then the reader's context at the end, which is the
  figure comparable with a task notification's.
A batch already in the log for that reading and job is not logged twice.
"""
import csv
import json
import os
import subprocess
import sys
import time

HERE = os.path.dirname(os.path.abspath(__file__))
MODEL = "claude-sonnet-5-5 (claude -p, a session of its own; the program adds a small claude-haiku-5-5 call)"


def main():
    root, job, folder = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
    sys.stdout.reconfigure(encoding="utf-8")
    sound = os.path.join(root, "evidence", "sound")
    log_path = os.path.join(sound, "run-log.csv")
    reading = {"read1": "1", "read2": "2"}[folder]
    done = {(r["batch"], r["reading"], r["job"]) for r in csv.DictReader(open(log_path, encoding="utf-8"))}
    bad = 0
    for arg in sys.argv[4:]:
        batch, _, figures = arg.partition(":")
        bfile = os.path.join(sound, "in", batch + ".json")
        b = json.load(open(bfile, encoding="utf-8"))
        parts = [os.path.join(sound, folder, p["output_name"]) for p in b["parts"]]
        missing = [os.path.basename(p) for p in parts if not os.path.exists(p)]
        print("=====", batch, folder)
        if missing:
            print("NOT WRITTEN:", ", ".join(missing))
            bad += 1
            continue
        merged = os.path.join(sound, folder, batch + ".jsonl")
        p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "validate_sound.py"), root, bfile] + parts + ["--merge", merged],
                           capture_output=True, text=True, encoding="utf-8")
        print(p.stdout.strip())
        if p.returncode:
            bad += 1
        if (batch, reading, job) in done:
            continue
        first = p.stdout.splitlines()[0] if p.stdout else ""
        own = sum(1 for x in b["pages"] if not x["tail"])
        if figures:
            tokens, tools, secs = figures.split(":")
            with open(log_path, "a", encoding="utf-8", newline="") as fh:
                csv.writer(fh, lineterminator="\n").writerow([
                    batch, job, reading, "claude-sonnet-5-5 (Agent tool: sonnet)", time.strftime("%Y-%m-%d"), tokens, tools, secs,
                    "%d own pages, %d images; %s" % (own, len(b["pages"]), first.split(" | errors")[0])])
            continue
        rec_path = os.path.join(sound, "logs", "%s.%s.json" % (batch, folder))
        if not os.path.exists(rec_path):
            print("no figures given and no record of the run in logs/: not logged")
            continue
        r = json.load(open(rec_path, encoding="utf-8"))
        note = "%d own pages, %d images; %s; output %s, cache read %s; list price $%.2f" % (
            r["own_pages"], r["images"], first.split(" | errors")[0], r["output_tokens"], r["cache_read_input_tokens"], r["cost_usd_at_list_price"] or 0)
        with open(log_path, "a", encoding="utf-8", newline="") as fh:
            csv.writer(fh, lineterminator="\n").writerow([batch, job, reading, MODEL, r["date"], r["context"], "turns %s" % r["turns"], r["seconds"], note])
    sys.exit(1 if bad else 0)


if __name__ == "__main__":
    main()
