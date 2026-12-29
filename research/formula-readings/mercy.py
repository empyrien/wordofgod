"""Ordered groups, following words and a frozen two-ending comparison.
python3 -B mercy.py RAW OLDER QURAN SIMPLE OUT PRIVATE
"""

import sys
from collections import Counter, defaultdict
from itertools import permutations
from math import comb
from pathlib import Path

from invocations import tag
from thirty import AUTHORS, FAST, KEY, corp, plain, write

PILOT = "BH08066"
NAMES = ["الرحمن الرحيم", "القادر المقتدر القدير", "العليم العلام العالم", "المحيط", "المجيب"]
GROUP = {word: str(i) for i, s in enumerate(NAMES, 1) for word in s.split()}
ENDINGS = {"ام": "العلام", "يم": "العليم"}


def exact(a, b, c, d):
    """One-sided Fisher exact, positive association. Rows and columns conditioned."""
    n = a + b + c + d
    if min(a + b, c + d, a + c, b + d) == 0:
        return ""
    x = sum(
        comb(a + c, r) * comb(b + d, a + b - r) for r in range(a, min(a + b, a + c) + 1)
    ) / comb(n, a + b)
    return f"{x:.10g}"


def continuations(w):
    assert [plain(w[i - 1]) for i in (33, 39, 48)] == ["الرحمن", "القدير", "العلام"]
    for method, options in [
        ("titles", [["المحيط"], ["المجيب"]]),
        ("verbs", ["احاط احاطت يحيط تحيط".split(), "اجاب اجابت يجيب تجيب".split()]),
        ("fast", [["الغالب"]]),
    ]:
        start = 48
        for n, v in enumerate(options):
            if start < 0:
                yield [method, n + 1, " ".join(v), "", "", "blocked", "", ""]
                continue
            stop = min(start + 19, len(w))
            hit = next(
                (
                    i
                    for i in range(start, stop)
                    if (w[i][1:] if w[i].startswith("و") else w[i]) in v
                ),
                -1,
            )
            yield [
                method,
                n + 1,
                " ".join(v),
                start + 1,
                stop,
                "match" if hit >= 0 else "miss",
                hit + 1 if hit >= 0 else "",
                w[hit] if hit >= 0 else "",
            ]
            start = hit + 1 if hit >= 0 else -1


def paths(w):
    hits = [(i, GROUP[v]) for i, u in enumerate(w) if (v := plain(u)) in GROUP]

    def more(k, at, order):
        if len(at) >= 3:
            yield order, at
        if len(at) == 5:
            return
        for j in range(k + 1, len(hits)):
            idx, cat = hits[j]
            if idx - at[-1] > 10:
                break
            if cat not in order:
                yield from more(j, at + (idx,), order + cat)

    for k, (i, cat) in enumerate(hits):
        yield from more(k, (i,), cat)


def evaluate(cases):
    for panel in [*AUTHORS, "PI", "all"]:
        group = defaultdict(set)
        for p, f, paragraph, at, s, _, _ in cases:
            if panel == "all" or (panel == "PI" and p[:2] in AUTHORS[:3]) or p[:2] == panel:
                group[s].add(f)
        vals = []
        for chars in permutations("12345"):
            pat = "".join(chars)
            any_start = []
            front = []
            for length in [3, 4, 5]:
                any_start.append(
                    len(set().union(*(group[pat[k : k + length]] for k in range(6 - length))))
                )
                front.append(len(group[pat[:length]]))
            best = max([0] + [i + 3 for i, u in enumerate(any_start) if u])
            vals.append([panel, pat, *any_start, *front, best])
        yield from vals


def observations(p, f, w, ref):
    for i, u in enumerate(w):
        name = plain(u)
        if name not in ENDINGS.values():
            continue
        for direction, step in [("before", -1), ("after", 1)]:
            positions = [i + step * j for j in range(1, 7) if 0 <= i + step * j < len(w)]
            j = next((k for k in positions if len(w[k]) >= 4 and w[k][-2:] in ENDINGS), -1)
            context = " ".join(w[k] for k in sorted(positions))
            cue = w[j][-2:] if j >= 0 else ""
            guess = ENDINGS.get(cue, "")
            yield (
                [
                    p,
                    f,
                    ref(i),
                    i + 1,
                    direction,
                    name,
                    cue,
                    abs(j - i) if j != -1 else "",
                    guess,
                    int(guess == name) if guess else "",
                    tag(context),
                ],
                [p, ref(i), i + 1, direction, name, context],
            )


def stats(sites):
    for panel in [*AUTHORS, "PI"]:
        for side in ["before", "after"]:
            subset = [
                r
                for r in sites
                if r[4] == side
                and (r[0][:2] == panel or (panel == "PI" and r[0][:2] in AUTHORS[:3]))
            ]
            for unit in ["site", "context", "family"]:
                kept = {}
                for row in subset:
                    if not row[6]:
                        continue
                    key = {"site": (row[0], row[3]), "context": row[-1], "family": row[1]}[unit]
                    kept.setdefault(key, row)
                tab = Counter((r[6], r[5][-2:]) for r in kept.values())
                a, b, c, d = (tab[i, j] for i in ENDINGS for j in ENDINGS)
                yield [
                    panel,
                    side,
                    unit,
                    len(subset),
                    len(kept),
                    a,
                    b,
                    c,
                    d,
                    a + d,
                    max(a + c, b + d),
                    exact(a, b, c, d),
                ]


def main(raw, older, quran, simple, out, priv):
    out.mkdir(parents=True, exist_ok=True)
    priv.mkdir(parents=True, exist_ok=True)
    close = []
    sites = []
    details = []
    contexts = []
    found = False
    for p, f, lang, w, ref in corp(raw, older, quran, simple):
        if p == PILOT:
            write(
                out,
                "mercy-next",
                "model rank words start stop result at form",
                list(continuations(w)),
            )
            found = True
        if p in (PILOT, KEY, FAST):
            continue
        for s, at in paths(w):
            v = [
                p,
                f,
                ref(at[0]),
                at[0] + 1,
                s,
                " ".join(str(i + 1) for i in at),
                " ".join(w[i] for i in at),
            ]
            close.append(v)
            contexts.append(
                v
                + [
                    " ".join(w[max(0, at[0] - 4) : at[-1] + 7]),
                    " ".join(w[i + 1] if i + 1 < len(w) else "∅" for i in at),
                ]
            )
        for entry, detail in observations(p, f, w, ref):
            sites.append(entry)
            details.append(detail)
    assert found
    cols = "work family paragraph start order indices forms"
    write(out, "mercy-hits", cols, sorted(close))
    write(priv, "mercy-context", cols + " context successors", sorted(contexts))
    write(
        out,
        "mercy-orders",
        "panel order three four five first3 first4 first5 best",
        list(evaluate(close)),
    )
    write(
        out,
        "mercy-endings",
        "work family paragraph at side truth cue distance prediction right digest",
        sorted(sites),
    )
    write(priv, "mercy-words", "work paragraph at side truth context", details)
    write(
        out,
        "mercy-rhyme",
        "panel side unit available eligible am_am am_im im_am im_im correct mode fisher",
        list(stats(sorted(sites))),
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
