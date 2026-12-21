"""Locate continuous passages on either side of the matrix by character overlap.
These are lookup candidates, not p-values or evidence of independent descent.
"""

from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import sys
import re
import json
from rows import c, HERE, save, normalized, value
from headings import PREFIXES

LENGTH = 19  # explicit exploratory threshold, separately check 24 and 36
TARGET = "BB00108"
FIRST = "وحيد محبوب بيدوي جزل اله ماجد ? باسط وازع ملوك حق".split()
KNOWN = {8, 9}


def letter(p):
    return c.inv.normalize(p).replace(" ", "")


def index(a, n):
    seen = defaultdict(list)
    for p, s in a.items():
        for i in range(len(s) - n + 1):
            seen[s[i : i + n]].append((p, i))
    return seen


def locations(a, table, b, n):
    for q, t in b.items():
        for j in range(len(t) - n + 1):
            for p, i in table.get(t[j : j + n], ()):
                s = a[p]
                if i and j and s[i - 1] == t[j - 1]:
                    continue
                size = n
                while (
                    i + size < len(s)
                    and j + size < len(t)
                    and s[i + size] == t[j + size]
                ):
                    size += 1
                yield p, q, i, j, size


def compare(a, table, b, k, n):
    seen = defaultdict(list)
    for p, q, i, j, size in locations(a, table, b, n):
        seen[p].append((q, i, j, size))
    for p, hits in sorted(seen.items()):
        q, i, j, longest = max(hits, key=lambda h: h[-1])
        d = {
            f"covered_{threshold}": len(
                {
                    u
                    for _, off, _, length in hits
                    if length >= threshold
                    for u in range(off, off + length)
                }
            )
            for threshold in (19, 24, 36)
        }
        yield dict(
            p=p,
            letters=len(a[p]),
            record=k,
            best_p=q,
            longest=longest,
            offset=i + 1,
            other_offset=j + 1,
            **d,
        )


def slot_report(paras, out):
    templates = json.loads((HERE.parent / "machine" / "fifth.json").read_text())
    assert len(templates["pi"]) == 19
    t = normalized(paras[3]).split()
    literal = []
    for j, (w, b) in enumerate(zip(FIRST, templates["base"], strict=True), 1):
        x = t[j + 1]
        literal.append(
            dict(
                column=j,
                token=j + 2,
                target=w,
                input=b,
                observed=x,
                abjad=value(x),
                known=int(j in KNOWN),
                exact=int(x in {p + w for p in PREFIXES}),
                equal=int(b == value(x)),
            )
        )
    c.write(out / "fixed_offset.csv", literal)
    grid = []
    for i in range(1, 20):
        parts = [c.inv.normalize(z) for z in re.split(r"[-–]", paras[i + 2])]
        parts = [z for z in parts if z]
        source = templates["pi"][i - 1]
        assert len(parts) == (11 if i < 5 else 1)
        for j, x in enumerate(parts, 1):
            left = source["names"][j - 1]
            goal = FIRST[j - 1] if i == 1 else left
            b = templates["base"][j - 1] * i
            grid.append(
                dict(
                    figure=i,
                    column=j,
                    table=left,
                    target=goal,
                    second=x,
                    exact=int(goal == x),
                    table_same=int(x == left),
                    ordinary=b,
                    abjad=value(x.replace(" ", "")),
                    equal=int(value(x.replace(" ", "")) == b),
                )
            )
    c.write(out / "slots.csv", grid)
    return grid


def run_leaf(base, out):
    target = next(raw for k, _, raw in c.inv.records(base, "BB") if k == TARGET)
    pars = dict(enumerate(c.inv.paragraphs(target), 1))
    a = {p: letter(s) for p, s in pars.items()}
    idx = index(a, LENGTH)
    matches = []
    works = 0
    for k, _, raw in c.inv.records(base, "BB"):
        if k == TARGET:
            continue
        b = {p: letter(s) for p, s in enumerate(c.inv.paragraphs(raw), 1)}
        works += 1
        matches += list(compare(a, idx, b, k, LENGTH))
    matches.sort(key=lambda x: (x["p"], -x["covered_19"], -x["longest"], x["record"]))
    c.write(out / "source_candidates.csv", matches)
    checked = Counter(r["p"] for r in matches)
    grid = slot_report(pars, out)
    data = dict(
        work=TARGET,
        raw_sha256=sha256(target).hexdigest(),
        other_records=works,
        digits=[int(w) for w in normalized(pars[3]).split() if w.isdecimal()],
        sizes={p: len(normalized(s).split()) for p, s in pars.items()},
        candidate_works=checked,
    )
    save(out / "catalogue.json", data)
    return matches, grid, data


if __name__ == "__main__":
    matches, grid, data = run_leaf(Path(sys.argv[1]), HERE)
    print(data)
    seen = set()
    for x in matches:
        if x["p"] not in seen:
            print(*x.values())
            seen.add(x["p"])
