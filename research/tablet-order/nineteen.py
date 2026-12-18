"""Compare the post hoc 458 observation with all one-slot differences and fresh panels."""

from collections import defaultdict, Counter
from itertools import combinations, permutations, groupby
import sys
import numpy as np
from materials import cache, tokens, documents, family, load, save, val, holm
from persian_frame import Q, F, heading, form
from refrain_factor import keys
from refrain_exact import vector
from read_streams import lang
from volume_test import metric
from language import nearby, packet
from interior import scramble


def arabic(p, w):
    return (
        p <= 4
        and 2 <= len(w) <= 7
        and w[0] in {"هو", "بسم", "بسمه"}
        and any(t.startswith("ال") for t in w)
    )


def panels(src, ab, D):
    groups = {t: {} for t in ("BH.fa", "BH.ar", "BB.fa", "BB.ar", "AB.fa", "AB.ar")}
    for f, flag in [(src, False), (ab, True)]:
        for k, g in groupby(cache(f, flag), key=lambda z: z[0]):
            if k != family(k) or (k.startswith("BH") and k not in D):
                continue
            first = {}
            for _, p, s in g:
                if p > 4:
                    break
                w = tokens(s)
                for code, criterion in [("fa", heading), ("ar", arabic)]:
                    if criterion(p, w):
                        first.setdefault(code, (k, p, w))
            if k.startswith("BH") and "fa" in first:
                first.pop("ar", None)
            for code, item in first.items():
                groups[k[:2] + "." + code][k] = item
    assert len(groups["BH.fa"]) == 1081
    return groups


def varieties(books):
    g = defaultdict(list)
    for k, p, z in books.values():
        g[z].append([k, p])
    frames = defaultdict(set)
    for formula in sorted(g):
        for i, w in enumerate(formula):
            frames[formula[:i] + ("…",) + formula[i + 1 :]].add(w)
    bypair = defaultdict(list)
    blocked = set()
    identical = 0
    for fr, members in frames.items():
        for a, b in combinations(sorted(members), 2):
            if any(val(k) <= 0 for k in (*fr, a, b) if k != "…"):
                blocked.add((fr, a, b))
                continue
            sub = Counter(a) & Counter(b)
            ca = "".join((Counter(a) - sub).elements())
            cb = "".join((Counter(b) - sub).elements())
            if not ca or not cb:
                identical += 1
                continue
            bypair[a, b, ca, cb].append(fr)
    return (
        dict(
            records=len(books),
            formulas=len(g),
            slots=sum(len(u) > 1 for u in frames.values()),
            comparisons=sum(map(len, bypair.values())),
            types=len(bypair),
            unread=len(blocked),
            zero_changes=identical,
        ),
        g,
        bypair,
    )


def score(P, keys):
    raw = np.zeros((5, len(keys)), dtype=np.int32)
    examples = []
    vocabulary = sorted(set(w for t, frames in P.items() for w in t[:2]))
    if not vocabulary:
        return raw, examples
    # Precompute values for the two open-slot words only. Inspect a frame
    # only for permutations where its variable terms already agree.
    pos = {w: i for i, w in enumerate(vocabulary)}
    weights = (
        keys @ np.array([vector(w) for w in vocabulary], dtype=np.int32).T
    ).T.copy()
    for (a, b, ca, cb), frames in P.items():
        ids = np.flatnonzero(weights[pos[a]] == weights[pos[b]])
        if not len(ids):
            continue
        v = keys[ids]
        r = v @ vector(ca)
        assert np.all(r == v @ vector(cb))
        raw[0, ids] += 1
        raw[1, ids] += r % 19 == 0
        union = np.zeros((3, len(ids)), dtype=bool)
        for f in frames:
            w = [t for t in f if t != "…"]
            units = v @ np.array([vector(t) for t in w]).T
            total = units.sum(axis=1) + weights[pos[a], ids]
            same19 = (total % 19 == 0) & (r % 19 == 0)
            middle = (units % 19 == 0).any(axis=1)
            union[0] |= same19
            union[1] |= same19 & middle
            common = np.gcd(total, r)
            union[2] |= common >= 19
            if ids[0] == 0:
                examples.append(
                    dict(
                        pair=[a, b],
                        word=val(a),
                        residue=[ca, cb],
                        remainder=int(r[0]),
                        heading=" ".join(f),
                        whole=int(total[0]),
                        gcd=int(common[0]),
                        divisible=bool(same19[0]),
                        fixed=bool(middle[0]),
                    )
                )
        raw[2:, ids] += union
    return raw, examples


