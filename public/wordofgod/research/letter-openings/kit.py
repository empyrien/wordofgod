"""Write the lists for reading the detached letters of INBA 3 in photographs, without giving any typed reading.

Usage: python3 kit.py inba3.txt ../changed-word-reading/manuscript-check/results.csv ../text-families/folios.csv OUTDIR
"""
import csv
import re
import sys
from pathlib import Path

sys.dont_write_bytecode = True
sys.path.insert(0, str(Path(__file__).resolve().parent.parent))
import header_review as earlier

MARK = re.compile(r"(?:^|\s)ص\s*(\d+)\b")
PARTS = 4


def clean(part):
    return " ".join(MARK.sub(" ", part).split())


def main():
    text = Path(sys.argv[1]).read_text(encoding="utf-8")
    done = {int(r["chapter"]) for r in csv.DictReader(open(sys.argv[2], encoding="utf-8")) if r["check"] == "letters"}
    pdf = {int(r["page"]): r["standard_pdf"] for r in csv.DictReader(open(sys.argv[3], encoding="utf-8"))}
    index = {n: page for n, page, _, _ in earlier.extract(text)}
    found = {n: raw for n, _, raw, _ in earlier.extract(text)}
    heads = list(earlier.HEADING.finditer(text))
    rows = []
    for n, head in enumerate(heads, 1):
        if n in done:
            continue
        body = text[head.end():heads[n].start() if n < 111 else len(text)]
        marks = [m for m in MARK.finditer(text[:head.start()])]
        page = int(marks[-1].group(1)) if marks else index.get(n)
        parts = [clean(p) for p in body.split("*")]
        parts = [p for p in parts if earlier.letters(p)]
        if n in found:
            i = next(i for i, p in enumerate(parts) if earlier.letters(re.sub(r"\([^)]*\)", "", p)) == earlier.letters(found[n]))
            before, after = parts[i - 1], parts[i + 1]
        else:
            before, after = (parts[0], parts[1]) if n != 1 else (parts[0], parts[1])
            # Typed without letters: the reader is told where the verse ends and the prose starts, like everywhere else.
            if n != 1:
                i = next(i for i, p in enumerate(parts) if "بسم" not in earlier.letters(p))
                before, after = parts[i], parts[i + 1]
        rows.append((n, clean(head.group()), page, index.get(n), before.split()[-6:], after.split()[:7]))
    out = Path(sys.argv[4])
    for k in range(PARTS):
        lines = []
        for n, title, page, listed, before, after in rows[k::PARTS]:
            photo = pdf.get(page, page + 4 if page else "?")
            lines.append(f"- **c{n:03d}**: chapter {n}, headed «{title}». Written page {page}, PDF page {photo}"
                         + (f" (the typed table of contents says page {listed}, PDF page {pdf.get(listed, '?')})" if listed and listed != page else "")
                         + f".\n  The words before end: «{' '.join(before)}»\n  The words after begin: «{' '.join(after)}»")
        (out / f"part-{k + 1}.md").write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(len(rows), "chapters")


if __name__ == "__main__":
    main()
