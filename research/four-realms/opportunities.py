"""Descriptive check conditional on two actual words of the prescribed shape."""

from pathlib import Path
import re
import sys
from equal import (
    c,
    HERE,
    FAMILY,
    BLOCK,
    ORIGINAL,
    value,
    variable,
    response,
    frame,
    definite,
    distinct,
)


def inspect(collection):
    known = {
        x["pin"]: x
        for x in c.read(HERE / "rubies.csv")
        if x["word"] == "الياقوت"
        and x["scope"] == "frame"
        and x["main"] == "1"
        and x["old"] == "0"
        and x["hit"] == "1"
    }
    assert len(known) == 6
    matches = []
    sites = []
    for k, _, raw in c.inv.records(collection):
        if FAMILY[k] != k:
            continue
        for p, ps in enumerate(c.inv.paragraphs(raw), 1):
            raw_tokens = c.inv.normalize(ps).split()
            tokens = [definite(t) for t in raw_tokens]
            for i, t in enumerate(tokens):
                if not frame(t):
                    continue
                s, j = response(tokens, i, 1, lambda x: distinct(t, x))
                if not s:
                    continue
                matches.append(
                    dict(
                        pin=k,
                        paragraph=p,
                        first=i + 1,
                        source=t,
                        second=j,
                        next=s,
                        source_value=value(t),
                        next_value=value(s),
                        variable=value(variable(t)),
                        equal=int(value(t) == value(s)),
                        original=int(t in ORIGINAL and s in ORIGINAL),
                        named=int(k in BLOCK),
                    )
                )
            if k in known and p == int(known[k]["paragraph"]):
                row = known[k]
                # End the search at the identified Nasut. Keep at most 80 tokens, including that noun.
                e = int(row["position"])
                text = "".join(raw_tokens[max(0, e - 80) : e])
                roots = ["ملكوت", "جبروت", "لاهوت", "ياقوت", "ناسوت"]
                tests = [bool(re.search(r, text)) for r in roots]
                sites.append(
                    dict(
                        pin=k,
                        paragraph=p,
                        first=int(row["start"]),
                        second=e,
                        present="".join(str(int(t)) for t in tests),
                        ordered=int(bool(re.search(".*".join(roots), text))),
                    )
                )
    return sorted(
        matches, key=lambda r: (r["pin"], r["paragraph"], r["first"])
    ), sorted(sites, key=lambda r: r["pin"])


def main(collection, out):
    out.mkdir(exist_ok=True, parents=True)
    cases, sites = inspect(collection)
    output = {}
    for a in ("BB", "BH"):
        rows = [r for r in cases if r["pin"].startswith(a)]
        for name, g in (
            ("all", rows),
            ("others", [r for r in rows if not r["named"] and not r["original"]]),
        ):
            output[a + "/" + name] = dict(
                n=len(g),
                families=len({r["pin"] for r in g}),
                pairs=len({(r["source"], r["next"]) for r in g}),
                equal=sum(r["equal"] for r in g),
                equal_families=len({r["pin"] for r in g if r["equal"]}),
                equal_pairs=sorted(
                    {
                        " / ".join(sorted([r["source"], r["next"]]))
                        for r in g
                        if r["equal"]
                    }
                ),
                eleven_tens=sum(r["variable"] == 110 and r["equal"] for r in g),
            )
    print(output)
    c.save(out / "opportunities.json", output)
    c.write(out / "opportunities.csv", cases)
    c.write(out / "outside.csv", sites)


if __name__ == "__main__":
    main(Path(sys.argv[1]), Path(sys.argv[2]))