def exact(free):
    # Only these four (or five) unit weights, three tens and two hundreds
    # affect the observed pair. The other weights supply equal multiplicity.
    unit = list(range(1, 10))
    if free:
        small = np.array(list(permutations(unit, 5)))
    else:
        small = np.array([(1, *q) for q in permutations(range(2, 10), 4)])
    tens = np.array(list(permutations([i * 10 for i in unit if free or i != 3], 3)))
    hundreds = np.array(list(permutations([i * 100 for i in unit], 2)))
    a, b, h, w, d = small.T
    y, m, n = tens.T
    x, t = hundreds.T
    overlap = (a + w - b - h)[:, None] == (y + m - n)[None, :]
    i, j = np.where(overlap)
    R = a[i] + w[i] + n[j]
    match = (R % 19) == 0
    start = b[i] + n[j] + a[i] + m[j]
    rn = 2 * d[i] + a[i] + w[i] + n[j]
    ra = 2 * a[i] + w[i] + n[j]
    step = start + rn + ra
    big = len(small) * len(tens) * len(hundreds)
    equal = len(i) * len(hundreds)
    whole = 0
    joint = 0
    strict = 0
    for u, v in zip(x, t):
        ok = (step + u + v) % 19 == 0
        whole += int(ok.sum())
        joint += int((ok & match).sum())
        strict += int((ok & match & ((rn + u) % 19 == 0)).sum())
    return dict(
        assignments=big,
        equal=equal,
        whole_and_equal=whole,
        remainder_and_equal=int(match.sum()) * len(hundreds),
        joint=joint,
        also_middle=strict,
        conditional=joint / equal,
        conditional_strict=strict / equal,
    )


def keys2(n):
    a = keys(0, 4581216, True)[0]
    rng = np.random.default_rng(4581216)
    out = np.tile(a, (n + 1, 1))
    for i in [0, 9, 18]:
        out[1:, i : i + 9] = rng.permuted(out[1:, i : i + 9], axis=1)
    return out


def address(D, work):
    table = load("frames-records.json.gz")["original"]["heading"]["بنام خداوند …"]
    out = {}
    for name in Q:
        for k, p, index in table[name]:
            first = None
            for para, row in D[k].paragraphs.items():
                if para <= p or len(row) < 12 or lang([w for w, _, _ in row]) != "fa":
                    continue
                for pos, (w, _, _) in enumerate(row):
                    f = form(w, F)
                    if f:
                        first = dict(
                            paragraph=para,
                            position=pos + 1,
                            word=f,
                            n=val(f),
                            next=D[k].word(para, pos + 1),
                            neighbor=D[k].word(para, pos + 2),
                        )
                        break
                out[k] = dict(
                    opening=name,
                    paragraph=para,
                    hit=first,
                    again=[
                        (j + 1, w) for j, (w, *_) in enumerate(row) if form(w, F) in Q
                    ],
                )
                break
            if k not in out:
                out[k] = dict(opening=name, paragraph=None, hit=None)
    assert len(out) == 15
    counts = Counter(r["hit"]["n"] for r in out.values() if r["hit"])
    ids = sorted(
        [k for k, r in out.items() if r["hit"] and counts[r["hit"]["n"]] == 1],
        key=lambda k: out[k]["hit"]["n"],
    )
    sheets = []
    if len(ids) >= 6:
        v = [out[k]["hit"]["next"] for k in ids]
        alt = [out[k]["hit"]["neighbor"] for k in ids]
        if all(v):
            for role, seq in [
                ("ordered", v),
                ("shuffled", scramble(v)),
                ("neighbor" if all(alt) else "reversed", alt if all(alt) else v[::-1]),
                ("prose", nearby(D, v, len(v))),
            ]:
                sheets.append(("fifteen", role, seq))
    return dict(
        works=out,
        present=sum(counts.values()),
        counts=counts,
        singletons=ids,
        blind=packet(work, "next19", sheets, 458143),
    )


def main(src, folder, ab, work):
    D = documents(src, folder, {"explore", "reserve", "train"})
    headsets = panels(src, ab, D)
    result = dict(
        exact={name: exact(free) for free, name in enumerate(("restricted", "band"))},
        continuation=address(D, work),
    )
    print(result["exact"], result["continuation"]["singletons"], flush=True)
    data = {}
    trials = {}
    p = {}
    standard = keys(99999, 4581216, True)
    labels = ["equal", "remainder19", "both19", "also_fixed", "any_large_divisor"]
    for code, rows in headsets.items():
        info, g, pool = varieties(rows)
        data[code] = {" ".join(w): v for w, v in g.items()}
        result[code] = dict(info=info)
        print(code, info, flush=True)
        for kind in ["all", "roster", "band"] if code == "BH.fa" else ["all"]:
            search = {
                key: frames
                for key, frames in pool.items()
                if kind != "roster" or all(form(t, F) for t in key[:2])
            }
            scores, examples = score(
                search, keys2(99999) if kind == "band" else standard
            )
            tests = {label: metric(t) for label, t in zip(labels, scores)}
            result[code][kind] = dict(tests=tests, cases=examples)
            if kind == "all" and code != "BH.fa":
                p[code] = tests["both19"]["p"]
            trials[code + "/" + kind] = scores.tolist()
            print(
                kind,
                [(t["observed"], round(t["null"], 4), t["p"]) for t in tests.values()],
                flush=True,
            )
    result["holm_transfer"] = holm(p)
    save("nineteen.json", result)
    save("nineteen-frames.json.gz", data)
    save("nineteen-trials.json.gz", trials)


if __name__ == "__main__":
    main(*sys.argv[1:])
