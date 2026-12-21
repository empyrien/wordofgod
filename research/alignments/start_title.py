"""Test the direction from the last mapped title preceding a list."""

from collections import Counter, defaultdict
from pathlib import Path
import json
import sys
from gate_month import EXCLUDE, collect, SEVEN
from chart import NBR, components, TARGET, FIRST, BY_WORD
from materials import cache, family, save, load
from cycle_four import parse

OUT = Path(__file__).parent / "results/start-title.json.gz"


def endpoints(s):
    return {x for x in s if len(NBR[x].intersection(s)) == 1}


def lead(w, i, loose):
    for j in range(i - 1, max(-1, i - 20), -1):
        t = w[j].removeprefix("و") if loose else w[j]
        if t in BY_WORD:
            return (BY_WORD[t], j + 1)
    return None, None


def test(pool, data, loose):
    result = []
    for s, sites in sorted(pool.items()):
        tips = endpoints(s)
        path = (
            len(tips) == 2
            and len(components(s)) == 1
            and max(len(NBR[i].intersection(s)) for i in s) == 2
        )
        for k, n, idx in sites:
            w = data[k, n]
            i = idx[0] - 1
            a, p = lead(w, i, loose)
            near = NBR.get(a, set())
            result.append(
                dict(
                    seq=s,
                    source=[k, n, idx],
                    lead=a,
                    place=p,
                    name=i > 0 and w[i - 1].removeprefix("و") == "اسمك",
                    tips=sorted(tips),
                    path=path,
                    contact=sorted(near.intersection(s)),
                )
            )
    counts = {}
    for clean in (0, 1):
        for level in ("path", "tips", "single"):
            for filt in ("any", "member", "name"):
                pairs = {}
                for r in result:
                    s = r["seq"]
                    if clean and SEVEN.intersection(s):
                        continue
                    if level == "path" and not r["path"]:
                        continue
                    if level == "tips" and len(r["tips"]) != 2:
                        continue
                    if filt == "member" and r["lead"] not in s:
                        continue
                    if filt == "name" and not r["name"]:
                        continue
                    touch = set(r["contact"])
                    if level != "single":
                        touch.intersection_update(r["tips"])
                    what = (
                        "none"
                        if not touch
                        else "many"
                        if len(touch) > 1
                        else "first"
                        if s[0] in touch
                        else "last"
                        if s[-1] in touch
                        else "interior"
                    )
                    pairs[r["lead"], s] = what if r["lead"] else "no_lead"
                counts[f"{clean}_{level}_{filt}"] = Counter(pairs.values())
    return dict(counts=counts, examples=result)


def run(path):
    _, pools = collect(path)
    keys = {(k, n) for pool in pools for ls in pool.values() for k, n, _ in ls}
    refs = {("BB00171", 12): FIRST, ("BH00033", 79): TARGET}
    data = {}
    known = []
    phrases = defaultdict(list)
    for k, n, t in cache(path):
        if (k, n) in keys:
            data[k, n] = t.split()
        if (k, n) in refs:
            s = refs[k, n]
            w = t.split()
            i = next(
                i
                for i in range(len(w))
                if tuple(BY_WORD.get(v) for v in w[i : i + len(s)]) == s
            )
            group = max(components(s), key=len)
            a, p = lead(w, i, False)
            assert a == 28 and endpoints(group) & NBR[a] == {29}
            known.append([k, n, i + 1, p, a, group, sorted(endpoints(group))])
        if "اسمك" not in t:
            continue
        w = [(a, j) for a, _, j in parse(n, t) if a]
        for i, (word, j) in enumerate(w[:-1]):
            if word != "اسمك":
                continue
            title, pos = w[i + 1]
            before = [v for v, _ in w[max(0, i - 4) : i]]
            depth = (
                2
                if before == ["الي", "ان", "ينتهي", "الي"]
                else 1
                if before[-2:] == ["ينتهي", "الي"]
                else 0
            )
            if title in BY_WORD or depth:
                name = (
                    "known"
                    if (k, n) in refs
                    else "outside"
                    if family(k) not in EXCLUDE
                    else "excluded"
                )
                phrases[name].append([k, n, j, pos, title, depth])
    assert len(known) == 2
    other = load(OUT.with_name("adjacent-turn.json.gz"))
    nxt = other["next_cases"]
    alternatives = []
    for k, n, s, _ in nxt:
        ends = endpoints(s)
        assert ends == {6, 30}
        z = next(r for r in other["sets"] if r["group"] == sorted(s))
        (mean,) = z["avg"]
        seq = next(
            [v for _, v in ls]
            for work, par, _, ls in z["sites"]
            if (work, par) == (k, n)
        )
        alternatives.append(
            [k, n, seq, mean, sorted(ends - {mean}), sorted(ends & NBR[mean])]
        )
    return dict(
        known=known,
        phrases=phrases,
        extra=alternatives,
        strict=test(pools[0], data, False),
        wide=test(pools[1], data, True),
    )


if __name__ == "__main__":
    x = run(sys.argv[1])
    if "--save" in sys.argv:
        save(OUT, x)
    assert json.loads(json.dumps(x)) == load(OUT)
    print("Confirmed", OUT.name)
