"""Score the blind readings of the kit. Written and committed before any answer was opened.

python3 -B readers.py reader-a.csv reader-b.csv

The plan's rule: a hit counts as a passage only if both readers' longest runs share at least four words in a row
(three for letters), and each reader judges the hit higher than every null stretch of its group.
Writes readers.json.
"""

from collections import defaultdict
import csv
import json
from pathlib import Path
import sys

HERE = Path(__file__).resolve().parent
KINDS = ("genuine prose", "planted", "hit", "below the threshold", "null copy")


def read(path, kit):
    rows = {int(r["item"]): r for r in csv.DictReader(open(path, encoding="utf-8"))}
    assert set(rows) == set(kit), "one row for every item"
    for i, r in rows.items():
        r["judgement"] = int(r["judgement"])
        assert 0 <= r["judgement"] <= 3
        r["kept"] = r["division"].replace(" ", "") == kit[i].replace(" ", "")
        r["run"] = r["run"].split()
    return rows


def shared(a, b):
    """The longest string of words that stands in both runs."""
    best = []
    for i in range(len(a)):
        for j in range(len(b)):
            n = 0
            while i + n < len(a) and j + n < len(b) and a[i + n] == b[j + n]:
                n += 1
            if n > len(best):
                best = a[i:i + n]
    return best


def main():
    key = {x["item"]: x for x in json.loads((HERE / "blind-kit-key.json").read_text())}
    kit = {i: x["string"] for i, x in key.items()}
    readers = [read(p, kit) for p in sys.argv[1:3]]
    ceiling = [defaultdict(int) for _ in readers]
    for i, x in key.items():
        if x["kind"] == "null copy":
            for c, r in zip(ceiling, readers):
                c[x["group"]] = max(c[x["group"]], r[i]["judgement"])

    table = {}
    for kind in KINDS:
        items = [i for i in key if key[i]["kind"] == kind]
        table[kind] = dict(items=len(items), judged=[[sum(r[i]["judgement"] == j for i in items) for j in range(4)] for r in readers])
    verdicts = []
    for i, x in sorted(key.items()):
        need = 4 if " " in x["string"] else 3
        common = shared(readers[0][i]["run"], readers[1][i]["run"])
        above = [r[i]["judgement"] > c[x["group"]] for r, c in zip(readers, ceiling)]
        verdicts.append(dict(item=i, kind=x["kind"], group=x["group"], judged=[r[i]["judgement"] for r in readers],
                             highest_null_of_group=[c[x["group"]] for c in ceiling], shared_run=" ".join(common),
                             passes=len(common) >= need and all(above)))
    both = [(a[i]["judgement"], b[i]["judgement"]) for a, b in [readers] for i in key]
    result = dict(judgements_0_to_3_by_kind=table, agreement=dict(same=sum(a == b for a, b in both), within_one=sum(abs(a - b) <= 1 for a, b in both), items=len(both)),
                  divisions_that_changed_the_string=[sorted(i for i in r if not r[i]["kept"]) for r in readers],
                  passing={k: f"{sum(v['passes'] for v in verdicts if v['kind'] == k)} of {table[k]['items']}" for k in KINDS}, items=verdicts)
    (HERE / "readers.json").write_text(json.dumps(result, indent=1, ensure_ascii=False) + "\n", encoding="utf-8")
    print(json.dumps({k: v for k, v in result.items() if k != "items"}, indent=1))
    for v in verdicts:
        if v["kind"] == "hit" or v["passes"]:
            print(v)


if __name__ == "__main__":
    main()
