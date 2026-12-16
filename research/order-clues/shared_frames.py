"""Interruption streams with one fixed pair of flanks in a text."""

from collections import Counter, defaultdict
from itertools import combinations
from hashlib import sha256
import random
import sys
from intact_spans import REQUIRE, cuts, family, library, payload, save


def extract(words, ps, width):
    return cuts(tuple(words), ps, width, True)[0]


def slow(w, ps, d):
    intact = defaultdict(list)
    pairs = defaultdict(list)
    for i, j in zip(ps, ps[1:]):
        for a in range(i, j - 2 * d + 1):
            intact[w[a : a + 2 * d]].append(a)
            for t in range(1, min(6, j - 2 * d - a) + 1):
                pairs[w[a : a + d] + w[a + d + t : a + 2 * d + t]].append((a + d, a + d + t))
    result = {}
    for tag, cand in pairs.items():
        selected = []
        for a, b in sorted(cand, key=lambda q: (q[1], q[0])):
            if selected and a <= selected[-1][1]:
                continue
            pool = [i for i in intact[tag] if i + 2 * d <= a - d or b + d <= i]
            if any(
                all(y - x >= 2 * d for x, y in zip(indices, indices[1:]))
                for indices in combinations(pool, REQUIRE[d])
            ):
                selected.append((a, b))
        if selected:
            result[tag] = selected
    return result


def verify():
    rng = random.Random(418)
    n = nonempty = 0
    for _ in range(600):
        size = rng.randint(10, 32)
        w = tuple(rng.choices(rng.choice(["a", "aab", "abc", "abbc"]), k=size))
        ps = sorted(
            set([0, len(w)] + [rng.randrange(1, len(w)) for _ in range(rng.randint(0, 3))])
        )
        for d in REQUIRE:
            data = extract(w, ps, d)
            assert slow(w, ps, d) == data
            n += 1
            nonempty += int(bool(data))
    return dict(verified=n, with_candidates=nonempty)


def scan(paths):
    data = {
        str(d) + t: dict(coverage=Counter(), records=[])
        for d in REQUIRE
        for t in ("BB", "BH", "AB", "IT")
    }
    for k, w, ps, _ in library(paths):
        for d in REQUIRE:
            q = data[str(d) + k[:2]]
            c = q["coverage"]
            groups = extract(w, ps, d)
            kept = []
            tokens = Counter()
            for tag, spans in sorted(groups.items()):
                if len(spans) < 6:
                    continue
                tokens.update(t for a, b in spans for t in range(a, b))
                dist = [v[0] - u[1] for u, v in zip(spans, spans[1:])]
                remote = sum(min(dist[i : i + 5]) >= 13 for i in range(len(spans) - 5))
                bits = [w[a:b] for a, b in spans]
                item = dict(
                    tag=tag,
                    spans=spans,
                    digest=sha256(payload(bits)).hexdigest(),
                    remote=remote,
                    left=len(set(b[0] for b in bits)),
                    right=len(set(b[-1] for b in bits)),
                )
                kept.append(item)
            c.update(
                records=1,
                frames=len(groups),
                pieces=sum(map(len, groups.values())),
                eligible=int(bool(kept)),
            )
            if kept:
                q["records"].append(
                    dict(
                        pin=k,
                        family=family(k),
                        groups=kept,
                        distinct_tokens=len(tokens),
                        overlapping=sum(v > 1 for v in tokens.values()),
                    )
                )
    for label, q in data.items():
        seen = set()
        chosen = []
        for v in sorted(q["records"], key=lambda r: r["pin"]):
            if v["family"] in seen:
                continue
            seen.add(v["family"])
            chosen.append(v)
        q["records"] = chosen
        g = [x for r in chosen for x in r["groups"]]
        c = q["coverage"]
        c.update(
            selected=len(chosen),
            retained_frames=len(g),
            tokens=sum(r["distinct_tokens"] for r in chosen),
            overlap=sum(r["overlapping"] for r in chosen),
            retained_pieces=sum(len(x["spans"]) for x in g),
            windows=sum(len(x["spans"]) - 5 for x in g),
            remote=sum(x["remote"] for x in g),
            longest=max((len(x["spans"]) for x in g), default=0),
            edge_matrices=sum(x["left"] * x["right"] for x in g),
            largest=max((x["left"] * x["right"] for x in g), default=0),
        )
        print(label, dict(c), flush=True)
    return dict(checks=verify(), panels=data)


if __name__ == "__main__":
    save(scan(sys.argv[1:4]), sys.argv[4])
