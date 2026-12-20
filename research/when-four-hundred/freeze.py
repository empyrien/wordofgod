"""Write only the registered guesses, positions, cue words and masked context digests."""

import argparse
from collections import Counter, defaultdict
from pathlib import Path
from corpus import HERE, corpora, library, save, write
from measure import common, endings, fitted, numbers, trials


def windows(w, i, size=11):
    # Require 3 words on each side if possible. A paragraph shorter
    # than 7 words is omitted from the strict comparison.
    size = min(size, len(w))
    if i >= len(w) or size < 7:
        return ()
    a = max(0, min(i - size // 2, len(w) - size))
    return tuple(w[a : a + size])


def duplicates(candidates, volumes):
    sizes = sorted({len(x) for x in candidates if x})
    matched = set()
    for _, _, w in library(volumes):
        for m in sizes:
            for i in range(len(w) - m + 1):
                row = tuple(w[i : i + m])
                if row in candidates:
                    matched.add(row)
    return matched


def build(base, update, volumes, show=False, extra=None):
    counts = fitted()
    marks = Counter()
    populations = defaultdict(Counter)
    rows = []
    saved = []
    terms = set()
    for g, k, ps, lang in corpora(base, update, extra):
        populations[g]["works"] += 1
        populations[g]["paragraphs"] += len(ps)
        populations[g]["tokens"] += sum(map(len, ps.values()))
        if g == "BB":
            for key, t in endings(k, ps):
                counts[key][t] += 1
            continue
        if not rows:
            mode = common(counts)
        for tr in trials(g, k, ps, lang, mode, marks):
            bits = [windows(ps[n], i) for n, i in tr.targets]
            terms.update(b for b in bits if b)
            rows.append((tr.meta, bits))
            if show:
                saved.append(tr.reveal(ps))
    overlaps = duplicates(terms, volumes)
    output = []
    for z, (row, bits) in enumerate(rows):
        flag = (
            "BRL"
            if any(b in overlaps for b in bits)
            else ("short" if not all(bits) else "clear")
        )
        row = dict(**row, copy_check=flag)
        if show:
            row.update(saved[z])
        output.append(row)
    results = sorted(
        output,
        key=lambda r: (r["test"], r["id"], numbers(r["start"]), numbers(r["source"])),
    )
    marked = set()
    for r in results:
        label = (r["test"], r["id"])
        r["first"] = int(label not in marked)
        marked.add(label)
    summary = dict(
        sources=dict(populations),
        bab_modes=common(counts),
        counts={".".join(k): v for k, v in marks.items()},
    )
    return results, summary


def args():
    parser = argparse.ArgumentParser()
    for name in ("base", "update", "volumes"):
        parser.add_argument(name, type=Path)
    parser.add_argument("--out", type=Path, default=HERE)
    return parser.parse_args()


def run(a):
    rows, scope = build(a.base, a.update, a.volumes)
    write(a.out / "predictions.csv", rows)
    save(a.out / "coverage.json", scope)
    print("Saved", len(rows), "calls. No answer columns.")
    print(scope["sources"])
    for g in ("added", "unlisted", "recorded", "exposed"):
        print(
            g, dict(Counter(r["test"] for r in rows if r["group"] == g and r["first"]))
        )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    run(args())
