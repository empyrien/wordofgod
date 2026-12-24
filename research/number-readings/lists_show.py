"""Inspect a complete list and the next six words from the local original-language cache."""
import argparse
import json
from itertools import accumulate
from pathlib import Path

from after import HERE, ab, inv, listnums, readzip, string
from lists import marked, next_six


def read_site(site=None, path=None):
    if (site is None) == (path is None):
        raise ValueError("Choose exactly one site or path")
    field, key = ("site", site) if site is not None else ("path", path)
    found = [r for r in readzip(HERE / "lists-lookup/sites.csv.gz") if r[field] == str(key)]
    if not found:
        raise ValueError("No such " + field)
    entry = found[0]
    if entry["status"] not in ("known", "complete"):
        raise ValueError("Excluded site. Recorded reason is " + entry["status"])
    return entry, [int(r["site"]) for r in found]


def books(raw, wanted):
    result = {pin: [] for pin in wanted}
    with (raw / "forms.tsv").open(encoding="utf-8") as source:
        for line in source:
            pin = line.partition("\t")[0]
            if pin in result:
                _, par, *words = line.rstrip().split("\t")
                result[pin].extend((u, int(par), i) for i, u in enumerate(words, 1))
    return result


def value(word):
    norm = inv.normalize(word)
    return sum(ab[x] for x in norm) if norm and all(x in ab for x in norm) else 0


def trace(row, records, reverse=False, radius=2):
    source = records[row["source"]]
    dest = records[row["destination"]]
    par, first, word, last = (int(row[k]) for k in ("paragraph", "first", "word", "last"))
    start = next(i for i, token in enumerate(source) if token[1] == par)
    paragraph = [inv.normalize(t[0]) for t in source if t[1] == par]
    assert (row["method"], first - 1, word - 1, last - 1) in marked(paragraph)
    lead = source[start+first-1:start+word-1]
    terms = source[start+word-1:start+last]
    post = source[start+last:start+last+6]
    assert all(inv.normalize(t[0]) == "و" for t in terms[1::2])
    for group, field in ((lead, "lead"), (terms, "steps"), (post, "after")):
        assert tuple(value(t[0]) for t in group) == listnums(row[field])
    if reverse:
        # Leave each separator at its actual place. Only the main terms move.
        terms[::2] = terms[::2][::-1]
    offset = sum(value(t[0]) for t in lead)
    positions = list(accumulate((value(t[0]) for t in terms), initial=offset))[1:]
    assert tuple(positions) == listnums(row["reverse" if reverse else "positions"])
    more, end = next_six([value(t[0]) for t in post], positions[-1], len(dest))
    assert tuple(more) == listnums(row["follow"]) and end == row["stop"]
    steps = []
    for i, ((src, sp, sn), pos) in enumerate(zip(terms+post, positions+more), 1):
        token, dp, dn = dest[pos-1]
        steps.append(dict(stage="list" if i <= len(terms) else "further", step=i,
                          source=f"{sp}.{sn}", term=src, value=value(src), position=pos,
                          destination=f"{dp}.{dn}", word=token,
                          before=string([t[0] for t in dest[max(0, pos-1-radius):pos-1]]),
                          after=string([t[0] for t in dest[pos:pos+radius]])))
    return dict(source=row["source"], site=int(row["site"]), path=int(row["path"] or 0) or None,
                destination=row["destination"], method=row["method"], reverse=reverse,
                lead=[t[0] for t in lead], lead_values=listnums(row["lead"]), offset=offset,
                steps=steps, end=end)


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("raw", type=Path)
    keys = p.add_mutually_exclusive_group(required=True)
    keys.add_argument("--site", type=int, help="One particular source occurrence")
    keys.add_argument("--path", type=int, help="First source for this list of positions")
    p.add_argument("--reverse", action="store_true", help="Reverse the main terms in place")
    p.add_argument("--radius", type=int, choices=range(9), default=2)
    p.add_argument("--json", action="store_true")
    a = p.parse_args()
    try:
        row, sites = read_site(a.site, a.path)
    except ValueError as error:
        p.error(str(error))
    data = books(a.raw, {row["source"], row["destination"]})
    result = trace(row, data, a.reverse, a.radius)
    result["sites"] = sites
    if a.json:
        print(json.dumps(result, ensure_ascii=False, indent=2))
        return
    print("Sites", string(sites), "using", result["site"], "path", result["path"] or "known")
    print(result["source"], "to", result["destination"],
          "reversed terms" if a.reverse else "original order")
    if result["lead"]:
        print("Lead", string(result["lead"]), "values", string(result["lead_values"]))
    print("Starting total", result["offset"])
    for stage in ("list", "further"):
        steps = [t for t in result["steps"] if t["stage"] == stage]
        print(stage, string([t["word"] for t in steps]))
        for t in steps:
            print(t["step"], t["source"], t["term"], "+" + str(t["value"]), "→", t["position"],
                  t["destination"], t["before"], "[", t["word"], "]", t["after"])
    print("Continuation", result["end"])


if __name__ == "__main__":
    main()
