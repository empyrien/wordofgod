"""Prepare shuffled Arabic contexts without calculating the selected chains."""

import csv
import re
import sys
from collections import defaultdict
from pathlib import Path

from actions import limit
from strips import write

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
from inventory import normalize


def inputs(private):
    key = {r["id"]: r for r in csv.DictReader((private / "context-key.csv").open())}
    forms = {}
    for s in (HERE / "action-forms.txt").read_text().splitlines():
        if s.startswith("#") or not s:
            continue
        code, *words = s.split()
        for word in words:
            forms[word] = code
    out = {}
    bywork = defaultdict(lambda: defaultdict(list))
    for s in (private / "contexts.txt").read_text().splitlines():
        item = s.split()[0]
        r = key[item]
        word = normalize(re.search(r"\[([^\]]+)\]", s)[1])
        code = forms.get(word) or forms.get("*" + word[-4:])
        if code:
            bywork[r["work"]][int(r["paragraph"])].append(tuple(map(int, code)))
            out[item] = (s, code, r)
    bounds = {p: limit([v[k] for k in sorted(v)]) for p, v in bywork.items()}
    return {i: t for i, t in out.items() if bounds[t[2]["work"]] >= 12}, bounds


def main(private, output):
    d, bounds = inputs(private)
    print(bounds, len(d))
    rows = []
    for j in range(6):
        packet = sorted(d)[j::6]
        (private / f"tag-{j + 1}-1.txt").write_text("".join(d[i][0] + "\n" for i in packet))
        for k, i in enumerate(packet, 1):
            _, code, r = d[i]
            rows.append([i, j + 1, k, code, r["work"], r["paragraph"], r["word"]])
    write(output, "action-sites", "id packet row possible work paragraph word", rows)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
