"""Replay the one token-boundary change, look up each block and check recurrence.
python3 -B spacing.py RAW DATA PRIVATE
"""

import sys
from bisect import bisect_left
from collections import Counter
from pathlib import Path

from strips import (
    N,
    panels,
    places,
    records,
    reference,
    source_map,
    strength,
    tag,
    write,
)

WORK = "BB00003"
START = 216144
RIVAL = 265848


def inspect(raw, data, priv):
    priv.mkdir(exist_ok=True, parents=True)
    bounds, w, forms = source_map(raw, {WORK})[WORK]
    lookup = {
        s: int(i) for i, _, s in map(str.split, (raw / "forms-index.tsv").read_text().splitlines())
    }
    assert (w[216137], w[216138]) == (lookup["سا"], lookup["جدون"])
    joined = w[:216137] + (lookup["ساجدون"],) + w[216139:]
    assert joined[START : START + 152] == w[START + 1 : START + 153]
    assert START % N == RIVAL % N == 0
    for size, stage in [(20, "spacing"), (40, "extended")]:
        examples = []
        for kind, pos in [
            ("first", places(START + 1, 0)[:size]),
            ("rival", places(RIVAL + 1, 7)[:size]),
            ("prose", list(range(START + 1 + N, START + 1 + N + size))),
            ("words", sorted(places(RIVAL + 1 + N, 7)[:size], key=lambda x: tag(f"mixed/{x}"))),
        ]:
            examples.append((kind, kind, WORK, pos, [forms[i] for i in pos]))
        panels(examples, stage, 1, priv, data)
    ref = reference(raw)
    checks = []
    for label, seq in [("original", w), ("one_change", joined)]:
        for phase in range(15):
            ranking = []
            for a in range(0, len(seq) - N + 1, N):
                key = places(a, phase)
                v = tuple(seq[i] for i in key[:20])
                if len(set(v)) < 14:
                    continue
                q = strength(v, *ref)
                ranking.append((-min(q), -sum(q), tag(f"stanza1/{WORK}/{a + 1}/{phase}"), a))
            ranking.sort()
            for location in (START, RIVAL):
                v = tuple(seq[i] for i in places(location, phase)[:20])
                pos = next((i for i, r in enumerate(ranking, 1) if r[-1] == location), 0)
                checks.append(
                    [
                        label,
                        location + 1,
                        phase,
                        *strength(v, *ref),
                        pos,
                        len(ranking),
                        ranking[0][-1] + 1,
                    ]
                )
    write(
        data, "spacing-comparison", "mode start shift join1 join2 join3 rank eligible best", checks
    )
    chunks = [w[START + 19 * i : START + 19 * i + 5] for i in range(4)]
    target = sum(chunks, ())
    direct = Counter()
    whole = Counter()
    related = []
    group = {g: i + 1 for i, g in enumerate(chunks)}
    assert len(group) == 4
    for p, f, l, b, text in records(raw):
        for i in range(len(text) - 4):
            block = text[i : i + 5]
            if block in group:
                direct[group[block], p] += 1
                if block == chunks[0] and text[i : i + 20] == target:
                    whole[p] += 1
            if p == WORK and i + 19 * 7 + 5 <= len(text) and block[:4] == target[:4]:
                caught = tuple(text[z] for z in places(i, 0))
                match = sum(a == b for a, b in zip(target, caught))
                prefix = next((j for j, (v, u) in enumerate(zip(target, caught)) if v != u), 20)
                related.append(
                    [i + 1, match, prefix, tag(" ".join(forms[z] for z in places(i, 0)))]
                )
    write(data, "spacing-anchors", "first matches prefix full_reading_hash", related)
    write(
        data,
        "spacing-blocks",
        "part same_book all_sources works",
        [
            [
                i,
                direct[i, WORK],
                sum(c for (j, p), c in direct.items() if i == j),
                sum(j == i and c > 0 for (j, p), c in direct.items()),
            ]
            for i in range(1, 5)
        ]
        + [["whole", whole[WORK], sum(whole.values()), len(whole)]],
    )
    siblings = []
    for pos, n, _, _ in related:
        if n != 20:
            continue
        i = pos - 1
        match = sum(a == b for a, b in zip(w[i : i + 62], w[START : START + 62]))
        continued = sum(w[j] == w[k] for j, k in zip(places(i, 0)[20:], places(START, 0)[20:]))
        siblings.append(
            [
                pos,
                bisect_left(bounds, pos) + 1,
                match,
                i % N,
                continued,
                int(w[i + 61] == w[i + 76] == lookup["و"]),
            ]
        )
    write(
        data, "spacing-parallels", "word paragraph same_in_62 phase next_same doubled_and", siblings
    )
    print(len(related), Counter(r[1] for r in related))


if __name__ == "__main__":
    inspect(*map(Path, sys.argv[1:]))
