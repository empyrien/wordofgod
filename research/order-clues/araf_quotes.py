"""Locate the five titles as a quotation or an approximate passage.
Token Levenshtein search uses free source start/end and no free target deletions.
"""

from collections import defaultdict, Counter
from itertools import chain, groupby
from pathlib import Path
from functools import lru_cache
from xml.etree import ElementTree as ET
from hashlib import sha256
import random, sys
from stage import read
from balance_score import openiti
from official_openings import joined, DIGEST
from circle_text import conjunctions
from read_streams import family
from three_ends import positions
from araf_clauses import NOUN, edit
from number_lookup import write
from intact_spans import save

MOTIVES = {"BH00033", "BH00094"}
FAMILIES = {family(p) for p in MOTIVES}
Q = "ثم اعلم ان في ذلك اليوم لم يكن معروفا غير الله ولا معبودا الا اياه ولا موصوفا سواه ولا محبوبا دونه ولا مقصودا غيره".split()
assert len(Q) == 24
ALIASES = {w + "ا": w for w in NOUN.values()}


def spans(path):
    p = {
        (k, n): conjunctions(t).split()
        for k, n, t in read(path)
        if k in MOTIVES and n in (48, 49, 24)
    }
    assert p["BH00033", 49][63:87] == p["BH00094", 24][154:178] == Q
    return {
        "quote": Q,
        "prior_94": p["BH00094", 24][66:148],
        "prior_33": p["BH00033", 48][58:78],
        "ring": p["BH00033", 48][80:94],
    }


def official(path):
    data = Path(path).read_bytes()
    assert sha256(data).hexdigest() == DIGEST
    out = []
    for p in ET.fromstring(data).iter():
        if not p.tag.endswith("}p"):
            continue
        v = [z.get("id") for z in p.iter() if z.get("class") == "sf"]
        w = list(joined("".join(p.itertext())))
        if "موصوفا" not in w:
            continue
        for i, t in enumerate(w):
            if t == "ثم" and w[i : i + len(Q)] == Q:
                out.append(
                    dict(
                        ids=v,
                        at=i + 1,
                        ring=[j + 1 for j, x in enumerate(w) if x == "خاتم"],
                        paragraph_size=len(w),
                    )
                )
    assert out and out[0]["ids"] == ["882465284"]
    return out


@lru_cache(maxsize=200000)
def segment(token):
    # Deliberately mechanical. Sever a single initial waw even on lexical waws.
    base = token[1:] if len(token) > 1 and token[0] == "و" else token
    y = ALIASES.get(base, base)
    return ("و", y) if base != token else (y,)


def wider(w):
    return list(chain.from_iterable(segment(t) for t in w))


def texts(paths):
    for k, group in groupby(
        chain(read(paths[0]), read(paths[1]), openiti(paths[2])), key=lambda p: p[0]
    ):
        ns = []
        strict = []
        broad = []
        a = [0]
        b = [0]
        for _, n, t in group:
            ns.append(n)
            w = conjunctions(t).split()
            strict += w
            broad += wider(w)
            a.append(len(strict))
            b.append(len(broad))
        yield k, ns, ((strict, a), (broad, b))


def masks(query):
    index = Counter()
    for i, t in enumerate(query):
        index[t] |= 1 << i
    return dict(index)


def distances(index, m, text):
    # Myers bit vectors, with a zero entering the first column on every step.
    pv = ~0
    mv = 0
    score = m
    high = 1 << (m - 1)
    for t in text:
        eq = index.get(t, 0)
        xv = eq | mv
        xh = (((eq & pv) + pv) ^ pv) | eq
        ph = mv | ~(xh | pv)
        mh = pv & xh
        score += int(bool(ph & high)) - int(bool(mh & high))
        ph <<= 1
        mh <<= 1
        pv = mh | ~(xv | ph)
        mv = ph & xv
        yield score


def semi(query, words):
    z = list(range(len(query) + 1))
    for t in words:
        a = [0]
        for k, s in enumerate(query, 1):
            a.append(min(a[-1] + 1, z[k] + 1, z[k - 1] + int(s != t)))
        yield a[-1]
        z = a


def starts(q, x, j, d):
    # All best starts for a given endpoint. Local DP traverses backwards.
    y = list(range(len(q) + 1))
    for n, t in enumerate(reversed(x[max(0, j - len(q) - d) : j]), 1):
        v = [n]
        for k, s in enumerate(reversed(q), 1):
            v.append(min(v[-1] + 1, y[k] + 1, y[k - 1] + int(s != t)))
        if v[-1] == d:
            yield j - n
        y = v


def trials():
    rng = random.Random(27773)
    for _ in range(38):
        q = rng.choices("abcd", k=rng.randint(2, 12))
        x = rng.choices("abdec", k=rng.randint(8, 29))
        scores = list(distances(masks(q), len(q), x))
        assert scores == list(semi(q, x))
        for j, score in enumerate(scores, 1):
            if score < len(q):
                assert list(starts(q, x, j, score)) == [
                    i for i in range(j - 1, -1, -1) if edit(q, x[i:j]) == score
                ]
    assert min(distances(masks(Q), len(Q), ["a"] + Q + ["b"])) == 0


