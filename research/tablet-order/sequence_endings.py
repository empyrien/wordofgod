"""Reassess a noticed triple using all internally bounded sections in five series."""

from collections import Counter, defaultdict
from itertools import permutations, groupby
from pathlib import Path
from random import Random
import sys
from materials import cache, save, tokens, split_tokens, load
from sequence_sections import ROWS, BOOKS, parse, normalize, texts
from sequence_reuse import targets
from interior import train
from language import packet, quality


def leaves(brl):
    edges = [394, 396, 398, 402, 408, 410, 412, 414, 420, 432, 436]
    paras = {
        i: (
            next(x.get("id") for x in p.iter() if x.get("id")),
            split_tokens(normalize("".join(p.itertext()))),
        )
        for i, p in enumerate(parse(brl).iter())
        if 394 <= i < 436 and p.tag.endswith("}p")
    }
    out = []
    for a, b in zip(edges, edges[1:]):
        row = [
            ["Kalimát", q, j, left, right, x]
            for i, (q, items) in paras.items()
            if a <= i < b
            for j, (x, left, right) in enumerate(items, 1)
        ]
        assert row[3][-1] == "ورق"
        out.append(row[7 if a == 394 else 8 :])
    return out


def words(z):
    return tuple(x[-1] for x in z)


def occurrences(src, ab, index):
    wanted = {t[i : i + n] for t in index for n in [2, 3] for i in range(4 - n)}
    found = defaultdict(Counter)
    for f, flag in [(src, False), (ab, True)]:
        for k, p, txt in cache(f, flag):
            row = tokens(txt)
            for n in [2, 3]:
                for tup in zip(*(row[i:] for i in range(n))):
                    if tup in wanted:
                        found[tup][k[:2]] += 1
    return {" ".join(t): found[t] for t in sorted(wanted)}


def main(src, ab, brl, scratch):
    rng = Random(430419)
    gen = texts(src, brl)
    _, body, _ = next(gen)
    _, longer, _ = next(gen)
    series = {b: [body[i] for i in row[:-1]] for b, row in zip(BOOKS, ROWS)}
    series["B"] = targets(src, brl, False)[:-1]
    series["K"] = leaves(brl)
    models, stats = train(src, ab)
    rows = {}
    tests = {}

    def stage(name, role, z):
        row = rows.setdefault(words(z), dict(case=name, role=role, loci=z))
        tests.setdefault(name, {})[role] = dict(ref=[row["case"], row["role"]], loci=z)

    rank = {}
    for b, units in series.items():
        end = [unit[-1] for unit in units]
        for i in range(len(end) - 2):
            z = end[i : i + 3]
            pos = b + str(i + 1)
            stage(pos, "actual", z)
            orders = {words(t): t for t in permutations(z)}
            others = [t for w, t in orders.items() if w != words(z)]
            if others:
                selected = rng.choice(others)
                stage(pos, "permuted", selected)
                if b == "J":
                    for j, t in enumerate(others):
                        if words(t) != words(selected):
                            stage(pos, "other" + str(j), t)
            scores = [quality(models.values(), words(t)) for t in permutations(z)]
            rank[pos] = dict(
                scores=scores,
                rank=sum(q >= scores[0] for q in scores),
                ties=scores.count(scores[0]),
            )
        para = list(next(groupby(units[0], key=lambda x: x[1]))[1])
        for k in (10, 20):
            span = para[k : k + 3]
            assert len(span) == 3
            stage(b + "p" + str(k), "prose", span)
    for flag, full in [("short", body), ("long", longer)]:
        stage("J4" + flag, "extension", [unit[-1] for unit in full[-4:]])
    cases = [(x["case"], x["role"], x["loci"]) for x in rows.values()]
    masked = packet(Path(scratch), "endings", cases, 430423)
    counts = occurrences(src, ab, [w for w in rows if len(w) == 3])
    save(
        "sequence-endings.json",
        dict(tests=tests, rank=rank, stats=stats, attestations=counts, masked=masked),
    )
    print(len(cases), Counter(c[1] for c in cases), rank["J1"])


def evaluate():
    ratings = load("sequence-ending-readings.json")
    scores = {
        (x["case"], x["role"]): x["overlap"] == [1, len(x["loci"])]
        for x in ratings["items"].values()
    }
    tests = load("sequence-endings.json")["tests"]
    result = Counter()
    for name, options in tests.items():
        if "permuted" in options:
            result[
                "/".join(
                    "full" if scores[tuple(options[r]["ref"])] else "partial_or_less"
                    for r in ["actual", "permuted"]
                )
            ] += 1
    save("sequence-ending-pairs.json", result)


if __name__ == "__main__":
    if len(sys.argv) == 1:
        evaluate()
    else:
        main(*sys.argv[1:])
