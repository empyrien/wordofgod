"""Constraints suggested by the passage and a check on consecutive vocatives."""

import json
import sys
from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path

from corpus import normalize, paragraphs, records
from partners import alpha, keys, val
from steps import SEEDS, runs, test_key, value


def shape(w):
    return w.count("ا") == 1 and w.count("ي") == 2


def literal_strings():
    # The compulsory ا ي ي account for 21. The other two letters must sum to 100.
    return {
        "".join(w)
        for a, b in product(alpha, repeat=2)
        if val(a + b) == 100
        for w in permutations("ايي" + a + b)
        if shape(w)
    }


def totals(bag):
    good = {s: n for s, n in bag.items() if shape(s)}
    short = {s: n for s, n in good.items() if len(s.replace(" ", "")) == 5}
    return dict(
        types=len(bag),
        letters=len(good),
        five_letters=len(short),
        forms=dict(sorted(good.items())),
    )


def search(folder):
    k = keys()
    raw = literal_strings()
    result = dict(
        alphabet=dict(count=len(raw), after_ya=sorted(s for s in raw if s.startswith("يا")))
    )
    for author in ["BB", "BH"]:
        single = Counter()
        pairs = Counter()
        calls = Counter()
        locations = {}
        groups = {}
        control = defaultdict(set)
        for pin, _, body in records(folder, author):
            for n, par in enumerate(paragraphs(body), 1):
                words = normalize(par).split()
                if author == "BB" and pin not in SEEDS:
                    for row in runs(words):
                        seq = [w for _, w in row]
                        for r in zip(seq, seq[1:], seq[2:]):
                            if len(set(r)) == 3:
                                control[r].add(pin)
                prev = None
                prev_score = -1
                for i, w in enumerate(words):
                    num = val(w)
                    if num == 121:
                        single[w] += 1
                    if num >= 0 and prev_score >= 0 and num + prev_score == 121:
                        key = prev + " " + w
                        pairs[key] += 1
                        if prev == "يا":
                            calls[key] += 1
                            locations.setdefault(key, [pin, n, i])
                    prev, prev_score = w, num
                    if (
                        w != "يا"
                        or i + 5 >= len(words)
                        or words[i + 2] != "يا"
                        or words[i + 4] != "يا"
                    ):
                        continue
                    r = tuple(words[i + 1 : i + 6 : 2])
                    if len(set(r)) == 3 and all(value(u) >= 0 for u in r):
                        groups.setdefault(r, [pin, n, i + 1])
        call = totals(calls)
        call["examples_before_shape"] = dict(sorted(locations.items()))
        call["counts_before_shape"] = dict(sorted(calls.items()))
        vocatives = {"types": len(groups)}
        for step in (0, 14):
            hits = []
            for r, loc in sorted(groups.items()):
                a, b, c = map(value, r)
                if b - a == c - b == step:
                    hits.append([r, loc])
            score = test_key(sorted(groups), k, step)
            assert len(hits) == score["real"]
            vocatives[str(step)] = dict(examples=hits, comparison=score)
        result[author] = dict(
            one=totals(single), two=totals(pairs), addresses=call, triples=vocatives
        )
        if author == "BB":
            result["extra_check"] = {}
            for label, drop in [("all", set()), ("without_BB00040", {"BB00040"})]:
                rows = sorted(r for r, pins in control.items() if pins - drop)
                result["extra_check"][label] = dict(types=len(rows), comparison=test_key(rows, k))
    return result


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(
        json.dumps(search(Path(sys.argv[1])), indent=2, ensure_ascii=False) + "\n",
        encoding="utf8",
    )
