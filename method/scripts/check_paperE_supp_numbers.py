"""First-pass number check of the supplement: every number in it is looked for in the source files.

Usage: python -I -X utf8 method/scripts/check_paperE_supp_numbers.py <root> <supplement.md> [<earlier supplement.md>]
A number that also stands in the earlier supplement (built by script from the data) is marked as inherited.
"""
import glob
import os
import sys


def main():
    sys.stdout.reconfigure(encoding="utf-8")
    root, supp = sys.argv[1:3]
    earlier = open(sys.argv[3], encoding="utf-8").read() if len(sys.argv) > 3 else ""
    sys.path.insert(0, os.path.join(root, "method", "scripts"))
    import check_paperE_numbers as E
    B = E.B
    text = open(supp, encoding="utf-8").read()
    src, files = "", []
    for pat in E.SOURCES + ["analysis/unasked/*.md", "analysis/unasked/*.csv", "analysis/distinct-acts/*.md",
                            "analysis/focal/maskR/*.md", "evidence/author-apart/*.md", "evidence/author-sample/*.md",
                            "analysis/paperC/*.md", "analysis/paperC/*.txt", "analysis/paperD/*.md",
                            "analysis/thesis-b-tests/*.csv", "analysis/sunni-anchors.md", "analysis/focal/runR/*.md",
                            "evidence/sound/*.md", "analysis/response-counts.md", "analysis/review-*.md"]:
        for f in sorted(glob.glob(os.path.join(root, pat))):
            if f not in files:
                files.append(f)
                src += open(f, encoding="utf-8", errors="replace").read() + "\n"
    srcn = src.replace(",", "")
    earliern = earlier.replace(",", "")
    masked = text
    for rx in B.CITE:
        masked = rx.sub(lambda m: " " * len(m.group(0)), masked)
    n = miss = 0
    for m in B.NUM.finditer(masked):
        tok = m.group(0).rstrip(",")
        bare = tok.replace(",", "")
        if bare.rstrip("%") in [str(i) for i in range(10)]:
            continue
        n += 1
        if tok in src or bare in srcn:
            continue
        ctx = text[max(0, m.start() - 60): m.end() + 40].replace("\n", " ")
        tag = "inherited" if (tok in earlier or bare in earliern) else "NEW"
        miss += 1
        print("%-9s %-10s ...%s..." % (tag, tok, ctx))
    print("%d numbers; %d not found in %d source files" % (n, miss, len(files)))


if __name__ == "__main__":
    main()
