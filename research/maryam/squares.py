"""Test new openings, keeping each pre-specified boundary separate."""

from collections import defaultdict
from itertools import pairwise
from math import isqrt
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "masud"))
from openings import quran, chapters, after, CHS, TARGET, value, c, save  # noqa: E402
from later import inventory, openings  # noqa: E402


def measure(words):
    text = "".join(words)
    amount = value(text)
    return len(text), amount


def starts(q, out):
    forms = chapters(q)
    roots = defaultdict(list)
    for n in CHS:
        if len(q[n, 1]) == 1:
            # The two parts of the initial letters of chapter 42 are separate verses.
            roots[value(q[n, 1][0])].append(n)
    assert q[1, 1] == ["بسم", "الله", "الرحمن", "الرحيم"]
    basmala = measure(q[1, 1])[1]
    assert basmala == 786
    rows = []
    for n in range(1, 115):
        for mode in ("two", "with_preface", "through_ordinary"):
            if mode == "through_ordinary" and n not in CHS:
                continue
            end = after(q, n)[0] if mode == "through_ordinary" else 2
            # Chapter 1 includes the invocation and 9 has none.
            prefix = q[1, 1] if mode == "with_preface" and n not in (1, 9) else []
            words = prefix + [w for v in range(1, end + 1) for w in q[n, v]]
            letters, amount = measure(words)
            z = isqrt(amount)
            root = z if z * z == amount else None
            refs = roots.get(root, [])
            keys = sorted({q[k, 1][0] for k in refs})
            rows.append(
                dict(
                    chapter=n,
                    form=forms.get(n, ""),
                    mode=mode,
                    last=end,
                    preface_added=int(bool(prefix)),
                    words=len(words),
                    letters=letters,
                    number=amount,
                    root=root,
                    match=" ".join(keys),
                    where=" ".join(map(str, refs)),
                )
            )
    windows = []
    for (n, v), (m, u) in pairwise(q):
        if n != m:
            continue
        assert u == v + 1
        t = q[n, v] + q[n, u]
        length, number = measure(t)
        if number == 48**2:
            windows.append(
                dict(
                    chapter=n,
                    first=v,
                    last=u,
                    words=len(t),
                    letters=length,
                    total=number,
                )
            )
    c.write(out / "squares.csv", rows)
    c.write(out / "two-verses.csv", windows)
    save(
        out / "reference.json",
        dict(
            first_verse_roots={
                n: dict(chapters=ns, forms=sorted({q[k, 1][0] for k in ns}))
                for n, ns in roots.items()
            },
            adjacent_inside_chapters=len(q) - 114,
        ),
    )
    return rows, windows


def later_sums(base, school, out):
    records = []
    for pin, words in inventory(base, school):
        for i, j, title in openings(words):
            p, idx, _ = words[i]
            bound = words[j + 1 : j + 6]
            t = [w for _, _, w in bound]
            length, num = measure([title] + t) if len(t) == 5 else (None, None)
            expected = value(TARGET[title][:2]) ** 2
            records.append(
                dict(
                    pin=pin,
                    p=p,
                    word=idx,
                    start=title,
                    surface=" ".join(v[2] for v in words[i : j + 1]),
                    following=" ".join(t),
                    letters=length,
                    value=num,
                    target=expected,
                    delta=num - expected if num is not None else None,
                    hit=int(num == expected),
                )
            )
    c.write(out / "later-sums.csv", records)
    return records


def main(base, school, qfile, out):
    out.mkdir(parents=True, exist_ok=True)
    q = quran(qfile)
    rows, windows = starts(q, out)
    print(
        "Squares:",
        [(r["chapter"], r["mode"], r["root"], r["match"]) for r in rows if r["root"]],
    )
    print("Two successive verses of value 2304:", windows)
    records = later_sums(base, school, out)
    print(
        "Cues:",
        len(records),
        "Complete:",
        sum(r["value"] is not None for r in records),
        "Hits:",
        sum(r["hit"] for r in records),
    )
    return rows, windows, records


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]), HERE)
