"""Survey four-part orders without using the first rank to choose a list."""

from collections import Counter, defaultdict
from itertools import combinations, product, permutations
from functools import lru_cache
import sys
from stage import read
from circle_text import conjunctions
from five_inflected import forms, pack
from five_links import TARGET, gaps
from three_ends import shapes, close, positions, lattice
from intact_spans import save
from number_lookup import write

FIRST = 4190
CUTS = ("الثاني", "الثالث", "الرابع")
VERSIONS = ("primary", "flex")
MODES = ("bare", "literal", "basic", "extra")


def invocation(s):
    return len(s) == 4 and s[:2] == ["بسم", "الله"] and s[2] == s[3]


def ispart(s, k, flex):
    t = k + " في " + k
    if s == t:
        return True
    if not flex or len(s.split()) > 5:
        return False
    if s in [k, k + " " + k, "ثم " + t, "و" + t]:
        return True
    return close(s, t) or s.replace(" ", "") == t.replace(" ", "")


def readbook(path):
    pars = [(n, conjunctions(t).split()) for k, n, t in read(path) if k == "BB00003"]
    starts = [q for q, (i, p) in enumerate(pars) if len(p) < 6 and p[:2] == ["واحد", "باب"]]
    assert len(starts) == 176
    chapters = {}
    for l, r in zip(starts, starts[1:] + [len(pars)]):
        n, title = pars[l]
        items = pars[l + 1 : r]
        raw = next(((j, s) for j, s in items if s[:2] == ["بسم", "الله"]), None)
        tag = raw[1][2] if raw and invocation(raw[1]) else None
        chapters[n] = dict(title=title[2:], inc=tag, opening=raw[0] if raw else None, items=items)
    return chapters


def split(chap, flex):
    entries = chap["items"]
    if not chap["inc"]:
        return "opening", []
    start = next(i for i, (q, s) in enumerate(entries) if q == chap["opening"])
    boundaries = [start]
    for k in CUTS:
        eligible = [
            i for i, (n, t) in enumerate(entries) if i > start and ispart(" ".join(t), k, flex)
        ]
        if len(eligible) != 1:
            return "boundary_" + k, []
        if eligible[0] <= boundaries[-1]:
            return "order", []
        boundaries.append(eligible[0])
    ranks = []
    for a, b in zip(boundaries, boundaries[1:] + [len(entries)]):
        part = entries[a:b]
        if not any(invocation(s) and s[2] == chap["inc"] for i, s in part):
            return "missing_match", []
        ranks.append(part)
    return "ok", ranks


def prep(part):
    w = []
    ps = [0]
    ns = []
    for n, row in part:
        ns.append(n)
        w += row
        ps.append(len(w))
    return w, ps, ns


def verbal(txt):
    w, ps, ns = txt
    m = shapes(w)
    n = 0
    answers = []
    for i, d, roots, flags in lattice(m):
        n += 1
        for offset in range(1, d):
            u = [i + j * d for j in range(3)]
            v = [a + offset for a in u]
            if v[-1] >= len(w):
                continue
            if not all(
                w[j] == "ي" + r or (r[1] == r[2] and w[j] == "ي" + r[:2])
                for j, r in zip(v, roots)
            ):
                continue
            answers.append(
                dict(
                    d=d,
                    offset=offset,
                    cores=roots,
                    flags=flags,
                    locations=positions(ps, ns, u + v),
                    nouns=[w[j] for j in u],
                    verbs=[w[j] for j in v],
                    contracted=[w[j] != "ي" + r for j, r in zip(v, roots)],
                )
            )
    return n, answers


def marked(txt, mode):
    w, ps, ns = txt
    if mode == "bare":
        return [(i, r, "", "", False) for i, (r, f) in shapes(w).items() if f == "b"]
    if mode == "literal":
        return [(i, r, f, "", False) for i, (r, f) in shapes(w).items()]
    return [r for r in forms(w) if mode == "extra" or not r[-1]]


def windows(m, pool, rank, partial):
    small = [row for row in m if row[1] in pool]
    n = len(pool)
    combos = []
    for a in range(len(small)):
        for size in range(3 if partial else n, n + 1):
            sub = small[a : a + size]
            if len(sub) != size or len({q[1] for q in sub}) != size:
                continue
            delta = gaps([q[0] for q in sub])
            if max(delta) > 20:
                continue
            left = a
            while left and small[left][0] - small[left - 1][0] <= 20:
                left -= 1
            right = a + size
            while right < len(small) and small[right][0] - small[right - 1][0] <= 20:
                right += 1
            w, ps, ns = rank
            r = pack(sub, ps, ns)
            r["all_present_in_run"] = set(r["core"]) == {v[1] for v in small[left:right]}
            r["maximal"] = left == a and right == a + size
            r["tokens"] = [w[j[0]] for j in sub]
            r["equal"] = len(set(delta)) == 1
            cues = []
            for h in [-3, -2, -1, 1, 2, 3]:
                freq = Counter(w[q[0] + h] for q in sub if 0 <= q[0] + h < len(w))
                if freq:
                    word, total = freq.most_common(1)[0]
                    cues.append([h, word, total])
            r["grammar"] = cues
            combos.append(r)
    return combos


def change(base, x):
    return tuple(base.index(t) for t in x)


def apply(v, m):
    return tuple(v[s] for s in m)


def complete(second, third, fourth):
    if len({second, third, fourth}) != 3:
        return "no", ()
    a, b = change(fourth, second), change(fourth, third)
    if apply(a, b) != apply(b, a):
        return "no", ()
    one = {i for i, z in enumerate(a) if z != i}
    two = {i for i, z in enumerate(b) if z != i}
    answer = apply(fourth, apply(a, b))
    if len(one) == len(two) == 2 and not one & two:
        return "disjoint", answer
    return "commuting", answer


