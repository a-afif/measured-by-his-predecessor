"""Build a revised Markdown file from an earlier one and a patch file. No AI involved.

Usage:  python -I -X utf8 method/scripts/paperE_build.py <in.md> <patch.md> <out.md>

paper-E is paper-D with the changes of `method/scripts/paperE_text.md`; its supplement is paper-D's with those of
`method/scripts/paperE_supp_text.md`. The patch file is a list of blocks. A block starts with a command line and
runs to the next command line:

  @@ LINE <start of a line>     replace that line by the block
  @@ AFTER <start of a line>    put the block after that line (with a blank line between)
  @@ ROW <start of a line>      put the block directly after that line, with no blank line (a further table row)
  @@ BEFORE <start of a line>   put the block before that line (with a blank line between)
  @@ DROP <start of a line>     delete that line (and one blank line after it)
  @@ SUB <start of a line>      inside that line replace the text above the line `==>` by the text below it
  @@ RANGE <start> ||| <end>    replace every line from the first to the second (both included) by the block

A start must match exactly one line and a SUB text must occur exactly once, or the build stops. Commands are
applied in the order written, each to the text as the commands before it left it.
"""
import io
import sys


def find(lines, start):
    hits = [i for i, l in enumerate(lines) if l.startswith(start)]
    if not hits:
        # an indented line (the command line itself cannot carry leading spaces)
        hits = [i for i, l in enumerate(lines) if l != l.lstrip() and l.lstrip().startswith(start)]
    if len(hits) != 1:
        sys.exit("'%s' matches %d lines" % (start[:70], len(hits)))
    return hits[0]


def main():
    src, patch, out = sys.argv[1:4]
    lines = io.open(src, encoding="utf-8").read().replace("\r\n", "\n").split("\n")
    blocks, cur = [], None
    for l in io.open(patch, encoding="utf-8").read().replace("\r\n", "\n").split("\n"):
        if l.startswith("@@ "):
            cmd, _, arg = l[3:].partition(" ")
            cur = [cmd, arg.strip(), []]
            blocks.append(cur)
        elif cur is not None:
            cur[2].append(l)
    n = 0
    for cmd, arg, body in blocks:
        while body and not body[-1].strip():
            body.pop()
        while body and not body[0].strip():
            body.pop(0)
        if cmd == "LINE":
            i = find(lines, arg)
            lines[i:i + 1] = body
        elif cmd == "AFTER":
            i = find(lines, arg)
            lines[i + 1:i + 1] = [""] + body
        elif cmd == "ROW":
            i = find(lines, arg)
            lines[i + 1:i + 1] = body
        elif cmd == "BEFORE":
            i = find(lines, arg)
            lines[i:i] = body + [""]
        elif cmd == "DROP":
            i = find(lines, arg)
            del lines[i:i + (2 if i + 1 < len(lines) and not lines[i + 1].strip() else 1)]
        elif cmd == "SUB":
            i = find(lines, arg)
            if "==>" not in body:
                sys.exit("SUB without ==> : " + arg[:60])
            k = body.index("==>")
            old, new = "\n".join(body[:k]).strip("\n"), "\n".join(body[k + 1:]).strip("\n")
            if lines[i].count(old) != 1:
                sys.exit("SUB text occurs %d times in the line '%s': %s" % (lines[i].count(old), arg[:50], old[:80]))
            lines[i] = lines[i].replace(old, new)
        elif cmd == "RANGE":
            a, _, b = arg.partition("|||")
            i, j = find(lines, a.strip()), find(lines, b.strip())
            if j < i:
                sys.exit("RANGE end before start: " + arg[:60])
            lines[i:j + 1] = body
        else:
            sys.exit("unknown command " + cmd)
        n += 1
    io.open(out, "w", encoding="utf-8", newline="\n").write("\n".join(lines))
    print("%d changes applied: %s -> %s (%d lines)" % (n, src, out, len(lines)))


if __name__ == "__main__":
    main()
