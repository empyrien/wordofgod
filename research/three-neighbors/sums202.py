"""Enumerate two and three standard letters without allographs, clitics or vowels."""

from itertools import product
from collections import Counter
from predict_pairs import c, HERE
from passages import value

ABC = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"


def spell(n, target):
    return sorted(
        "".join(t) for t in product(ABC, repeat=n) if value("".join(t)) == target
    )


def sums(out, roots):
    occurrences = Counter()
    for r in roots:
        occurrences[r["base"]] += int(r["n"])
    ans = []
    for n, target in [(2, 202), (3, 606)]:
        for s in spell(n, target):
            ans.append(
                dict(
                    length=n,
                    total=target,
                    sequence=s,
                    base_screen_occurrences=occurrences[s] if n == 3 else "",
                )
            )
    c.write(out / "combinations.csv", ans)
    return ans


if __name__ == "__main__":
    sums(HERE, c.read(HERE / "roots.csv"))
