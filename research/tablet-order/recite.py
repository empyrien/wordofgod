"""Long route readings, masked formula comparisons and context checks."""

from volumes import load, save, documents, official
from materials import cache, tokens
from language import packet, nearby
from random import Random
from collections import Counter, defaultdict
from itertools import permutations
import numpy as np
import sys


def location(D, r, side):
    p, i = r["first"]
    return D[r["pin"]].word(p, i + side)


def sheet(D, book, path, work):
    by = {r["pin"]: r for pos, r in book if r}
    rng = Random(551092)
    samples = []
    levels = Counter()
    for side in (-1, 1):
        code = "before" if side < 0 else "after"
        base = [location(D, by[q], side) for q in path]
        alt = [location(D, by[q], side * 2) or location(D, by[q], -side) for q in path]
        if not all(alt):
            kind = "reversed"
            alt = base[::-1]
        else:
            kind = "neighbor"
        assert all(base) and len(base) == 8
        shuffle = [base[j - 1] for j in (3, 1, 5, 2, 6, 4, 8, 7)]
        for key, w in [
            ("ordered", base),
            (kind, alt),
            ("shuffled", shuffle),
            ("prose1", nearby(D, base[:1], 8)),
            ("prose2", nearby(D, base[1:2], 8)),
        ]:
            samples.append((code, key, w))
        for j in range(6):
            chosen = []
            for k in path:
                r = by[k]
                used = set(path) | {x[0] for x in chosen}
                cand = [
                    v for x, v in by.items() if x not in used and location(D, v, side)
                ]
                for test, tag in [
                    (
                        lambda v: v["code"] == r["code"]
                        and (v["first"][0] == 1) == (r["first"][0] == 1),
                        "both",
                    ),
                    (lambda v: (v["first"][0] == 1) == (r["first"][0] == 1), "heading"),
                    (lambda v: True, "other"),
                ]:
                    eligible = [v for v in cand if test(v)]
                    if eligible:
                        break
                levels[tag] += 1
                chosen.append(location(D, rng.choice(eligible), side))
            samples.append((code, "match" + str(j + 1), chosen))
    summary = packet(work, "recite", samples, 551093)
    return dict(blind=summary, matching=levels)


def shape(w):
    index = {}
    return tuple(index.setdefault(v, len(index)) for v in w)


def conditions(w):
    return [
        shape(w) == (0, 1, 1, 2, 2, 1),
        w[1] == w[2] and w[3] == w[4],
        w == ("انت", "الله", "الله", "ربنا", "ربنا", "الله"),
    ]


def test_walks(D, profile, walks, rng):
    out = []
    for b, rows in profile.items():
        index = {r["pin"]: r for _, r in rows if r}
        routes = [
            z[:6]
            for z in walks
            if z[0] in index and all(location(D, index[k], -1) for k in z[:6])
        ]
        if not routes:
            continue
        strata = defaultdict(list)
        for pin, r in index.items():
            w = location(D, r, -1)
            if w:
                strata[r["code"], r["first"][0] == 1].append(pin)
        keys = [p for g in strata.values() for p in g]
        w = [location(D, index[k], -1)[-1] for k in keys]
        codes = {x: i for i, x in enumerate(sorted(set(w)))}
        v = np.array([codes[x] for x in w], dtype=np.int32)
        draws = np.tile(v, (10000, 1))
        for ps in strata.values():
            ids = [keys.index(x) for x in ps]
            draws[1:, ids] = rng.permuted(draws[1:, ids], axis=1)
        values = np.zeros((10000, 3), dtype=np.int32)
        cases = []
        for z in routes:
            ids = [keys.index(x) for x in z]
            a, b1, c, d, e, f = draws[:, ids].T
            weak = (b1 == c) & (d == e)
            abc = weak & (b1 == f) & (a != b1) & (b1 != d) & (a != d)
            eq = np.all(
                draws[:, ids]
                == np.array(
                    [codes.get(x, -1) for x in "انت الله الله ربنا ربنا الله".split()]
                ),
                axis=1,
            )
            text = tuple(w[i] for i in ids)
            assert [abc[0], weak[0], eq[0]] == conditions(text)
            values += np.column_stack([abc, weak, eq])
            cases.append(
                dict(
                    start=z[0],
                    loci=[location(D, index[k], -1)[:-1] for k in z],
                    patterns=conditions(text),
                )
            )
        out.append((b, cases, values))
    return out


