"""Consecutive references to four titles, and matched pairs of titles and month names."""

from collections import Counter, defaultdict
from itertools import groupby, permutations
from pathlib import Path
import sys
import json
from gate_month import EXCLUDE, mapping
from chart import WORD
from materials import save, load, family, cache

OUT = Path(__file__).parent / "results/cycle-four.json.gz"
ORDER = (1, 2, 3, 19)
NOUN = dict(zip("بهاء جلال جمال علاء".split(), ORDER))
TITLE = {"ال" + WORD[i]: a for i, a in zip((6, 7, 9, 28), ORDER)}
FORM = {w: k for n, k in NOUN.items() for w in (n, "ال" + n)}
K = {w: k for n, k in NOUN.items() for w in (n, n + "ك", "ال" + n)}
EXTRA = {"BB00411", "BB00601", "BB00096"}
FOLD = str.maketrans("ھہےۃ", "ههية")


def parse(n, t):
    for i, w in enumerate(t.translate(FOLD).split(), 1):
        if w.startswith("هوال"):
            yield "هو", n, i
            w = w[2:]
        yield w.removeprefix("و"), n, i


def cut(row, kind):
    return [(z[0], z[1:3]) for z in row if z[0] != "" and z[0] in kind]


def groups(row):
    # و by itself becomes the empty string, and attached و has been removed.
    w = [z for z in row if z[0]]
    for mode in ("noun_title", "title_noun"):
        links = {}
        for j in range(len(w) - 1):
            a, b = w[j][0], w[j + 1][0]
            if mode == "title_noun":
                a, b = b, a
            if a in K and TITLE.get(b) == K[a]:
                links[j] = K[a]
        for i in links:
            if i - 2 in links:
                continue
            j = i
            while j in links:
                j += 2
            s = tuple(links[r] for r in range(i, j, 2))
            if len(set(s)) >= 2:
                yield mode, w[i][1:3], w[j - 1][1:3], s


def cycle(s):
    k = s.index(1)
    return s[k:] + s[:k]


def examine(rows, skip):
    counts = Counter()
    frames = []
    chains = []
    paired = []
    hits = defaultdict(list)

    def match(kind, seq, scope):
        order = ORDER if kind != "three" else ORDER[:3]
        z = TITLE if kind != "nouns" else FORM
        ix = [i for i, (a, *_) in enumerate(seq) if z.get(a) in order]
        n = len(order)
        for i in range(len(ix) - n + 1):
            pos = ix[i : i + n]
            s = tuple(z[seq[j][0]] for j in pos)
            if len(set(s)) != n:
                continue
            width = pos[-1] - pos[0] + 1
            loc = [seq[j][1:3] for j in pos]
            entry = (k, width, s, loc)
            if scope == "cross":
                if width <= 19 and loc[0][0] != loc[-1][0]:
                    hits[kind + "-cross"].append(entry)
                continue
            hits[kind].append(entry)

    for k, g in groupby(rows, key=lambda x: x[0]):
        if family(k) in skip:
            continue
        counts["records"] += 1
        candidates = {}
        window = []
        for _, n, t in g:
            line = list(parse(n, t))
            counts["paragraphs"] += 1
            for kind in ("titles", "three", "nouns"):
                match(kind, line, "within")
            paired.extend((k, *e) for e in groups(line))
            text = t.translate(FOLD).split()
            if text[:2] == ["و", "لله"]:
                text[:2] = ["ولله"]
            if len(text) >= 3 and text[0] == "ولله" and text[1] in MONTH:
                candidates[n] = (MONTH[text[1]], text[2])
            window.extend(line)
        for kind in ("titles", "three", "nouns"):
            match(kind, window, "cross")
        for n, (m, x) in candidates.items():
            if n + 1 not in candidates or candidates[n + 1][1] != x:
                continue
            frames.append((k, n, m, candidates[n + 1][0], x))
            if n + 2 in candidates and candidates[n + 2][1] == x:
                chains.append((k, n, m, candidates[n + 1][0], candidates[n + 2][0], x))
    cases = {}
    for kind in ("titles", "three", "nouns"):
        order = ORDER[:3] if kind == "three" else ORDER
        table = {}
        for width in (len(order), 19, 29, None):
            arr = [e for e in hits[kind] if not width or e[1] <= width]
            table[str(width)] = []
            for p in permutations(order[1:]):
                v = (1, *p)
                select = [e for e in arr if cycle(e[2]) == v]
                table[str(width)].append(
                    [v, len(select), len(set(family(e[0]) for e in select))]
                )
        cases[kind] = table
    return dict(
        counts=counts,
        tally=cases,
        hits=hits,
        frames=frames,
        triples=chains,
        paired=paired,
    )


def run(path):
    global MONTH
    rows = list(cache(path))
    MONTH = mapping({n: t for k, n, t in rows if k == "BB00016"})[0]
    cand = []
    for k, n, t in rows:
        if "جلالك" not in t:
            continue
        z = [w for w, *_ in parse(n, t) if w]
        if " بهائك الابهي جلالك الاجل جمالك الاجمل " in " " + " ".join(z) + " ":
            cand.append((k, n))
    assert ("BB00452", 3) in cand
    skip = EXCLUDE | {family(k) for k in EXTRA} | {family(k) for k, n in cand}
    result = dict(seen=cand, excluded=sorted(skip))
    for auth in ("BB", "BH"):
        result[auth] = examine((e for e in rows if e[0].startswith(auth)), skip)
    result["known"] = examine(
        (
            e
            for e in rows
            if e[0] in {*EXTRA, "BB00452", "BB00011", "BB00171", "BH00033"}
        ),
        set(),
    )
    assert any(z[:5] == ("BB00411", 11, 18, 19, 1) for z in result["known"]["triples"])
    assert any(
        z[0] == "BB00411" and z[1:3] == (19, ORDER)
        for z in result["known"]["hits"]["titles"]
    )
    assert any(
        z[0] == "BB00601" and z[1:3] == (3, ORDER[:3])
        for z in result["known"]["hits"]["three"]
    )
    return result


if __name__ == "__main__":
    data = run(sys.argv[1])
    if "--save" in sys.argv:
        save(OUT, data)
    assert json.loads(json.dumps(data)) == load(OUT)
    print("Confirmed", OUT.name)
