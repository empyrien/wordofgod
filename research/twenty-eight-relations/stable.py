"""Split fourteen surface words by first occurrence and by the Báb's positions. See two-sevens-plan.md."""

from collections import Counter, defaultdict
from itertools import groupby
from pathlib import Path
from functools import lru_cache
from statistics import mean, median
from math import log
from random import Random
import sys

from names import write, dump
from sources import works, commentary
from seen import ROLES, SIGNALS, FOURTEEN


def indexes(seq):
    keep, again = [], []
    for i, t in enumerate(seq):
        (again if t in seq[:i] else keep).append(i)
    return keep, again


def pattern(seq):
    return tuple(seq.index(t) for t in seq)


def take(w, r):
    return tuple(w[i] for i in r)


F, R = indexes(FOURTEEN)
FR = F + R
RF = R + F
assert FR == [0, 1, 2, 3, 4, 7, 8, 5, 6, 9, 10, 11, 12, 13]
FREQ = sorted(Counter(FOURTEEN).values())
PAT = pattern(FOURTEEN)


def train(path):
    un = Counter()
    bi = Counter()
    d = Counter()
    for k, n, s in commentary.make(path):
        w = s.split()
        un.update(w)
        bi.update(zip(w, w[1:]))
        d.update(w[:-1])
    den = sum(un.values()) + len(un) + 1

    @lru_cache(None)
    def lp(a, b):
        return log((bi[a, b] + 20 * (un[b] + 1) / den) / (d[a] + 20))

    def score(t):
        return sum(lp(a, b) for a, b in zip(t, t[1:])) / (len(t) - 1)

    return score, dict(
        training_tokens=sum(un.values()), training_vocab=len(un), bigrams=len(bi), prior=20
    )


def stripped(t):
    if t.startswith("و") and len(t) > 1:
        t = t[1:]
    if t.startswith("ال") and len(t) > 2:
        t = t[2:]
    return t


def sample(p, key, n, i, kind, lab, base, w, rng, score):
    early, r = indexes(base)
    for rule, front, back in [("fixed", F, R), ("lexical", early, r)]:
        if len(front) != len(back):
            continue
        a, b = take(base, front), take(base, back)
        actual, opp = (a + b, b + a) if lab == "FR" else (b + a, a + b)
        raw = score(base)
        correct = score(actual)
        other = score(opp)
        rev = score(base[::-1])
        # Positive control. Invert each specified permutation of 14 positions
        # to plant the real line before applying the candidate reconstructions.
        control = None
        if rule == "fixed":
            order = FR if lab == "FR" else RF
            inverse = [order.index(j) for j in range(14)]
            planted = take(base, inverse)
            assert take(planted, order) == tuple(base)
            foil = take(planted, RF if lab == "FR" else FR)
            control = int(raw > score(foil) + 1e-10)
        rand = []
        for _ in range(99):
            copy = list(base)
            rng.shuffle(copy)
            rand.append(score(copy))
        before = set(zip(base, base[1:]))
        changed = [f"{x}~{y}" for x, y in zip(actual, actual[1:]) if (x, y) not in before]
        more = w[i + 15 : i + 22]
        yield (
            p,
            key,
            n,
            i + 2,
            kind,
            rule,
            lab,
            len(front),
            len(early),
            int(actual != tuple(base)),
            round(raw, 9),
            round(correct, 9),
            round(other, 9),
            round(rev, 9),
            round(score(a + b) - score(b + a), 9),
            round(mean(rand), 9),
            int(sum(v >= correct - 1e-10 for v in rand)),
            control,
            actual[6] + "~" + actual[7],
            opp[6] + "~" + opp[7],
            " ".join(changed),
            " ".join(base),
            " ".join(actual),
            " ".join(more),
            round(score(actual + tuple(more)) - score(tuple(base) + tuple(more)), 9)
            if len(more) == 7
            else "",
        )


def labels(k, n, w, kind, dic, rng, score, out, denom):
    prev = None
    for i, z in enumerate(w):
        if z not in dic:
            continue
        if prev is not None and dic[w[prev]] != dic[z] and i - prev <= 40:
            lab = dic[w[prev]] + dic[z]
            den = denom[k[:2] + "_" + kind + "_" + lab]
            den["pairs"] += 1
            base = w[i + 1 : i + 15]
            if len(base) == 14:
                den["full"] += 1
                out.extend(sample(k[:2], k, n, i, kind, lab, base, w, rng, score))
        prev = i


def windows(k, n, w, kind, ix, den):
    if kind == "raw":
        a = w
        coords = range(1, len(w) + 1)
    else:
        a = []
        coords = []
        for i, t in enumerate(w, 1):
            if t != "و":
                a.append(stripped(t))
                coords.append(i)
    den["all"] += max(0, len(a) - 13)
    for i in range(len(a) - 13):
        u = tuple(a[i : i + 14])
        if len(set(u)) != 7:
            continue
        den["eligible"] += 1
        if sorted(Counter(u).values()) == FREQ:
            den["shape"] += 1
            if pattern(u) == PAT:
                den["exact"] += 1
        ix[u].append((k, n, coords[i]))


