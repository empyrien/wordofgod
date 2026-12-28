"""Measure the omitted intervals in editors' masks. Separately choose unique cuts."""

import sys
from collections import Counter, defaultdict
from pathlib import Path
from statistics import mean

from blind import pack, results, shuffled, string
from edits import orbit, pairs
from patterns import LABELS
from sample_texts import firsts, lang, paras, records, source_map, table, tag, vocab, write
from strips import reference

OLDDIR = Path(__file__).resolve().parents[1] / "number-readings"
ARMS = (("main", 0), ("minus", -1), ("plus", 1))


def sums(seq, pattern):
    x = 0
    totals = []
    for g, n in pattern:
        gap = seq[x : x + g]
        totals.append(sum(gap) if len(gap) == g and min(gap) > 0 else -1)
        x += g + n
    return tuple(totals)


def editor(raw, out):
    _, v = vocab(raw)
    targets = {r["id"]: r for r in table(out, "targets")}
    src = source_map(raw, {t["pin"] for t in targets.values()})
    detail = []
    by = defaultdict(list)
    for study in LABELS:
        decision = results(out, study)
        for r in table(out, study + "-choices"):
            t = r["target"]
            key = r["item"]
            row = targets[t]
            at = int(row["offset"])
            seq = [v[w] for w in src[row["pin"]][1][at : at + 38]]
            primary = pairs(r["edit"])
            a = sums(seq, primary)
            b = [sums(seq, z) for z in orbit(primary) if z != primary]
            approved = decision[key, "edit"]["pass"]
            for mod in (5, 9, 19, 95, 361):

                def hits(g):
                    return sum(x > 0 and x % mod == 0 for x in g)

                observed = hits(a)
                comp = [hits(z) for z in b]
                detail.append(
                    [key, t, approved, mod, *a, observed, len(b), sum(comp), comp.count(3)]
                )
                if approved and b:
                    by[mod, t].append(
                        [observed, mean(comp), int(observed == 3), comp.count(3) / len(comp)]
                    )
    write(
        out,
        "retained-sums",
        "item target approved divisor gap1 gap2 gap3 unchanged alternatives total all3",
        detail,
    )
    summary = []
    for mod in (5, 9, 19, 95, 361):
        sites = [v for (m, t), v in by.items() if m == mod]
        assert sites
        per = [list(map(mean, zip(*vs))) for vs in sites]
        summary.append(
            [
                mod,
                len(sites),
                sum(map(len, sites)),
                sum(v[0] for pp in sites for v in pp),
                sum(v[2] for pp in sites for v in pp),
                *map(mean, zip(*per)),
            ]
        )
    write(
        out,
        "residue-edits",
        "divisor targets edits preserved all3 mean mean_other rate_3 rate_other",
        summary,
    )
    print(summary)


def cuts(q):
    # Zero-based stop excluded. Keep at least five words at both ends.
    assert len(q) == 19
    options = []
    for a in range(5, 14):
        s = 0
        for b in range(a, 14):
            s += q[b]
            if s > 0 and s % 19 == 0:
                options.append((a, b + 1, s))
    return options


def score(part, a, b, reference):
    duos, trios = reference
    return (
        int((part[a - 1], part[b]) in duos)
        + int((part[a - 2], part[a - 1], part[b]) in trios)
        + int((part[a - 1], part[b], part[b + 1]) in trios)
    )


def positions(spec, shift):
    full = []
    for i, (lo, hi, n) in enumerate(spec):
        full.extend(19 * i + t + 1 for t in range(19) if not lo + shift <= t < hi + shift)
    return tuple(full)


