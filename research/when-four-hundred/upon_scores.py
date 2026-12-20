"""The ambiguous name is a surface criterion. The retained spelling ى needs a separate reading."""

from collections import Counter, defaultdict
from dots import first
from score import sign_tail
from measure import total, signature
from upon import FIX, LONG


def common(a, b, detach=False):
    (u, i), (v, j) = a, b

    def fold(x):
        return "علي" if detach and x == "عليك" else x

    assert u[i] == v[j] == LONG
    left = 0
    while left < min(i, j) and fold(u[i - left - 1]) == fold(v[j - left - 1]):
        left += 1
    right = 0
    while right + 1 < min(len(u) - i, len(v) - j) and fold(u[i + right + 1]) == fold(
        v[j + right + 1]
    ):
        right += 1
    return " ".join(map(fold, u[i - left : i + right + 1]))


def metric(cases):
    out = dict(n=len(cases), right=sum(r["hit"] for r in cases))
    if not cases:
        return out
    out["forms"] = dict(Counter(r["actual"] for r in cases).most_common(8))
    out["numeric"] = Counter(
        i for r in cases for i in ("four", "one", "without", "verb", "partial") if r[i]
    )
    comparisons = ["short", "baseline"]
    if cases[0]["test"] in ("muhammad", "other"):
        comparisons += "انزل نزل صلي الله و".split()
    out["comparisons"] = {}
    for c in comparisons:
        pairs = Counter((r["hit"], int(r["actual"] == r.get(c, c))) for r in cases)
        a, b = pairs[1, 0], pairs[0, 1]
        out["comparisons"][c] = dict(
            right=b + pairs[1, 1], wins=a, losses=b, p=sign_tail(a, b)
        )
    return out


def score(tab, out, sites, contexts):
    data = []
    buckets = defaultdict(list)
    examples = {}
    for a, (w, idx) in zip(sites, contexts, strict=True):
        if a["id"] in FIX and a["form"] == "linked":
            examples[a["id"]] = w, idx
    assert set(examples) == set(FIX)
    pair = [examples[k] for k in FIX]
    for site, ctx in zip(sites, contexts, strict=True):
        for k, ex in examples.items():
            site[k] = len(common(ctx, ex).split()) if site["form"] != "dome" else 0
    for r, actual in zip(tab, out, strict=True):
        x = actual.split()[0]
        price = total(x)
        info = {k: r[k] for k in ("panel", "id", "test", "source", "at")} | dict(
            actual=actual,
            hit=int(r["guess"] == actual),
            verb=int(x == LONG),
            partial=int(
                actual.split()[1:] == r["guess"].split()[1:] and len(actual.split()) > 1
            ),
            price=price or "",
            one=int(price == 1001),
            without=int(price == 601),
            four=int(x.startswith("ا") and sorted(x[1:]) == sorted("شرقت")),
            result=signature(actual),
        )
        data.append(info)
        labels = [r["panel"] + (".early" if r["early"] else "")]
        if r["panel"] == "BH" and not r["early"]:
            labels.append(r["group"] if r["group"] in ("exposed", "added") else "base")
            if not r["prior"] and r["group"] == "unlisted":
                labels.append("unmarked")
        for p in labels:
            key = p + "." + r["test"]
            both = r | info
            buckets[key].append(both)
            for check in ("near", "exact", "numbers", "alif"):
                if r[check]:
                    buckets[key + "." + check].append(both)
            if r["rel"]:
                buckets[key + "." + ("qad" if "قد" in r["rel"] else "relative")].append(
                    both
                )
    tests = {
        k: dict(first=metric(list(first(rows))), all=metric(rows))
        for k, rows in buckets.items()
    }
    return data, dict(
        literal=common(*pair),
        detached=common(*pair, True),
        tests=tests,
        counts=Counter(r["panel"] + "." + r["form"] for r in sites),
    )
