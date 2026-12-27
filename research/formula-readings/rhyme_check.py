"""Tests of manuscript and paragraph sensitivity. Third pair and complete successor streams.
python3 -B rhyme_check.py RAW OLDER QURAN SIMPLE OUT PRIVATE
"""

import sys
from collections import Counter, defaultdict
from pathlib import Path

from invocations import tag
from mercy import FAST, KEY, PILOT, exact
from rhyme import INDEX, PAIRS, cases, cell, conditional, votes
from thirty import corp, plain, rows, write

CHECK = "BH06574"
THIRD = {"ير": "القدير", "در": "المقتدر"}


def oldest(c):
    values = {}
    for r in sorted(c):
        values.setdefault(r.family, r)
    return list(values.values())


def extra(w, i, ref, r):
    labels = PAIRS[r.bank]

    def ok(d):
        return d <= i and ref(i - d) == r.paragraph

    def get(a, b):
        for d in range(a, b + 1):
            if not ok(d):
                break
            u = w[i - d]
            if len(u) >= 4 and u[-2:] in labels:
                if plain(u) in labels.values():
                    return "", 0
                return u[-2:], d
        return "", 0

    # If cue would be a target name itself, omit it without moving farther back.
    cue, j = get(2, 6)
    assert not cue or (j == r.distance2 and cue == r.cue)
    far, k = get(7, 11)
    p2 = tag(" ".join(w[i - 2 : i])) if ok(2) else ""
    p3 = tag(" ".join(w[i - 3 : i])) if ok(3) else ""
    return cue, j, far, k, p2, p3


def rigorous(pop, cond):
    bank = pop[0].bank
    labels = PAIRS[bank]
    stats = []
    controls = []
    for stop in ["full", "omit"]:
        strict = [r for r in pop if (stop == "full" or r.work != CHECK) and cond[r][0]]
        fixed = [r for r in strict if r.neighbor == "العزيز"]
        for unit, seq in [("sites", fixed), ("family", oldest(fixed))]:
            for width in range(1, 4):
                strata = defaultdict(list)
                for r in seq:
                    k = r.neighbor if width == 1 else cond[r][width + 2]
                    if k:
                        strata[k].append(r)
                dt = [cell(g, bank) for g in strata.values()]
                a, b, c, d = cell(seq, bank)
                stats.append(
                    [
                        bank,
                        stop,
                        unit,
                        len(seq),
                        a,
                        b,
                        c,
                        d,
                        a + d,
                        max(a + c, b + d),
                        width,
                        len(strata),
                        sum(map(len, strata.values())),
                        *conditional(dt),
                    ]
                )
            h = Counter()
            vals = Counter()
            for r in seq:
                b, g, *_ = votes(strict, r, "family")
                h[int(b == r.truth), int(g == r.truth)] += 1
                if cond[r][2]:
                    vals[int(labels[r.cue] == r.truth), int(labels[cond[r][2]] == r.truth)] += 1
            controls.append(
                [
                    bank,
                    stop,
                    unit,
                    len(seq),
                    h[1, 1] + h[1, 0],
                    h[1, 1] + h[0, 1],
                    h[0, 1],
                    h[1, 0],
                    sum(vals.values()),
                    vals[1, 1],
                    vals[1, 0],
                    vals[0, 1],
                    vals[0, 0],
                ]
            )
    return stats, controls


def main(raw, older, quran, simple, out, priv):
    PAIRS["power"] = THIRD
    INDEX.update({u: "power" for u in THIRD.values()})
    subjects = defaultdict(list)
    extras = {}
    detail = []
    succ = {}
    for p, f, l, w, ref in corp(raw, older, quran, simple):
        if p in (PILOT, KEY, FAST):
            continue
        for r, note in cases(p, f, w, ref):
            if r.side != "before" or not r.cue:
                continue
            i = r.at - 1
            succ[r] = w[i + 1] if i + 1 < len(w) else "∅"
            subjects[p[:2], r.bank].append(r)
            if p.startswith("BH"):
                extras[r] = extra(w, i, ref, r)
                detail.append(
                    [p, r.paragraph, r.at, r.bank, r.truth, r.neighbor, r.cue, note[-1], *extras[r]]
                )
    logs = []
    diffs = defaultdict(list)
    targets = []
    strata = []
    controls = []
    for (panel, bank), c in sorted(subjects.items()):
        c.sort()
        if panel == "BH":
            results, abl = rigorous(c, extras)
            strata.extend(results)
            controls.extend(abl)
        forecasts = {r: votes(c, r, "family") for r in c}
        for r in c:
            b, g, _, n, m, good, new = forecasts[r]
            if b != g:
                diffs[r.work].append((r.at, r.bank, r.paragraph, b, g, succ[r]))
            if panel == "BH":
                logs.append(
                    [
                        bank,
                        r.work,
                        r.family,
                        r.paragraph,
                        r.at,
                        r.neighbor,
                        r.cue,
                        r.distance2,
                        r.truth,
                        b,
                        g,
                        good,
                        new,
                        *extras[r],
                    ]
                )
        for group in ("all", "aziz", "rest"):
            test = [r for r in c if group == "all" or (r.neighbor == "العزيز") == (group == "aziz")]
            if panel != "BH" and group != "all":
                continue
            a, b, d, e = cell(test, bank)
            profile = Counter()
            fam = Counter()
            for r in test:
                x, y = forecasts[r][-2:]
                profile[x, y] += 1
                fam[r.family] += y - x
            targets.append(
                [
                    panel,
                    bank,
                    group,
                    len(test),
                    len(fam),
                    a,
                    b,
                    d,
                    e,
                    exact(a, b, d, e),
                    profile[1, 1] + profile[1, 0],
                    profile[1, 1] + profile[0, 1],
                    profile[0, 1],
                    profile[1, 0],
                    sum(i > 0 for i in fam.values()),
                    sum(i < 0 for i in fam.values()),
                ]
            )
    write(
        out,
        "end-sensitivity",
        "pair exclude unit n aa ab ba bb correct mode width strata usable changing variable tail",
        strata,
    )
    write(
        out,
        "end-controls",
        "pair exclude unit n old new gains losses paired both closer farther neither",
        controls,
    )
    write(
        out,
        "end-votes",
        "pair work family paragraph at neighbor cue distance truth baseline guess old new strict gap far offset two three",
        logs,
    )
    write(
        priv,
        "end-context",
        "work paragraph at pair truth neighbor cue left strict gap far offset two three",
        detail,
    )
    write(
        out,
        "end-totals",
        "panel pair region sites families aa ab ba bb fisher baseline guess gain loss better worse",
        targets,
    )
    # Verify original family-excluded predictions for both earlier pairs.
    old = {
        (r["work"], int(r["at"])): (r["baseline"], r["guess"])
        for r in rows(out, "rhyme-votes")
        if r["side"] == "before" and r["exclude"] == "family"
    }
    assert old == {(r[1], r[4]): (r[9], r[10]) for r in logs if r[0] != "power"}
    lengths = []
    readings = []
    for p, z in sorted(diffs.items()):
        z = sorted(z)
        stream = " ".join(v[-1] for v in z)
        lengths.append(
            [p, len(z), sum(v[-1] != "∅" for v in z), " ".join(str(r[0]) for r in z), tag(stream)]
        )
        readings.append([p, stream])
    write(out, "end-lengths", "work opportunities present positions digest", lengths)
    write(priv, "end-words", "work sequence", readings)


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
