"""Find four rhyming words, and the two adjectives and their reversed nouns."""

from collections import Counter, defaultdict
from pathlib import Path
import sys
from prayers import c, FAMILY
from directions import expand, forms


STEMS = {
    "A": "علو",
    "S": "سمو",
    "M": "محو",
    "C": "صحو",
    "m": "محوانية محوانيه",
    "c": "صحوانية صحوانيه",
}
STRICT = {"ال" + s: k for k, s in STEMS.items() if k.isupper()}
BROAD = {
    a + suf + word: k
    for k, names in STEMS.items()
    for word in names.split()
    for a in ("", "و", "ف")
    for suf in ("", "ال")
}
assert len(BROAD) == 48
assert all(w in expand(STEMS[k], True) for w, k in BROAD.items())


def windows(seq):
    # seq = (absolute, paragraph, local index, position class, normalized)
    for start, first in enumerate(seq):
        order = {}
        for j in range(start, len(seq)):
            hit = seq[j]
            if hit[0] - first[0] >= 50:
                break
            if hit[3] not in order:
                order[hit[3]] = hit
            if len(order) == 4:
                yield "".join(order), list(order.values())
                break


def contrast(sequence):
    paired = []
    for r in sequence:
        if r[3] not in "mMcC":
            continue
        if paired and paired[-1][3] == r[3]:
            continue
        paired.append(r)
    for j in range(len(paired) - 3):
        group = paired[j : j + 4]
        order = "".join(r[3] for r in group)
        if (
            order[:2] in ("mc", "cm")
            and order[2:] in ("MC", "CM")
            or order[:2] in ("MC", "CM")
            and order[2:] in ("mc", "cm")
        ):
            yield order, group


def numbers(rows):
    by = defaultdict(list)
    for r in rows:
        by[r["pin"]].append(r)
    return dict(
        works=len(by),
        records=len(rows),
        authors=Counter(p[:2] for p in by),
        orders=Counter(r["order"] for r in rows),
    )


def main(base, out):
    events = []
    inventory = Counter()
    for pin, _, raw in c.inv.records(base):
        main = int(FAMILY[pin] == pin)
        inventory[pin[:2]] += 1
        paragraphs = c.inv.paragraphs(raw)
        written = {}
        seq = []
        pos = 0
        for p, s in enumerate(paragraphs, 1):
            words = c.inv.normalize(s).split()
            for i, w in enumerate(words, 1):
                if w in BROAD:
                    seq.append((pos + i, p, i, BROAD[w], w))
            pos += len(words)

        def record(test, order, group, **more):
            coords = []
            tokens = []
            for _, p, i, _, _ in group:
                if p not in written:
                    written[p] = forms(paragraphs[p - 1])
                coords.append(f"{p}.{i}")
                tokens.append(written[p][i - 1])
            events.append(
                dict(
                    pin=pin,
                    main=main,
                    test=test,
                    order=order,
                    span=group[-1][0] - group[0][0] + 1,
                    positions=" ".join(coords),
                    words=" ".join(tokens),
                    **more,
                )
            )

        for test in ("strict", "broad"):
            items = [
                r
                for r in seq
                if (r[4] in STRICT if test == "strict" else r[3].isupper())
            ]
            first = {}
            best = None
            for order, group in windows(items):
                if order not in first:
                    first[order] = group
                width = group[-1][0] - group[0][0] + 1
                if best is None or width < best[0]:
                    best = width, order, group
            if best:
                _, order, group = best
                record(test + "_shortest", order, group)
            for order, group in first.items():
                record(test + "_first", order, group)

        by = defaultdict(list)
        for r in seq:
            by[r[1]].append(r)
        for p, group in by.items():
            distinct = {}
            for r in group:
                if r[3].isupper():
                    distinct.setdefault(r[3], r)
            if len(distinct) == 4:
                record("paragraph", "".join(distinct), list(distinct.values()))
            for order, pair in contrast(group):
                changed = order[0].lower() == order[-1].lower()
                record("opposite" if changed else "same", order, pair)
    events.sort(key=lambda r: (r["pin"], r["test"], r["positions"]))
    c.write(out / "four-words.csv", events)
    totals = {"inventory": inventory}
    for mode in ("all", "main"):
        pool = [r for r in events if mode == "all" or r["main"]]
        d = {
            k: numbers([r for r in pool if r["test"] == k])
            for k in (
                "strict_shortest",
                "broad_shortest",
                "strict_first",
                "broad_first",
                "paragraph",
                "opposite",
                "same",
            )
        }

        def ids(name):
            return {
                (r["pin"], int(r["positions"].split(".")[0]))
                for r in pool
                if r["test"] == name
            }

        d["both"] = sorted(ids("opposite") & ids("paragraph"))
        totals[mode] = d
    c.save(out / "four-words.json", totals)
    return totals


if __name__ == "__main__":
    t = main(*map(Path, sys.argv[1:]))
    print(t["all"])
