"""Can a pair in a BH heading identify a source, outside the motivating pair?
python3 -B heading_transfer.py RAW QURAN SIMPLE OUT PRIVATE

Draw only the informative rows of a uniform within-block permutation by
sampling the observed multiset without replacement. Do not pool the sources.
"""

import sys
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import permutations
from math import fsum
from pathlib import Path
from random import Random

from moon_limits import source
from numeral_advice import alphabet, records, write
from opening_pair import SAME, app, heading, plain
from stream import representatives

REPS = 19_999
SEED = 285924


def sig(s):
    return sha256(" ".join(s).encode()).hexdigest()


def words(v):
    return [plain(s) for s in v if s and s != "و"]


def gramset(x):
    # Only comparison words undergo an initial waw fold. A natural initial
    # waw is indistinguishable from the conjunction under this mechanical rule.
    m = [w[1:] if w.startswith("و") and len(w) > 1 else w for w in x]
    return {tuple(m[i : i + 4]) for i in range(len(m) - 3)}


def clean(gram, pair):
    return all(w not in pair for w in gram)


def as_source(x):
    if len(x) >= 14 and all(map(app, x[-2:])):
        return tuple(x[-2:]), x[-102:-2]
    return (), []


def collect(r, js, simple):
    _, v = alphabet(r)
    v = [plain(s) for s in v]
    rep = representatives(r)
    targets = {}
    bb = {}
    headcounts = Counter()
    excluded = []
    hold = []
    for p, f, l, b, u in records(r, ("BB", "BH")):
        if p == "BH01816":
            hold.append(f)
        if p not in rep:
            continue
        x = [v[t] for t in u]
        if p[:2] == "BB":
            i = 0
            for k, j in enumerate(b, 1):
                if j - i >= 14:
                    pair, body = as_source([z for z in x[i:j] if z and z != "و"])
                    if pair:
                        bb[p + "." + str(k)] = (pair, body)
                i = j
            continue
        x = [z for z in x if z and z != "و"]
        pair = heading(x)
        if pair:
            why = "eligible"
            if len(x) < 15:
                why = "short"
            elif app(x[3]):
                why = "extended"
            elif pair in SAME:
                why = "exposed"
            if why == "eligible":
                targets[p] = (f, l, pair, x[3:103])
            else:
                excluded.append((p, f, l, sig(pair), len(x) - 3, why))
    assert len(hold) == 1
    for p in list(targets):
        f, l, pair, body = targets[p]
        if f in hold:
            excluded.append((p, f, l, sig(pair), len(body), "exposed-family"))
            del targets[p]
    assert all(x[2] not in SAME and x[0] not in hold for x in targets.values())
    for p, (_, _, pair, _) in targets.items():
        headcounts[pair] += 1
    q = {}
    for (s, a), z in source(js, simple)["simple"].items():
        pair, body = as_source(words(z))
        if pair:
            q[f"Q{s}.{a}"] = (pair, body)
    return targets, headcounts, excluded, {"Q": q, "BB": bb}


def candidates(targets, src, headcounts):
    fs = Counter()
    idx = defaultdict(list)
    catalog = []
    available = Counter(t for t, _ in src.values())
    for k, (t, body) in src.items():
        grams = gramset(body)
        fs.update(grams)
        if t in headcounts:
            for g in grams:
                if clean(g, t):
                    idx[g].append((k, t))
        catalog.append([k, sig(t), len(body), headcounts[t], len(grams)])
    options = defaultdict(set)
    evidence = []
    for p, (_, _, own, x) in targets.items():
        if own not in available:
            continue
        options[p]
        for g in sorted(gramset(x)):
            if fs[g] > 20:
                continue
            for k, t in idx.get(g, []):
                # The two excluded words depend on the *assigned* pair,
                # both in the observed and the shuffled data.
                options[p].add(t)
                evidence.append([p, k, sig(t), sig(g), fs[g], int(t == own), g, t])
    return available, catalog, options, evidence


