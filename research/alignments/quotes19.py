"""Which of the ambiguous candidates is a complete quotation? See quotation-plan.md."""

from collections import defaultdict, Counter
from itertools import combinations, chain
from pathlib import Path
from random import Random
import sys
import re

import numpy as np

from sentences import save
from materials import cache, tokens, family
from rows import num
from addresses import code
from caption import verses, spans, cleanq
from circle_text import pools
from number_words import all_original, raw_digits


def clips(ws):
    left = width = 0
    for right, t in enumerate(ws, 1):
        width += len(t)
        while width > 19:
            width -= len(ws[left])
            left += 1
        if width == 19:
            yield left, right


def verify():
    rng = Random(5438)
    for _ in range(500):
        ws = ["a" * rng.randint(1, 25) for i in range(rng.randrange(1, 35))]
        expected = [
            (i, j)
            for i in range(len(ws))
            for j in range(i + 1, len(ws) + 1)
            if len("".join(ws[i:j])) == 19
        ]
        assert list(clips(ws)) == expected
    # A reference occurrence deep inside a verse and one at an edge.
    assert extends(["p", "t", "q"], 1, 2, [("p", "o", "p", "o")]) == [
        True,
        False,
        True,
        False,
    ]
    assert extends(
        ["p", "t", "q"], 1, 2, [(None, "x", "p", "x"), ("m", None, "m", "q")]
    ) == [False, False, True, True]
    assert extends(["t"], 0, 1, [(None, None, None, None)]) == [False] * 4


def edges(path, db):
    books = {(i, j): cleanq(s).split() for i, j, s in verses(path)}
    result = []
    for ws, locs in db.items():
        links = []
        for i, j, u, v, whole in locs:
            words = books[i, j]
            assert tuple(words[u - 1 : v]) == ws
            low = 5 if j == 1 and i not in (1, 9) else 1
            before = words[u - 2] if u > low else None
            after = words[v] if v < len(words) else None
            links.append(
                (
                    before,
                    after,
                    before or books.get((i, j - 1), [None])[-1],
                    after or books.get((i, j + 1), [None])[0],
                )
            )
        result.append(links)
    return result


def extends(words, u, v, links):
    return [
        any(w is not None and x[k] == w for x in links)
        for k, w in enumerate(
            [words[u - 1] if u else None, words[v] if v < len(words) else None] * 2
        )
    ]


def find(source, related, db, links):
    lookup = defaultdict(list)
    for idx, ws in enumerate(db):
        lookup["".join(ws)].append((idx, ws))
    hits = []
    counts = Counter()
    for k, n, t in chain(cache(source), cache(related, True)):
        ws = tokens(t)
        for u, v in clips(ws):
            counts[k[:2]] += 1
            for idx, ref in lookup.get("".join(ws[u:v]), ()):
                hits.append(
                    [
                        k,
                        n,
                        u + 1,
                        v,
                        idx,
                        ws[u:v] == ref,
                        *extends(ws, u, v, links[idx]),
                    ]
                )
    return hits, counts


def numbers(collection, hits, strings):
    wanted = set()
    for k, n, u, v, idx, strict, left, r, l2, r2 in hits:
        if k[:2] != "AB" and v - u >= 2 and strict and not (left or r):
            wanted.update((k, n + j) for j in [-1, 0, 1])
    context = {}
    for k, n, raw in all_original(collection):
        if (k, n) in wanted:
            without = re.sub(r"\[[^\]]*?\]|\([^)]*?\)|【[^】]*?】", " ", raw)
            context[k, n] = [sorted(raw_digits(raw)), sorted(raw_digits(without))]
    check = []
    score = defaultdict(Counter)
    for k, n, u, v, idx, strict, left, r, *rest in hits:
        if k[:2] == "AB" or v - u < 2 or not strict or left or r:
            continue
        score[k[:2]]["eligible"] += 1
        assert (k, n) in context
        target = num(strings[idx])
        ns = {m: x for m in [n - 1, n, n + 1] if (x := context.get((k, m))) and x[0]}
        if ns:
            score[k[:2]]["digits"] += 1
            check.append(
                [
                    k,
                    n,
                    u,
                    v,
                    idx,
                    target,
                    ns,
                    any(target in d[0] for d in ns.values()),
                    any(target in d[1] for d in ns.values()),
                ]
            )
    return dict(counts=score, rows=check)


