"""Append the text of one file to another, keeping the line endings of the file appended to.

Usage:  python -I method/scripts/append_text.py <target> <file to append>
"""
import io
import sys

target, add = sys.argv[1], sys.argv[2]
raw = io.open(target, encoding="utf-8", newline="").read()
crlf = "\r\n" in raw
new = io.open(add, encoding="utf-8").read().replace("\r\n", "\n")
if crlf:
    new = new.replace("\n", "\r\n")
if not raw.endswith("\n"):
    raw += "\r\n" if crlf else "\n"
io.open(target, "w", encoding="utf-8", newline="").write(raw + new)
print("appended %d lines to %s; line endings %s" % (new.count("\n"), target, "CRLF" if crlf else "LF"))
