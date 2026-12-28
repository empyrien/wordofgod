"""Count how often only one numerical order and only one site survive."""

from fractions import Fraction
from math import prod
from pathlib import Path
import sys

from sample_texts import table, write


def tally(name, rows):
    rates = []
    single = unique = assisted = exhaustive = 0
    count = matches = all_other = all_orders = 0
    for sites, alternatives, covered in rows:
        assert 0 <= covered <= alternatives
        count += 1
        matches += int(sites > 0)
        single += int(sites == 1)
        unique += int(sites > 0 and not covered)
        assisted += int(sites == 1 and not covered)
        exhaustive += int(sites > 0 and covered == alternatives)
        n = 1 + alternatives
        total = covered + int(sites > 0)
        rates.append(Fraction(total, n))
        all_other += covered
        all_orders += alternatives
    # A descriptive scale for finite search opportunity. One independently drawn
    # full order per edit. No assumption that editorial choices are uniform.
    return [
        name,
        count,
        matches,
        single,
        unique,
        assisted,
        exhaustive,
        all_orders,
        all_other,
        float(sum(rates)),
        float(prod(1 - z for z in rates)),
    ]


def run(out):
    old = table(out, "readability")
    longer = table(out, "five-prefixes")
    totals = []
    for name, subset in [("all", old), ("approved", [r for r in old if int(r["good"])])]:
        totals.append(
            tally(
                name,
                [(int(r["sources"]), int(r["alternatives"]), int(r["covered"])) for r in subset],
            )
        )
    for k in range(1, 6):
        subset = [r for r in longer if int(r["k"]) == k]
        # Alternatives have equal weights as complete orders, even if their prefixes coincide.
        totals.append(
            tally(
                "prefix" + str(k),
                [(int(r["edit_hits"]), int(r["alternatives"]), int(r["covered"])) for r in subset],
            )
        )
    write(
        out,
        "specificity",
        "group n matched single_site sole_order both every_order other_orders other_matches uniform_mean uniform_none",
        totals,
    )


if __name__ == "__main__":
    run(Path(sys.argv[1]))