def lookup(hits, ids, strings, whole):
    data = defaultdict(set)
    for row in hits:
        k, _, _, _, j, strict, left, r = row[:8]
        if strict and not (left or r) and j in ids:
            data[j].add(family(k))
    by = defaultdict(set)
    for j in data:
        by[num(strings[j])].add(j)
    counts = defaultdict(Counter)
    calls = []
    for j, fams in sorted(data.items()):
        for fam in sorted(fams):
            candidates = sorted(i for i in by[num(strings[j])] if data[i] - {fam})
            size = len(candidates)
            target = j in candidates
            status = (
                "none"
                if size == 0
                else ("right" if target else "wrong")
                if size == 1
                else ("with" if target else "without")
            )
            counts["all"][status] += 1
            counts["verse" if whole[j] else "excerpt"][status] += 1
            calls.append([j, fam, candidates, status])
    return dict(counts=counts, calls=calls)


def controls(rows, strings, values, counts):
    keys = sorted(set(rows))
    totals = Counter(values)
    wordct = Counter(counts)
    hw = Counter(zip(values, counts))
    unique = {
        "number": sum(totals[values[j]] == 1 for j in keys),
        "words": sum(wordct[counts[j]] == 1 for j in keys),
        "number_words": sum(hw[values[j], counts[j]] == 1 for j in keys),
    }
    mapping = {t: j for j, t in enumerate(sorted(set("".join(strings))))}
    base = len(mapping)
    letters = np.asarray([[mapping[c] for c in t] for t in strings], np.int64)
    sums = np.array(values, np.int64)
    choices = list(combinations(range(19), 3))
    pos = choices.index((0, 9, 18))
    a = []
    b = []
    for i, j, k in choices:
        z = (letters[:, i] * base + letters[:, j]) * base + letters[:, k]
        a.append(int((np.bincount(z)[z[keys]] == 1).sum()))
        hashed = sums * base**3 + z
        y = np.sort(hashed)
        count = np.searchsorted(y, hashed[keys], "right") - np.searchsorted(
            y, hashed[keys], "left"
        )
        b.append(int((count == 1).sum()))

    def report(arr):
        return dict(
            chosen=arr[pos],
            at_least=sum(n >= arr[pos] for n in arr),
            best=max(arr),
            worst=min(arr),
            hist=sorted(Counter(arr).items()),
        )

    pair = Counter(zip(values, map(code, strings)))
    assert b[pos] == sum(pair[values[j], code(strings[j])] == 1 for j in keys)
    return dict(n=len(keys), controls=unique, positions=report(a), both=report(b))


def summarize(hits, db, bank):
    ws = list(db)
    strings = ["".join(w) for w in ws]
    totals = list(map(num, strings))
    counts = list(map(len, ws))
    full = [any(v[-1] for v in locs) for locs in db.values()]
    groups = defaultdict(list)
    for j, t in enumerate(strings):
        groups[totals[j], code(t)].append(j)
    ties = [ix for ix in groups.values() if len(ix) > 1]
    subjects = {
        **{k: [j for j, s in enumerate(strings) if s == t] for k, t in bank.items()}
    }
    locations = sorted(
        {j for entry in hits for j in [entry[4]]}
        | {j for ix in ties for j in ix}
        | {j for ix in subjects.values() for j in ix}
    )
    panels = {}
    for tag in ["BB", "BH", "AB"]:
        sample = [h for h in hits if h[0][:2] == tag]
        summary = {}
        for level in ("literal", "space"):
            found = [h for h in sample if level == "space" or h[5]]
            for how in ("any", "within", "chapter"):
                eligible = [
                    h
                    for h in found
                    if how == "any"
                    or (how == "within" and not any(h[6:8]))
                    or (how == "chapter" and not any(h[8:]))
                ]
                ids = {h[4] for h in eligible}
                summary[level + "_" + how] = dict(
                    occ=len(eligible),
                    distinct=len(ids),
                    whole=sum(full[j] for j in ids),
                    three=sum(counts[j] >= 3 for j in ids),
                    pairs_entire=[ix for ix in ties if all(j in ids for j in ix)],
                    pairs_partial=[
                        [j for j in ix if j in ids]
                        for ix in ties
                        if any(j in ids for j in ix)
                    ],
                    candidates=[k for k, ix in subjects.items() if set(ix) & ids],
                )
                if level == "literal" and how == "within":
                    primary = ids
        panels[tag] = dict(
            summary=summary,
            by_family=lookup(sample, primary, strings, full),
            against_q=controls(primary, strings, totals, counts),
        )
    return dict(
        coordinates={j: db[ws[j]] for j in locations},
        candidates=subjects,
        ambiguous=ties,
        panels=panels,
    )


def main(source, related, collection, quran, out):
    verify()
    found = spans(quran, False)
    first, second = pools(source)
    hits, counts = find(source, related, found, edges(quran, found))
    result = summarize(hits, found, {**first, **second})
    result["eligible_windows"] = counts
    result["nearby_numbers"] = numbers(collection, hits, ["".join(w) for w in found])
    save(out / "quotes19.json", result)
    save(out / "quotes19-positions.json.gz", hits)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
