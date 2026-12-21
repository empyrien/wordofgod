"""Compare each maximum against all orders permitted by two literary controls."""

from bisect import bisect_left
from collections import defaultdict
from itertools import permutations, product
from pathlib import Path
import sys
from prayers import c, HEAD, ATTR, SECTIONS, summary, HERE


def options(grouping):
    d = defaultdict(list)
    for k, h in enumerate(grouping, 1):
        d[h].append(k)
    return list(d.values())


def assignments():
    classes = options([s[0] for s in ATTR])
    for p in product(*(tuple(permutations(k)) for k in classes)):
        index = dict(pair for a, b in zip(classes, p) for pair in zip(a, b))
        order = tuple(index[i] for i in range(1, 20))
        assert "".join(ATTR[j - 1][0] for j in order) == "".join(HEAD)
        yield "initial", order, tuple(map(len, HEAD))
    for seq in permutations(options(SECTIONS)):
        yield "group", tuple(i for group in seq for i in group), tuple(map(len, seq))


def length(data):
    # Minimal possible last value for strictly increasing subsequences of each size.
    tails = []
    for k in data:
        at = bisect_left(tails, k)
        if at == len(tails):
            tails.append(k)
        else:
            tails[at] = k
    return len(tails)


def sequences(digits):
    for first in range(6):
        start = sum(digits[:first]) + 1
        for last in range(first + 2, 7):
            n = sum(digits[first:last])
            if n >= 6:
                yield bytes(range(start, start + n))


def compare(order, digits, books):
    ranks = {slot: i for i, slot in enumerate(order, 1)}
    runs = list(sequences(digits))
    maximum = 0
    shorter = 0
    best = []
    for pin, seq in books.items():
        indices = bytes(ranks[s] for s in seq)
        ln = length(indices)
        if ln > maximum:
            best = []
            maximum = ln
        if ln == maximum:
            best.append(pin)
        if pin in ("BB00005", "BH00181"):
            chosen = ln
        shorter += int(any(t in indices for t in runs))
    # Any work left out has at most five distinct slots, hence cannot affect
    # this maximum or supply any of the admissible short runs.
    if maximum < 6:
        return None
    return maximum, " ".join(best), chosen, shorter


def main(home, out):
    out.mkdir(parents=True, exist_ok=True)
    rows = c.read(home / "concordance.csv")
    samples = defaultdict(dict)
    fewer = defaultdict(dict)
    for r in rows:
        pin = r["pin"]
        slots = [int(t.split(".")[-1]) for t in r["all_hits"].split()]
        assert length(slots) == int(r["length"])
        books = samples if int(r["distinct"]) >= 6 else fewer
        books[pin[:2]][pin] = slots
    comparisons = []
    for test, order, digits in assignments():
        for auth in ("BB", "BH"):
            books = samples[auth]
            findings = compare(order, digits, books)
            if not findings:
                findings = compare_all(order, digits, books, fewer[auth])
            best, pins, selected, shorter = findings
            comparisons.append(
                dict(
                    author=auth,
                    test=test,
                    order=" ".join(map(str, order)),
                    maximum=best,
                    works=pins,
                    selected=selected,
                    short=shorter,
                )
            )
    stats = {}
    for test, n in [("initial", 192), ("group", 720)]:
        for author in ["BB", "BH"]:
            data = [
                r for r in comparisons if r["author"] == author and r["test"] == test
            ]
            assert len(set(r["order"] for r in data)) == n == len(data)
            assert data[0]["order"] == " ".join(map(str, range(1, 20)))
            result = {
                m: summary([r[m] for r in data], data[0][m])
                for m in ("maximum", "selected")
            }
            result["any_short"] = sum(r["short"] > 0 for r in data)
            stats[f"{author}_{test}"] = result
    c.save(out / "ranks.json", stats)
    c.write(out / "orders.csv", comparisons)
    return stats


def compare_all(order, digits, books, fewer):
    # Include low-diversity works whenever the more varied works score below six.
    ranking = {s: k for k, s in enumerate(order, 1)}
    best = 0
    winners = []
    runs = list(sequences(digits))
    shorter = 0
    for pin, seq in (books | fewer).items():
        ids = bytes(ranking[k] for k in seq)
        n = length(ids)
        if pin in ("BB00005", "BH00181"):
            selected = n
        if n > best:
            winners = []
            best = n
        if n == best:
            winners.append(pin)
        shorter += int(any(pattern in ids for pattern in runs))
    return best, " ".join(winners), selected, shorter


if __name__ == "__main__":
    results = main(HERE, Path(sys.argv[1]))
    for name, d in results.items():
        print(name, d)
