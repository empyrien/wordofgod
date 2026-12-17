"""Check all eligible triples, written shaddas, witnesses and successor positions."""

from collections import defaultdict, Counter
from itertools import combinations
import unicodedata
from pathlib import Path
import json
import sys
import numpy as np
from bridge import LEX, START, records, catalogue, frame_index, val, load, save, write
from refrain_factor import keys
from refrain_exact import vector
from official_openings import parse
from stage import records as sources, paragraphs, normalize

PREF = tuple("هو الفرد الواحد المقتدر العزيز".split())


def audit_triples(frames, runs, out):
    vocab = sorted(LEX)
    idx = {w: i for i, w in enumerate(vocab)}
    vectors = np.stack([vector(w) for w in vocab])
    weights = keys(9999, 172136, True) @ vectors.T
    stats = np.zeros((10000, 3), dtype=int)
    witnesses = []
    tested = 0
    for f, dd in frames.items():
        if len(dd) < 3:
            continue
        inworks = {x: {runs[h][0] for h in hh} for x, hh in dd.items()}
        pool = sorted(dd)
        eligible = []
        for a, b, c in combinations(pool, 3):
            # Three distinct works exist exactly when Hall's condition holds.
            A, B, C = (inworks[x] for x in (a, b, c))
            if min(len(A | B), len(B | C), len(A | C)) < 2 or len(A | B | C) < 3:
                continue
            x, y, z = (idx[q] for q in (a, b, c))
            if np.array_equal(vectors[x], vectors[y]) and np.array_equal(
                vectors[y], vectors[z]
            ):
                continue
            eligible.append((x, y, z))
        if not eligible:
            continue
        tested += 1
        # Most keys have no triple here. Verify witnesses only in rows that do.
        vals = weights[:, [idx[x] for x in pool]]
        sort = np.sort(vals, axis=1)
        poss = np.flatnonzero((sort[:, 2:] == sort[:, :-2]).any(axis=1))
        if not len(poss):
            continue
        valid = set(eligible)
        for s in poss:
            groups = defaultdict(list)
            for w, u in zip(pool, vals[s]):
                groups[int(u)].append(idx[w])
            good = []
            for value, indices in groups.items():
                if len(indices) < 3:
                    continue
                if any(t in valid for t in combinations(indices, 3)):
                    good.append((value, [vocab[q] for q in indices]))
            if good:
                stats[s, 0] += 1
                stats[s, 1] += len(groups) == 1
                stats[s, 2] = max(stats[s, 2], len(f) - 1)
                if s == 0:
                    witnesses.append(
                        dict(frame=" ".join(f), equal=good, alternatives=len(pool))
                    )
    save(stats[1:].tolist(), out / "bridge-triple-trials.json.gz")
    return dict(
        tested=tested,
        examples=witnesses,
        metrics=["qualifying frames", "value exhaustive", "longest fixed context"],
        observed=stats[0].tolist(),
        mean=stats[1:].mean(axis=0).tolist(),
        tails=(stats >= stats[0]).mean(axis=0).tolist(),
    )


def tagged(raw):
    # Preserve written marks to test a second convention. A standalone waw
    # is attached exactly once, also across paragraph boundaries.
    words = []
    for n, t in enumerate(paragraphs(raw), 1):
        chars = []
        for x in unicodedata.normalize("NFKC", t):
            if x in "ـ\u200c\u200d":
                continue
            if unicodedata.category(x).startswith("M"):
                if chars and chars[-1] != " ":
                    chars.append(x)
            else:
                chars.append(
                    x if x.isalpha() and "ARABIC" in unicodedata.name(x, "") else " "
                )
        words.extend((n, s) for s in "".join(chars).split())
    j = 0
    while j < len(words):
        n, s = words[j]
        if normalize(s) == "و" and j + 1 < len(words):
            j += 1
            s += words[j][1]
        yield n, s
        j += 1


def marked_value(s):
    total = val(normalize(s))
    previous = None
    for c in s:
        if c == "ّ" and previous:
            total += val(previous)
        if c.isalpha():
            previous = normalize(c)
    return total


