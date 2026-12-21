"""Registered rearrangement of three radicals and two vowel letters.
Surface spelling only. In particular letter ي can itself be a radical.
"""

from collections import Counter, defaultdict
from itertools import permutations
import sys
from epistle_openings import ORDER
from letter_census import ABJD
from verbs import rows
from number_lookup import write

LETTERS = set(ABJD)
PERMS = list(permutations(range(3)))
SHAPES = {"C": "01ي2", "A": "0ا12", "D": "01ا2", "F": "0ي1و2"}
TESTS = {
    "C+": ("C", "F", 1),
    "A+": ("A", "F", 1),
    "D+": ("D", "F", 1),
    "F+": ("F", "C", 1),
    "F-": ("F", "C", -1),
    "F-A": ("F", "A", -1),
    "F-D": ("F", "D", -1),
}
SET = set(ORDER)


def generate(root, code):
    return "ال" + "".join(root[int(t)] if t.isdigit() else t for t in SHAPES[code])


def parse(token):
    if len(token) not in (6, 7) or not token.startswith("ال"):
        return {}
    word = token[2:]
    if not set(word) <= LETTERS:
        return {}
    d = {}
    for name, fmt in SHAPES.items():
        if len(fmt) == len(word) and all(c.isdigit() or c == t for t, c in zip(word, fmt)):
            stem = "".join(t for t, c in zip(word, fmt) if c.isdigit())
            assert generate(stem, name) == token
            d[name] = stem
    return d


def strip(t):
    return t[1:] if t.startswith("وال") else t


def preference(c):
    return sorted(c, key=lambda t: (-c[t], t))


def choose(pool, deduct, order):
    best = None
    count = 0
    for x in order:
        if pool[x] < count:
            break
        value = pool[x] - deduct[x]
        if value > count or (value == count and value > 0 and x < best):
            best, count = x, value
    return best


def tabulate(lists, keep_details=True):
    # (work,para,pos,source spell,actual,generated,root,preceding count,target has specified shape)
    glob = Counter()
    local = defaultdict(Counter)
    by_author = defaultdict(Counter)
    by_word = defaultdict(Counter)
    for (k, p, x, s, t, h, g, b, ok), n in lists.items():
        local[s][t] += n
        glob[t] += n
        by_author[k][t] += n
        by_word[k, s][t] += n
    lead = preference(glob)
    modes = {s: preference(u) for s, u in local.items()}
    # f_loo uses the same trigger word in all other works, or the overall distribution excluding the work.
    # f_type also excludes the trigger globally and the test work. No dropping the test record.
    body = {}
    no_type = {}
    fit = {}
    for k, sub in by_author.items():
        body[k] = choose(glob, sub, lead)
    res = defaultdict(Counter)
    exact = Counter()
    examples = []
    failed = []
    first = set()
    works = set()
    wins = set()
    for (k, p, x, s, t, h, g, b, ok), n in lists.items():
        works.add(k)
        if (k, s) not in fit:
            fit[k, s] = choose(local[s], by_word[k, s], modes[s]) or body[k]
            # For every candidate word remove the union of these two restrictions.
            a = local[s]
            b0 = by_author[k]
            overlap = by_word[k, s]
            best = None
            val = 0
            for z in lead:
                if glob[z] < val:
                    break
                cnt = glob[z] - a[z] - b0[z] + overlap[z]
                if cnt > val or (cnt > 0 and cnt == val and z < best):
                    val = cnt
                    best = z
            no_type[k, s] = best
        pred = fit[k, s]
        less = no_type[k, s]
        correct = t == h
        if correct:
            exact[s, h] += n
            wins.add(k)
        groups = ["all", "repeat" if len(set(g)) < 3 else "distinct_radicals"]
        if pred != h:
            groups.append("different_from_frequency")
        if ok:
            groups.append("target_shape_known")
        if s not in first:
            groups.append("first")
            first.add(s)
        for label in groups:
            c = res[label]
            q = 1 if label == "first" else n
            c["n"] += q
            c["fixed"] += int(correct) * q
            c["frequency"] += int(t == pred) * q
            c["fallback"] += int(t == less) * q
            c["frequency_called"] += int(bool(pred)) * q
            c["fallback_called"] += int(bool(less)) * q
        if keep_details and (ok or correct) and (correct or len(failed) < 45):
            v = dict(k=k, p=p, x=x, heard=s, actual=t, call=h, frequency=pred)
            (examples if correct else failed).append(v)
    return dict(
        tests=res,
        works=len(works),
        works_correct=len(wins),
        different_pairs=len(exact),
        top=exact.most_common(50),
        examples=examples,
        other_shapes=failed,
    )


