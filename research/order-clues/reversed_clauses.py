"""Run the pre-specified reversal rules, including all eligible misses.
The only inference is a post hoc placement check on an already seen example.
"""

import sys, itertools, math
from collections import Counter, defaultdict
from fractions import Fraction
from official_openings import parse
from end361 import panels
from number_lookup import write
from positions import val
from paired_halves import ed1, h

EX = "BH00155"
STEMS = {"فسق", "عدل", "جهل", "علم"}
PAIRS = {frozenset(["فسق", "عدل"]), frozenset(["جهل", "علم"])}
GROUPS = ["BH", "BB", "AB", "IT"]
TAGS = ["strict", "bare", "the", "long", "bare_both"]
K = "كل"


def mask(s):
    return "".join(sorted("".join(s)))


def three(x):
    return x[0] + "ا" + x[1:]


def extract(a, b, c, tag):
    if tag == "long":
        if (
            len(a) == 6
            and a[:2] == "وا"
            and a[3] == "ت"
            and b == K
            and len(c) == 5
            and c[0] == "م"
            and c[3] == "و"
        ):
            return a[2] + a[4:], c[1:3] + c[4]
        return
    if tag == "the":
        if not b.startswith("ال"):
            return
        c = b[2:]
    elif b != K:
        return
    if len(c) != 4 or c[1] != "ا":
        return
    if tag.startswith("bare"):
        if len(a) != 3:
            return
        return a, c[0] + c[2:]
    if len(a) == 4 and a[0] == "و":
        return a[1:], c[0] + c[2:]


def render(b, a, tag):
    if tag == "long":
        return ("وا" + b[0] + "ت" + b[1:], K, "م" + a[:2] + "و" + a[2])
    if tag == "the":
        return ("و" + b, "ال" + three(a))
    return (("" if tag == "bare_both" else "و") + b, K, three(a))


def foil(x, y, tag):
    for i in (1, 2):
        yield "rotate_both_" + str(i), render(y[i:] + y[:i], x[i:] + x[:i], tag)
        yield "rotate_verb_" + str(i), render(y[i:] + y[:i], x, tag)
        yield "rotate_adj_" + str(i), render(y, x[i:] + x[:i], tag)
    yield "keep_verb", render(x, x, tag)
    yield "keep_adj", render(y, y, tag)
    yield "repeat_template", render(x, y, tag)


def bucket():
    return dict(
        counts=Counter(),
        inputs=set(),
        sources=set(),
        correct_inputs=set(),
        outputs=set(),
        works=set(),
        hits=[],
        near=[],
        first_examples=[],
    )


def finish(z):
    for k in ("inputs", "sources", "correct_inputs", "outputs", "works"):
        z[k] = len(z[k])
    return z


def check(d, w, j, tag, x, y, k, p):
    n = 2 if tag == "the" else 3
    first = tuple(w[j : j + n])
    actual = tuple(w[j + n : j + 2 * n])
    guess = render(y, x, tag)
    same = guess == actual
    ok = guess[0] == actual[0]
    mid = actual[1].startswith("ال") if tag == "the" else actual[1] == K
    fresh = not ({x, y} & STEMS)
    known = frozenset([x, y]) in PAIRS
    preceding = extract(*w[j - n : j - n + 3], tag) if j >= n else None
    cue = bool(preceding and preceding[0] != preceding[1])
    u = d["counts"]
    u["opportunities"] += 1
    d["inputs"].add(first)
    d["sources"].add(k)
    u["mid"] += mid
    u["other_stems"] += fresh
    u["same_pair"] += known
    u["prior"] += cue
    u["first"] += ok
    u["first_and_mid"] += ok and mid
    u["first_two"] += guess[:2] == actual[:2]
    u["last"] += guess[-1] == actual[-1]
    i = "".join(guess)
    r = "".join(actual)
    if tag != "bare":
        assert mask(first) == mask(guess)
    delta = val(r) - val(i) if min(val(r), val(i)) > 0 else None
    one = ed1(i, r)
    near = delta is not None and abs(delta) <= 5
    u["equal_values"] += delta == 0
    u["one_to_five"] += near and delta != 0
    u["one_edit"] += one
    u["same_letters"] += mask(actual) == mask(guess)
    u["literal_repeat"] += actual == first
    for name, pred in foil(x, y, tag):
        u[name] += pred == actual
        u[name + "_excluding_ties"] += pred == actual and pred != guess
    loc = [k, p, j + 1]
    if same:
        u["correct"] += 1
        u["correct_other_stems"] += fresh
        u["correct_other_pair"] += not known
        u["correct_prior"] += cue
        d["correct_inputs"].add(first)
        d["outputs"].add(actual)
        d["works"].add(k)
        d["hits"].append([*loc, x, y, val(i), cue])
    elif one or near:
        d["near"].append([*loc, x, y, delta, one, h(" ".join(actual)), mid])
    if ok and not same:
        d["first_examples"].append([*loc, x, y, mid, h(" ".join(actual))])