def binner(n):
    assert 12 <= n <= 100
    return 0 if n < 50 else 1 if n < 100 else 2


def bucket(t, match):
    f, l, x, z = t
    return l, binner(len(z)), x[0] if match else ""


def quant(x, q):
    return sorted(x)[int((len(x) - 1) * q)]


def shuffles(targets, options, match, reps=REPS):
    groups = defaultdict(list)
    for p in sorted(options):
        groups[bucket(targets[p], match)].append(p)
    held = set()
    observed = set()
    mobile = set()
    obs = 0
    constant = 0
    work = []
    cases = []
    blocks = []
    opport = Counter()
    fixed_hits = set()
    for n, (key, pins) in enumerate(sorted(groups.items())):
        pool = [targets[p][2] for p in pins]
        mult = Counter(pool)
        for t in mult:
            opport[t] += 1
        actual = []
        always = 0
        free = 0
        for p, own in zip(pins, pool, strict=True):
            ok = options[p]
            npos = sum(mult[t] for t in ok)
            hit = int(own in ok)
            obs += hit
            if hit:
                observed.add(own)
            change = 0 < npos < len(pool)
            if npos:
                actual.append(ok)
            if change:
                free += 1
                if hit:
                    mobile.add(own)
            if npos == len(pool):
                always += 1
                fixed_hits.add(p)
            cases.append([match, p, n, len(pool), len(mult), npos, int(change), hit])
        if len(mult) == 1:
            if always:
                held.add(pool[0])
                constant += always
        elif actual:
            work.append((pool, actual))
        blocks.append(
            [
                match,
                n,
                *key[:2],
                sig((key[2],)) if match else "",
                len(pins),
                len(mult),
                free,
                always,
            ]
        )
    rng = Random(SEED)
    scores = []
    different = []
    for _ in range(reps):
        score = constant
        got = held.copy()
        for pool, actual in work:
            for h, ok in zip(rng.sample(pool, len(actual)), actual, strict=True):
                if h in ok:
                    score += 1
                    got.add(h)
        scores.append(score)
        different.append(len(got))
    nv = sum(q[6] for q in cases)
    nmov = sum(q[6] * q[7] for q in cases)
    assert len(fixed_hits) + nmov == obs
    expected = fsum(q[5] / q[3] for q in cases)

    def row(k, observed, curve):
        tail = sum(v >= observed for v in curve)
        return [
            match,
            k,
            len(options),
            len(blocks),
            sum(b[6] == 1 for b in blocks),
            nv,
            nmov,
            len(mobile),
            observed,
            f"{expected:.6f}" if k == "works" else "",
            f"{sum(curve) / len(curve):.6f}",
            quant(curve, 0.025),
            quant(curve, 0.975),
            tail,
            len(curve),
            f"{(tail + 1) / (len(curve) + 1):.6f}",
        ]

    dist = Counter(zip(scores, different, strict=True))
    return (
        [row("works", obs, scores), row("endings", len(observed), different)],
        blocks,
        cases,
        [[match, a, b, v] for (a, b), v in sorted(dist.items())],
    )


