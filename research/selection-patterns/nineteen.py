"""A prospective closure rule after the BH00084 observation, including six comparison panels."""

from collections import Counter, defaultdict
from math import gcd
from random import Random
from pathlib import Path
import sys

from birdsong import represent
from residue import OLDDIR, cuts
from sample_texts import firsts, lang, paras, records, source_map, table, tag, vocab, write

REPS = 9999
SEED = 281912
METHODS = ("grid", "address")
AUTHORS = ("BH", "BB", "AB")


def permitted(out):
    omit = {"BH00001", "BH02252", "BH00223", "BH00336"}
    omit.update(q["pin"] for name in ("targets", "pair-sites") for q in table(out, name))
    omit.update(
        q["target"]
        for name in ("first", "opus")
        for q in table(OLDDIR / (name + "-sample"), "targets")
    )
    return omit


def unique(block):
    options = cuts(block)
    tally = Counter(x[2] for x in options)
    return {v: (a, b, v) for a, b, v in options if tally[v] == 1}, len(options)


def closure(a, b, total=19):
    return gcd(a, b) * total - a - b


def reassignment(pools, required, obs, source, method):
    rng = Random(f"{SEED}/{source}/{method}")
    arms = [(pools[source, method, code], required[source, method, code]) for code in ("ar", "fa")]
    assert all(all(x > 0 for x in qs) and len(qs) <= len(vs) for vs, qs in arms)
    draws = Counter()
    for _ in range(REPS):
        score = sum(sum(c in row for c, row in zip(qs, rng.sample(vs, len(qs)))) for vs, qs in arms)
        draws[score] += 1
    above = sum(n for k, n in draws.items() if k > obs)
    equal = draws[obs]
    rate = (1 + above + equal) / (1 + REPS)
    count = sum(len(qs) for vs, qs in arms)
    expected = sum(k * n for k, n in draws.items()) / REPS
    return [source, method, count, obs, expected, above, equal, REPS, rate, min(1, 6 * rate)], draws


def twelves(seq):
    return {tuple(seq[k : k + 12]) for k in range(len(seq) - 11)}


def run(raw, out):
    forms, v = vocab(raw)
    old = permitted(out)
    src = source_map(raw, {"BH00084"})
    stops, words, surface = src["BH00084"]
    orig = twelves(words[stops[21] : stops[22]])
    tallies = Counter()
    spectrum = Counter()
    pools = defaultdict(list)
    wants = defaultdict(list)
    sample = []
    for source in AUTHORS:
        allowed = firsts(raw, source)
        for pin, family, _, ends, seq in records(raw, (source,)):
            if pin not in allowed:
                continue
            prior = "initial" if source == "BH" and pin not in old else "additional"
            in_case = family == "BH00084"
            for j, off, part in paras(ends, seq):
                if len(part) < 57:
                    continue
                norm = [forms[i] for i in part]
                code = lang(norm)
                if code not in ("ar", "fa"):
                    continue
                starts = [
                    i for i in range(len(norm) - 56) if norm[i] == "ان" and norm[i + 1] == "يا"
                ]
                for method, sites in (("grid", range(0, len(norm) - 56, 57)), ("address", starts)):
                    identity = source, method, code
                    group = (*identity, "case" if in_case else prior)
                    for i in sites:
                        tallies[group, "all"] += 1
                        triple = part[i : i + 57]
                        vals = [v[x] for x in triple]
                        if min(vals) < 1:
                            continue
                        tallies[group, "known"] += 1
                        third, n = unique(vals[38:])
                        if not in_case:
                            pools[identity].append(set(third))
                        left = cuts(vals[:19])
                        if len(left) != 1:
                            continue
                        right = cuts(vals[19:38])
                        if len(right) != 1:
                            continue
                        tallies[group, "two"] += 1
                        a, b = left[0][2], right[0][2]
                        u = gcd(a, b)
                        if n == 1:
                            tallies[group, "old"] += 1
                        if not in_case:
                            for target in range(5, 51):
                                c = target * u - a - b
                                if c in third:
                                    spectrum[source, method, target] += 1
                        need = closure(a, b)
                        if need <= 0:
                            continue
                        tallies[group, "positive"] += 1
                        if not in_case:
                            wants[identity].append(need)
                        if need not in third:
                            continue
                        segments = [left[0], right[0], third[need]]
                        strict = int(n == 1)
                        ratio = int(a == 7 * u and b == 4 * u and need == 8 * u)
                        exact = int(ratio and u == 209)
                        repeat = int(bool(orig & twelves(triple)))
                        four = ""
                        if i + 76 <= len(part):
                            nextblock = [v[x] for x in part[i + 57 : i + 76]]
                            if min(nextblock) > 0:
                                more, four_n = unique(nextblock)
                                four = int(9 * u in more)
                        for attr, ok in [
                            ("hit", 1),
                            ("strict", strict),
                            ("ratio", ratio),
                            ("full", exact),
                            ("copy", repeat),
                            ("four", int(ratio and four == 1)),
                        ]:
                            tallies[group, attr] += ok
                        first = off + i + 1
                        sample.append(
                            [
                                *group,
                                pin,
                                family,
                                j,
                                i + 1,
                                first,
                                u,
                                represent(segments),
                                strict,
                                ratio,
                                exact,
                                repeat,
                                four,
                                tag(f"nineteen/{pin}/{first}/{method}"),
                            ]
                        )
    labels = "author method lang pool"
    cols = "all known two old positive hit strict ratio full copy four"
    summary = [
        [*g, *[tallies[g, k] for k in cols.split()]]
        for g in sorted({key for key, label in tallies})
    ]
    write(out, "nineteen-summary", labels + " " + cols, summary)
    item_fields = (
        "pin family paragraph at first unit cuts strict ratio exact repeat fourth priority"
    )
    write(out, "nineteen-sites", labels + " " + item_fields, sorted(sample))
    assert (
        sum(r[4] for r in summary if r[0] == "BH" and r[1] == "grid" and r[3] != "additional")
        == 31222
    )
    assert (
        sum(r[7] for r in summary if r[0] == "BH" and r[1] == "grid" and r[3] != "additional")
        == 529
    )
    hist = []
    tests = []
    context = []
    for mode in METHODS:
        for author in AUTHORS:
            print(author, mode, flush=True)
            obs = spectrum[author, mode, 19]
            assert obs == sum(r[0] == author and r[1] == mode and r[3] != "case" for r in sample)
            test, draws = reassignment(pools, wants, obs, author, mode)
            print(test, flush=True)
            tests.append(test)
            hist.extend([[author, mode, k, v] for k, v in sorted(draws.items())])
            context.extend([[author, mode, k, spectrum[author, mode, k]] for k in range(5, 51)])
    write(
        out,
        "nineteen-test",
        "author method positive found expected above ties draws plus_one adjusted",
        tests,
    )
    write(out, "nineteen-draws", "author method hits times", hist)
    write(out, "nineteen-totals", "author method total hits", context)
    rem = []
    selected = set()
    for m in METHODS:
        for s in AUTHORS:
            available = [
                r for r in sample if r[0] == s and r[1] == m and r[3] != "case" and not r[14]
            ]
            n = 0
            for r in sorted(available, key=lambda z: (-z[13], -z[12], -z[11], z[-1])):
                if r[5] in selected:
                    continue
                n += 1
                selected.add(r[5])
                rem.append([f"N{s}{m[0]}{n}", *r])
                if n == 4:
                    break
    write(out, "nineteen-chosen", "item " + labels + " " + item_fields, rem)
    print("Selected", len(rem))


if __name__ == "__main__":
    run(*map(Path, sys.argv[1:3]))