def group(k):
    if k == ORDER[10]:
        return "11"
    return "other19" if k in SET else k[:2]


def run(paths, with_waw=False):
    counts = defaultdict(Counter)
    against = defaultdict(Counter)
    distance = defaultdict(Counter)
    shifts = defaultdict(Counter)
    all_counts = defaultdict(Counter)
    unscored = defaultdict(Counter)
    context = defaultdict(Counter)
    for _, k, p, words in rows(*paths):
        w = tuple(strip(s) for s in words) if with_waw else words
        if not any(s.startswith("ال") and len(s) in (6, 7) for s in w):
            continue
        stems = {j: s for j, t in enumerate(w) if (s := parse(t))}
        if not stems:
            continue
        part = group(k)
        aset = defaultdict(list)
        for j, m in stems.items():
            for t in m:
                aset[t].append(j)
        nxt = {
            t: {j: v[u + 1 if u + 1 < len(v) else 0] for u, j in enumerate(v)}
            for t, v in aset.items()
        }
        for name, (source, target, d) in TESTS.items():
            key = (part, name)
            for j in aset[source]:
                g = stems[j][source]
                h = generate(g, target)
                i = j + d
                if not 0 <= i < len(w):
                    unscored[key]["paragraph_edge"] += 1
                    continue
                ok = i in stems and target in stems[i]
                row = (k, p, j + 1, w[j], w[i], h, g, 0, ok)
                counts[key][row] += 1
                if k[:2] == "BB":
                    all_counts[name][row] += 1
                if ok:
                    rr = stems[i][target]
                    for q, perm in enumerate(PERMS):
                        against[key][q] += int(rr == "".join(g[y] for y in perm))
                    if len(aset[target]) > 1:
                        r = nxt[target][i]
                        shifts[key]["testable"] += 1
                        shifts[key]["actual"] += int(w[i] == h)
                        shifts[key]["shifted"] += int(w[r] == h)
                if d > 0 and source != "F":
                    for pos in range(max(j - 6, 0), min(j + 7, len(w))):
                        if pos == j:
                            continue
                        src = distance[key]
                        src["n." + str(pos - j)] += 1
                        if w[pos] == h:
                            src["found." + str(pos - j)] += 1
                if name == "F-":
                    # Can any earlier nearby root have furnished the next outer form?
                    ctx = context[part]
                    ctx["n"] += 1
                    for side, sgn in [("before", -1), ("after", 1)]:
                        for step in range(1, 7):
                            pos = j + sgn * step
                            if pos not in stems:
                                continue
                            candidates = [
                                a
                                for a, z in stems[pos].items()
                                if a in ("A", "C", "D") and z == g
                            ]
                            if candidates:
                                ctx[side + "." + str(step)] += 1
                                break
    out = defaultdict(dict)
    for part, code in sorted(set(counts) | set(unscored)):
        key = (part, code)
        out[part][code] = dict(
            result=tabulate(counts[key], code in ("F-", "C+") and not with_waw),
            matched_permutations=[against[key][j] for j in range(6)],
            next_available=shifts[key],
            distances=distance[key],
            edges=unscored[key],
        )
    out["BB_including_20"] = {m: dict(result=tabulate(v, False)) for m, v in all_counts.items()}
    return dict(summary=out, near=context)


if __name__ == "__main__":
    write(
        dict(
            names=SHAPES, tests=TESTS, literal=run(sys.argv[1:4]), joined=run(sys.argv[1:4], True)
        ),
        sys.argv[4],
    )
