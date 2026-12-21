"""Smallest change at one location. Arithmetic diagnostic only, no text correction."""

from itertools import combinations
from equal import HERE, write, save
from leave import FIRST, GOAL
from spacing import starts, shift


def fixes(board):
    """For each new target, two unaffected rows must already share it."""
    for begin in range(1, 18):
        window = {begin, begin + 1, begin + 2}
        for a, b in combinations(sorted(window), 2):
            (missing,) = window - {a, b}
            for n in sorted((board[a - 1] & board[b - 1]) - board[missing - 1]):
                for j, seed in enumerate(FIRST, 1):
                    product = missing * seed
                    yield dict(
                        start=begin,
                        first=a,
                        second=b,
                        total=n,
                        row=missing,
                        column=j,
                        product=product,
                        change=n - product,
                    )


def compute(out):
    g = shift(FIRST, {})
    rows = sorted(
        fixes(g), key=lambda r: (r["start"], abs(r["change"]), r["total"], r["column"])
    )
    write(out, "one-cell.csv", rows)
    summary = {}
    for start in range(1, 18):
        allowed = [r for r in rows if r["start"] == start]
        smallest = min((abs(r["change"]) for r in allowed), default=None)
        summary[start] = dict(
            available=len(allowed),
            minimum=smallest,
            ties=[r for r in allowed if abs(r["change"]) == smallest],
        )
    # Every possible new three-row equality at 8 induced by a single
    # column-five offset from 6, including offsets exceeding one step.
    # The three cells of the shifted column remain distinct. At least
    # two unshifted entries must therefore already agree.
    options = []
    for c7 in (0, 20):
        fixed = {7: (7, c7)}
        base = [
            {
                i * s + (c7 if j == 7 and i >= 7 else 0)
                for j, s in enumerate(FIRST, 1)
                if j != 5
            }
            for i in range(1, 20)
        ]
        assert 8 not in starts(base)
        for r in fixes(base):
            if r["start"] == 8 and r["column"] == 5:
                result = starts(shift(FIRST, {**fixed, 5: (6, r["change"])}))
                assert r["total"] in result[8]
                options.append(
                    dict(
                        col7=c7,
                        **r,
                        runs=result,
                        exact_starts=sorted(result) == sorted(GOAL),
                        exact=result == GOAL,
                    )
                )
    save(out / "one-cell.json", dict(minimum_by_start=summary, unbounded=options))
    return rows, options


if __name__ == "__main__":
    compute(HERE)
