"""Recount 114|126|311 after establishing that spacing of kull shay' varies.
The first search tested joined waw with the word spaces of PI. Preserve that
baseline. Re-segment the whole corpus under each alternate policy. No skipping.
"""

import sys, re
from collections import Counter, defaultdict
from itertools import permutations
from positions import val
from number_lookup import write
from end361 import panels, collected, hexid, qrows
from kawthar import load

Q = "لم يلد ولم يولد ولم يكن له كفوا احد".split()
B = "باقيا بعد كل شيء".split()
READINGS = ["source", "space", "word"]
TITLE = "BB00003"
R = re.compile(r"(?<!\S)([وفلبك]{0,2})كل *(شيي ?ء|شي ?ء|شيئ|شئ|شيي|شي)(?=\s|$)")
FIND = re.compile(
    r"(?<!\S)([وف]?)(ال)?باقي([اة]?)(?: +)(?:بعد|قبل) +كل *(?:شيي ?ء|شي ?ء|شيئ|شئ|شيي|شي)(?=\s|$)"
)


def reword(w, rule):
    if rule == "source":
        return w
    if rule == "space":
        # Split all attached instances. Explicitly preserve *every* letter.
        return R.sub(lambda m: m[1] + "كل " + m[2].replace(" ", ""), " ".join(w)).split()
    assert rule == "word"
    return R.sub(lambda m: m[1] + "كل شيء", " ".join(w)).split()


def blocks(paths, rule):
    for k, i, w in panels(*paths):
        yield k, i, reword(w, rule)


def requested():
    labels = defaultdict(list)
    for s in (120, 126):
        q = (66, 13, 66, 134, 114, s, 311)
        for r in (q, q[:2] + q[3:]):
            for i in range(len(r) - 2):
                labels[r[i : i + 3]].append(f"units.{len(r)}.{s}.{i + 1}")
        for y in ((114, s, 311), (114, s - 50, 50, 311)):
            for i, p in enumerate(permutations(y)):
                labels[p].append(f"orders.{len(p)}.{s}.{i}")
    return dict(labels)


def name(x):
    return "-".join(map(str, x))


REQUESTS = requested()


def index():
    states = defaultdict(dict)
    for q in REQUESTS:
        for j, t in enumerate(q):
            states[q[:j]][t] = q[: j + 1]
    table = {}
    for st, opts in states.items():
        tr = defaultdict(list)
        for t, n in opts.items():
            for d in range(-5, 6):
                tr[t + d].append((n, d))
        table[st] = (max(tr), dict(tr))
    return table


LOOKUP = index()


def contiguous(w):
    weights = [val(x) for x in w]
    n = len(w)

    def advance(st, start, delta, cuts):
        cap, table = LOOKUP[st]
        total = 0
        for j in range(start, n):
            if weights[j] <= 0:
                break
            total += weights[j]
            if total > cap:
                break
            for new, err in table.get(total, ()):
                new_cuts = cuts + (j + 1,)
                diff = delta + (err,)
                if new in REQUESTS:
                    yield new, new_cuts, diff
                if new in LOOKUP:
                    yield from advance(new, j + 1, diff, new_cuts)

    for i in range(n - 2):
        if 0 < weights[i] <= 316:
            yield from advance((), i, (), (i,))


def reconfirm(w):
    # Independently rerun the main triple at zero error. With positive weights,
    # a cumulative threshold has at most one endpoint per starting position.
    prefix = 0
    starts = {0: 0}
    for i, b in enumerate(w):
        v = val(b)
        if v <= 0:
            prefix = 0
            starts = {0: i + 1}
            continue
        prefix += v
        starts[prefix] = i + 1
        if prefix - 551 in starts and prefix - 437 in starts and prefix - 311 in starts:
            yield (starts[prefix - 551], starts[prefix - 437], starts[prefix - 311], i + 1)


def empty():
    return dict(
        groups=0,
        words=0,
        counts=defaultdict(Counter),
        different=defaultdict(set),
        cases=[],
        near=[],
        formulae=[],
        prefix=Counter(),
        before=Counter(),
        near_before=[],
        anchors=Counter(),
        after_count=Counter(),
        fixed_windows=0,
        close_fixed=Counter(),
        spans=defaultdict(Counter),
    )


def equal(words):
    t = "".join(words)
    return "quote" if t == "".join(Q) else "formula" if t == "".join(B) else "other"


