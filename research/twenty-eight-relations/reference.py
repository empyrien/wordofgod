"""Calibration for long lines. Save locators and measurements, not the control prose."""

from collections import defaultdict
from itertools import groupby
from random import Random
from statistics import median
import sys

from language import estimates, scores
from read import rows, routes, normal
from names import write, dump
from sources import works, inv

SEED = 321061
CASES = (2, 3, 7, 8)
SCOPE = 48
LIMIT = 250
AR = set(inv.normalize("في من الي قد الله هو ثم لا يا ان علي كل الذي الذين").split())
FA = set(
    inv.normalize("از را در كه اين انست آنست مي است بود باشد شود تا هر اي چون بر اگر آن كند").split()
)


def grade(s, score):
    j = len(s) // 2
    z = [score(s[a : a + SCOPE]) for a in range(len(s) - SCOPE + 1)]
    return (score(s), score(s[:j]), score(s[j:]), min(z), round(median(z), 12), max(z))


def sample(collection, meta):
    pools = {no: {} for no in CASES}
    exclude = {normal(r["id"]) for r in meta.values()}
    streams = {no: Random(SEED + no) for no in CASES}
    counts = {no: defaultdict(int) for no in CASES}
    for x in works(collection):
        grp = normal(x.key)
        if x.author not in {"BB", "BH"} or grp in exclude:
            continue
        for p, group in groupby(zip(x.at, x.w), lambda r: r[0][0]):
            words = [w for idx, w in group]
            size = sum(map(len, words))
            if size < 112:
                continue
            vocab = set(words)
            if x.author == "BH":
                if len(vocab & FA) < 2:
                    continue
            elif vocab & FA or len(vocab & AR) < 2:
                continue
            for no, r in meta.items():
                if x.author != r["id"][:2]:
                    continue
                n = int(r["n"])
                if size < n:
                    continue
                seen = counts[no]
                # Reservoir of one uniform start within each family of eligible paragraphs.
                extra = size - n + 1
                seen[grp] += extra
                j = streams[no].randrange(seen[grp])
                if j < extra:
                    cut = []
                    used = 0
                    for word in words:
                        length = len(word)
                        if used + length > j and used < j + n:
                            cut.append(word[max(0, j - used) : j + n - used])
                        used += length
                        if used >= j + n:
                            break
                    assert all(cut) and "".join(words)[j : j + n] == "".join(cut)
                    pools[no][grp] = (x.key, p, j + 1, cut)
    for no, pool in pools.items():
        assert pool
        keys = sorted(pool)
        for key in sorted(streams[no].sample(keys, min(LIMIT, len(keys)))):
            yield no, len(keys), key, *pool[key]


def calibrate(collection, score, meta):
    reference = defaultdict(list)
    values = []
    for no, total, group, key, p, start, words in sample(collection, meta):
        s = "".join(words)
        v = s[::-1]
        gr = grade(s, score)
        rev = grade(v, score)
        wr = score("".join(words[::-1]))
        rivals = {"".join(v[j] for j in idx) for idx in routes(len(s)).values()}
        rivals.remove(s)
        high = max(map(score, rivals))
        reference[no].append((gr, rev, wr, high, total))
        values.append((no, len(s), group, key, p, start, *gr, *rev, wr, high, int(gr[0] > high)))
    f = "score first second min48 median48 max48"
    write(
        "reference-control.csv",
        "no n family id paragraph character "
        + f
        + " "
        + " ".join("back_" + e for e in f.split())
        + " reversed_words best_competitor recovered",
        values,
    )
    return reference


def run(collection):
    _, _, grams, ctx, _ = estimates(collection)
    score = scores(grams, ctx)
    readings = [r for r in rows("language.csv") if int(r["no"]) in CASES]
    meta = {int(r["no"]): r for r in readings if r["methods"] == "plain"}
    assert set(meta) == set(CASES)
    controls = calibrate(collection, score, meta)
    data = []
    summary = {}
    for no in CASES:
        samples = controls[no]
        gr = grade(meta[no]["text"], score)
        gains = 0
        best = (-100, "")
        for r in readings:
            if int(r["no"]) != no:
                continue
            g = grade(r["text"], score)
            assert round(g[0], 6) == float(r["markov"])
            n = sum(a[0] <= g[0] for a, b, c, h, t in samples)
            nmax = sum(a[-1] <= g[-1] for a, b, c, h, t in samples)
            nrev = sum(b[0] >= g[0] for a, b, c, h, t in samples)
            loss = gr[0] - g[0]
            nloss = sum(a[0] - b[0] <= loss for a, b, c, h, t in samples)
            wins = int(all(u > v for u, v in zip(g[:3], gr[:3])))
            gains += wins
            if r["methods"] != "plain":
                best = max(best, (g[0], r["methods"]))
            is_reverse = r["methods"] == "reverse"
            data.append(
                (
                    no,
                    r["id"],
                    r["methods"],
                    int(r["n"]),
                    *g,
                    n,
                    nmax,
                    wins,
                    nrev if is_reverse else "",
                    nloss if is_reverse else "",
                )
            )
        summary[no] = dict(
            n=len(samples),
            available=samples[0][-1],
            recovered=sum(a[0] > h for a, b, c, h, t in samples),
            beats_word_reversal=sum(a[0] > c for a, b, c, h, t in samples),
            beats_letter_reversal=sum(a[0] > b[0] for a, b, c, h, t in samples),
            median=median(a[0] for a, b, c, h, t in samples),
            median_reversed_words=median(c for a, b, c, h, t in samples),
            original=gr[0],
            best_changed=best,
            both_halves=gains,
        )
    write(
        "reference-lines.csv",
        "no id method n score first second min48 median48 max48 ref_le_score ref_le_max48 win_all backwards_at_least losses_at_most",
        data,
    )
    dump("reference.json", dict(seed=SEED, limit=LIMIT, width=SCOPE, groups=summary))


if __name__ == "__main__":
    run(sys.argv[1])