def benchmark(panel, kind, index, den, rows):
    for t, where in index.items():
        a, b = indexes(t)
        f, r = take(t, a), take(t, b)
        shape = int(sorted(Counter(t).values()) == FREQ)
        same = int(pattern(t) == PAT)
        for code, other in (("FR", f + r), ("RF", r + f), ("reverse", t[::-1])):
            if other == t:
                continue
            den[code + "_changed"] += len(where)
            if other not in index:
                continue
            dest = sorted(index[other])
            for key, n, i in where:
                options = [u for u in dest if u[0] != key]
                if options:
                    den[code + "_cross"] += 1
                    target = options[0]
                    rows.append(
                        (
                            panel,
                            kind,
                            code,
                            key,
                            n,
                            i,
                            shape,
                            same,
                            " ".join(t),
                            " ".join(other),
                            *target,
                            len(options),
                        )
                    )


def stats(rows):
    scores = defaultdict(list)
    for row in rows:
        scores[(row[0], row[4], row[5])].append(row)
    out = {}
    for key, allrows in sorted(scores.items()):
        first = {}
        for r in allrows:
            first.setdefault((r[1], r[6]), r)
        both = {k for k, early in first if (k, early[::-1]) in first}
        one = [r for (k, early), r in first.items() if k not in both]

        def numbers(rr):
            return dict(
                n=len(rr),
                unchanged=sum(1 - x[9] for x in rr),
                beat_raw=sum(x[11] > x[10] for x in rr),
                beat_opposite=sum(x[11] > x[12] for x in rr),
                beat_reverse=sum(x[11] > x[13] for x in rr),
                beat_shuffle_mean=sum(x[11] > x[15] for x in rr),
                top5=sum(x[16] < 5 for x in rr),
                planted=sum(x[17] or 0 for x in rr) if key[2] == "fixed" else None,
                mean_delta=round(mean([x[11] - x[10] for x in rr]), 9) if rr else None,
                median_delta=round(median([x[11] - x[10] for x in rr]), 9) if rr else None,
                more=sum(x[-1] != "" for x in rr),
                still_better=sum(x[-1] != "" and x[11] > x[10] and x[-1] > 0 for x in rr),
            )

        info = dict(both=len(both), eligible=len(allrows))
        for lab in ("FR", "RF"):
            info[lab] = numbers([r for r in first.values() if r[6] == lab])
        info["first"] = numbers(list(first.values()))
        a = [r[14] for r in one if r[6] == "FR"]
        b = [r[14] for r in one if r[6] == "RF"]
        info["test_n"] = [len(a), len(b)]
        if a and b:
            delta = mean(a) - mean(b)
            rng = Random(1729)
            mix = a + b
            n = len(a)
            m = len(b)
            good = 1
            for _ in range(9999):
                rng.shuffle(mix)
                good += sum(mix[:n]) / n - sum(mix[n:]) / m >= delta - 1e-10
            info.update(delta=round(delta, 9), p=good / 10000, adequate=min(len(a), len(b)) >= 5)
        out["_".join(key)] = info
    return out


def run(folder):
    score, training = train(folder)
    ix = defaultdict(lambda: defaultdict(list))
    totals = defaultdict(Counter)
    denom = defaultdict(Counter)
    rng = Random(1729)
    details = []
    found = []
    for x in works(folder):
        if x.key[:2] not in ("BH", "BB"):
            continue
        for n, places in groupby(range(len(x.w)), key=lambda i: x.at[i][0]):
            w = [x.w[i] for i in places]
            for mode in ("raw", "stripped"):
                g = (x.key[:2], mode)
                windows(x.key, n, w, mode, ix[g], totals["_".join(g)])
            labels(x.key, n, w, "main", ROLES, rng, score, details, denom)
            labels(x.key, n, w, "also_shuhud", SIGNALS, rng, score, details, denom)
    for (p, mode), cur in sorted(ix.items()):
        benchmark(p, mode, cur, totals[p + "_" + mode], found)
    details.sort(key=lambda r: (r[1], r[2], r[3], r[4], r[5]))
    write(
        "stable-cross.csv.gz",
        "panel mode reading id para first shape exact words moved other other_para other_start n",
        found,
    )
    write(
        "stable-text.csv.gz",
        "panel id para first mode rule direction length unique moved raw predicted opposite reverse score_FR_less_RF null_mean null_ge planted join foil_join changed original result following extended_gain",
        details,
    )
    dump(
        "stable.json",
        dict(
            training=training,
            position_one_based=dict(F=[i + 1 for i in F], R=[i + 1 for i in R]),
            windows=totals,
            labels=denom,
            results=stats(details),
        ),
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
