"""Run one reader of module S as a separate session that has nothing but the sheet, its batch and two tools.

Usage:  python -I method/scripts/run_sound_reader.py <root> <batch> <read1|read2>

The reader is the command-line program `claude` in print mode, model Sonnet, started in an empty folder outside the
project so that it is given none of the project's notes: its whole brief is the short text SYSTEM below, the prompt
PROMPT, the instruction sheet and the batch file. It has two tools, Read and Write, and may touch only
<root>/evidence/sound and <root>/method. No web, no library, no shell. It is not told whether a first reading exists.

The reasoning effort is not chosen here: the setting inherited from the calling session is removed, so the reader
runs at the model's own default.

When the reader has finished, a short record is written to <root>/evidence/sound/logs/<batch>.<read1|read2>.json
(tokens, turns, seconds, the reader's closing report) and one line is printed. "context" is what the reader held at
the end (everything it was sent, counted once); it is the figure comparable with the pilot's.
"""
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

SYSTEM = """You are a careful reader of printed pages for a research project.

Your task names an instruction sheet, a batch file and an output folder. Read the sheet and the batch file first, then the page images the batch file lists, then write the output files the sheet asks for.

- Follow the instruction sheet to the letter.
- Work only from the page images you are given. Open no other file.
- Add nothing from memory. You cannot look anything up, and you do not need to.
- Copy Arabic exactly as it is printed, without the vowel marks.
- Write your output only with the Write tool.
- When you have written the files, reply with the short report the sheet asks for, and nothing else."""

PROMPT = """You are a reader for module S of a research project.

Do exactly this, in this order.

1. In ONE message, read these two files with the Read tool:
   - {sheet}  (the instruction sheet: follow it to the letter)
   - {batch_file}  (your batch: {own} own pages, {tails} tail pages, {parts} parts)
2. In ONE message, read every page image the batch file lists ({images} Read calls in that one message).
3. Write the lines of each part with ONE Write call, each in a message of its own, part 1 first, to these files:
{outputs}
4. Reply as the last section of the sheet says.

Hard rules:
- Work only from the page images. Open no file other than the sheet, the batch file and the images it lists. Nothing from memory. Use no tool other than Read and Write.
- Copy Arabic exactly as printed, without the vowel marks. `pdf_page` and `printed_page` are JSON numbers; `report_no` is a JSON string. A report that is an act of leading has all nineteen fields of the sheet, in the sheet's order; one that is not has the short line.
- Summaries are plain and respectful (see "Manners" in the sheet)."""


def main():
    root, batch, folder = os.path.abspath(sys.argv[1]), sys.argv[2], sys.argv[3]
    sys.stdout.reconfigure(encoding="utf-8")
    if folder not in ("read1", "read2"):
        sys.exit("the folder is read1 or read2")
    sound = os.path.join(root, "evidence", "sound")
    method = os.path.join(root, "method")
    batch_file = os.path.join(sound, "in", batch + ".json")
    b = json.load(open(batch_file, encoding="utf-8"))
    out_dir = os.path.join(sound, folder)
    log_dir = os.path.join(sound, "logs")
    os.makedirs(out_dir, exist_ok=True)
    os.makedirs(log_dir, exist_ok=True)
    outs = [os.path.join(out_dir, p["output_name"]) for p in b["parts"]]
    there = [o for o in outs if os.path.exists(o)]
    if there:
        sys.exit("output exists already, remove it first: " + ", ".join(there))
    own = sum(1 for p in b["pages"] if not p["tail"])
    tails = sum(1 for p in b["pages"] if p["tail"])
    prompt = PROMPT.format(sheet=os.path.join(method, "sound-leading-instructions.md"), batch_file=batch_file, own=own, tails=tails,
                           parts=len(b["parts"]), images=len(b["pages"]),
                           outputs="\n".join("   - part %d: %s" % (p["part"], o) for p, o in zip(b["parts"], outs)))
    exe = shutil.which("claude")
    if not exe:
        sys.exit("the program claude was not found")
    env = dict(os.environ)
    env.pop("CLAUDE_EFFORT", None)          # the caller's effort setting is not passed on
    cwd = tempfile.mkdtemp(prefix="sound-reader-")
    cmd = [exe, "-p", prompt, "--model", "sonnet", "--system-prompt", SYSTEM, "--tools", "Read,Write",
           "--allowedTools", "Read", "Write", "--permission-mode", "dontAsk", "--add-dir", sound, method,
           "--strict-mcp-config", "--setting-sources", "local", "--no-session-persistence",
           "--output-format", "json", "--max-budget-usd", "8"]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=cwd, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=2400)
    except subprocess.TimeoutExpired:
        sys.exit("%s %s: no answer after 40 minutes" % (batch, folder))
    finally:
        shutil.rmtree(cwd, ignore_errors=True)
    secs = int(time.time() - t0)
    raw = p.stdout.decode("utf-8", "replace").strip()
    try:
        o = json.loads(raw)
    except ValueError:
        print("%s %s: the reader's answer is not JSON | exit %d | %s | %s" % (batch, folder, p.returncode, raw[:300], p.stderr.decode("utf-8", "replace")[:300]))
        sys.exit(1)
    u = o.get("usage") or {}
    rec = {"batch": batch, "reading": folder, "date": time.strftime("%Y-%m-%d"), "seconds": secs, "turns": o.get("num_turns"),
           "is_error": o.get("is_error"), "subtype": o.get("subtype"), "stop_reason": o.get("stop_reason"),
           "input_tokens": u.get("input_tokens"), "cache_creation_input_tokens": u.get("cache_creation_input_tokens"),
           "cache_read_input_tokens": u.get("cache_read_input_tokens"), "output_tokens": u.get("output_tokens"),
           "context": (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0),
           "cost_usd_at_list_price": o.get("total_cost_usd"),
           "models": {m: {k: v.get(k) for k in ("inputTokens", "outputTokens", "cacheReadInputTokens", "cacheCreationInputTokens", "contextWindow")}
                      for m, v in (o.get("modelUsage") or {}).items()},
           "permission_denials": len(o.get("permission_denials") or []), "own_pages": own, "images": len(b["pages"]),
           "parts_written": [os.path.basename(x) for x in outs if os.path.exists(x)], "reply": o.get("result")}
    with open(os.path.join(log_dir, "%s.%s.json" % (batch, folder)), "w", encoding="utf-8", newline="\n") as fh:
        json.dump(rec, fh, ensure_ascii=False, indent=1)
    print("%s %s | context %s | output %s | cache read %s | turns %s | seconds %d | parts written %d of %d | denials %d | error %s" % (
        batch, folder, rec["context"], rec["output_tokens"], rec["cache_read_input_tokens"], rec["turns"], secs,
        len(rec["parts_written"]), len(outs), rec["permission_denials"], rec["is_error"]))
    print("--- the reader's report:")
    print((o.get("result") or "")[:2500])
    sys.exit(0 if len(rec["parts_written"]) == len(outs) and not o.get("is_error") else 1)


if __name__ == "__main__":
    main()
