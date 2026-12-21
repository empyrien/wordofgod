"""Which parts of a historical list of letters follow from its source names?"""

from collections import Counter
from itertools import permutations
from math import factorial
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "seven-signs"))
from roster import TWELVE, FOURTEEN, PERSON, c  # noqa: E402
from passages import value  # noqa: E402
from openings import save  # noqa: E402

PHRASES = {
    "najaf": "علي حسن مجد رؤف",
    "beirut": "علي حسن مجد رؤوف",
    "kafami_print": "علم حني فسر وجد",
    "kafami_other_conjecture": "علم حفي سر وجد",
    "persian_report": "علم حين فسر وجد",
    "fourteen_report": "طه علم حين فسر وجد",
    "initials_control": "صراط علي حق نمسكه",
}
DOTS = {ch: n for chs, n in [("بجخذزضظغفن", 1), ("تقية", 2), ("ثش", 3)] for ch in chs}
# Dotted forms of the modern spellings in the name list. Letter dots only.
BASE = str.maketrans("ؤىی", "ويي")
SECOND = str.maketrans({"ؤ": "و", "ى": "ي", "ی": "ي", "ئ": "ي", "ة": "ه", "ء": None})


def base(s):
    return s.translate(BASE)


def clean(s):
    return base(s.replace(" ", ""))


def distinct(s):
    return "".join(dict.fromkeys(s))


def last(s):
    return distinct(s[::-1])[::-1]


def names(key):
    return [PERSON[t] for t in key]


def dot_count(words, letter_dots=True, ta_dots=True):
    for w in words:
        for i, x in enumerate(w):
            if (x == "ي" and not letter_dots and i + 1 == len(w)) or (
                x == "ة" and not ta_dots
            ):
                yield 0
            else:
                yield DOTS.get(x, 0)


def signature(s):
    return "".join(sorted(s))


LETTERS = distinct(base("".join(names(TWELVE))))
CONTROL = clean(PHRASES["initials_control"])
FOUR = clean(PHRASES["fourteen_report"])
SETS = {
    signature(w): k
    for k, w in [("twelve", LETTERS), ("initials", CONTROL), ("fourteen", FOUR)]
}


def inventory():
    rows = []
    dots = []
    for label, key in (("twelve", TWELVE), ("fourteen", FOURTEEN)):
        n = names(key)
        for mode, fn in [
            ("written", str),
            ("base", base),
            ("diagnostic", lambda x: x.translate(SECOND)),
        ]:
            raw = fn("".join(n))
            counts = Counter(raw)
            rows.append(
                dict(
                    group=label,
                    mode=mode,
                    run=raw,
                    total=len(raw),
                    distinct=len(counts),
                    after_first=len(raw) - len(counts),
                    positions_of_frequent_types=sum(
                        v for v in counts.values() if v > 1
                    ),
                    first=distinct(raw),
                    last=last(raw),
                    initials=fn("".join(w[0] for w in n)),
                    endings=fn("".join(w[-1] for w in n)),
                    value=value(distinct(raw)),
                )
            )
        for y in [True, False]:
            for ta in [True, False] if key == FOURTEEN else [True]:
                amounts = list(dot_count(n, y, ta))
                dots.append(
                    dict(
                        group=label,
                        final_ya=int(y),
                        ta_marbuta=int(ta),
                        dotted_positions=sum(v > 0 for v in amounts),
                        points=sum(amounts),
                    )
                )
    return rows, dots


def readings():
    rows = []
    for label, phrase in PHRASES.items():
        text = clean(phrase)
        # Distinct forms of fourteen written personal names include the alif in فاطمة.
        for frame, target in [
            ("twelve", LETTERS),
            ("fourteen_written", distinct("".join(names(FOURTEEN)).translate(SECOND))),
            ("initials", CONTROL),
        ]:
            left = Counter(text)
            right = Counter(target)
            rows.append(
                dict(
                    expression=label,
                    form=phrase,
                    count=len(text),
                    distinct=len(left),
                    value=value(text),
                    frame=frame,
                    exact=int(left == right),
                    missing="".join(sorted((right - left).elements())),
                    extra="".join(sorted((left - right).elements())),
                )
            )
    return rows


def generate(n):
    # The second and later identical names add nothing in a first-occurrence pass.
    # For last occurrences apply the dual observation in reverse. Grouped copies
    # realize every possible first-name or last-name ordering.
    uniq = tuple(dict.fromkeys(map(base, n)))
    first = Counter()
    final = Counter()
    for ordering in permutations(uniq):
        combined = "".join(ordering)
        first[distinct(combined)] += 1
        final[last(combined)] += 1
    return uniq, first, final


def main(out):
    out.mkdir(exist_ok=True, parents=True)
    rows, dots = inventory()
    c.write(out / "inventory.csv", rows)
    c.write(out / "dots.csv", dots)
    c.write(out / "expressions.csv", readings())
    uniq, first, final = generate(names(TWELVE))
    outputs = [
        dict(
            order=t,
            n_first=first[t],
            n_last=final[t],
            reversed_first=first[t[::-1]],
            reversed_last=final[t[::-1]],
        )
        for t in sorted(
            set(first)
            | set(final)
            | {w[::-1] for w in first}
            | {w[::-1] for w in final}
        )
    ]
    c.write(out / "orders.csv", outputs)
    lookup = {t["order"]: t for t in outputs}

    def result(t):
        return {
            k: lookup[t][k] if t in lookup else 0
            for k in ("n_first", "n_last", "reversed_first", "reversed_last")
        }

    report = dict(
        name_orders=factorial(len(uniq)),
        letters=LETTERS,
        value=value(LETTERS),
        first=len(first),
        last=len(final),
        distinct_including_reversed=len(outputs),
        all_unconstrained=factorial(len(LETTERS)),
        phrase_matches={
            k: result(clean(v)) for k, v in PHRASES.items() if len(clean(v)) == 12
        },
    )
    save(out / "orders.json", report)
    print(report)
    return report


if __name__ == "__main__":
    main(HERE)
