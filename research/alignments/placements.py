"""Reattach the observed letters by the original assignments. No language guessing."""

from pathlib import Path
from collections import Counter
from math import prod, factorial
import sys

from sentences import save
from materials import tokens
from rows import ROWS, letters, get_record, num
from circle_text import A, B
from blinds import SECTORS, score
from spokes import orbit

# The two eight-band views have the same boundaries by alignment to the BB00381 transcription.
# The last token in each interval, ordinary normalized spaces (and not including the numeral).
ENDS = [1, 6, 10, 14, 17, 21, 25, 29, 33, 38, 46, 50, 54, 58, 65, 70, 77, 83, 91]
TRIANGLES = {12: 2, 13: 3, 16: 2}
# These are the four features checked above the line, with hooks coded on their own.
MARKS = {**TRIANGLES, 19: "hooks"}
# Conservative ambiguity flags for a guided alignment of the folded drawing.
# Diminutive dāl, wāw and rāʾ can be hard to distinguish. 9 and 12 touch the star.
AMBIGUOUS = {6: {7, 12}, 7: {1, 4, 7, 9, 10, 11, 13, 16}, 8: {2, 3, 9, 12}}
NAME_CAUTION = {3, 13, 16, 18}


def rim(rec):
    ws = rec[5].split()
    assert len(ws) == ENDS[-1]
    periods = [" ".join(ws[a:b]) for a, b in zip([0] + ENDS, ENDS)]
    assert " ".join(periods) == rec[5]
    return periods


def reference(rec):
    names = rec[6].split()
    return [
        {
            "sector": j,
            "outer_end": ENDS[j - 1],
            "outer_words": len(t.split()),
            "outer_joined": len(tokens(t)),
            "letters": len(letters(t)),
            "sum": num(t),
            "name": names[2 * j - 1],
            "name_caution": j in NAME_CAUTION,
            "feature": MARKS.get(j),
            "cambridge": [A[j - 1], B[j - 1], None],
            "transcription": [letters(s)[j - 1] for s in ROWS],
            "guided_caution": [j in AMBIGUOUS[i] for i in (6, 7, 8)],
        }
        for j, t in enumerate(rim(rec), 1)
    ]


def compare(s, t):
    def exact(u):
        return [i + 1 for i, (a, b) in enumerate(zip(s, u)) if a == b]

    counts = [len(exact(v)) for v in orbit(t)]
    return dict(
        positions=exact(t), all=counts, as_good=sum(x >= counts[0] for x in counts)
    )


def align_marks():
    narrow = "".join("t" if j in TRIANGLES else "." for j in range(1, 20))
    full = "".join(str(MARKS.get(j, "."))[0] for j in range(1, 20))
    return {
        k: compare(s, s) for k, s in [("triangle_positions", narrow), ("four", full)]
    }


def restore():
    seq = [letters(t) for t in ROWS]
    out = {}
    for case, grade in score().items():
        target = {**dict(grade["recovered"]), **{j: j for j in MARKS}}
        assert sorted(target.values()) == list(range(1, 20))
        tracks = {}
        for n, s in enumerate(seq, 6):
            recovered = "".join(s[target[j] - 1] for j in range(1, 20))
            diff = [
                [i + 1, x, y] for i, (x, y) in enumerate(zip(s, recovered)) if x != y
            ]
            tracks[n] = dict(
                sequence=recovered,
                wrong=diff,
                correct=19 - len(diff),
                masked=15 - len(diff),
            )
        out[case] = tracks
    rates = {}
    for key, s in [*enumerate(seq, 6), ("all", list(zip(*seq)))]:
        counts = Counter(s[j - 1] for j in SECTORS)
        hits = prod(factorial(v) for v in counts.values())
        rates[key] = [hits, factorial(len(SECTORS)), hits / factorial(len(SECTORS))]
    return {"by_reader": out, "uniform_matching": [[k, *p] for k, p in rates.items()]}


def main(path, out):
    rec = get_record(path)
    s = reference(rec)
    a, b, _ = map(letters, ROWS)
    comparisons = {
        k: compare(x, y) for k, x, y in [("invocations", A, a), ("six_names", B, b)]
    }
    assert all(x["outer_words"] >= x["outer_joined"] for x in s)
    save(
        Path(out) / "placements.json",
        dict(
            sectors=s, marks=align_marks(), letters=comparisons, restoration=restore()
        ),
    )


if __name__ == "__main__":
    main(*sys.argv[1:])
