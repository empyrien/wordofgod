"""Forecast from independent participle series. No reading of BB00004 from paragraph 408 onwards."""

import sys
from collections import Counter, defaultdict
from stage import read
from circle_text import conjunctions
from number_lookup import write

START = "سبحانك اللهم فاشهد علي فانني انا اول".split()
FIRST = "العابدين"


def candidate(x):
    u = x[1:] if x.startswith("و") else x
    u = u[2:] if u.startswith("ال") else u
    if 5 <= len(u) <= 12 and u[-2:] in ("ين", "ون"):
        return "ال" + u[:-2] + "ين"


def lists(w, specific):
    z = []
    for j, x in enumerate(w):
        if specific and (j == 0 or w[j - 1] != "اول"):
            continue
        y = candidate(x)
        if not y:
            continue
        if z and (j - z[-1][0] > (20 if specific else 12) or y == FIRST):
            if len(z) > 1:
                yield z[0][0] + 1, tuple(o for _, o in z)
            z = []
        if z or y == FIRST:
            z.append((j, y))
    if len(z) > 1:
        yield z[0][0] + 1, tuple(o for _, o in z)


def best(votes):
    group = Counter(votes).most_common()
    if not group:
        return [None, 0, 0, 0]
    word, n = group[0]
    tied = sum(m == n for w, m in group)
    return [word if tied == 1 else None, n, len(votes), tied]


def cast(d):
    keys = sorted(d, key=lambda t: (-len(t), min(d[t])))
    top = list(keys[0][1:11]) if keys else []
    longest = [top + [None] * (10 - len(top)), min(d[keys[0]]) if keys else None]
    seq = {}
    for label, control in [("free", False), ("eight", True)]:
        votes = [
            [t[i] for t in keys if len(t) > i and (not control or len(t[i]) == 8)]
            for i in range(1, 11)
        ]
        seq[label] = dict(
            by_position=[best(v) for v in votes],
            pooled=best([a for v in votes for a in v]),
            n=sum(map(len, votes)),
            different=len({a for v in votes for a in v}),
        )
    return dict(
        unique=len(d),
        occurrences=sum(map(len, d.values())),
        longest=longest,
        max_length=max(map(len, d), default=0),
        votes=seq,
    )


def gather(cache):
    pools = {
        a: defaultdict(list) for a in ("other_first", "other_any", "earlier_first", "earlier_any")
    }
    for k, i, t in read(cache):
        if not k.startswith("BB") or (k == "BB00004" and i >= 408):
            continue
        if "عابد" not in t:
            continue
        w = conjunctions(t).split()
        source = "earlier" if k == "BB00004" else "other"
        for tag, flag in [("first", True), ("any", False)]:
            for j, key in lists(w, flag):
                pools[source + "_" + tag][key].append([k, i, j])
    return pools


def run(cache):
    d = gather(cache)
    return dict(
        template=START,
        first=FIRST,
        manual="الساجدين",
        primary="other_first" if d["other_first"] else "other_any",
        pools={k: cast(v) for k, v in d.items()},
    )


if __name__ == "__main__":
    write(run(sys.argv[1]), sys.argv[2])