def descriptions(seq):
    n = len(seq)
    bags = [mask(t) for t in seq]
    lags = Counter()
    diff = Counter()
    where = []
    eq = Counter()
    for j in range(n):
        for r in range(j + 1, n):
            if bags[j] == bags[r]:
                lags[r - j] += 1
                if seq[r] != seq[j]:
                    diff[r - j] += 1
                    where.append([j + 1, r + 1])
            if val(bags[j]) > 0 and val(bags[j]) == val(bags[r]) and bags[j] != bags[r]:
                eq[r - j] += 1
    return dict(
        equal_letters=lags,
        nonidentical=diff,
        positions=where,
        other_equal_value=eq,
        double=sum(([r, r + 1] in where and [r + 2, r + 3] in where) for r in range(1, n - 2)),
    )


def runs(w, step, minimum=6):
    # Include all repeated centers, even where a flanking word is unavailable.
    for j in range(len(w) - step * (minimum - 1)):
        s = w[j]
        if (j >= step and s == w[j - step]) or s != w[j + step]:
            continue
        stop = j + 2 * step
        while stop < len(w) and w[stop] == s:
            stop += step
        size = (stop - j) // step
        if size >= minimum:
            yield j, size, s


def series(k, p, w, bags, whole, run_list):
    for step in (2, 3, 4, 5, 6):
        for j, n, s in runs(w, step):
            t = bags[k[:2]][step]
            t["all_counts"][n] += 1
            if s == K:
                t["kull"][n] += 1
            if n > t["max"]:
                t["max"] = n
                t["examples"] = []
            if n == t["max"]:
                t["examples"].append([k, p, j + 1, s])
            if step != 3:
                continue
            start = j if j > 0 else j + 3
            seq = [tuple(w[z - 1 : z + 2]) for z in range(start, j + 3 * n, 3) if z + 1 < len(w)]
            if len(seq) < 6:
                continue
            out = descriptions(seq)
            item = [k, p, start + 1, len(seq), s, out]
            if s == K:
                run_list.append(item)
            if out["double"]:
                t.setdefault("all_double", []).append(item)
            for label in ("all", "kull" if s == K else "non_kull"):
                part = whole[k[:2]][label]
                part["runs"] += 1
                part["neighbors"] += len(seq) - 1
                part["doubles"] += out["double"]
                part["adjacent"] += out["nonidentical"][1]
                part["four"] += len(seq) - 3
                part["pairs"] += sum(out["nonidentical"].values())


def fraction(f):
    return [str(f), float(f)]


def odd_blocks(n, base):
    """List all relative placements of blocks containing one of slots 31–34.
    Keep internal order and include the singleton as a movable block. Represent
    each block by its length and the labels on its members, 0 for irrelevant.
    """
    flags = [int(i in (31, 32)) + 2 * int(i in (33, 34)) for i in range(1, n + 1)]
    pool = ([flags[:1]] if base else []) + [flags[j : j + 2] for j in range(base, n, 2)]
    detail = [x for x in pool if len(x) == 1 or any(x)]
    good = 0
    total = 0
    for where in itertools.permutations(range(len(pool)), len(detail)):
        blocks = [[0, 0]] * len(pool)
        for idx, b in zip(where, detail):
            blocks[idx] = b
        a = "".join(str(x) for b in blocks for x in b)
        good += "1122" in a or "2211" in a
        total += 1
    return dict(yes=good, total=total, anywhere=fraction(Fraction(good, total)))