def test():
    pair = ("الملك", "العليم")
    assert not as_source(["شي"] * 11 + list(pair))[0]
    assert as_source(["شي"] * 12 + list(pair))[0] == pair
    assert not clean(("ح", "ر", "ف", "الملك"), pair)
    gram = ["ماء", "بحر", "قل", "لون"]
    assert gramset(gram) == gramset(["وماء", *gram[1:]])
    panel = {
        str(i): (str(i), "ar", t, gram * 3)
        for i, t in enumerate([pair, ("الملك", "الكريم"), ("الملك", "الكريم")])
    }
    common = [(pair, gram) for _ in range(21)]
    hist = Counter(t[2] for t in panel.values())
    result = candidates(panel, dict(enumerate(common)), hist)[2]
    assert not any(result.values())
    result = candidates(panel, dict(enumerate(common[:20])), hist)[2]
    assert result["0"] == {pair}
    opt = {"0": {pair}, "1": {pair}, "2": set()}
    stats, b, c, d = shuffles(panel, opt, 0, reps=3000)
    assert stats[0][8] == 1 and abs(float(stats[0][9]) - 2 / 3) < 1e-5
    # Exhaustive permutations on the same toy fixture.
    law = Counter(
        sum(left in opt[p] for p, left in zip(panel, per, strict=True))
        for per in permutations([t[2] for t in panel.values()])
    )
    assert law == {1: 4, 0: 2} and abs(float(stats[0][10]) - 2 / 3) < 0.05
    # The same draw can change the number of distinct pairs even for
    # a row with hit probability one. It must not be discarded.
    opt["2"] = set(hist)
    _, _, _, d = shuffles(panel, opt, 1, reps=500)
    assert {z[2] for z in d} == {1, 2}


def run(r, js, simple, out, private):
    test()
    out.mkdir(parents=True, exist_ok=True)
    private.mkdir(parents=True, exist_ok=True)
    targets, h, excluded, pools = collect(r, js, simple)
    base = []
    sources = []
    choice = []
    summary = []
    strata = []
    details = []
    hist = []
    links = []
    audit = []
    titlelist = []
    for t, q in sorted(h.items()):
        titlelist.append([sig(t), *t, q])
        base.append(
            [sig(t), q, *[sum(pair == t for pair, v in db.values()) for db in pools.values()]]
        )
    write(private, "heading-key", "pair one two n", titlelist)
    for tag, src in pools.items():
        positions, catalog, opt, evidence = candidates(targets, src, h)
        print(tag, len(targets), len(h), len(src), len(positions), len(opt), len(evidence))
        for p, (f, l, t, x) in sorted(targets.items()):
            choice.append(
                [
                    tag,
                    p,
                    f,
                    l,
                    len(x),
                    sig(t),
                    positions[t],
                    len(opt.get(p, ())),
                    int(t in opt.get(p, ())),
                    int(bool(opt.get(p, set()) - {t})),
                ]
            )
        sources.extend([tag, *z] for z in catalog)
        for p, k, t, hashword, n, good, gram, pair in evidence:
            links.append([tag, p, k, t, hashword, n, good])
            if good:
                audit.append(
                    [
                        tag,
                        p,
                        k,
                        " ".join(pair),
                        " ".join(gram),
                        n,
                        " ".join(targets[p][-1]),
                        " ".join(src[k][-1]),
                    ]
                )
        for a in (0, 1):
            score, blocks, cases, dist = shuffles(targets, opt, a)
            summary.extend([tag, *t] for t in score)
            strata.extend([tag, *t] for t in blocks)
            details.extend([tag, *t] for t in cases)
            hist.extend([tag, *t] for t in dist)
            print(tag, score[0])
    write(private, "heading-audit", "panel pin source pair shared freq target passage", audit)
    for n, cols, vals in [
        ("omitted", "pin family language pair length cause", excluded),
        ("inventory", "pair n_target n_Q n_BB", base),
        (
            "targets",
            "panel pin family language length pair source_units candidates same different",
            choice,
        ),
        ("sources", "panel source pair length n_target n_groups", sources),
        ("evidence", "panel pin source ending phrase prevalence same", links),
        (
            "scores",
            "panel hold_first outcome targets blocks fixed_blocks movable_targets movable_hits movable_endings observed exact_mean simulated_mean low high tail draws p",
            summary,
        ),
        (
            "blocks",
            "panel hold_first block language bin first_hash size pairs variable always",
            strata,
        ),
        ("chances", "panel hold_first pin block size pairs favorable variable hit", details),
        ("dist", "panel hold_first count endings frequency", hist),
    ]:
        write(out, "transfer-" + n, cols, vals)


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:]))
