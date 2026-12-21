"""Evaluate the short Persian reading without treating discovery ranks as tests of intent."""

from collections import Counter, defaultdict
from functools import lru_cache
from itertools import permutations
from pathlib import Path
import sys
from world_packet import subject, PIN, INDEX, WIDTH, FLANK, STEP
from stage import read
from distance_cases import digest
from read_streams import family
from number_lookup import write
from nine_frame import books
from circle_text import conjunctions
from distance_model import training, prior, HERE
from read_screen import load


def spacing(cache):
    # The left/right position of every token is tracked through both cuts.
    detached = [(i, u) for k, i, s in read(cache) if k == PIN for u in s.split()]
    grouped = []
    i = 0
    while i < len(detached):
        end = i + 1
        if (
            detached[i][1] == "و"
            and i + 1 < len(detached)
            and detached[i][0] == detached[i + 1][0]
        ):
            end += 1
        grouped.append((i, end))
        i = end
    words = ["".join(t for _, t in detached[a:b]) for a, b in grouped]
    assert words == [u for k, _, s in read(cache) if k == PIN for u in conjunctions(s).split()]
    assert words[INDEX - 1] == "اينعالم"
    for split, detach in ((False, False), (True, False), (False, True), (True, True)):
        seq = []
        for j, (a, b) in enumerate(grouped, 1):
            terms = [t for _, t in detached[a:b]] if detach else [words[j - 1]]
            for t in terms:
                if split and t == "اينعالم":
                    parts = ["اين", "عالم"]
                elif split and t == "واينعالم":
                    parts = ["واين", "عالم"]
                else:
                    parts = [t]
                seq.extend((s, j) for s in parts)
        anchor = next(i for i, (_, j) in enumerate(seq) if j == INDEX)
        pos = [anchor + j * STEP for j in range(-FLANK, WIDTH + FLANK)]
        yield (
            ("split" if split else "as_pi") + "_" + ("detached" if detach else "joined"),
            len(seq),
            [k + 1 for k in pos],
            [seq[k][1] for k in pos],
            [seq[k][0] for k in pos],
        )


def references(paths, t):
    grams = defaultdict(list)
    for j in range(WIDTH):
        for n in range(2, WIDTH - j + 1):
            grams[t[j]].append((j, n, list(t[j : j + n])))
    out = {(j, n): defaultdict(list) for g in grams.values() for j, n, x in g}
    volume = Counter()
    seen = Counter()
    for k, w, at in books(paths):
        if family(k) == family(PIN):
            continue
        c = k[:2]
        volume[c] += len(w)
        seen[c] += 1
        for i, y in enumerate(w):
            if y in grams:
                for j, n, seq in grams[y]:
                    if w[i : i + n] == seq:
                        out[j, n][c].append((k,) + at(i))
    recs = []
    for (j, n), groups in sorted(out.items()):
        counts = {}
        for c, items in sorted(groups.items()):
            counts[c] = dict(
                occurrences=len(items),
                records=len({k for k, _, _ in items}),
                families=len({family(k) for k, _, _ in items}),
                sample=items[:3],
            )
        recs.append(dict(start=j + 1, width=n, by_collection=counts))
    return dict(records=seen, words=volume, ngrams=recs)


def run(paths):
    w, idx, t = subject(paths[0])
    center = t[7:15]
    model, stats = training(paths[:2])
    stats["previous"] = prior(model, paths[0])
    assert stats == load(HERE / "distance-model.json")

    @lru_cache(None)
    def point(x, y):
        return int(model.score([x, y])[0])

    def score(u):
        return sum(point(x, y) for x, y in zip(u, u[1:]))

    def note(u):
        return dict(score=score(u), hash=digest(u))

    def paired(u):
        return dict(short=note(u[7:15]), wide=note(u))

    def compare(values, base):
        a = sorted(values)
        return dict(
            all=len(a),
            observed=base,
            greater=sum(r > base for r in a),
            equal=a.count(base),
            min=min(a),
            median_pair=[a[(len(a) - 1) // 2], a[len(a) // 2]],
            max=max(a),
        )

    assert score(t) == int(model.score(t).sum())
    orders = sorted(set(permutations(center)))
    assert len(orders) == 10080
    results = {}
    for label, flank in (("short", False), ("wide", True)):

        def full(q):
            return list(t[:7]) + list(q) + list(t[15:]) if flank else list(q)

        scores = [score(full(q)) for q in orders]
        results[label] = compare(scores, score(full(center)))
    shifts = []
    for j in (-3, -2, -1, 0, 1, 2, 3):
        pos = [i + j for i in idx]
        shifts.append(dict(shift=j, positions=pos, **paired([w[i - 1] for i in pos])))
    slips = []
    for h in range(1, 8):
        for v in (-1, 1):
            pos = [i + v * int(j >= 7 + h) for j, i in enumerate(idx)]
            slips.append(
                dict(after=h, new_gap=STEP + v, positions=pos, **paired([w[i - 1] for i in pos]))
            )
    alt = {}
    for k, n, p, a, u in spacing(paths[0]):
        if k == "as_pi_joined":
            assert a == p == idx and u == t
        alt[k] = dict(
            n=n,
            positions=p,
            maps_to_original=a,
            same_token=sum(x == y for x, y in zip(u, t)),
            same_center=sum(x == y for x, y in zip(u[7:15], center)),
            same_center_position=sum(x == y for x, y in zip(a[7:15], idx[7:15])),
            **paired(u),
        )
    return dict(
        pin=PIN,
        index=INDEX,
        source=idx,
        order=results,
        centers=[point(x, y) for x, y in zip(center, center[1:])],
        neighbors=shifts,
        changes=slips,
        spacings=alt,
        reference=references(paths, center),
        note="Ranks among distinct permutations of the eight words only, including the observed order. A wide score retains the two seven-word borders as selected. All scores are integer ten-thousandths. Planned after reading the phrase. No chance probability. The four segmentation diagnostics start at the same physical word, at its first part where split.",
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4]), Path(sys.argv[4]))
