"""Score frozen eleven-clause forecasts and the proposed continuation."""

import sys
from itertools import combinations
from math import comb, factorial
from circle_text import conjunctions
from eleven_calls import FIRST, START, run as votes
from next_ten import run as chains
from number_lookup import write
from stage import read


def compare(actual, predicted):
    shared = set(actual) & set(predicted)
    observed_order = [x for x in actual if x in shared]
    predicted_order = [x for x in predicted if x in shared]
    ranks = [observed_order.index(x) for x in predicted_order]
    ordered = max(
        (
            c
            for n in range(len(ranks) + 1)
            for c in combinations(ranks, n)
            if all(a < b for a, b in zip(c, c[1:]))
        ),
        key=len,
    )
    hits = [a == b for a, b in zip(actual, predicted)]
    # In a permutation of the available calls, only shared words whose observed
    # slots are filled can be fixed points. Count their upper-tail probability.
    filled = sum(x is not None for x in predicted)
    eligible = sum(a in shared and b is not None for a, b in zip(actual, predicted))
    ways = sum(
        (-1) ** (j - k) * comb(eligible, j) * comb(j, k) * factorial(filled - j)
        for k in range(sum(hits), eligible + 1)
        for j in range(k, eligible + 1)
    )
    return dict(
        words=predicted,
        hits=hits,
        overlap=len(shared),
        lcs=[observed_order[j] for j in ordered],
        inversions=sum(a > b for a, b in combinations(ranks, 2)),
        permutation_tail=[ways, factorial(filled)],
    )


def widths(words, size, shift):
    return [sum(map(len, words[j : j + size])) for j in range(shift, len(words) - size + 1, size)]


def run(cache):
    ballots = votes(cache)
    forecasts = chains(cache)
    paragraphs = {
        n: conjunctions(t).split()
        for k, n, t in read(cache)
        if k == "BB00004" and n in (407, 408, 409)
    }
    words = paragraphs[408]
    assert words[:8] == START + [FIRST]
    units = [words[j : j + 8] for j in range(0, len(words) - 7, 8)]
    actual = [u[-1] for u in units[1:11]]
    assert len(actual) == len(set(actual)) == 10
    output = {}
    coverage = {
        pool: {
            mode: dict(total=v["n"], distinct=v["different"]) for mode, v in data["votes"].items()
        }
        for pool, data in ballots["pools"].items()
    }
    for pool, data in ballots["pools"].items():
        output[pool] = {"longest": compare(actual, data["longest"][0])}
        for mode, entries in data["votes"].items():
            output[pool][mode] = compare(actual, [v[0] for v in entries["by_position"]])
    for pool, data in forecasts.items():
        for mode, entries in data.items():
            output[pool][mode] = compare(actual, [v[0] for v in entries["calls"]])
    after = paragraphs[409]
    tails = ("المعظمين", "المعززين")
    return dict(
        paragraph_words=len(words),
        template=START,
        endings=[FIRST, *actual],
        fixed_matches=sum(a == b for u in units[1:11] for a, b in zip(u[:7], START)),
        ending_shape=[len(w) == 8 and w.startswith("ال") and w.endswith("ين") for w in actual],
        widths={s: widths(words, 4, s) for s in range(4)},
        word89=words[88:89],
        next_paragraph=dict(
            first=after[:4],
            template_exact=[
                after[8 * j : 8 * j + 8] == START + [end] for j, end in enumerate(tails)
            ],
            roots=[w for w in after[:16] if "عظم" in w or "عزز" in w],
        ),
        preceding=paragraphs[407][-16:],
        primary=ballots["primary"],
        scores=output,
        coverage=coverage,
    )


if __name__ == "__main__":
    write(run(sys.argv[1]), sys.argv[2])
