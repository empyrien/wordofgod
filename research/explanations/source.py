"""Aggregate masked readings and seek the two matched changes in the source text."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations, combinations, product
import csv
import sys
from collect import HERE, c, collect, inventory, definite, ABC, Path

HOLD = set("ياقوت ناسوت ايقان انسان انعام".split())
VALUES = {x: (i % 9 + 1) * 10 ** (i // 9) for i, x in enumerate(ABC)}
SEED = ("ياقوت", "ايقان")
EQUAL = defaultdict(list)
for a, b in permutations(ABC, 2):
    for m, n in permutations(ABC, 2):
        if (
            len(set(a + b + m + n)) == 4
            and VALUES[a] + VALUES[b] == VALUES[m] + VALUES[n]
        ):
            EQUAL[a + b].append(m + n)


def key(r):
    return r["left"], r["right"]


def archive(folder, target):
    keyrows = c.read(folder / "key.csv")
    expected = [r["label"] for r in keyrows]
    judgments = {}
    for n in range(1, 13):
        code = f"Q{n:02d}"
        with (folder / (code + ".tsv")).open(encoding="utf-8") as f:
            for label, category, reason in csv.reader(
                f, delimiter="\t", quoting=csv.QUOTE_NONE
            ):
                assert (
                    label.startswith(code + "-")
                    and label not in judgments
                    and category in ("G", "A", "R", "U")
                    and reason
                )
                judgments[label] = (category, reason)
    assert set(judgments) == set(expected) and len(expected) == 472
    combined = [
        dict(
            row=r["row"],
            label=r["label"],
            category=judgments[r["label"]][0],
            reason=judgments[r["label"]][1],
        )
        for r in keyrows
    ]
    c.write(target / "readers.csv", combined)


def evaluate(events, folder):
    decisions = defaultdict(list)
    for r in c.read(folder / "readers.csv"):
        decisions[int(r["row"])].append(r["category"])
    agree = Counter()
    labels = defaultdict(lambda: defaultdict(list))
    for m, row in enumerate(events, 1):
        assert len(decisions[m]) == 2
        j, k = decisions[m]
        agree[j + k] += 1
        labels[key(row)][j + k].append(m)
    good = {xy for xy, q in labels.items() if q.get("GG")}
    rows = []
    for xy, v in sorted(labels.items()):
        x, y = xy
        if HOLD.intersection(xy):
            group = "hold"
        elif xy in good:
            group = "explanation"
        elif v.get("RR") and (y, x) not in good:
            group = "different"
        else:
            group = "unassigned"
        rows.append(
            dict(
                left=x,
                right=y,
                group=group,
                observations=sum(map(len, v.values())),
                G=len(v.get("GG", ())),
                R=len(v.get("RR", ())),
                sites=" ".join(
                    f"{m}.{jk}"
                    for m, jk in sorted((m, jk) for jk, z in v.items() for m in z)
                ),
            )
        )
    return rows, agree, labels


def letters(w):
    if not set(w) <= VALUES.keys():
        return
    for i, j in combinations(range(len(w)), 2):
        old = w[i] + w[j]
        if old in EQUAL:
            for alt in EQUAL[old]:
                yield (
                    old,
                    alt,
                    i,
                    j,
                    w[:i] + alt[0] + w[i + 1 : j] + alt[1] + w[j + 1 :],
                )


@lru_cache(maxsize=None)
def options(w):
    by = defaultdict(list)
    for old, alt, i, j, dest in letters(w):
        by[old, alt].append((i + 1, j + 1, dest))
    return by


def squarebase(x, y, vocab):
    first, second = options(x), options(y)
    for rec in sorted(first.keys() & second.keys()):
        old, new = rec
        for (i, j, s), (k, last, t) in product(first[rec], second[rec]):
            if len({x, y, s, t}) != 4:
                continue
            yield dict(
                change=old + ">" + new,
                top=f"{i} {j}",
                bottom=f"{k} {last}",
                other_left=s,
                other_right=t,
                attested=int(s in vocab and t in vocab),
            )


def main(base, out, readers=HERE):
    out.mkdir(exist_ok=True, parents=True)
    events, vocab = collect(base)
    c.write(out / "markers.csv", events)
    rows, agreement, labels = evaluate(events, readers)
    c.write(out / "pairs.csv", rows)
    records = []
    wanted = set()
    for r in rows:
        x, y = key(r)
        candidates = list(squarebase(x, y, vocab))
        attested = [z for z in candidates if z["attested"]]
        records.append(dict(**r, possible=len(candidates), attested=len(attested)))
        for z in attested:
            wanted.update([x, y, z["other_left"], z["other_right"]])
    where = defaultdict(lambda: defaultdict(list))
    for pin, p, w in inventory(base):
        for i, v in enumerate(w, 1):
            a = definite(v)
            if a in wanted:
                where[pin, a][p].append(i)
    alternatives = []
    for r in records:
        x, y = key(r)
        r["complete"] = 0
        if not r["attested"]:
            continue
        for z in squarebase(x, y, vocab):
            if not z["attested"]:
                continue
            s, t = z["other_left"], z["other_right"]
            for decision, sites in sorted(labels[x, y].items()):
                for m in sites:
                    event = events[m - 1]
                    pin, p = event["pin"], event["p"]
                    a, b = where[pin, x], where[pin, s]
                    contacts = sorted(a.keys() & b.keys())
                    fourth = where[pin, t].get(p, [])
                    complete = bool(contacts and fourth)
                    if complete:
                        r["complete"] += 1
                    alternatives.append(
                        dict(
                            row=m,
                            decision=decision,
                            pin=pin,
                            p=p,
                            left=x,
                            right=y,
                            **z,
                            same_paragraph=" ".join(map(str, fourth)),
                            contacts=" ".join(
                                f"{u}.{i}.{j}"
                                for u in contacts
                                for i, j in product(a[u], b[u])
                            ),
                            complete=int(complete),
                        )
                    )
    c.write(out / "opportunities.csv", records)
    c.write(out / "squares.csv", alternatives)
    assert any(key(r) == SEED and r["complete"] for r in alternatives)
    result = dict(
        agreement=agreement,
        sites=sum(agreement.values()),
        words=len(vocab),
        groups=Counter(r["group"] for r in rows),
        possible=sum(r["possible"] for r in records),
        vocabulary_squares=sum(r["attested"] for r in records),
        complete=[r["row"] for r in alternatives if r["complete"]],
    )
    c.save(out / "source.json", result)
    print(result)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
