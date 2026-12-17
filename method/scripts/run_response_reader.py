"""Run one reader of module R as a separate session that is handed nothing but the sheet and the parts of its batch.

Usage:  python -I method/scripts/run_response_reader.py <root> <pilot|full> <batch> <read1|read2>

The reader is the command-line program `claude` in print mode, model Sonnet. It is started in a new, empty folder
outside the project, into which only the instruction sheet and the batch's part files are copied. It is given none
of the project's notes, no earlier reading, no event id, and is not told which reading it is or that a pilot is
being run. Its tools are Read and Write, and it may touch only that folder. No web, no library, no shell.

The reasoning effort is not chosen here: the setting inherited from the calling session is removed, so the reader
runs at the model's own default.

When the reader has finished, its part files are copied to <stage>/raw/<read1|read2>/, a record of the run is
written to <stage>/logs/<batch>.<read1|read2>.json (tokens, turns, seconds, the reader's closing report), and the
output is checked, joined and logged by finish_response_batch.finish(). <stage> is <root>/analysis/focal/pilotR for
the pilot and <root>/analysis/focal/runR for the full reading.

"context" is what the reader held at the end (everything it was sent, counted once); with the output it is the
figure logged as the tokens of the run.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

sys.path.insert(0, os.path.dirname(os.path.abspath(__file__)))

SYSTEM = """You are a careful reader of Arabic historical texts for a research project.

Your task names an instruction sheet, the part files of a batch and the output files. Read the sheet and the part files first, then write the output files the sheet asks for.

- Follow the instruction sheet to the letter.
- Work only from the passages you are given. Open no other file.
- Add nothing from memory. You cannot look anything up, and you do not need to.
- Copy Arabic exactly as it stands, without the vowel marks.
- Write your output only with the Write tool.
- When you have written the files, reply with the short report the sheet asks for, and nothing else."""

PROMPT = """You are a reader for module R of a research project.

Do exactly this, in this order.

1. In ONE message, read these files with the Read tool:
   - {sheet}  (the instruction sheet: follow it to the letter)
{parts}
2. Write the lines of each part with ONE Write call, each in a message of its own, part 1 first, to these files:
{outputs}
3. Reply as the last section of the sheet says.

Hard rules:
- Work only from the passages. Open no file other than the sheet and the part files. Bring nothing from memory about these happenings. Use no tool other than Read and Write.
- One line for every event of a part, in the order of the part ({counts}). Every encounter has all fifteen fields of the sheet, in the sheet's order.
- Each Arabic quotation is 6 to 30 words in a row, copied exactly from the passage of the row you name: nothing left out, nothing added, no dots.
- Summaries are plain and respectful, as the sheet asks."""


def stage(work, sheet, part_files):
    """Copy the sheet and the parts into the reader's folder. -> (sheet path, part paths, output paths)"""
    s = os.path.join(work, "sheet.md")
    shutil.copyfile(sheet, s)
    parts, outs = [], []
    for k, p in enumerate(part_files, 1):
        d = os.path.join(work, "part%d.txt" % k)
        shutil.copyfile(p, d)
        parts.append(d)
        outs.append(os.path.join(work, "out-part%d.jsonl" % k))
    return s, parts, outs


MASK_NOTE = """

Names in this batch:
- In every passage the names of the two caliphs have been replaced by «الخليفة (س)» and «الخليفة (ص)». Which caliph each stands for is not given, and it differs from event to event.
- Wherever the sheet asks for `caliph`, write «س» or «ص», as the passage has it.
- Code each encounter only from what the passages say."""


def prompt(sheet, parts, outs, counts, masked=False):
    """The reader's task. With masked=True (the masking test, method/masking-test-rule.md section 4) one paragraph is
    added on the tokens; nothing else differs."""
    return PROMPT.format(sheet=sheet,
                         parts="\n".join("   - %s  (part %d of your batch)" % (p, k) for k, p in enumerate(parts, 1)),
                         outputs="\n".join("   - part %d: %s" % (k, o) for k, o in enumerate(outs, 1)),
                         counts=", ".join("part %d: %d events" % (k, n) for k, n in enumerate(counts, 1))) + (MASK_NOTE if masked else "")


def sheet_state(sheet, mark):
    """-> (sha256 of the sheet, "not frozen" | "frozen" | "changed since it was frozen").
    The mark is a file beside the sheet whose first word is the sha256 the sheet had when it was frozen."""
    import hashlib
    with open(sheet, "rb") as fh:
        digest = hashlib.sha256(fh.read()).hexdigest()
    if not os.path.exists(mark):
        return digest, "not frozen"
    with open(mark, encoding="utf-8") as fh:
        frozen = (fh.read().split() or [""])[0]
    return digest, "frozen" if frozen == digest else "changed since it was frozen"


def stage_dir(root, stage_name):
    if stage_name not in ("pilot", "full", "mask"):
        sys.exit("the stage is pilot, full or mask")
    return os.path.join(root, "analysis", "focal", {"pilot": "pilotR", "full": "runR", "mask": "maskR"}[stage_name])


