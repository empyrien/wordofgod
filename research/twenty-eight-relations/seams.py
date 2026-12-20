"""Assess only the changed word joins using the actual surrounding text."""

from collections import Counter, defaultdict
from pathlib import Path
from itertools import groupby
from math import log
import sys
from names import write, dump
from sources import commentary, works
from seen import ROLES, SIGNALS
from stable import FR, RF, take, stripped, PAT


def train(path):
    uni, bi, ctx = Counter(), Counter(), Counter()
    for _, _, s in commentary.make(path):
        w = s.split()
        uni.update(w)
        ctx.update(w[:-1])
        bi.update(zip(w, w[1:]))
    den = sum(uni.values()) + len(uni) + 1

    def lp(a, b):
        return log((bi[a, b] + 20 * (uni[b] + 1) / den) / (ctx[a] + 20))

    def score(w):
        return log((uni[w[0]] + 1) / den) + sum(lp(a, b) for a, b in zip(w, w[1:]))

    return bi, score


def same_shape(s):
    if len(s) < 14:
        return
    # first-occurrence coordinates, including unequal words
    for i in range(len(s) - 13):
        if s[i] != s[i + 6] or s[i] != s[i + 10] or s[i + 1] != s[i + 5]:
            continue
        u = s[i : i + 14]
        if tuple(u.index(t) for t in u) == PAT:
            yield i


def big(t):
    return Counter(zip(t, t[1:]))


def process(p, key, n, w, dic, mode, bi, score, out):
    prev = None
    for i, z in enumerate(w):
        if z not in dic:
            continue
        h = prev
        prev = i
        if h is None or dic[z] == dic[w[h]] or i - h > 40 or i + 14 >= len(w):
            continue
        tight = int(i - h == 1 and z.startswith("و") or i - h == 2 and w[h + 1] == "و")
        direction = dic[w[h]] + dic[z]
        correct, wrong = (FR, RF) if direction == "FR" else (RF, FR)
        a, b = w[max(0, i - 6) : i + 1], w[i + 15 : i + 22]
        line = w[i + 1 : i + 15]

        def surround(x):
            return tuple(a) + tuple(x) + tuple(b)

        new = take(line, correct)
        other = take(line, wrong)
        old = surround(line)
        raw = score(old)
        call = score(surround(new))
        opp = score(surround(other))
        edits = big(surround(new)) - big(old)
        e = list(edits.elements())
        never = sum(bi[pair] == 0 for pair in e)
        plant = take(line, [correct.index(j) for j in range(14)])
        assert take(plant, correct) == tuple(line)
        foil = score(surround(take(plant, wrong)))
        out.append(
            (
                p,
                key,
                n,
                i + 2,
                mode,
                direction,
                h + 1,
                i + 1,
                w[h],
                w[i],
                tight,
                len(b),
                round(call - raw, 8),
                round(call - opp, 8),
                round(raw - foil, 8),
                len(e),
                never,
                " ".join(a),
                " ".join(line),
                " ".join(new),
                " ".join(b),
                " ".join(f"{x}~{y}={bi[x, y]}" for x, y in e),
            )
        )


def summary(cases):
    return dict(
        n=len(cases),
        distinct=len({r[1] for r in cases}),
        gain=sum(r[12] > 0 for r in cases),
        preferred=sum(r[13] > 0 for r in cases),
        planted=sum(r[14] > 0 for r in cases),
        tied=sum(r[14] == 0 for r in cases),
        seven=sum(r[11] == 7 for r in cases),
        gain7=sum(r[11] == 7 and r[12] > 0 for r in cases),
        eligible=sum(r[15] > 0 and r[12] > 0 and r[13] > 0 and r[16] == 0 for r in cases),
    )


def run(path):
    bi, score = train(path)
    out, pat = [], []
    for x in works(path):
        p = x.key[:2]
        for n, positions in groupby(range(len(x.w)), key=lambda i: x.at[i][0]):
            w = [x.w[i] for i in positions]
            if len(w) < 14:
                continue
            for label, lex in (("main", ROLES), ("also_shuhud", SIGNALS)):
                process(p, x.key, n, w, lex, label, bi, score, out)
            src = [(j + 1, stripped(t)) for j, t in enumerate(w) if t != "و"]
            plain = [u for i, u in src]
            for i in same_shape(plain):
                pat.append(
                    (
                        p,
                        x.key,
                        n,
                        src[i][0],
                        " ".join(str(t) for t, v in src[i : i + 14]),
                        " ".join(plain[i : i + 14]),
                    )
                )
    out.sort(key=lambda r: (r[1], r[2], r[3], r[4]))
    groups = defaultdict(list)
    chosen = []
    taken = set()
    for t in out:
        for kind in ("any", "tight"):
            if kind == "tight" and not t[10]:
                continue
            k = t[1], t[4], t[5], kind
            if k in taken:
                continue
            taken.add(k)
            group = "_".join((t[0], t[4], kind))
            groups[group].append(t)
            groups[group + "_" + t[5]].append(t)
            if t[15] and t[12] > 0 and t[13] > 0 and t[16] == 0:
                chosen.append((kind, *t))
    fields = "panel id para first mode direction start end a b tight following gain over_other planted edits unsupported before original moved after changed"
    write("seams.csv.gz", fields, out)
    write("seams-supported.csv", "selection " + fields, chosen)
    write("seams-exact.csv", "panel id para first positions tokens", pat)
    dump("seams.json", {k: summary(v) for k, v in groups.items()})


if __name__ == "__main__":
    run(Path(sys.argv[1]))
