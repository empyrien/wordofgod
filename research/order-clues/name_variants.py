"""Small differences around paired name forms. See three-name-readings-plan.md.

One edit means a single letter insertion, subtraction or substitution.
The additional undotted approximation is deliberately coarse. It is applied
to the source words, the pattern, all three radicals, and the target.
"""

from collections import Counter, defaultdict
from functools import lru_cache
import sys
from itertools import permutations
from radical_context import STR, CFG, BASIC, EXTRA, parse, build, clean, LETTERS
from name_readings import near, apart, labib
from epistle_openings import ORDER
from number_lookup import write
from verbs import rows

FAMILIES = ("بتثني", "جحخ", "دذ", "رز", "سش", "صض", "طظ", "عغ", "فق")
DOTS = str.maketrans({a: b[0] for b in FAMILIES for a in b})
ORDERS = ["".join(p) for p in permutations("012")]
NAMES = set(ORDER)
SKETCH = {k: v.translate(DOTS) for k, v in STR.items()}


@lru_cache(180000)
def marked(w):
    return tuple((m, f, g) for m, f, g in parse(w) if f != "F")


@lru_cache(180000)
def sketch(w):
    if not 4 <= len(w) <= 8 or not set(w) <= LETTERS:
        return ()
    options = []
    for code, (a, b) in CFG.items():
        if not w.startswith(a) or not w.endswith(b):
            continue
        part = w[len(a) : len(w) - len(b)]
        for typ, patt in SKETCH.items():
            if typ == "F" or len(part) != len(patt):
                continue
            if all(c.isdigit() or c == q for c, q in zip(patt, part)):
                options.append((code, typ, "".join(t for c, t in zip(patt, part) if c.isdigit())))
    return tuple(options)


def queries(w, approx):
    forms = sketch if approx else marked
    roots = {}
    for i, t in enumerate(w):
        if not 4 <= len(t) <= 8:
            continue
        for code, f, g in forms(t):
            friends = roots.setdefault((code, g), [])
            here = f in BASIC
            if not here and f not in EXTRA:
                continue
            for j, x in reversed(friends):
                if i - j > 5:
                    break
                if ((x in BASIC) != here) and w[i] != w[j]:
                    yield j, i, code, g, x + f if not here else f + x, x + f
            friends.append((i, f))


def grade(a, b):
    return 2 if a == b else int(near(a, b))


def scan(samples, drop, approx):
    measures = defaultdict(Counter)
    details = []
    seen = set()
    for label, k, n, words in samples:
        w = tuple(clean(t) for t in words) if drop else words
        if approx:
            w = tuple(t.translate(DOTS) for t in w)
        for i, j, mode, g, family, order in queries(w, approx):
            for tag in ("any", "DI" if family == "DI" else "other"):
                ix = (k, n, i, j, mode, g, tag)
                if ix in seen:
                    continue
                seen.add(ix)
                cand = range(max(0, j - 5), min(i + 6, len(w)))
                targets = [p for p in cand if p != i and p != j]
                if not targets:
                    continue
                r = measures[label + "." + mode + "." + tag]
                r["nearby_pairs"] += 1
                primary = j == i + 1 and j + 1 < len(w)
                if primary:
                    r["adjacent_pairs"] += 1
                directed = primary and order == "DI"
                if directed:
                    r["DI_directed_pairs"] += 1
                actual = None
                for z in ORDERS:
                    trial = build(mode, "".join(g[int(h)] for h in z), "F")
                    if approx:
                        trial = trial.translate(DOTS)
                    if z == "012":
                        actual = trial
                    same = trial == actual
                    result = [(p, grade(trial, w[p])) for p in targets]
                    best = max(t for _, t in result)
                    step = grade(trial, w[j + 1]) if primary else -1
                    for group, value in [
                        ("nearby", best),
                        ("adjacent", step),
                        ("DI_directed", step if directed else -1),
                    ]:
                        if value < 0:
                            continue
                        if same:
                            r[group + "." + z + ".ties"] += 1
                        if value:
                            r[group + "." + z + (".exact" if value == 2 else ".one")] += 1
                    if z != "012" or tag == "any":
                        continue
                    if (
                        best == 2
                        or step > 0
                        or (directed and not approx)
                        or (family == "DI" and best)
                    ):
                        details.append(
                            dict(
                                label=label,
                                k=k,
                                n=n,
                                i=i + 1,
                                j=j + 1,
                                mode=mode,
                                order=order,
                                pair=[words[i], words[j]],
                                forecast=trial,
                                actual=words[j + 1] if primary else None,
                                forward=step,
                                matches=[[p + 1, words[p], a] for p, a in result if a],
                            )
                        )
    return dict(groups=dict(sorted(measures.items())), samples=details)


def sources(paths, pdf):
    for _, k, n, w in rows(*paths):
        yield "series" if k in NAMES else k[:2], k, n, w
    for i, w in labib(pdf):
        yield "Labib", "L" + str(i), 1, apart(w)


if __name__ == "__main__":
    out = {}
    for name, drop, approx in (
        ("main", False, False),
        ("allow_waw", True, False),
        ("sketch", False, True),
    ):
        print(name, flush=True)
        out[name] = scan(sources(sys.argv[1:4], sys.argv[4]), drop, approx)
    write(dict(families=FAMILIES, results=out), sys.argv[5])