def audit(original, collection, official, out):
    text = records(original)
    runs, _ = catalogue(text)
    frames = frame_index(text, runs)
    main = json.loads((out / "bridge-scores.json").read_text())["graph"]
    links = {
        tuple(row["pair"]): [tuple(s.split()) for s in row["frames"]]
        for row in main["pairs"]
        if row["frames"]
    }
    report = {"triple": audit_triples(frames, runs, out)}
    print(report["triple"], flush=True)
    brl = {}
    bruns = []
    for ids, blocks in parse(official):
        k = ids[0]
        w = tuple(t for block in blocks for t in block)
        assert k not in brl
        brl[k] = w
        for i, t in enumerate(w):
            if t not in START:
                continue
            j = i + 1
            while j < len(w) and w[j] in LEX:
                j += 1
            if j - i >= 3:
                bruns.append((k, i, j))
    bframes = frame_index(brl, bruns)
    required = defaultdict(set)
    for pair, ff in links.items():
        for f in ff:
            for title in pair:
                for h in frames[f][title]:
                    k, i, j = runs[h]
                    required[k].add(i + f.index("_"))
    matches = []
    strict = {
        h
        for h, (k, i, j) in enumerate(runs)
        if j == i + 6 and text[k][i : i + 5] == PREF
    }
    strict_loc = {(runs[h][0], runs[h][1]) for h in strict}
    for k, w in text.items():
        for i, t in enumerate(w):
            if t == PREF[0] and w[i : i + 5] == PREF:
                if i + 5 < len(w):
                    required[k].add(i + 5)
                matches.append((k, i))
    calls = load(out / "bridge-forecasts.json.gz")
    ledger = load(out / "bridge-ledger.json.gz")
    paths = [p for p, reason in ledger["walks"]["skip"] if len(p) > 1]
    assert len(paths) == 1
    examples = []
    for r in calls:
        if not r["scores"][0]:
            continue
        h, g = r["h"], r["g"]
        k, i, j = runs[h]
        m, x, y = runs[g]
        length = 0
        while (
            j + length < len(text[k])
            and y + length < len(text[m])
            and text[k][j + length] == text[m][y + length]
        ):
            length += 1
        examples.append(dict(source=h, target=g, agreed=length, first=text[k][j]))
    assert len(examples) == 10
    report["correct"] = examples
    locs = {h for line in paths[0] for h in line}
    locs.update(h for row in examples for h in (row["source"], row["target"]))
    choices = json.loads((out / "bridge-selection.json").read_text())["sample"]
    for nr in (16, 20):
        a, slot, b, d = choices[nr - 1]
        locs.update([a, b, d])
    for h in locs:
        k, i, j = runs[h]
        required[k].update([i, j])
    tags = {}
    for k, _, raw in sources(collection, "BH"):
        if k not in required:
            continue
        tagged_words = list(tagged(raw))
        assert tuple(normalize(s) for n, s in tagged_words) == text[k], k
        tags[k] = {i: tagged_words[i] for i in required[k]}
    assert set(tags) == set(required)
    report["run_locations"] = {
        h: [k, i + 1, tags[k][i][0], j + 1, tags[k][j][0]]
        for h in sorted(locs)
        for k, i, j in [runs[h]]
    }
    report["longer"] = []
    for k, i in matches:
        if i + 5 == len(text[k]):
            report["longer"].append([k, i + 1, None])
            continue
        n, w = tags[k][i + 5]
        report["longer"].append(
            [k, i + 6, n, w, val(normalize(w)), marked_value(w), (k, i) in strict_loc]
        )
    print(
        "literal and strict",
        len(matches),
        len(strict),
        "172",
        [r for r in report["longer"] if r[4] == 172],
    )
    print("agreements", Counter(r["agreed"] for r in examples))
    results = []
    for (a, b), ff in links.items():
        official_hits = []
        pair_counts = Counter()
        for f in ff:
            d = bframes.get(f, {})
            for h in d.get(a, []):
                g = next((g for g in d.get(b, []) if bruns[h][0] != bruns[g][0]), None)
                if g is not None:
                    official_hits.append(
                        [" ".join(f), *[[bruns[o][0], bruns[o][1] + 1] for o in (h, g)]]
                    )
                    break

            def variants(x):
                z = []
                for h in frames[f][x]:
                    k, i, j = runs[h]
                    n, s = tags[k][i + f.index("_")]
                    z.append((k, marked_value(s)))
                return z

            for k, x in variants(a):
                for m, y in variants(b):
                    if k != m:
                        pair_counts["equal" if x == y else "different"] += 1
        results.append(
            dict(
                pair=[a, b],
                same_vector=bool(np.array_equal(vector(a), vector(b))),
                marked=pair_counts,
                official=official_hits,
            )
        )
    report["witnesses"] = results
    print(
        "official", [(r["pair"], len(r["official"])) for r in results if r["official"]]
    )
    print(
        "marked",
        [(r["pair"], r["marked"]["equal"], r["marked"]["different"]) for r in results],
    )
    write(report, out / "bridge-audit.json")


if __name__ == "__main__":
    audit(*map(Path, sys.argv[1:]))