def phrase_counts(study, source, officials):
    keys = defaultdict(set)
    for row in study:
        for n in range(2, 7):
            for j in range(7 - n):
                keys[row[j]].add(row[j : j + n])
    hits = defaultdict(Counter)
    examples = defaultdict(list)
    for tag, rows in [
        ("PI", ((k, p, tokens(t)) for k, p, t in cache(source))),
        (
            "DA",
            (
                (k, p, tuple(x[0] for x in w))
                for k, d in officials.items()
                for p, w in d.paragraphs.items()
            ),
        ),
    ]:
        for k, p, w in rows:
            for i, a in enumerate(w):
                for q in keys.get(a, ()):
                    if w[i : i + len(q)] != q:
                        continue
                    mark = tag if tag == "DA" else k[:2]
                    hits[q][mark] += 1
                    if hits[q][mark] <= 3:
                        examples[q].append([k, p, i + 1])
    return {
        " ".join(q): dict(sum=hits[q], examples=examples[q])
        for q in sorted(set().union(*keys.values()))
    }


def summarize(v):
    return [
        dict(
            observed=int(a[0]),
            mean=float(np.mean(a[1:])),
            p=float(np.mean(a >= a[0])),
            ties=int(sum(a[1:] == a[0])),
        )
        for a in v.T
    ]


def main(src, folder, xhtml, work):
    D = documents(src, folder)
    off = official(xhtml)
    D.update(off)
    slots = load("volumes-records.json.gz")
    paths = load("volume-neighbors.json")
    res = sheet(D, slots["official"]["DA"], paths["official"]["walks"][0], work)
    origins = load("volume-readings.json")["items"]
    cases = [tuple(origins[a]["text"].split()) for a in ["EA5C44", "FEF834"]]
    res["subphrases"] = phrase_counts(cases, src, off)
    res["case_checks"] = {}
    for key, w in zip(["EA5C44", "FEF834"], cases):
        same = set(permutations(w))
        counts = Counter(shape(p) for p in same)
        res["case_checks"][key] = dict(
            permutations=len(same),
            same_shape=counts[shape(w)],
            same_joins=sum(conditions(p)[1] for p in same),
        )
    rng = np.random.default_rng(551094)
    total = np.zeros((10000, 3), dtype=np.int32)
    cases = []
    trials = {}
    for panel, books in slots.items():
        data = test_walks(D, books, paths[panel]["walks"], rng)
        for b, examples, v in data:
            total += v
            trials[b] = v.tolist()
            cases.extend(examples)
    res["walks"] = cases
    res["tests"] = summarize(total)
    res["unique"] = len(
        {tuple(D[k].word(p, i - 1)[-1] for k, p, i, a, b in r["loci"]) for r in cases}
    )
    res["distinct_matches"] = [
        len(
            {
                tuple(D[k].word(p, i - 1)[-1] for k, p, i, a, b in r["loci"])
                for r in cases
                if r["patterns"][h]
            }
        )
        for h in range(3)
    ]
    # Independent relabeling of the start's book for the two inspected six-word shapes.
    rng = np.random.default_rng(551095)
    for panel, key, word, side in [
        ("official", "EA5C44", origins["EA5C44"]["text"].split(), -1),
        ("aqa", "FEF834", origins["FEF834"]["text"].split(), 1),
    ]:
        start = paths[panel]["walks"][0][0]
        rows = next(
            trace
            for trace in slots[panel].values()
            if any(d and d["pin"] == start for pin, d in trace)
        )
        vocab = [
            location(D, d, side)[-1] for pin, d in rows if d and location(D, d, side)
        ]
        c = Counter()
        for j in range(9999):
            seq = [vocab[k] for k in rng.choice(len(vocab), 6, replace=False)]
            c["shape"] += int(shape(seq) == shape(word))
            c["exact"] += int(seq == word)
        res["case_checks"][key].update(available=len(vocab), random=c)
    print(
        res["matching"],
        res["case_checks"],
        len(cases),
        res["unique"],
        res["tests"],
        flush=True,
    )
    save("recite.json", res)
    save("recite-trials.json.gz", trials)


if __name__ == "__main__":
    main(*sys.argv[1:])