@lru_cache(None)
def possible(want, t):
    return any(y == t for y in combinations(want, len(t)))


def configure(first, others, kind, answer, keys):
    one = []
    for r in first:
        got = tuple(r["core"])
        same = possible(answer, got)
        b = [list(u) for u in permutations(sorted(keys)) if possible(u, got)]
        one.append(
            dict(
                observed=r,
                compatible=same,
                partial=len(got) < len(keys),
                copy=[possible(v, got) for v in others],
                compatible_orders=b,
            )
        )
    return dict(method=kind, forecast=answer, one=one)


def evaluate(parts, mode):
    m = [marked(t, mode) for t in parts]
    common = sorted(set.intersection(*({q[1] for q in t} for t in m[1:])))
    out = []
    counts = Counter()
    for k in (4, 5):
        for pool in combinations(common, k):
            counts[f"shared{k}"] += 1
            series = [windows(a, pool, t, False) for a, t in zip(m[1:], parts[1:])]
            if not all(series):
                continue
            first = windows(m[0], pool, parts[0], True)
            for x in product(*series):
                eq = all(t["equal"] for t in x)
                orders = [tuple(t["core"]) for t in x]
                kind, answer = complete(*orders)
                for scope in ["all", "even"] if eq else ["all"]:
                    counts[f"{scope}{k}"] += 1
                    counts[f"{scope}{k}_{kind}"] += 1
                target = configure(first, orders, kind, answer, pool) if kind != "no" else None
                out.append(dict(pool=pool, others=x, equal=eq, test=target))
    return counts, out


def headings(chapters):
    items = []
    for n, v in chapters.items():
        star = v["inc"]
        c = star[2:] if star and star.startswith("ال") else star
        items.append(dict(paragraph=n, supplied=v["title"], invocation=v["opening"], title=c))
    a = [x for x in items if x["paragraph"] >= FIRST][:5]
    calls = {}
    for forecast in ("احب اقصد اعبد", "احبب اقصد اعبد", "احب اعبد اقصد", "احبب اعبد اقصد"):
        calls[forecast] = [s == v["title"] for s, v in zip(forecast.split(), a[2:])]
    return dict(
        starts=items,
        focal=a,
        calls=calls,
        comparable=sum(v["title"] is not None for v in items),
        conflicts=[t for t in items if t["title"] and t["supplied"] != [t["title"]]],
    )


def matches_title(r, word):
    return word in ({"ا" + r, "ا" + r[:2]} if r[1] == r[2] else {"ا" + r})


def rankscan(chaps, head, version):
    diag = Counter()
    totals = {k: Counter() for k in MODES}
    queries = defaultdict(list)
    allparts = {}
    verbs = []
    included = []
    for j, (n, chap) in enumerate(chaps.items()):
        reason, parts = split(chap, version == "flex")
        diag[reason] += 1
        if reason != "ok":
            continue
        included.append(n)
        text = list(map(prep, parts))
        ledger = {}
        for q, t in enumerate(text, 1):
            cnt, seen = verbal(t)
            diag["tested_triples"] += cnt
            for case in seen:
                title = head["starts"][j : j + 3]
                known = len(title) == 3 and all(z["title"] for z in title)
                calls = (
                    [matches_title(s, z["title"]) for s, z in zip(case["cores"], title)]
                    if known
                    else None
                )
                verbs.append(dict(start=n, rank=q, case=case, calls=calls))
        for mode in MODES:
            c, r = evaluate(text, mode)
            totals[mode].update(c)
            ledger[mode] = dict(numbers=c, rows=r)
            for t in r:
                if not t["test"]:
                    continue
                answer = t["test"]
                queries[mode].append(
                    dict(
                        n=n,
                        others=[v["local"][0] for v in t["others"]],
                        even=t["equal"],
                        kind=answer["method"],
                        forecast=answer["forecast"],
                        actual=[(h["observed"]["core"], h["compatible"]) for h in answer["one"]],
                    )
                )
        allparts[n] = ledger
    return dict(
        diagnostic=diag, valid=included, totals=totals, forecasts=queries, verb_hits=verbs
    ), allparts


def logic():
    full = ("ACBED", "ACBDE", "ABCED", "ABCDE")
    results = []
    for i in range(4):
        right = tuple(full[i ^ 1])
        below = tuple(full[i ^ 2])
        diag = tuple(full[i ^ 3])
        method, answer = complete(right, below, diag)
        assert method == "disjoint" and "".join(answer) == full[i]
        results.append("".join(answer))
    assert complete(tuple("ABCDE"), tuple("ACBDE"), tuple("ABCDE"))[0] == "no"
    assert complete(tuple("ACBDE"), tuple("ABDCE"), tuple("ABCDE"))[0] == "no"
    assert complete(tuple("ACBDE"), tuple("ABCED"), tuple("ABCDE"))[0] == "disjoint"
    assert len(TARGET) == 5
    return results


def main(path, out):
    chapters = readbook(path)
    head = headings(chapters)
    metadata = dict(titles=head, rotation=logic(), all_verb_hits=[], by_chapter={})
    for n, c in chapters.items():
        txt = prep(c["items"])
        total, hits = verbal(txt)
        metadata["by_chapter"][n] = dict(eligible=total, n=len(hits))
        metadata["all_verb_hits"] += [dict(chapter=n, hit=z) for z in hits]
    reports = {}
    for v in VERSIONS:
        metadata[v], reports[v] = rankscan(chapters, head, v)
    save(reports, out)
    return metadata


if __name__ == "__main__":
    write(main(sys.argv[1], sys.argv[2]), sys.argv[3])
