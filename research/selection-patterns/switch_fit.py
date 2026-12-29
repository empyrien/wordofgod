"""Infer every necessary state transition, without advancing beyond the edited position."""

import sys
from collections import Counter, defaultdict
from pathlib import Path
from random import Random
from statistics import mean

from blind import results, string
from edits import expand, orbit, pairs
from patterns import LABELS
from sample_texts import source_map, table, tag, vocab, write

REPEATS = 9999
SEED = 812919
BITS = 38
CALIBRATION = sum(1 << x for x in (0, 5, 9, 20, 23, 33))


def states(amounts):
    total = 0
    for value in amounts:
        if value <= 0:
            break
        total += value
        yield total % 19


def cell(remainder, keep):
    return 1 << (remainder + 19 * int(keep))


def names(bits):
    return tuple(string(x for x in range(19) if cell(x, s) & bits) for s in (False, True))


def constraints(residues, keep, final):
    """Return mandatory switches and stays. Their intersection consists of conflicts."""
    if len(residues) < len(keep):
        return None
    assert not keep[0]
    flip = hold = 0
    for r, s, t in zip(residues, keep, keep[1:] + (final,)):
        b = cell(r, s)
        if s != t:
            flip |= b
        else:
            hold |= b
    return flip, hold


def infer(residues, pattern):
    mask = tuple(s for g, n in pattern for s in (False,) * g + (True,) * n)
    return constraints(residues, mask, False)


def valid(x):
    return x is not None and not (x[0] & x[1])


def apply(residues, flips):
    state = False
    for r in residues:
        nxt = not state if cell(r, state) & flips else state
        yield state, nxt
        state = nxt


def calibration(residues):
    seq = tuple(apply(residues, CALIBRATION))
    if not seq:
        return [0, 0, BITS, 0, "", ""]
    mask = tuple(x for x, z in seq)
    end = seq[-1][1]
    flip, hold = constraints(residues, mask, end)
    assert flip & hold == 0 and flip & CALIBRATION == flip and not hold & CALIBRATION
    assert tuple(apply(residues, flip)) == seq
    seen = flip | hold
    return [len(seq), seen.bit_count(), BITS - seen.bit_count(), flip.bit_count(), *names(flip)]


def reachable(trials):
    # Fit membership is equivalent to satisfying every required switch and stay.
    tables = {q[0] for t, q in trials if valid(q)}
    return {
        f: {t for t, q in trials if valid(q) and f & q[0] == q[0] and not f & q[1]} for f in tables
    }


def bestscore(trials):
    values = [(t, q) for t, q in trials if valid(q)]
    return max((len(s) for s in reachable(values).values()), default=0)


def choose(out, training, observed):
    supports = reachable(observed)
    sort = sorted(
        supports, key=lambda f: (-len(supports[f]), f.bit_count(), tag("|".join(names(f))))
    )
    leaders = [
        [i, *names(f), f.bit_count(), len(supports[f]), string(sorted(supports[f]))]
        for i, f in enumerate(sort, 1)
    ]
    write(out, "switch-leaders", "rank enter leave active n targets", leaders)
    top = leaders[0][4] if leaders else 0
    rng = Random(SEED)
    counts = Counter(
        bestscore([(t, rng.choice(options)) for t, options in training]) for _ in range(REPEATS)
    )
    write(out, "switch-draws", "best frequency", sorted(counts.items()))
    above = sum(n for k, n in counts.items() if k > top)
    eq = counts[top]
    comparison = [
        len(training),
        len(leaders),
        top,
        above,
        eq,
        REPEATS,
        (above + eq + 1) / (REPEATS + 1),
    ]
    print("Refit", comparison)
    write(out, "switch-test", "approved rules support above ties draws plus_one", [comparison])


def fit(raw, out, extended=False):
    labels = ("five",) if extended else LABELS
    prefix = "switch-five" if extended else "switch"
    targets = table(out, "five-targets" if extended else "targets")
    grade = {k: z for stage in labels for k, z in results(out, stage).items()}
    src = source_map(raw, {x["pin"] for x in targets})
    _, amount = vocab(raw)
    traces = {}
    checks = []
    for r in targets:
        i = int(r["offset"])
        n = 60 if extended else 38
        trace = tuple(states(amount[w] for w in src[r["pin"]][1][i : i + n]))
        traces[r["id"]] = trace
        if not extended:
            checks.append([r["id"], *calibration(trace)])
    if not extended:
        write(
            out, "switch-calibration", "target length observed free recovered enter leave", checks
        )
    training = []
    observed = []
    eligible = defaultdict(list)
    detail = []
    for label in labels:
        for r in table(out, label + "-choices"):
            t = r["target"]
            a = r["item"]
            ok = grade[a, "edit"]["pass"]
            original = pairs(r["edit"])
            alt = pairs(r["comparison"])
            tests = {v: infer(traces[t], v) for v in orbit(original)}
            assert len(tests) == int(r["orders"])
            fit = tests[original]
            switched = held = problems = unknown = free = ""
            if fit is not None:
                switched, held = names(fit[0])
                problems = (fit[0] & fit[1]).bit_count()
                unknown = BITS - (fit[0] | fit[1]).bit_count()
                free = (1 << unknown) if valid(fit) else 0
            if valid(fit):
                selected = tuple(
                    i for i, (s, _) in enumerate(apply(traces[t][: int(r["end"])], fit[0]), 1) if s
                )
                assert selected == expand(original)
            if ok:
                if not extended:
                    training.append((t, tuple(tests.values())))
                    observed.append((t, fit))
                if valid(fit):
                    eligible[t].append((a, r["edit"], switched, held))
            other = sum(valid(b) for v, b in tests.items() if v != original)
            detail.append(
                [
                    t,
                    a,
                    ok,
                    switched,
                    held,
                    problems,
                    unknown,
                    free,
                    int(valid(fit)),
                    int(valid(tests[alt])) if alt else "",
                    len(tests) - 1,
                    other,
                ]
            )
    write(
        out,
        prefix + "-fit",
        "target item approved enter leave conflicts unseen tables possible other orders valid_others",
        detail,
    )
    summary = []
    for mode in ("all", "approved"):
        sample = [r for r in detail if mode == "all" or r[2]]
        paired = [r for r in sample if r[10]]
        summary.append(
            [
                mode,
                len(sample),
                sum(r[8] for r in sample),
                len(paired),
                sum(r[9] for r in paired),
                mean(r[11] / r[10] for r in paired) if paired else "",
            ]
        )
    write(out, prefix + "-summary", "group n compatible compared other_hit mean_other", summary)
    print(prefix, summary)
    if not extended:
        picks = [
            [t, *min(options, key=lambda z: tag("admit/" + z[0]))]
            for t, options in sorted(eligible.items())
        ]
        write(out, "switch-chosen", "target item pattern enter leave", picks)
        choose(out, training, observed)


if __name__ == "__main__":
    fit(Path(sys.argv[1]), Path(sys.argv[2]), sys.argv[3:] == ["five"])
