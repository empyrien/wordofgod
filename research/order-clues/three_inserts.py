"""Score the actual Arabic verbs, and check for a conventional verbal precedent."""

import sys
from collections import Counter, defaultdict
from itertools import permutations
from math import factorial
from hashlib import sha256
from pathlib import Path
from number_lookup import write
from positions import val
from nine_frame import books, ADDRESSES, ORDER, form, paired
from verify_100 import ACTIONS

OMIT = {"BB00299", "BB00413", "BB00130"}
WORSHIP = ("نعبد", "نسجد", "نرجو")
LOOK = ("نقنت", "نخشع", "نخضع", "نرجو", "نسبح", "نقدس", "نوحد", "نكبر")
FORMS = {
    "تسجد": "نسجد",
    "نسجدوا": "نسجد",
    "نرجوا": "نرجو",
    "نعبده": "نعبد",
    "نسجده": "نسجد",
    "نرجوه": "نرجو",
    "نسجدلك": "نسجد",
    "نعبدك": "نعبد",
    "نرجوك": "نرجو",
}


def score(actual, forecast):
    return dict(
        words=forecast,
        n=len(forecast),
        hits=sum(a == b for a, b in zip(actual, forecast)),
        overlap=sum((Counter(actual) & Counter(forecast)).values()),
    )


def occurrences(k, w, at):
    for i, t in enumerate(w):
        if t not in ADDRESSES:
            continue
        n = paired(w, i)
        if n < 3 or i >= 2 and w[i - 2] in ADDRESSES and t == "واياك":
            continue
        actions = w[i + 1 : i + 2 * n : 2]
        start = [k, *at(i)]
        s = "".join(w[i : i + 2 * n])
        x = len(s) // 2
        a = actions[1:-1]
        mid = actions[n // 2]
        v = val(mid[-3:])
        total = sum(val(b[-3:]) for b in a)
        yield dict(
            loc=start,
            actions=actions,
            letters=len(s),
            middle=mid,
            mid_val=v,
            midpoint3=s[x : x + 3],
            midpoint3_value=val(s[x : x + 3]),
            sum_variable=total,
            n_times_nineteen=v == 19 * n,
            divisible=total % 187 == 0,
            begins=actions[0] == "نعبد",
            ends=actions[-1] == "نستعين",
            linked=actions[1] == "نسجد" and mid == "نرجو",
            four_anywhere=any(tuple(actions[j : j + 4]) == ACTIONS[-4:] for j in range(n - 3)),
            first9=[len(w[i + 2 * j]) + len(b) for j, b in enumerate(actions)],
        )


def label(t, kind):
    if t in WORSHIP:
        return t
    if kind == "literal":
        return None
    if t[0] == "و":
        t = t[1:]
    return FORMS.get(t, t) if kind == "relaxed" else t


def triples(w, at, k, mode, out):
    hits = []
    for j, t in enumerate(w):
        if t[0] not in "وتن":
            continue
        token = label(t, mode)
        if token in WORSHIP:
            hits.append((j, token))
    for h, (i, v) in enumerate(hits):
        for g in range(h + 1, len(hits)):
            j, y = hits[g]
            if j - i > 20:
                break
            if v == y:
                continue
            for r, z in hits[g + 1 :]:
                if r - j > 20:
                    break
                if z in (v, y):
                    continue
                key = " ".join((v, y, z))
                tag = out[key]
                tag["all"] += 1
                tag["works"].add(k)
                if at(i)[0] == at(r)[0]:
                    tag["same_para"] += 1
                if len(tag["samples"]) < 8:
                    tag["samples"].append([k, *at(i), j - i, r - j, [w[i], w[j], w[r]]])


def blank():
    return {
        kind: {
            " ".join(p): dict(all=0, works=set(), same_para=0, samples=[])
            for p in permutations(WORSHIP)
        }
        for kind in ["literal", "and", "relaxed"]
    }


def report(paths):
    evidence = []
    after = Counter()
    after_verb = defaultdict(Counter)
    verse = defaultdict(Counter)
    indirect = defaultdict(Counter)
    triples_out = {c: blank() for c in [*ORDER, "studied"]}
    others = []
    for k, w, at in books(paths):
        c = k[:2]
        evidence.extend(occurrences(k, w, at))
        for j, t in enumerate(w[:-1]):
            if t == "نعبد":
                if w[j + 1] == "واياك" and j > 0 and j + 2 < len(w) and w[j - 1] in ADDRESSES:
                    a = paired(w, j - 1)
                    x = w[j + 2]
                    last = w[j + 2 * a - 2]
                    verse[c][x] += 1
                    if x != "نستعين":
                        others.append([k, *at(j - 1), x, last])
                elif k not in OMIT:
                    b = w[j + 1]
                    after_verb[c][b] += 1
                    if b in ("نسجد", "ونسجد"):
                        indirect[c][b] += 1
                    for u in w[j + 1 : j + 21]:
                        if u.startswith("واياك"):
                            break
                        if u in ("نسجد", "ونسجد"):
                            indirect[c]["within20"] += 1
                            break
            if k not in OMIT and c == "BB" and t in ADDRESSES and form(w[j + 1]):
                after[w[j + 1]] += 1
        record = triples_out["studied" if k in OMIT else c]
        for kind, d in record.items():
            triples(w, at, k, kind, d)
    for data in triples_out.values():
        for kind, d in data.items():
            for item in d.values():
                item["works"] = len(item["works"])
    d = {r["loc"][0]: r for r in evidence}
    assert len(evidence) == len(d) == 3
    a = d["BB00413"]["actions"][1:-1]
    b = d["BB00130"]["actions"][1:]
    top = sorted(after, key=lambda t: (-after[t], t))
    pred = {
        "first": ACTIONS[:3],
        "first_swapped": ACTIONS[:2] + (ACTIONS[3],),
        "last": ACTIONS[-3:],
        "middle_thirds": ACTIONS[1::3],
        "thirds": ACTIONS[2::3],
        "common": top[:3],
    }
    forecasts = {name: score(a, words) for name, words in pred.items()}
    freq = {
        c: dict(n=sum(v.values()), usual=v.most_common(5), next=indirect[c])
        for c, v in sorted(after_verb.items())
    }
    return dict(
        lists=evidence,
        forecast_three=forecasts,
        forecast_eight=score(b, LOOK),
        candidates=after,
        openings=verse,
        longer=others,
        after_verb=freq,
        three_words=triples_out,
        one_in_9_conditioning_on_words=factorial(8) / factorial(9),
    )


if __name__ == "__main__":
    assert (
        sha256(Path("nine-frame.json").read_bytes()).hexdigest()
        == "83a296fd140fb78cbd6af7a35e13f89931b30b22fd9a89302d873fb3c6274a25"
    )
    z = report(sys.argv[1:4])
    print(z["forecast_three"], z["forecast_eight"])
    print(z["openings"], z["longer"])
    write(z, sys.argv[4])