def exactindex(sections):
    a = defaultdict(list)
    for k, q in sections.items():
        for i in range(len(q) - 5):
            a[tuple(q[i : i + 6])].append((k, i))
    return a, {t[0] for t in a}


def exact(sections, idx, pin, ns, x, ps):
    keys, first = idx
    for j, t in enumerate(x):
        if t not in first:
            continue
        for kind, i in keys.get(tuple(x[j : j + 6]), ()):
            q = sections[kind]
            if i and j and x[j - 1] == q[i - 1]:
                continue
            s = 6
            while i + s < len(q) and j + s < len(x) and q[i + s] == x[j + s]:
                s += 1
            yield dict(
                key=kind,
                target=i + 1,
                n=s,
                pin=pin,
                at=j + 1,
                local=positions(ps, ns, (j, j + s - 1)),
            )


def fused(w, ps, ns, pin, q):
    """Compare letters without silent token repairs. Require both outer boundaries."""
    text = "".join(w)
    for key, phrase in q.items():
        seq = "".join(phrase)
        start = text.find(seq)
        if start == -1:
            continue
        ends = [0]
        for t in w:
            ends.append(ends[-1] + len(t))
        ix = {x: i for i, x in enumerate(ends)}
        while start != -1:
            end = start + len(seq)
            if start in ix and end in ix:
                i, j = ix[start], ix[end]
                cuts = [0]
                for t in phrase:
                    cuts.append(cuts[-1] + len(t))
                present = set(e - start for e in ends[i : j + 1])
                yield dict(
                    key=key,
                    pin=pin,
                    at=i + 1,
                    end=j,
                    local=positions(ps, ns, (i, j - 1)),
                    absent_after_target=[u for u, x in enumerate(cuts) if x not in present],
                    added_after_char=sorted(present.difference(cuts)),
                )
            start = text.find(seq, start + 1)


def scan(paths, brl, ledger):
    trials()
    base = spans(paths[0])
    results = dict(brl=official(brl), trials=[], fused=[], all_records=Counter())
    detail = {}
    variants = [base, {k: wider(u) for k, u in base.items()}]
    ctx = [(q["quote"], masks(q["quote"]), exactindex(q)) for q in variants]
    scores = defaultdict(dict)
    allhits = defaultdict(list)
    quantities = Counter()
    for k, ns, streams in texts(paths):
        results["all_records"][k[:2]] += 1
        results["fused"] += list(fused(*streams[0], ns, k, base))
        if family(k) in FAMILIES:
            continue
        for tag, (x, ps) in enumerate(streams):
            q, mask, ix = ctx[tag]
            label = ("base" if tag == 0 else "wide") + "/" + k[:2]
            d = min(distances(mask, len(q), x))
            scores[label][k] = d
            quantities[label] += len(x)
            allhits[label] += list(exact(variants[tag], ix, k, ns, x, ps))
    limits = {}
    bests = defaultdict(list)
    for label, u in scores.items():
        byfam = {}
        for k, d in u.items():
            byfam[family(k)] = min(d, byfam.get(family(k), 9999))
        limits[label] = sorted(byfam.values())[min(3, len(byfam) - 1)]
    for k, ns, streams in texts(paths):
        if family(k) in FAMILIES:
            continue
        for tag, (x, ps) in enumerate(streams):
            q, mask, ix = ctx[tag]
            label = ("base" if tag == 0 else "wide") + "/" + k[:2]
            d = scores[label][k]
            if d > limits[label]:
                continue
            for j, err in enumerate(distances(mask, len(q), x), 1):
                if err != d:
                    continue
                for i in starts(q, x, j, d):
                    edits = edit(q, x[i:j], True)
                    assert len(edits) == d
                    bests[label].append(
                        dict(
                            pin=k,
                            family=family(k),
                            at=i + 1,
                            end=j,
                            local=positions(ps, ns, (i, j - 1)),
                            distance=d,
                        )
                    )
    for label, v in scores.items():
        ext = {}
        for h in variants[0]:
            records = [r for r in allhits[label] if r["key"] == h]
            top = max([r["n"] for r in records] + [0])
            ext[h] = dict(
                n=len(records), max=top, which=[x for x in records if x["n"] == top][:10]
            )
        compact = {}
        for item in sorted(
            bests[label], key=lambda r: (r["distance"], r["pin"], r["at"], r["end"])
        ):
            compact.setdefault(item["family"], item)
        results["trials"].append(
            dict(
                label=label,
                records=len(v),
                words=quantities[label],
                minimum=min(v.values()),
                cutoff=limits[label],
                labels=len(compact),
                spans=len(bests[label]),
                selected=list(compact.values()),
                exact=ext,
            )
        )
        detail[label] = dict(scores=v, hits=allhits[label], spans=bests[label])
    save(detail, ledger)
    return results


if __name__ == "__main__":
    write(scan(sys.argv[1:4], sys.argv[4], sys.argv[5]), sys.argv[6])
