"""Is the pairing of two fixed letter tracks a usable address?"""

from collections import Counter
from itertools import permutations
import json, sys
from pathlib import Path
import numpy as np
from circle_text import A, B, BASMALA, SIX, NAMES, expanded, joined, para, pools
from positions import val
from partners import idx, alpha

TRIALS = 99999
SEED = 611190


def values(u):
    return [val(x) for x in u]


def address(a, b):
    return [val(x) + val(y) for x, y in zip(a, b)]


def orbit(x):
    return [s[i:] + s[:i] for s in [x, x[::-1]] for i in range(19)]


def score(a, b):
    return [len(set(zip(a, b))), len(set(address(a, b)))]


def stats(rows):
    h = Counter(tuple(x) for x in rows)
    return dict(
        n=sum(h.values()),
        pairs19=sum(n for (u, v), n in h.items() if u == 19),
        sums19=h[19, 19],
        histogram=[[int(u), int(v), n] for (u, v), n in sorted(h.items())],
    )


def vector(a):
    return np.array([idx[ch] for ch in a], np.int32)


def nuniq(x):
    y = np.sort(x, axis=1)
    return np.sum(y[:, 1:] != y[:, :-1], axis=1) + 1


def randomization():
    rng = np.random.default_rng(SEED)
    a, b = vector(A), vector(B)
    w = np.asarray(values(alpha))
    wr = np.tile(w, (TRIALS, 1))
    rng.permuted(wr, axis=1, out=wr)
    br = np.tile(b, (TRIALS, 1))
    rng.permuted(br, axis=1, out=br)
    sums = nuniq(wr[:, a] + wr[:, b])
    pairs = nuniq(a * 28 + br)
    return dict(
        n=TRIALS,
        seed=SEED,
        weights=stats(zip(np.full(TRIALS, 19), sums)),
        letters=stats(zip(pairs, nuniq(w[a] + w[br]))),
    )


def match(t):
    assert len(t) == 19
    y = values([joined(x) for x in t])
    assert min(y) > 0
    addr = address(A, B)
    out = dict(length=len(y), values=y)
    for mod in (0, 19):
        byrot = [
            [
                i
                for i, (z, r) in enumerate(zip(addr, u), 1)
                if ((z - r) % mod == 0 if mod else z == r)
            ]
            for u in orbit(y)
        ]
        count = [len(z) for z in byrot]
        out["mod19" if mod else "exact"] = dict(
            positions=byrot[0],
            all=count,
            at_least=sum(n >= count[0] for n in count),
            best=max(count),
            has_address_anywhere=sum(
                any((z - r) % mod == 0 if mod else z == r for z in addr) for r in y
            ),
        )
    return out


def run(cache):
    aw = ["".join(t) for t in permutations(BASMALA.split())]
    bw = ["".join(t) for t in permutations(SIX.split())]
    a, b = pools(cache)
    verses = {**a, **{k: t for k, t in b.items() if t not in a.values()}}
    q = [score(A, u) for u in orbit(B)]
    variants = {
        key: dict(against5=score(A, u), against6=score(B, u)) for key, u in verses.items()
    }
    # The first lexical word at each of 19 invocations. Report the entire span separately.
    passages = "الفردانية|الربوبية|دوام الديمومية|الحيات السرمدية|ينابيع الحكمة|القدرة|اليقين|الوجود|الملك|الحكم|الكبرياء|الملكوت|العناية|الدلالة|اللطف|القيوم|الديان|الولاية|السكينة".split(
        "|"
    )
    assert all(s in para(cache, 73) for s in passages)
    first = [x.split()[0].removeprefix("ال") for x in passages]
    third = "فردانيتك ربانيتك ديموميتك حماديتك ياقوتيتك قدوسيتك يمينك وصافيتك مجاديتك حقك كافوريتك ملاكيتك عظاميتك ديانيتك لاهوتيتك قيوميتك ديهوريتك وحدانيتك سبوحيتك".split()
    for series in [first, third]:
        assert "".join(w[0] for w in series) == B
    data = {
        "B6_name": NAMES,
        "B6_full": [expanded(u) for u in NAMES],
        "BB00032p73_bare": first,
        "BB00032p73_first": [p.split()[0] for p in passages],
        "BB00032p73_full": passages,
        "BB00038p27": third,
    }
    return dict(
        pairs=[A[i] + B[i] for i in range(19)],
        sums=address(A, B),
        observed=score(A, B),
        orbit=q,
        orbit_counts=stats(q),
        against_verses=variants,
        verses=dict(
            n=len(variants),
            against5=stats(score(A, t) for t in verses.values()),
            against6=stats(score(B, t) for t in verses.values()),
        ),
        reorder6=stats(score(A, u) for u in bw),
        reorder4=stats(score(u, B) for u in aw),
        both=stats(score(u, v) for u in aw for v in bw),
        randomization=randomization(),
        tests={key: match(t) for key, t in data.items()},
        three_spokes={
            key: [[k, "".join(x[i] for i in (0, 18, 9))] for k, x in group.items()]
            for key, group in [("primary", a), ("album", b)]
        },
    )


if __name__ == "__main__":
    Path(sys.argv[2]).write_text(
        json.dumps(run(sys.argv[1]), indent=2, ensure_ascii=False) + "\n", encoding="utf8"
    )
