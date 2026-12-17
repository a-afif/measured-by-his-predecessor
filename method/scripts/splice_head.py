"""Replace the head of a text file, up to (not including) the first line that starts with a given marker, by the
text of another file. The line endings of the target are kept.

Usage:  python -I method/scripts/splice_head.py <target> <marker> <new head file>
"""
import io
import sys

target, marker, head = sys.argv[1], sys.argv[2], sys.argv[3]
raw = io.open(target, encoding="utf-8", newline="").read()
crlf = "\r\n" in raw
text = raw.replace("\r\n", "\n")
lines = text.split("\n")
at = next(i for i, l in enumerate(lines) if l.startswith(marker))
new = io.open(head, encoding="utf-8").read().replace("\r\n", "\n")
out = new.rstrip("\n") + "\n\n" + "\n".join(lines[at:])
if crlf:
    out = out.replace("\n", "\r\n")
io.open(target, "w", encoding="utf-8", newline="").write(out)
print("replaced %d lines of %s by %d; line endings %s" % (at, target, new.count("\n"), "CRLF" if crlf else "LF"))
