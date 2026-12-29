"""Names in the initials of lines and paragraphs. Usage: run.py COLLECTION power|score"""

from collections import Counter
import csv
import json
import math
from multiprocessing import get_context
import random
import re
from statistics import median
import sys

from names import HERE, controls, fold, table
from streams import ABJAD, show, words_of

sys.path.insert(0, str(HERE.parent / "recipient-names"))
from common import load as load_recipients
from inventory import paragraphs, records
from pathlib import Path

RUNS = 9999
CHUNK = 250
G = {}


def material(folder):
    texts, seen = [], set()
    for pin, _, raw in sorted(records(Path(folder)), key=lambda x: x[0]):
        units, halves = [], []
        for p in paragraphs(raw):
            w = words_of(p)
            if not w:
                continue
            units.append(w)
            halves.append([h for h in (words_of(x) for x in re.split(r"\n| {5,}|\t", p)) if h])
        if len(units) < 4:
            continue
        first = tuple(u[0][0] for u in units)
        key = first, tuple(units[1][:10])
        if key in seen:
            continue
        seen.add(key)
        sizes = [len(u) for u in units]
        split = sum(len(h) == 2 for h in halves) >= len(units) / 2
        lines = split or 5 <= median(sizes) <= 18 and sum(5 <= n <= 20 for n in sizes) >= .7 * len(sizes)
        texts.append(dict(pin=pin, units=units, halves=halves, lines=lines, split=split,
                          first=first, last=tuple(u[-1][-1] for u in units)))
    return texts


def test_streams(texts):
    """(test, text, label, letters)"""
    out = []
    for t in texts:
        if t["lines"]:
            out.append((1, t["pin"], "first", t["first"]))
        if t["split"]:
            pairs = [h for h in t["halves"] if len(h) == 2]
            out.append((2, t["pin"], "halves", tuple(h[0][0] for u in t["halves"] for h in u)))
            out.append((2, t["pin"], "first halves", tuple(h[0][0][0] for h in pairs)))
            out.append((2, t["pin"], "second halves", tuple(h[1][0][0] for h in pairs)))
        out.append((3, t["pin"], "first", t["first"]))
        out.append((4, t["pin"], "last", t["last"]))
    return out


def tree(names):
    root = {}
    for name in names:
        node = root
        for c in name:
            node = node.setdefault(c, {})
        node["name"] = name
    return root


def spots(n, anywhere):
    if anywhere:
        return [(i, 1) for i in range(n)] + [(i, -1) for i in range(n)]
    return [(i, 1) for i in range(min(3, n))] + [(i, -1) for i in (n - 1, n - 2) if i >= 0]


def found(line, root, anywhere):
    """Every (name, start, direction) in the allowed places."""
    out, n = [], len(line)
    for start, step in spots(n, anywhere):
        node, i = root, start
        while 0 <= i < n:
            node = node.get(line[i])
            if node is None:
                break
            if "name" in node:
                out.append((node["name"], start, step))
            i += step
    return out


def expected(name, line, anywhere):
    n, length = len(line), len(name)
    if length > n:
        return 0.0
    have, chance = Counter(line), 1.0
    for i, c in enumerate(name):
        chance *= max(0, have[c]) / (n - i)
        have[c] -= 1
    if anywhere:
        places = 2 * (n - length + 1)
    else:
        places = sum(s + length <= n for s in range(3)) + sum(length <= n - e for e in range(2))
    return chance * places


def weights(line, names, anywhere):
    letters = set(line)
    out = {}
    for name in names:
        if len(name) <= len(line) and letters.issuperset(name):
            e = expected(name, line, anywhere)
            if e:
                out[name] = e
    return out


def total(hits, e):
    return sum(max(0.0, -math.log(e[h[0]])) for h in hits)


def prepare(streams, names):
    G["rows"] = [(test, line, weights(line, names, test <= 2)) for test, _, _, line in streams]
    G["root"] = tree(names)


def shuffled(seed):
    """Totals of CHUNK random orders, for each test."""
    rng, out = random.Random(seed), {t: [0.0] * CHUNK for t in (1, 2, 3, 4)}
    for test, line, e in G["rows"]:
        if not e:
            continue
        pool = list(line)
        for k in range(CHUNK):
            rng.shuffle(pool)
            hits = found(pool, G["root"], test <= 2)
            if hits:
                out[test][k] += total(hits, e)
    return out


def null(streams, names, label, runs):
    prepare(streams, names)
    out = {t: [] for t in (1, 2, 3, 4)}
    with get_context("fork").Pool() as workers:
        for part in workers.imap(shuffled, [f"{label}{i}" for i in range(math.ceil(runs / CHUNK))]):
            for t in out:
                out[t] += part[t]
    return {t: sorted(v[:runs]) for t, v in out.items()}


def holm(rows, size=None):
    """Adjust the list of dicts with key p in place."""
    size, high = size or len(rows), 0
    for i, r in enumerate(sorted(rows, key=lambda r: r["p"])):
        high = max(high, min(1, (size - i) * r["p"]))
        r["holm"] = high


def text_bound(e, best):
    return min(1.0, sum(min(x, best) for x in e.values()))


def plant(line, name, anywhere, rng):
    line, n = list(line), len(line)
    choice = [(s, d) for s, d in spots(n, anywhere) if 0 <= s + d * (len(name) - 1) < n]
    start, step = rng.choice(choice)
    for i, c in enumerate(name):
        line[start + step * i] = c
    return line


