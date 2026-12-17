"""Run several readers of module R, at most five at a time.

Usage:  python -I method/scripts/run_response_queue.py <root> <pilot|full> <batch>:<read1|read2> [<batch>:<reading> ...]

Each job is one call of run_response_reader.py (a blind reader in a folder of its own, then the check, the joining
and the log). A job whose joined output exists already is not run again, so a queue that was cut short can simply be
started again. What each reader printed is kept in <stage>/logs/<batch>.<reading>.txt; here one line is printed for
each job as it ends. The exit code is the number of jobs that failed.
"""
import concurrent.futures
import os
import subprocess
import sys

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
from finish_response_batch import joined_path   # noqa: E402

AT_ONCE = 5
HERE = os.path.dirname(os.path.abspath(__file__))


def parse(args):
    jobs = []
    for a in args:
        batch, _, reading = a.partition(":")
        if reading not in ("read1", "read2") or not batch:
            sys.exit("a job is written <batch>:<read1|read2>, not %r" % a)
        jobs.append((batch, reading))
    return jobs


def pending(root, stage, jobs):
    return [(b, r) for b, r in jobs if not os.path.exists(joined_path(root, stage, r, b))]


def run(root, stage, batch, reading):
    p = subprocess.run([sys.executable, "-I", os.path.join(HERE, "run_response_reader.py"), root, stage, batch, reading],
                       capture_output=True, stdin=subprocess.DEVNULL)
    text = p.stdout.decode("utf-8", "replace") + p.stderr.decode("utf-8", "replace")
    log_dir = os.path.join(root, "analysis", "focal", "pilotR" if stage == "pilot" else "runR", "logs")
    os.makedirs(log_dir, exist_ok=True)
    with open(os.path.join(log_dir, "%s.%s.txt" % (batch, reading)), "w", encoding="utf-8", newline="\n") as fh:
        fh.write(text)
    lines = [x for x in text.splitlines() if x.strip()]
    first = lines[0] if lines else "(nothing printed)"
    last = next((x for x in reversed(lines) if x.startswith(batch + " " + reading + ":")), lines[-1] if lines else "")
    return p.returncode, first, last


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root, stage = os.path.abspath(sys.argv[1]), sys.argv[2]
    if stage not in ("pilot", "full"):
        sys.exit(__doc__)
    jobs = parse(sys.argv[3:])
    todo = pending(root, stage, jobs)
    for b, r in jobs:
        if (b, r) not in todo:
            print("%s %s: joined output exists already; not run again" % (b, r), flush=True)
    failed = 0
    with concurrent.futures.ThreadPoolExecutor(max_workers=AT_ONCE) as pool:
        futures = {pool.submit(run, root, stage, b, r): (b, r) for b, r in todo}
        for f in concurrent.futures.as_completed(futures):
            b, r = futures[f]
            code, first, last = f.result()
            failed += 1 if code else 0
            print("%s | %s%s" % (first[:230], last[:230], "" if not code else " | FAILED (exit %d): see the log" % code), flush=True)
    print("jobs %d | run %d | failed %d" % (len(jobs), len(todo), failed))
    sys.exit(failed)


if __name__ == "__main__":
    main()