def main():
    import finish_response_batch as FB
    root, stage_name, batch, folder = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3], sys.argv[4]
    sys.stdout.reconfigure(encoding="utf-8")
    if stage_name == "mask":
        if folder != "mask":
            sys.exit("the reading of the stage mask is called mask")
        import make_masked_batches as MB
        if MB.rule_state(root)[1] != "frozen":
            sys.exit("the masking rule is not frozen, or was changed after it was frozen: no reader is run")
    elif folder not in ("read1", "read2"):
        sys.exit("the reading is read1 or read2")
    sd = stage_dir(root, stage_name)
    in_dir = os.path.join(sd, "in") if stage_name == "mask" else os.path.join(root, "analysis", "focal", "in")
    items = [json.loads(x) for x in open(os.path.join(in_dir, batch + ".jsonl"), encoding="utf-8") if x.strip()]
    n_parts = max(it["part"] for it in items)
    counts = [sum(1 for it in items if it["part"] == k) for k in range(1, n_parts + 1)]
    part_files = [os.path.join(in_dir, "%s.part%d.txt" % (batch, k)) for k in range(1, n_parts + 1)]
    raw_dir, log_dir = os.path.join(sd, "raw", folder), os.path.join(sd, "logs")
    os.makedirs(raw_dir, exist_ok=True)
    os.makedirs(log_dir, exist_ok=True)
    kept = [os.path.join(raw_dir, "%s.part%d.jsonl" % (batch, k)) for k in range(1, n_parts + 1)]
    there = [o for o in kept if os.path.exists(o)]
    if there:
        sys.exit("output exists already, remove it first: " + ", ".join(there))
    exe = shutil.which("claude")
    if not exe:
        sys.exit("the program claude was not found")
    sheet_src = os.path.join(root, "method", "response-reading-instructions.md")
    sheet_sha, state = sheet_state(sheet_src, os.path.join(root, "method", "response-reading-instructions.frozen"))
    if state == "changed since it was frozen":
        sys.exit("the instruction sheet was changed after it was frozen: no reader is run")
    work = tempfile.mkdtemp(prefix="response-reader-")
    sheet, parts, outs = stage(work, sheet_src, part_files)
    env = dict(os.environ)
    env.pop("CLAUDE_EFFORT", None)          # the caller's effort setting is not passed on
    cmd = [exe, "-p", prompt(sheet, parts, outs, counts, masked=stage_name == "mask"), "--model", "sonnet", "--system-prompt", SYSTEM, "--tools", "Read,Write",
           "--allowedTools", "Read", "Write", "--permission-mode", "dontAsk", "--add-dir", work,
           "--strict-mcp-config", "--setting-sources", "local", "--no-session-persistence",
           "--output-format", "json", "--max-budget-usd", "6"]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=work, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=2400)
        for o, k in zip(outs, kept):
            if os.path.exists(o):
                shutil.copyfile(o, k)
    except subprocess.TimeoutExpired:
        sys.exit("%s %s: no answer after 40 minutes" % (batch, folder))
    finally:
        shutil.rmtree(work, ignore_errors=True)
    secs = int(time.time() - t0)
    raw = p.stdout.decode("utf-8", "replace").strip()
    try:
        o = json.loads(raw)
    except ValueError:
        print("%s %s: the reader's answer is not JSON | exit %d | %s | %s" % (batch, folder, p.returncode, raw[:300], p.stderr.decode("utf-8", "replace")[:300]))
        sys.exit(1)
    u = o.get("usage") or {}
    rec = {"batch": batch, "stage": stage_name, "reading": folder, "date": time.strftime("%Y-%m-%d"), "seconds": secs, "turns": o.get("num_turns"),
           "is_error": o.get("is_error"), "subtype": o.get("subtype"), "stop_reason": o.get("stop_reason"),
           "input_tokens": u.get("input_tokens"), "cache_creation_input_tokens": u.get("cache_creation_input_tokens"),
           "cache_read_input_tokens": u.get("cache_read_input_tokens"), "output_tokens": u.get("output_tokens"),
           "context": (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0),
           "cost_usd_at_list_price": o.get("total_cost_usd"),
           "models": {m: {k: v.get(k) for k in ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens", "contextWindow")}
                      for m, v in (o.get("modelUsage") or {}).items()},
           "sheet_sha256": sheet_sha, "sheet_state": state,
           "permission_denials": len(o.get("permission_denials") or []), "events": len(items), "parts": n_parts,
           "characters": sum(os.path.getsize(f) for f in part_files),
           "parts_written": [os.path.basename(x) for x in kept if os.path.exists(x)], "reply": o.get("result")}
    with open(os.path.join(log_dir, "%s.%s.json" % (batch, folder)), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(rec, fh, ensure_ascii=False, indent=1)
    print("%s %s | context %s | output %s | cache read %s | turns %s | seconds %d | parts written %d of %d | denials %d | error %s" % (
        batch, folder, rec["context"], rec["output_tokens"], rec["cache_read_input_tokens"], rec["turns"], secs,
        len(rec["parts_written"]), n_parts, rec["permission_denials"], rec["is_error"]))
    print("--- the reader's report:")
    print((o.get("result") or "")[:2500])
    if len(rec["parts_written"]) != n_parts or o.get("is_error"):
        sys.exit(1)
    print("--- the check:")
    sys.exit(FB.finish(root, stage_name, folder, batch))


if __name__ == "__main__":
    main()
