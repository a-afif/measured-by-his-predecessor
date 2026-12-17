"""Sum the tokens of a reader's run from its transcript, without printing the transcript.

Usage:  python -I method/scripts/agent_usage.py <transcript.jsonl> [<transcript.jsonl> ...]

A transcript is a JSONL file with one record per message. Each assistant message carries a `usage` block
(input, cache-write, cache-read and output tokens) and the model's id. A message can be written more than once
while it streams; the last record of each message id is used. Prints one line per file:
model | messages | tool calls | input | cache write | cache read | output | total | seconds.
"""
import json
import sys
from datetime import datetime


def find(o, key):
    """First value of `key` anywhere inside a nested record."""
    if isinstance(o, dict):
        if key in o:
            return o[key]
        for v in o.values():
            r = find(v, key)
            if r is not None:
                return r
    elif isinstance(o, list):
        for v in o:
            r = find(v, key)
            if r is not None:
                return r
    return None


def main():
    for path in sys.argv[1:]:
        msgs, tools, times, models = {}, 0, [], {}
        for line in open(path, encoding="utf-8", errors="replace"):
            line = line.strip()
            if not line:
                continue
            try:
                rec = json.loads(line)
            except ValueError:
                continue
            ts = rec.get("timestamp") if isinstance(rec, dict) else None
            if isinstance(ts, str):
                try:
                    times.append(datetime.fromisoformat(ts.replace("Z", "+00:00")))
                except ValueError:
                    pass
            msg = rec.get("message") if isinstance(rec, dict) else None
            if not isinstance(msg, dict) or msg.get("role") != "assistant":
                continue
            usage = msg.get("usage")
            if isinstance(usage, dict):
                msgs[msg.get("id") or len(msgs)] = usage
                if msg.get("model"):
                    models[msg["model"]] = models.get(msg["model"], 0) + 1
            for block in msg.get("content") or []:
                if isinstance(block, dict) and block.get("type") == "tool_use":
                    tools += 1
        keys = ("input_tokens", "cache_creation_input_tokens", "cache_read_input_tokens", "output_tokens")
        tot = {k: sum(int(u.get(k) or 0) for u in msgs.values()) for k in keys}
        secs = int((max(times) - min(times)).total_seconds()) if len(times) > 1 else 0
        ctx = [sum(int(u.get(k) or 0) for k in keys[:3]) for u in msgs.values()]   # what the model was sent at each message
        print("%s | messages %d | tool calls %d | input %d | cache write %d | cache read %d | output %d | total %d | seconds %d" % (
            ",".join(sorted(models)) or "?", len(msgs), tools, tot["input_tokens"], tot["cache_creation_input_tokens"],
            tot["cache_read_input_tokens"], tot["output_tokens"], sum(tot.values()), secs))
        if ctx:
            print("   sent to the model at the first message %d | at the last %d | at each: %s" % (ctx[0], ctx[-1], " ".join(str(c) for c in ctx)))


if __name__ == "__main__":
    main()
