"""Predict the next Qur'anic excerpt using the sum of the first plus twice its opening.
No PI input. Store a reference and first word index for every unique and ambiguous result.
"""

from hashlib import sha256
from collections import defaultdict, Counter
import sys
from circle_text import quran, joined
from number_lookup import write
from two_totals import filtered, tracks, prefix, C1, C2, P, T
from positions import val
from next_prayers import ref, bank_from
from next_score import contiguous


def weight(x):
    return val(joined(x))


def prediction(first, off=0):
    return weight(first) + 2 * prefix(first) + off if prefix(first) > 0 else -1


def index(bank):
    by = defaultdict(list)
    for t in bank:
        by[weight(t)].append(t)
    return by


def capacity(bank, by, delta=0):
    tally = Counter()
    recover = Counter()
    outs = set()
    for t in bank:
        y = weight(t)
        goal = prediction(t, delta)
        pot = by.get(goal, ())
        tally[len(pot)] += 1
        if len(pot) == 1:
            outs.add(pot[0])
        if prefix(t) == P and y + goal == T:
            recover["firsts_with_answer"] += int(bool(pot))
            recover["pairs"] += len(pot)
    assert sum(tally.values()) == len(bank)
    return dict(
        size=len(bank),
        two_or_more_words=sum(prefix(t) > 0 for t in bank),
        unique=tally[1],
        distinct_out=len(outs),
        none=tally[0],
        ambiguous=len(bank) - tally[0] - tally[1],
        all_pairs=sum(i * n for i, n in tally.items()),
        max_candidates=max(tally),
        example=recover,
        from_first=len(by.get(prediction(C1, delta), ())),
        exact_second=C2 in by.get(prediction(C1, delta), ()),
        attainable_first=C1 in bank,
        attainable_second=C2 in bank,
    )


def scan(q):
    out = {}
    for cut in [False, True]:
        base = tracks(q, cut)
        for field in ["end", "all"]:
            bank = filtered(q, base, field)
            by = index(bank)
            out[field + ("_clip" if cut else "")] = capacity(bank, by)
    return out


def generate(simple, uthmani):
    q = quran(simple, "simple")
    bank = bank_from(q)
    assert len(bank) == 1144
    refs = {t: ref(places) for t, places in bank.items()}
    assert len(set(refs.values())) == len(bank)
    d = index(bank)
    direct = contiguous(q, bank)
    keys = ["first", "total", "prefix", "second_value", "second_refs", "consecutive_refs"]
    rows = []
    for t, r in refs.items():
        y = prediction(t)
        outs = d.get(y, [])
        rows.append(
            [
                r,
                weight(t),
                prefix(t),
                y,
                [refs[x] for x in outs],
                [refs[x] for x in outs if (t, x) in direct],
            ]
        )
    assert refs[C1] == "3.173.14" and refs[C2] == "8.40.7"
    assert d[prediction(C1)] == [C2]
    sha = sha256(("\n".join("\t".join(str(x) for x in r) for r in rows)).encode()).hexdigest()
    return dict(
        simple=scan(q),
        uthmani=scan(quran(uthmani, "uthmani")),
        controls={str(n): capacity(bank, d, n) for n in [-1, 1]},
        forecast_sha256=sha,
        fields=keys,
        rows=rows,
    )


if __name__ == "__main__":
    out = generate(*sys.argv[1:3])
    write(out, sys.argv[3])
    print(out["simple"]["end"])
