"""Run one blind reader: a separate `claude -p` session that holds nothing but a frozen sheet and one batch file.

Usage: python -I run_blind_reader.py <sheet.md> <sheet.frozen> <batch.txt> <out.jsonl> <log.json> [model]

The reader starts in a new, empty folder outside the project. Only the sheet and the batch are copied
there. It may use Read and Write in that folder and nothing else: no web, no library, no shell, no MCP,
no project notes. The caller's effort setting is not passed on. The sheet must match the sha256 in
<sheet.frozen>, or no reader runs. The run is logged (tokens, seconds, the reader's reply) to <log.json>.
"""
import hashlib
import json
import os
import shutil
import subprocess
import sys
import tempfile
import time

SYSTEM = """You are a careful reader of Arabic texts for a research project.
Read the instruction sheet and the batch file you are given, then write the output file the sheet asks for.
- Follow the sheet to the letter.
- Work only from the passages you are given. Open no other file. Add nothing from memory.
- Copy Arabic exactly as it stands, without vowel marks.
- Write your output only with the Write tool, then reply with the short report the sheet asks for."""

PROMPT = """Do exactly this, in this order.
1. In ONE message, read these two files with the Read tool:
   - {sheet}  (the instruction sheet: follow it to the letter)
   - {batch}  (your batch: {n} passages)
2. Write one JSON line for every passage, in order, with ONE Write call, to: {out}
3. Reply as the last section of the sheet says.
Hard rules: open no other file; use no tool other than Read and Write; bring nothing from memory."""


def main():
    sheet_src, mark, batch_src, out_dst, log_dst = sys.argv[1:6]
    model = sys.argv[6] if len(sys.argv) > 6 else "sonnet"
    digest = hashlib.sha256(open(sheet_src, "rb").read()).hexdigest()
    frozen = (open(mark, encoding="utf-8").read().split() or [""])[0] if os.path.exists(mark) else ""
    if digest != frozen:
        sys.exit("the sheet is not frozen or was changed after it was frozen: no reader is run")
    if os.path.exists(out_dst):
        sys.exit("output exists already: " + out_dst)
    exe = shutil.which("claude")
    if not exe:
        sys.exit("the program claude was not found")
    text = open(batch_src, encoding="utf-8").read()
    n = text.count("\n### ") + (1 if text.startswith("### ") else 0)
    work = tempfile.mkdtemp(prefix="blind-reader-")
    sheet = os.path.join(work, "sheet.md")
    batch = os.path.join(work, "batch.txt")
    out = os.path.join(work, "out.jsonl")
    shutil.copyfile(sheet_src, sheet)
    shutil.copyfile(batch_src, batch)
    env = dict(os.environ)
    env.pop("CLAUDE_EFFORT", None)
    cmd = [exe, "-p", PROMPT.format(sheet=sheet, batch=batch, out=out, n=n), "--model", model,
           "--system-prompt", SYSTEM, "--tools", "Read,Write", "--allowedTools", "Read", "Write",
           "--permission-mode", "dontAsk", "--add-dir", work, "--strict-mcp-config", "--setting-sources", "local",
           "--no-session-persistence", "--output-format", "json", "--max-budget-usd", "8"]
    t0 = time.time()
    try:
        p = subprocess.run(cmd, cwd=work, env=env, stdin=subprocess.DEVNULL, capture_output=True, timeout=3000)
        if os.path.exists(out):
            os.makedirs(os.path.dirname(os.path.abspath(out_dst)), exist_ok=True)
            shutil.copyfile(out, out_dst)
    except subprocess.TimeoutExpired:
        sys.exit("no answer after 50 minutes: " + batch_src)
    finally:
        shutil.rmtree(work, ignore_errors=True)
    raw = p.stdout.decode("utf-8", "replace").strip()
    try:
        o = json.loads(raw)
    except ValueError:
        print("not JSON | exit %d | %s | %s" % (p.returncode, raw[:300], p.stderr.decode("utf-8", "replace")[:300]))
        sys.exit(1)
    u = o.get("usage") or {}
    rec = {"batch": os.path.basename(batch_src), "model": model, "date": time.strftime("%Y-%m-%d"),
           "seconds": int(time.time() - t0), "turns": o.get("num_turns"), "is_error": o.get("is_error"),
           "input_tokens": u.get("input_tokens"), "cache_creation_input_tokens": u.get("cache_creation_input_tokens"),
           "cache_read_input_tokens": u.get("cache_read_input_tokens"), "output_tokens": u.get("output_tokens"),
           "context": (u.get("input_tokens") or 0) + (u.get("cache_creation_input_tokens") or 0),
           "cost_usd_at_list_price": o.get("total_cost_usd"), "sheet_sha256": digest, "passages": n,
           "written": os.path.exists(out_dst), "reply": o.get("result")}
    os.makedirs(os.path.dirname(os.path.abspath(log_dst)), exist_ok=True)
    with open(log_dst, "w", encoding="utf-8") as fh:
        json.dump(rec, fh, ensure_ascii=False, indent=1)
    sys.stdout.reconfigure(encoding="utf-8")
    print("%s | context %s | output %s | seconds %d | written %s | error %s" % (
        rec["batch"], rec["context"], rec["output_tokens"], rec["seconds"], rec["written"], rec["is_error"]))
    print((o.get("result") or "")[:600])
    sys.exit(0 if rec["written"] and not o.get("is_error") else 1)


if __name__ == "__main__":
    main()
