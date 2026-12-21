"""What does the one with three points determine? No text selection."""

import itertools as it
from collections import Counter
from sources import save

ABC = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
PLACES = (1, 10, 100, 1000)


def abjad(i):
    return (i % 9 + 1) * 10 ** (i // 9)


def geometry():
    assert len(set(ABC)) == len(ABC) == 28
    assert [abjad(i) for i in range(0, 28, 9)] == list(PLACES)
    rows = []
    for i, c in enumerate(ABC):
        digit = i % 9
        rank = i // 9
        # 4 places for the family of one, 3 for 2 through 9.
        mirror = ((2 if digit else 3) - rank) * 9 + digit
        rows.append([i + 1, c, abjad(i), ABC[27 - i], abjad(27 - i), ABC[mirror], abjad(mirror)])
    common = [n for n, _, _, a, _, b, _ in rows if a == b]
    assert common == [1, 10, 19, 28]
    orders = {}
    for seq in it.permutations(range(1, 5)):
        images = [PLACES[i - 1] for i in seq]
        orders["".join(map(str, seq))] = dict(
            first_last=seq[-1] == 1,
            ends=seq[-1] == 1 and seq[0] == 4,
            step_one=all(abs(a - b) == 1 for a, b in zip(seq, seq[1:])),
            products=[x * y for x, y in zip(PLACES, images)],
        )
    assert sum(v["first_last"] for v in orders.values()) == 6
    assert sum(v["ends"] for v in orders.values()) == 2
    assert sum(v["ends"] and v["step_one"] for v in orders.values()) == 1
    assert [k for k, v in orders.items() if v["products"] == [1000] * 4] == ["4321"]

    # Reversing occupied places always uses four slots. Count marks
    # after writing the result as a numeral without leading zeros.
    def flip(n):
        return int(f"{n:04}"[::-1])

    allnums = sorted(sum(x) for r in range(1, 5) for x in it.combinations(PLACES, r))
    assert sorted(map(flip, allnums)) == allnums
    counts = {}
    for skip in [None] + allnums:
        ns = [n for n in allnums if n != skip]
        digits = Counter("".join(map(str, ns)))
        counts[str(skip)] = dict(
            strokes=digits["1"], dots=digits["0"], mirrored_omission=flip(skip) if skip else None
        )
    assert [k for k, v in counts.items() if v["strokes"] == 31 and v["dots"] == 17] == ["1"]
    return dict(
        order=orders,
        omissions=counts,
        agreement_positions=common,
        alphabet=rows,
        reflected_rows=[[n, flip(n)] for n in allnums],
    )


if __name__ == "__main__":
    data = geometry()
    # Independent of the inventory search, no repairs or numerical fits.
    print(data["omissions"]["1"], data["omissions"]["1000"])
    save("geometry.json", data)