def power(streams, names):
    nulls = null(streams, names, "power", 1999)
    rng, out = random.Random(20261214), dict(names=len(names), totals={}, single={})
    rows = {t: [line for test, _, _, line in streams if test == t] for t in (1, 2, 3, 4)}
    out["streams"] = {t: len(v) for t, v in rows.items()}
    for t, lines in rows.items():
        cut = nulls[t][int(.99 * len(nulls[t]))]
        out["totals"][t] = {}
        for k in (1, 2, 3, 4, 5, 6, 8, 10, 15, 20, 30):
            ok = 0
            for _ in range(200):
                score = rng.choice(nulls[t])
                for _ in range(k):
                    name = rng.choice(names)
                    line = rng.choice([x for x in rng.sample(lines, min(60, len(lines))) if len(x) >= len(name)] or [max(lines, key=len)])
                    line = list(line)
                    rng.shuffle(line)
                    line = plant(line, name, t <= 2, rng)
                    score += max(0.0, -math.log(expected(name, line, t <= 2)))
                ok += score > cut
            out["totals"][t][k] = ok / 200
            if ok >= 190:
                break
    for t, lines in rows.items():
        size = 2 * sum(len(v) for u, v in rows.items() if (u <= 2) == (t <= 2))
        for length in range(4, 13):
            pick = [n for n in names if len(n) == length]
            fit = [x for x in lines if len(x) >= length]
            if not pick or not fit:
                continue
            ok = 0
            for _ in range(300):
                name, line = rng.choice(pick), list(rng.choice(fit))
                rng.shuffle(line)
                line = plant(line, name, t <= 2, rng)
                e = weights(line, names, t <= 2)
                ok += text_bound(e, e[name]) * size <= .05
            out["single"].setdefault(t, {})[length] = round(ok / 300, 3)
    return out


def recipients(folder, texts):
    """Test 5: each text's own recipient, against recipients dealt out again."""
    by_pin = {t["pin"]: t for t in texts}
    rows = [(by_pin[r["pin"]], tuple(fold(n) for n in r["names"]), r["stratum"])
            for r in load_recipients(folder) if r["pin"] in by_pin]
    every = sorted({n for _, names, _ in rows for n in names if len(n) >= 3})
    root, score, hits = tree(every), [], []
    for t, names, _ in rows:
        mine = {}
        for label in ("first", "last"):
            for name, start, step in found(t[label], root, False):
                e = expected(name, t[label], False)
                mine[name] = mine.get(name, 0) + max(0.0, -math.log(e))
                if name in names:
                    hits.append((t["pin"], label, show(name), start + 1, step, round(e, 5)))
        score.append(mine)
    owners = [names for _, names, _ in rows]
    value = lambda deal: sum(s.get(n, 0) for s, names in zip(score, deal) if s for n in set(names))
    observed, rng, strata = value(owners), random.Random(20261215), {}
    for i, (_, _, s) in enumerate(rows):
        strata.setdefault(s, []).append(i)
    live = [i for i, s in enumerate(score) if s]
    reach = [0.0] * RUNS
    where = {i: s for s, ids in strata.items() for i in ids}
    for k in range(RUNS):
        for s, ids in strata.items():
            need = [i for i in ids if score[i]]
            for i, j in zip(need, rng.sample(ids, len(need))):
                reach[k] += sum(score[i].get(n, 0) for n in set(owners[j]))
    high = sum(x >= observed - 1e-9 for x in reach)
    return dict(test=5, texts=len(rows), score=observed, chance=sum(reach) / RUNS, p=(high + 1) / (RUNS + 1), hits=len(hits)), hits


def main():
    texts = material(sys.argv[1])
    streams, names = test_streams(texts), table()
    if sys.argv[2] == "power":
        out = power(streams, names)
        out["texts"], out["line_texts"], out["split_texts"] = len(texts), sum(t["lines"] for t in texts), sum(t["split"] for t in texts)
        (HERE / "power.json").write_text(json.dumps(out, indent=1) + "\n")
        print(json.dumps(out))
        return
    summary, every, single = [], [], []
    for kind, group in (("names", names), ("controls", controls(names))):
        nulls = null(streams, group, kind, RUNS)
        root, sums, counts = tree(group), Counter(), Counter()
        for test, pin, label, line in streams:
            hits = found(line, root, test <= 2)
            if not hits:
                continue
            e = weights(line, group, test <= 2)
            sums[test] += total(hits, e)
            counts[test] += len(hits)
            for name, start, step in hits:
                every.append(dict(kind=kind, test=test, text=pin, stream=label, name=show(name), letters=len(name), start=start + 1,
                                  direction=step, units=len(line), expected=f"{e[name]:.3g}", p=text_bound(e, e[name])))
        for t in (1, 2, 3, 4):
            high = sum(x >= sums[t] - 1e-9 for x in nulls[t])
            summary.append(dict(kind=kind, test=t, streams=sum(s[0] == t for s in streams), hits=counts[t], score=sums[t],
                                chance=sum(nulls[t]) / RUNS, p=(high + 1) / (RUNS + 1)))
    five, own = recipients(sys.argv[1], texts)
    summary.append(dict(kind="names", **five))
    holm([r for r in summary if r["kind"] == "names"])
    for kind in ("names", "controls"):
        for verse in (True, False):
            holm([r for r in every if r["kind"] == kind and (r["test"] <= 2) == verse],
                 2 * sum((s[0] <= 2) == verse for s in streams))
    every.sort(key=lambda r: (r["kind"] != "names", r["p"]))
    (HERE / "result.json").write_text(json.dumps(dict(summary=summary, recipients=own), ensure_ascii=False, indent=1) + "\n")
    with open(HERE / "hits.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, every[0].keys(), lineterminator="\n")
        w.writeheader()
        w.writerows(every)
    for r in summary:
        print(r)


if __name__ == "__main__":
    main()