def eligible(raw, out, private):
    forms, v = vocab(raw)
    omit = {"BH00001", "BH02252", "BH00223", "BH00336"}
    omit.update(row["pin"] for name in ("targets", "pair-sites") for row in table(out, name))
    omit.update(
        row["target"]
        for f in ("first", "opus")
        for row in table(OLDDIR / (f + "-sample"), "targets")
    )
    allowed = firsts(raw, "BH") - omit
    census = Counter()
    hist = Counter()
    by = defaultdict(list)
    sites = []
    choices = []
    ref = reference(raw)
    for pin, f, _, ends, seq in records(raw, ("BH",)):
        if pin not in allowed:
            continue
        for j, start, par in paras(ends, seq):
            if len(par) < 57:
                continue
            language = lang([forms[i] for i in par])
            if language not in ("ar", "fa"):
                continue
            for k in range(0, len(par) - 56, 57):
                census[language, "all"] += 1
                group = par[k : k + 57]
                amounts = [v[i] for i in group]
                if min(amounts) <= 0:
                    continue
                census[language, "known"] += 1
                blocks = [cuts(amounts[i : i + 19]) for i in (0, 19, 38)]
                for col, b in enumerate(blocks, 1):
                    hist[language, col, len(b)] += 1
                if not all(len(b) == 1 for b in blocks):
                    continue
                census[language, "unique"] += 1
                pattern = [b[0] for b in blocks]
                scores = []
                for arm, delta in ARMS:
                    s = sum(
                        score(group[19 * i : 19 * (i + 1)], a + delta, b + delta, ref)
                        for i, (a, b, n) in enumerate(pattern)
                    )
                    scores.append(s)
                by[language, pin].append((2 * scores[0] - scores[1] - scores[2]) / 2)
                priority = tag(f"residue/{pin}/{j}/{k + 1}")
                desc = string(v for a, b, n in pattern for v in (a + 1, b, n))
                sites.append([pin, j, k + 1, start + k + 1, language, desc, *scores, priority])
                choices.append((priority, pin, language, start + k, pattern))
    write(
        out,
        "residue-groups",
        "pin paragraph pos first lang cuts main minus plus priority",
        sorted(sites),
    )
    write(
        out,
        "residue-frequency",
        "lang block solutions count",
        [[*k, hist[k]] for k in sorted(hist)],
    )
    checks = []
    for label in ("ar", "fa", "both"):
        # A record containing both languages still gets only one vote in the pooled comparison.
        pooled = defaultdict(list)
        for (language, pin), v in by.items():
            if label in (language, "both"):
                pooled[pin].extend(v)
        means = [mean(v) for v in pooled.values()]
        pool = [k for k in ("ar", "fa") if label in (k, "both")]
        checks.append(
            [
                label,
                *[sum(census[k, group] for k in pool) for group in ("all", "known", "unique")],
                len(means),
                sum(m > 0 for m in means),
                sum(m == 0 for m in means),
                sum(m < 0 for m in means),
                mean(means) if means else "",
            ]
        )
    write(
        out, "residue-summary", "lang groups known unique records better equal worse mean", checks
    )
    write(
        out,
        "residue-records",
        "lang pin groups advantage",
        [[*k, len(by[k]), mean(by[k])] for k in sorted(by)],
    )
    print(checks, flush=True)
    bylang = Counter()
    used = set()
    sample = []
    both = defaultdict(list)
    for digest, p, language, start, pattern in sorted(choices):
        if p in used or bylang[language] >= 6:
            continue
        used.add(p)
        bylang[language] += 1
        item = f"{language}{bylang[language]}"
        sample.append((item, p, start + 1, digest))
        options = {arm: positions(pattern, d) for arm, d in ARMS}
        early = positions(pattern[:2], 0)
        later = options["main"][len(early) :]
        options["random"] = shuffled(early, item + "/open") + shuffled(later, item + "/end")
        options["prose"] = tuple(range(1, len(options["main"]) + 1))
        for name, cap in (("cutshort", len(early)), ("cutlong", len(options["main"]))):
            for arm, indices in options.items():
                both[name].append((item, item, arm, p, tuple(start + i for i in indices[:cap])))
    write(out, "residue-sample", "item pin first priority", sample)
    for name, items in both.items():
        pack(raw, out, private, name, items, 6)


if __name__ == "__main__":
    if sys.argv[1] == "editor":
        editor(*map(Path, sys.argv[2:4]))
    else:
        eligible(*map(Path, sys.argv[1:4]))
