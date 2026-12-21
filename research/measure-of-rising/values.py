"""Reproduce the rising and setting calculation and its selection checks."""

from pathlib import Path
import sys
import random

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "petition-words"))
from prayers import ATTR, c, WORK  # noqa: E402
from directions import forms  # noqa: E402

ABC = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
WEIGHTS = [*range(1, 10), *range(10, 100, 10), *range(100, 1000, 100), 1000]
TABLE = dict(zip(ABC, WEIGHTS, strict=True))
assert len(TABLE) == 28
TERMS = ["ب" + a + "ك" for a in ATTR]
HEADS = [("مشرق", "مغرب"), ("شمس", "قمر"), ("بدايات", "نهايات"), ("مشارق", "مغارب")]


def abjad(w, table=TABLE):
    return sum(map(table.__getitem__, w))


def eight():
    return [
        r
        for r in c.read(HERE.parent / "petition-words/opposites.csv")
        if r["possessive"] == "1"
    ]


def words(base):
    raw = next(r for k, _, r in c.inv.records(base, "BB") if k == WORK)
    para = c.inv.paragraphs(raw)[26]
    display = forms(para)
    search = c.inv.normalize(para).split()
    for num, term in enumerate(TERMS, 1):
        i = search.index(term)
        yield dict(
            slot=num,
            position=i + 1,
            word=display[i],
            normalized=term,
            value=abjad(term),
            without_ba=abjad(term[1:]),
        )


def sensitivity(seed, fixed, trials=99_999):
    rng = random.Random(seed)
    free = [i for i, ch in enumerate(ABC) if ch not in fixed]
    start = [WEIGHTS[i] for i in free]
    table = WEIGHTS[:]
    indices = {k: i for i, k in enumerate(ABC)}
    terms = [[indices[c] for c in t] for t in TERMS]
    images = [[indices[c] for c in t] for pair in HEADS for t in pair]
    counts = [0] * 4
    successes = []
    for trial in range(1, trials + 1):
        values = start[:]
        rng.shuffle(values)
        for i, x in zip(free, values):
            table[i] = x
        totals = [sum(map(table.__getitem__, letters)) for letters in images]
        diff = [abs(a - b) for a, b in zip(totals[::2], totals[1::2])]
        assert diff[3] == diff[0]
        litany = [sum(map(table.__getitem__, letters)) for letters in terms]
        s = set(litany)
        a = diff[0] == litany[5]
        b = diff[0] in s
        d0 = not s.isdisjoint(diff)
        d1 = d0 or any(x + table[indices["ب"]] in s for x in diff)
        for j, test in enumerate((a, b, d0, d1)):
            counts[j] += test
        if a and len(successes) < 10:
            successes.append(dict(trial=trial, gap=diff[0], values=table[:]))
    return dict(
        seed=seed,
        fixed=fixed,
        trials=trials,
        random_counts=counts,
        including_observed=[n + 1 for n in counts],
        denominator=trials + 1,
        first_ten=successes,
    )


def main(base, out):
    out.mkdir(exist_ok=True, parents=True)
    entries = list(words(base))
    assert len(entries) == 19 and [r["position"] for r in entries] == sorted(
        r["position"] for r in entries
    )
    c.write(out / "litany.csv", entries)
    raw = [dict(**r, gap=abs(abjad(r["first"]) - abjad(r["second"]))) for r in eight()]
    c.write(out / "eight.csv", raw)
    contrasts = []
    for a, b in HEADS:
        gap = abs(abjad(a) - abjad(b))
        contrasts.append(
            dict(
                a=a,
                b=b,
                value_a=abjad(a),
                value_b=abjad(b),
                gap=gap,
                matches=[r["slot"] for r in entries if r["value"] == gap],
                without_ba=[r["slot"] for r in entries if r["without_ba"] == gap],
            )
        )
    assert contrasts[0]["matches"] == [6]
    checks = [sensitivity(602202, ""), sensitivity(602203, "بيتك")]
    results = dict(
        alphabet=ABC,
        weights=WEIGHTS,
        contrasts=contrasts,
        checks=checks,
        alternative_words={
            t: abjad(t) for t in ("بمجاديتك", "بباقونيتك", "بعقلك", "بدهوريتك")
        },
    )
    c.save(out / "comparisons.json", results)
    return results


if __name__ == "__main__":
    results = main(*map(Path, sys.argv[1:]))
    print(results["contrasts"])
    for r in results["checks"]:
        print(r["seed"], r["random_counts"], r["including_observed"])
