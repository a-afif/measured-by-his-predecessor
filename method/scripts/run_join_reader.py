"""Module J: run one joining reader as a separate session that is handed nothing but the sheet and one caliph's list.

Usage:  python -I method/scripts/run_join_reader.py <root> <umar|uthman> <read1|read2> [--trial <folder of lists>] [--model <name>] [--case]

--case runs module K instead of module J: the reader is given the occasions of the first joining reading (the lists
of make_case_lists.py, in <join folder>/case/) and the sheet method/response-case-instructions.md, and joins them
into cases. Its output goes to <join folder>/case/<reading>/.

--trial runs the reader on lists made from a partial reading, kept in the folder named (outside the project): it
tries the sheet and the tool before the real joining. Its groups are never used for a count; its tokens are logged.

Like the readers of module R (run_response_reader.py), the reader is started with `claude -p` in an empty folder
outside the project that holds only the instruction sheet (method/response-join-instructions.md) and the parts of
the list (analysis/focal/join/J-<caliph>.partK.txt). It has the tools Read and Write and nothing else, and is given
none of the project's notes. Model: sonnet unless --model names another; the run log records the model that answered.

What it writes is copied to analysis/focal/join/raw/<reading>/<caliph>.jsonl and checked (response_join.check_groups).
If it is sound, the groups are written to analysis/focal/join/<reading>/<caliph>.json, and the run is logged in
analysis/focal/join/logs/ and in analysis/focal/run-log-J.csv.
"""
import csv
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))
import response_join as RJ   # noqa: E402

SYSTEM = """You are a careful reader of historical summaries. You work alone on one task and then stop.

Your task names an instruction sheet, the part files of a list and one output file. Read the sheet and the part files first, then write the output file the sheet asks for.

Rules:
- Follow the instruction sheet to the letter.
- Use only the Read tool and the Write tool. Open no file other than the ones named in your task.
- When you have written the file, reply with the short report the sheet asks for, and nothing else."""

PROMPT = """Your task:

1. Read these files with the Read tool, all in one message:
   - {sheet}  (the instruction sheet: follow it to the letter)
{parts}
2. Write the groups, as the sheet says, to this file with the Write tool:
   - {out}
3. Reply as the last section of the sheet says.

Before you write, check:
- The list has {n} {what} in {m} part(s). Look through all of them: the same person can stand in two places.
- Every id you write is copied exactly from the list. An {one} stands in one group at most.
- When you are not sure, do not join."""

LOG_FIELDS = ["caliph", "reading", "model", "date", "tokens", "context", "output", "cache_read", "turns", "seconds", "list_price_usd",
              "entries", "groups", "entries_joined", "doubts"]


