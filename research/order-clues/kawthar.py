"""Controls for a stated cross-chapter comparison in BB00007, paragraphs 842–855.
Run on the pinned simple and Uthmani Tanzil texts. No corpora are bundled.
"""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import combinations
from pathlib import Path
import re, sys

from stage import read
from positions import val
from circle_text import quran, conjunctions, BASMALA, cleanq
from number_lookup import write

LETTERS = {"108": "الكوثر", "112": "التوحيد"}
FULL = "244fef960ae27eb289ade46144d913041dc0944461a156ae18e471c0fe3a58d1"
KEYS = (0, 5, 30, 35)
EDITS = str.maketrans("ؤئ", "ءء")
ORIGINAL = {
    108: [52, 161, 757, 200, 252, 265, 51, 381, 11, 634],
    112: [130, 11, 66, 13, 66, 165, 70, 44, 76, 50, 76, 80, 35, 107, 13],
}
PAIRS = [(2,), (1, 3), (4,), (5, 6), (7, 8), (9, 10), (11, 12), (13,), (14,), (15,)]
KNOWN = [41, -35, None, -1, 140, 139, -105, 337, None, None]


def load(source, pointed, kind):
    q = quran(source, kind)
    lines = [t for t in Path(pointed).read_text(encoding="utf8").splitlines() if t[:1].isdigit()]
    if kind == "simple":
        assert sha256("\n".join(lines).encode()).hexdigest() == FULL
    raw = {}
    for t in lines:
        a, b, s = t.split("|")
        k = a + "." + b
        separated = [x for x in s.split() if cleanq(x)]
        assert list(map(cleanq, separated)) == q[k], k
        if b == "1" and a not in ("1", "9"):
            assert q[k][:4] == BASMALA.split()
            q[k] = q[k][4:]
            separated = separated[4:]
        raw[k] = separated
    assert set(q) == set(raw)
    return q, raw


def weighted(t, seat=False):
    return val(t.translate(EDITS) if seat else t)


def groups(verses):
    out = defaultdict(list)
    for tag, w in verses.items():
        out[int(tag.split(".")[0])].extend(w)
    return dict(out)


def repeat(w, t, rule):
    if rule == "written":
        return ""
    doubles = []
    for i, c in enumerate(t):
        if c != "ّ":
            continue
        preceding = cleanq(t[:i]).replace(" ", "")
        assert preceding
        if rule == "lexical":
            # Operational spelling heuristic. Exclude particle, assimilation,
            # doubled divine name. This rule was suggested by the answer.
            if re.fullmatch("(?:[وفبكل]{0,2})ان(?:ا)?", w) or w.endswith("الله"):
                continue
            if len(preceding) == 1:
                continue
            if re.fullmatch("(?:[وفبكل]{0,2})(?:ال|لل)[تثدذرزسشصضطظلن]", preceding):
                continue
        doubles.append(preceding[-1])
    return "".join(doubles)


def calc(w, t, seat=False, rule="written", dagger=False):
    # Restore the missing ordinary alif specifically in the given word.
    return (
        weighted(w, seat)
        + weighted(repeat(w, t, rule), seat)
        + int(dagger and w == "اعطينك" and "ٰ" in t)
    )


def data(q, raw, seat, rule, dagger=False):
    return {k: [calc(a, b, seat, rule, dagger) for a, b in zip(v, raw[k])] for k, v in q.items()}


def equations(left, right):
    # Left is ch.108; column entries in PAIRS are one-based coordinates in 112.
    out = []
    for j, (idx, adjust) in enumerate(zip(PAIRS, KNOWN)):
        value = sum(right[t - 1] for t in idx)
        actual = left[j] - value
        out.append(
            dict(
                i=j + 1,
                in112=idx,
                v108=left[j],
                v112=value,
                delta=actual,
                error=None if adjust is None else actual - adjust,
            )
        )
    return out


def compare(src, resp, keys=KEYS):
    # Unordered sum, in reading order. Count opportunities by position pair,
    # with a binary hit per pair. Each target paragraph/verse is separate.
    choices = defaultdict(list)
    for i, n in enumerate(resp):
        if n > 0:
            choices[n].append(i + 1)
    possible = sorted(choices)
    out = {key: Counter() for key in keys}
    examples = []
    for i, x in enumerate(src):
        for j in range(i + 1, min(len(src), i + 3)):
            if x <= 0 or src[j] <= 0:
                continue
            for key in keys:
                v = x + src[j] - key
                counts = out[key]
                counts["n"] += 1
                dist = next((d for d in range(6) if v - d in choices or v + d in choices), None)
                if dist is not None:
                    counts[str(dist)] += 1
                if v in choices:
                    counts["occurrences"] += len(choices[v])
                    if len(examples) < 25:
                        examples.append([key, i + 1, j + 1, choices[v], v])
    return dict(counts=out, exact=examples, targets=len(possible))


def allpairs(v):
    c = Counter(int(k.split(".")[0]) for k in v)
    small = sorted(k for k, n in c.items() if n <= 5)
    tot = defaultdict(Counter)
    examples = []
    for a in small:
        for b in small:
            if a == b:
                continue
            z = compare(v[str(a) + ".1"], v[str(b) + ".1"])
            for adj, h in z["counts"].items():
                tot[adj].update(h)
                tot[adj]["pairs"] += 1
                if h["0"]:
                    tot[adj]["pairs_with_match"] += 1
            examples.extend([[a, b] + r for r in z["exact"] if r[0] == 35])
    return dict(chapters=small, summary=dict(tot), hits35=examples)


