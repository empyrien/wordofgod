"""Post hoc checks of the 19- and 21-letter openings and the secondary strata.
Preserve repeated adjectives as a unit. Match first two letters after the article,
and rerun without the two large source books.
"""

from collections import defaultdict, Counter
import sys, numpy as np
from openings import extract, primary, shape, null, SEED, near
from number_lookup import write


def label(t, mode):
    if mode == "stem":
        return (t[0][:4], t[1][:4])
    if mode == "start":
        return (t[0][:3], t[1][:3])
    if mode == "last":
        return (t[0][-1], t[1][-1])
    raise ValueError(mode)


def grouped(pairs, mode, rounds=9999):
    # Omit equal pairs. Permute only the remaining seconds within
    # bins of the selected type. Preserve both lists and all bin labels.
    q = defaultdict(list)
    for a, b in pairs:
        q[label((a, b), mode)].append((a, b))
    total = {i: np.zeros(rounds, dtype=np.int32) for i in (12, 14)}
    rng = np.random.default_rng(SEED)
    can_move = 0
    for block in q.values():
        a = np.array([len(x) for x, _ in block], dtype=np.int16)
        b = np.array([len(x) for _, x in block], dtype=np.int16)
        if len(set(a)) > 1 and len(set(b)) > 1:
            can_move += len(b)
        ab = a + rng.permuted(np.broadcast_to(b, (rounds, len(b))), axis=1)
        for t in total:
            total[t] += (ab == t).sum(1)
    return dict(
        movable=can_move,
        top={
            t: dict(
                mean=round(float(v.mean()), 5),
                ge=int((v >= sum(len(a) + len(b) == t for a, b in pairs)).sum()),
                draws=rounds,
            )
            for t, v in total.items()
        },
    )


def summary(records):
    distinct = sorted(set(t[6] for t in records))
    result = {}
    for title, keep in [
        ("all", distinct),
        ("unequal_words", [(a, b) for a, b in distinct if a != b]),
        ("different_by_two_or_more", [(a, b) for a, b in distinct if not near(a, b)]),
    ]:
        result[title] = dict(
            observed=shape(keep),
            test=null(keep, 9999),
            strata={h: grouped(keep, h) for h in ("start", "stem", "last")}
            if title == "unequal_words"
            else {},
        )
    # Simulate nonidentical pairs alone for the secondary comparison.
    return result


def main(paths):
    data = extract(paths)[0]
    out = {}
    for group in ("BB", "BH"):
        rec = data[group, "bism"]
        for mode in ("first", "later", "alone"):
            obj = primary(rec, mode=mode)
            sub = [t for t in obj if t[0] not in ("BB00003", "BB00005")]
            out[group + "." + mode] = dict(
                top_works=Counter(r[0] for r in obj).most_common(10),
                base=summary(obj),
                reduced=summary(sub) if len(sub) != len(obj) else None,
            )
    return out


if __name__ == "__main__":
    write(main(sys.argv[1:4]), sys.argv[4])