def main_example(seq):
    info = descriptions(seq)
    n = len(seq)
    assert n == 45 and info["positions"] == [[31, 32], [33, 34]]
    # 2! group orders times 2! orientations for each group times (45-3)
    # positions. Treating 41 other clauses as distinguishable cancels out.
    expected = [i for i, r in enumerate(seq, 1) if extract(*r, "strict")]
    used = [i for i in expected if len(set(extract(*seq[i - 1], "strict"))) == 2]

    def pattern(t):
        a, b, c = t
        return (len(a), a.startswith("و"), len(c), c[1:2] == "ا")

    indices = [i for i, r in enumerate(seq, 1) if pattern(r) == pattern(seq[30])]
    assert used == indices
    # Condition on which positions are available given this spelling. Randomize
    # only the labels of the 4 special clauses over all of these positions.
    ways = math.perm(len(indices), 4)
    yes = 8 * sum(all(x + j in indices for j in range(4)) for x in indices)
    return dict(
        **info,
        clauses=n,
        strict_positions=used,
        total_letters=sum(map(lambda r: len("".join(r)), seq)),
        clause_values=[val("".join(s)) for s in seq],
        clause_word_lengths=[list(map(len, s)) for s in seq],
        clauses_sha=h(" ".join(" ".join(s) for s in seq)),
        uniform=fraction(Fraction(8, n * (n - 1) * (n - 2))),
        shape_conditioned=fraction(Fraction(yes, ways)),
        blocks_12=odd_blocks(n, 0),
        blocks_23=odd_blocks(n, 1),
    )


def run(paths, brl):
    official = next(list(v[6]) for ids, v in parse(brl) if "534037040" in ids)
    start = official.index("ببقائه") + 40
    assert official[start + 135] == "وهبت"
    base = official[start : start + 135]
    seq = [tuple(base[j : j + 3]) for j in range(0, 135, 3)]
    exemplar = main_example(seq)
    buckets = {tag: {key: bucket() for key in GROUPS + ["seen"]} for tag in TAGS}
    stats = {
        q: {
            n: dict(all_counts=Counter(), kull=Counter(), max=0, examples=[]) for n in range(2, 7)
        }
        for q in GROUPS
    }
    triples = {q: defaultdict(Counter) for q in GROUPS}
    run_list = []
    for k, p, w in panels(*paths):
        if k == EX and p == 29:
            i = w.index("علا")
            assert w[i : i + 135] == base
            exemplar["inventory"] = [k, p, i + 1]
        series(k, p, w, stats, triples, run_list)
        if K in w:
            for j in range(len(w) - 5):
                if w[j + 1] != K:
                    continue
                for tag in ["strict", "bare", "long"]:
                    xy = extract(*w[j : j + 3], tag)
                    if xy is None or xy[0] == xy[1]:
                        continue
                    for name in [tag, "bare_both"] if tag == "bare" else [tag]:
                        check(buckets[name]["seen" if k == EX else k[:2]], w, j, name, *xy, k, p)
        for j in range(len(w) - 3):
            if len(w[j]) != 4 or w[j][0] != "و" or len(w[j + 1]) != 6:
                continue
            xy = extract(*w[j : j + 3], "the")
            if xy and xy[0] != xy[1]:
                check(buckets["the"]["seen" if k == EX else k[:2]], w, j, "the", *xy, k, p)
    assert "inventory" in exemplar
    for tag, books in buckets.items():
        for b in books.values():
            finish(b)
    return dict(
        note="1-based start of input in joined-waw paragraph. Seen is BH00155 only. Other stems excludes all four observed triples in either word. Near includes all wrong continuations differing by one edit (without spaces), or by 0–5 on valued letters. All equalities refer to written unvowelled forms. Conditions on clause position are diagnostics on a selected run. Positional counting includes unflanked centers, three-word analysis removes incomplete outer triples.",
        example=exemplar,
        forecasts=buckets,
        run_counts=stats,
        triple_groups=triples,
        all_kull=run_list,
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4]), sys.argv[5])