def collide(q, v):
    qg, vg = groups(q), groups(v)
    output = {}
    for name, ids in (("chapters", [108, 112]), ("all", sorted(qg))):
        by = defaultdict(lambda: defaultdict(list))
        for i in ids:
            for j, (w, n) in enumerate(zip(qg[i], vg[i]), 1):
                if n in (11, 161):
                    by[n][w].append([i, j])
        levels = {}
        for n, cue in [(11, "هو"), (161, "اعطيناك")]:
            d = by[n]
            keys = sorted(d)
            answers = {}
            for ty, f in (
                ("sum", lambda x: True),
                ("first", lambda x: x[0]),
                ("last", lambda x: x[-1]),
                ("length", len),
                ("both", lambda x: x[0] + x[-1]),
                ("all", lambda x: (x[0], x[-1], len(x))),
            ):
                keep = [s for s in keys if f(s) == f(cue)]
                answers[ty] = [len(keep), cue in keep]
            levels[n] = dict(
                positions=sum(map(len, d.values())),
                distinct=len(keys),
                choices=answers,
                spellings=[dict(word=x, first=d[x][0], occurrences=len(d[x])) for x in keys],
            )
        output[name] = levels
    return output


def subsets(source, target):
    rows = []
    for n in range(1, len(source) + 1):
        for ids in combinations(range(len(source)), n):
            v = sum(source[i] for i in ids)
            for d in KEYS:
                for j, b in enumerate(target):
                    if v - d == b:
                        rows.append([[i + 1 for i in ids], d, j + 1, b])
    return dict(calls=(2 ** len(source) - 1) * len(KEYS), hits=rows)


def titles(path):
    head = defaultdict(list)
    allrefs = defaultdict(list)
    for k, p, s in read(path):
        if k[:2] not in ("BB", "BH"):
            continue
        line = conjunctions(s)
        for n, word in LETTERS.items():
            if word not in line:
                continue
            if not re.search(r"سور(?:ة|ه|هٴ|ۃ|ت|ت[يک]?)\s*" + word + r"(?=\s|$)", line):
                continue
            r = (k, p, list(map(val, line.split())))
            allrefs[n].append(r)
            if p == 1:
                head[n].append(r)
    out = {}
    for tag, coll in [("paragraph_one", head), ("all_explicit", allrefs)]:
        pairs = []
        res = defaultdict(Counter)
        for a, b in [("108", "112"), ("112", "108")]:
            for k, i, x in coll[a]:
                for m, j, y in coll[b]:
                    if k == m:
                        continue
                    r = compare(x, y)
                    for key, c in r["counts"].items():
                        res[key].update(c)
                    pairs.append([k, i, m, j, r["counts"][35]["0"]])
        out[tag] = dict(
            docs={n: [[k, p] for k, p, _ in coll[n]] for n in LETTERS},
            total=len(pairs),
            totals=dict(res),
            pairs=pairs,
        )
    return out


def run(main, uth, full, cache):
    cases = {}
    for f, p, kind in [(main, full, "simple"), (uth, uth, "uthmani")]:
        q, raw = load(f, p, kind)
        v = data(q, raw, False, "written")
        baseline = groups(v)
        if kind == "simple":
            for ch, u in ORIGINAL.items():
                assert baseline[ch] == u
        direct = {}
        for a, b in [(112, 108), (108, 112)]:
            key = str(a) + "to" + str(b)
            src = [k for k in v if k.startswith(str(a) + ".")]
            other = [k for k in v if k.startswith(str(b) + ".")]
            direct[key] = dict(
                first=compare(v[src[0]], v[other[0]]),
                subsets=subsets(v[src[0]], v[other[0]]),
                others={x + "to" + y: compare(v[x], v[y]) for x in src[1:] for y in other[1:]},
                rest_joint=compare(
                    baseline[a][len(v[src[0]]) :], baseline[b][len(v[other[0]]) :]
                ),
            )
        signed = {}
        for seat in [False, True]:
            for ls, rs in [
                ("written", "written"),
                ("all", "all"),
                ("all", "written"),
                ("lexical", "written"),
            ]:
                for dagger in [False, True] if kind == "uthmani" else [False]:
                    k = (
                        ("hamza" if seat else "chair")
                        + "."
                        + ls
                        + "."
                        + rs
                        + (".restored" if dagger else "")
                    )
                    w = groups(q)
                    t = groups(raw)
                    u = [calc(x, y, seat, ls, dagger) for x, y in zip(w[108], t[108])]
                    z = [calc(x, y, seat, rs, dagger) for x, y in zip(w[112], t[112])]
                    signed[k] = equations(u, z)
        cases[kind] = dict(
            chapters=direct, corpus=allpairs(v), vocabulary=collide(q, v), equations=signed
        )
    return dict(comparisons=cases, inventory_titles=titles(cache))


if __name__ == "__main__":
    write(run(*sys.argv[1:5]), sys.argv[5])