def observe(d, k, w, ends, at):
    d["groups"] += len(ends)
    d["words"] += len(w)
    best = {}
    goal = (114, 126, 311)
    ref = (114, 76, 50, 311)
    triples = []
    for q, cuts, delta in contiguous(w):
        a, b = cuts[0], cuts[-1]
        dist = max(map(abs, delta))
        r = (q, a, b)
        item = (dist, sum(map(abs, delta)), cuts, delta)
        if r not in best or best[r] > item:
            best[r] = item
        if dist == 0 and q == goal:
            triples.append(cuts)
    independently = list(reconfirm(w))
    assert triples == independently, (k, triples, independently)
    for (q, a, b), (dist, _, cuts, delta) in best.items():
        start, stop = at(a), at(b - 1)
        p = name(q)
        local = start[0] == stop[0]
        tag = "within" if local else "cross"
        suffix = equal(w[a:b])
        key = hexid(w[a:b])
        d["counts"][p][(tag, dist)] += 1
        if not dist:
            d["different"][p].add(key)
            d["spans"][p][suffix] += 1
            if q in (goal, ref) or suffix != "quote":
                d["cases"].append(
                    [p, k, start, stop, [v - u for u, v in zip(cuts, cuts[1:])], key, suffix]
                )
        if q == ref and dist and local:
            if b == a + 4:
                d["close_fixed"][dist] += 1
            if dist <= 2 or (q == ref and b == a + 4):
                d["near"].append([k, start, stop, delta, key])
        if dist == 0 and q == ref and b == a + 4 and local:
            d["close_fixed"][0] += 1
    prev = 0
    for stop in ends:
        d["fixed_windows"] += max(0, stop - prev - 3)
        for j in range(prev, stop):
            if w[j] == "شيء":
                d["anchors"]["thing"] += 1
            if j + 1 < stop and w[j] == "كل" and w[j + 1] == "شيء":
                d["anchors"]["all"] += 1
            if j + 2 >= stop or w[j] not in ("بعد", "قبل"):
                continue
            if w[j + 1] != "كل" or w[j + 2] != "شيء":
                continue
            tag = "before" if w[j] == "قبل" else "prefix"
            d["anchors"][tag] += 1
            if j == prev:
                continue
            word = w[j - 1]
            d[tag][word] += 1
            v = val(word)
            if tag == "prefix" and abs(v - 114) <= 5:
                d["near_before"].append([k, at(j - 1), word, v - 114])
            if tag == "prefix":
                d["after_count"][v] += 1
        prev = stop


def pack(d):
    b = d.pop("counts")
    z = d.pop("different")
    a = d.pop("spans")
    out = {}
    for p, c in b.items():
        out[p] = dict(
            within=[c[("within", i)] for i in range(6)],
            across=[c[("cross", i)] for i in range(6)],
            exact=a[p],
            distinct=len(z[p]),
        )
    d["sequences"] = out
    for x in ["prefix", "before"]:
        top = d[x]
        d[x] = dict(
            distinct=len(top),
            n=sum(top.values()),
            top=top.most_common(20),
            exact=top["باقيا"],
            class114=sum(m for t, m in top.items() if val(t) == 114),
        )
    return d


def forms(paths):
    out = defaultdict(list)
    for k, p, w in panels(*paths):
        s = " ".join(w)
        for m in FIND.finditer(s):
            out[m[0]].append([k, p, s[: m.start()].count(" ") + 1])
    return out


def run(main, uth, full, *paths):
    d = {
        "orders": {name(k): v for k, v in REQUESTS.items()},
        "form_variants": forms(paths),
        "detail": "Per-work search. Bins are the smallest maximum absolute error per unit, from 0 to 5. Across spans cross at least one paragraph or verse break, within spans do not. Only exact values score. A case lists query, record, first and last [unit, word], number of words per unit, normalized SHA256 prefix and relationship to the two observed phrases. Coordinates follow the specified spacing. Absent queries are zero.",
    }
    for f, p, kind in [(main, full, "simple"), (uth, uth, "uthmani")]:
        q, _ = load(f, p, kind)
        m = empty()
        for k, w, e, at in collected(qrows(q)):
            observe(m, k, w, e, at)
        d[kind] = pack(m)
    for rule in READINGS:
        sets = defaultdict(empty)
        for k, w, ends, at in collected(blocks(paths, rule)):
            observe(sets[k[:2]], k, w, ends, at)
        d[rule] = {k: pack(z) for k, z in sets.items()}
        print(
            rule,
            {
                k: z["sequences"].get("114-126-311", {}).get("exact", {})
                for k, z in d[rule].items()
            },
        )
    raw = d["source"]
    assert raw["BB"]["sequences"]["114-126-311"]["within"][0] == 11
    assert raw["BH"]["sequences"]["114-126-311"]["within"][0] == 0
    return d


if __name__ == "__main__":
    write(run(*sys.argv[1:7]), sys.argv[7])