def main():
    root, caliph, reading = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
    trial = os.path.abspath(sys.argv[sys.argv.index("--trial") + 1]) if "--trial" in sys.argv else ""
    model = sys.argv[sys.argv.index("--model") + 1] if "--model" in sys.argv else "sonnet"
    case = "--case" in sys.argv
    sys.stdout.reconfigure(encoding="utf-8")
    if caliph not in ("umar", "uthman") or reading not in ("read1", "read2"):
        sys.exit("usage: <root> <umar|uthman> <read1|read2>")
    join = trial or os.path.join(root, "analysis", "focal", "join")
    if case:                                # module K: the occasions of the first joining reading, joined into cases
        join = os.path.join(join, "case")
    with open(os.path.join(join, "manifest-J.json"), encoding="utf-8") as fh:
        man = json.load(fh)
    if man.get("partial") and not trial:
        sys.exit("the lists were made from a partial reading: make them again from the whole reading first")
    info = man["lists"][caliph]
    ids = [i for part in info["ids"] for i in part]
    final = os.path.join(join, reading, caliph + ".json")
    if os.path.exists(final):
        sys.exit("read already: " + final)
    exe = shutil.which("claude")
    if not exe:
        sys.exit("the program claude was not found")
    for d in (os.path.join(join, "raw", reading), os.path.join(join, reading), os.path.join(join, "logs")):
        os.makedirs(d, exist_ok=True)
    work = tempfile.mkdtemp(prefix="join-reader-")
    sheet = os.path.join(work, "sheet.md")
    shutil.copyfile(os.path.join(root, "method", "response-case-instructions.md" if case else "response-join-instructions.md"), sheet)
    parts = []
    for k in range(1, info["parts"] + 1):
        d = os.path.join(work, "part%d.txt" % k)
        shutil.copyfile(os.path.join(join, "%s-%s.part%d.txt" % ("K" if case else "J", caliph, k)), d)
        parts.append(d)
    out = os.path.join(work, "groups.jsonl")
    prompt = PROMPT.format(sheet=sheet, parts="\n".join("   - %s  (part %d of the list)" % (p, k) for k, p in enumerate(parts, 1)),
                           out=out, n=len(ids), m=len(parts), what="exchanges" if case else "entries", one="exchange" if case else "entry")
    env = dict(os.environ)
    env.pop("CLAUDE_EFFORT", None)          # the caller's effort setting is not passed on
    cmd = [exe, "-p", prompt, "--model", model, "--system-prompt", SYSTEM, "--tools", "Read,Write",
           "--allowedTools", "Read", "Write", "--permission-mode", "dontAsk", "--add-dir", work,
           "--strict-mcp-config", "--setting-sources", "local", "--no-session-persistence",
           "--output-format", "json", "--max-budget-usd", "6"]
    raw_out = os.path.join(join, "raw", reading, caliph + ".jsonl")
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=work, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=2400)
        if os.path.exists(out):
            shutil.copyfile(out, raw_out)
    except subprocess.TimeoutExpired:
        sys.exit("%s %s: no answer after 40 minutes" % (caliph, reading))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    secs = int(time.time() - t0)
    try:
        o = json.loads(p.stdout.decode("utf-8", "replace").strip())
    except ValueError:
        print("%s %s: the reader's answer is not JSON | exit %d | %s" % (caliph, reading, p.returncode, p.stderr.decode("utf-8", "replace")[:300]))
        sys.exit(1)
    u = o.get("usage") or {}
    context = (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0)
    rec = {"caliph": caliph, "reading": reading, "date": time.strftime("%Y-%m-%d"), "seconds": secs, "turns": o.get("num_turns"),
           "is_error": o.get("is_error"), "context": context, "output_tokens": u.get("output_tokens"),
           "cache_read_input_tokens": u.get("cache_read_input_tokens"), "cost_usd_at_list_price": o.get("total_cost_usd"),
           "models": sorted((o.get("modelUsage") or {}).keys()), "permission_denials": len(o.get("permission_denials") or []),
           "entries": len(ids), "reply": o.get("result")}
    with open(os.path.join(join, "logs", "%s.%s.json" % (caliph, reading)), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(rec, fh, ensure_ascii=False, indent=1)
    print("%s %s | context %s | output %s | turns %s | seconds %d | error %s" % (caliph, reading, context, rec["output_tokens"], rec["turns"], secs, rec["is_error"]))
    print("--- the reader's report:")
    print((o.get("result") or "")[:1500])
    if not os.path.exists(raw_out) or o.get("is_error"):
        print("%s %s: no output file" % (caliph, reading))
        sys.exit(1)
    lines, bad = [], []
    with open(raw_out, encoding="utf-8-sig") as fh:
        for n, x in enumerate(fh, 1):
            if x.strip():
                try:
                    lines.append(json.loads(x))
                except ValueError:
                    bad.append("line %d: not JSON" % n)
    errors, groups = RJ.check_groups(ids, lines)
    errors = bad + errors
    if errors:
        print("%s %s: NOT SOUND\n  %s" % (caliph, reading, "\n  ".join(errors[:30])))
        sys.exit(1)
    doubts = [x for x in lines if "maybe" in x]
    with open(final, "w", encoding="utf-8", newline="\n") as fh:
        json.dump({"caliph": caliph, "reading": reading, "groups": [x for x in lines if "group" in x], "maybe": doubts}, fh, ensure_ascii=False, indent=1)
    log = os.path.join(root, "analysis", "focal", "run-log-J.csv")
    new = not os.path.exists(log)
    with open(log, "a", encoding="utf-8", newline="") as fh:
        w = csv.DictWriter(fh, LOG_FIELDS)
        if new:
            w.writeheader()
        w.writerow({"caliph": caliph, "reading": ("case " if case else "") + reading + (" (trial on a partial list)" if trial else ""), "model": "%s (claude -p, a session of its own)" % (" + ".join(rec["models"]) or model), "date": rec["date"],
                    "tokens": context + (rec["output_tokens"] or 0), "context": context, "output": rec["output_tokens"],
                    "cache_read": rec["cache_read_input_tokens"], "turns": rec["turns"], "seconds": secs, "list_price_usd": rec["cost_usd_at_list_price"],
                    "entries": len(ids), "groups": len(groups), "entries_joined": sum(len(g) for g in groups), "doubts": len(doubts)})
    print("%s %s: OK | entries %d | groups %d | entries in groups %d | doubts %d" % (caliph, reading, len(ids), len(groups), sum(len(g) for g in groups), len(doubts)))


if __name__ == "__main__":
    main()
