"""A retrospective test that moves a complete final pair while preserving its internal grammar."""

from math import comb
import csv
import gzip
from names import HERE, dump


def rate(rows):
    slots = [(p.split()[0], p.split()[3], p.split()[-1]) for p in rows]
    x = sum(terms[:2] == ("الرحمن", "الكريم") for terms in slots)
    end = sum(terms[-1] == "البصير" for terms in slots)
    n = len(rows)
    both = slots.count(("الرحمن", "الكريم", "البصير"))
    return {
        "n": n,
        "possible": x,
        "ends": end,
        "both": both,
        "any": 1 - comb(n - x, end) / comb(n, end),
    }


def main():
    allrows = [
        r["phrase"]
        for r in csv.DictReader(gzip.open(HERE / "pen-clauses.csv.gz", "rt"))
        if r["panel"] == "BH" and r["pattern"] == "exact"
    ]
    narrow = [r for r in allrows if not r.startswith("الا ")]
    unique = list(dict.fromkeys(narrow))
    dump(
        "pen-slots.json",
        {k: rate(s) for k, s in (("all", allrows), ("nouns", narrow), ("distinct", unique))},
    )


if __name__ == "__main__":
    main()
