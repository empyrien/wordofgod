"""Check two forms of address independently of the direction being scored."""

import argparse
from collections import defaultdict
import csv
import json
from pathlib import Path

from all_things import FORMS, thing
from sun import HERE, paragraphs, records, emit

OLD = {"BH09507", "BH00948"}


def last(pre):
    you = full = people = 0
    for i, word in enumerate(pre):
        if word in {"انك", "وانك", "فانك"} and pre[i + 1 : i + 2] == ["انت"]:
            you = i + 1
            if pre[i + 2 : i + 3] == ["الله"]:
                full = i + 1
        if word == "ياقوم" or pre[i : i + 2] == ["يا", "قوم"]:
            people = i + 1
    return you, full, people


def call(you, people):
    if you > people:
        return "add"
    return "drop" if people > you else ""


def tally(data, key):
    marked = [r for r in data if r[key]]
    return dict(
        pairs=len(data),
        scored=len(marked),
        you=sum(r[key] == "add" for r in marked),
        people=sum(r[key] == "drop" for r in marked),
        right=sum(r[key] == r["mode"] for r in marked),
        shorter_first=sum(r["mode"] == "add" for r in marked),
    )


def run(volumes, collection, out):
    index = defaultdict(list)
    with (HERE / "echo-pairs.csv").open(encoding="utf8") as f:
        for row in csv.DictReader(f):
            index[row["id"], int(row["paragraph"])].append(row)
    scored = []
    plain = []
    for item in records(volumes, collection):
        k = item.key
        panel = k[:2] if k[0].isupper() else "BRL"
        for n, w in paragraphs(item):
            for r in index.pop((k, n), []):
                i = int(r["start"]) - 1
                j = i + int(r["distance"])
                assert (w[i], w[j], " ".join(w[i + 1 : j])) == (
                    r["a"],
                    r["b"],
                    r["inside"],
                )
                you, full, people = last(list(w[:i]))
                scored.append(
                    dict(
                        panel=panel,
                        id=k,
                        paragraph=n,
                        start=i + 1,
                        mode=r["mode"],
                        sun=int("شمس" in w[i + 1 : j]),
                        old=int(k in OLD),
                        you=you,
                        full=full,
                        people=people,
                        short_call=call(you, people),
                        full_call=call(full, people),
                    )
                )
            if not FORMS.keys().isdisjoint(w):
                for i in range(len(w) - 1):
                    if w[i] in FORMS and w[i + 1].startswith("كل") and thing(w, i + 1):
                        plain.append(
                            dict(
                                panel=panel,
                                id=k,
                                paragraph=n,
                                start=i + 1,
                                word=w[i],
                                context=" ".join(w[max(i - 8, 0) : i + 11]),
                            )
                        )
    assert not index
    summary = {}
    for panel in ("BH", "BB", "AB", "BRL"):
        for solar in (True, False):
            data = [
                r
                for r in scored
                if r["panel"] == panel and not r["old"] and (not solar or r["sun"])
            ]
            first = {}
            for r in data:
                first.setdefault(r["id"], r)
            for label, subset in [("first", list(first.values())), ("all", data)]:
                for cue in ("short_call", "full_call"):
                    name = "_".join((panel, "solar" if solar else "any", label, cue))
                    summary[name] = tally(subset, cue)
                    if panel == "BH":
                        print(name, summary[name])
    emit(out, "address", scored)
    emit(out, "plain-all", plain)
    (out / "address.json").write_text(
        json.dumps(summary, indent=2) + "\n", encoding="utf8"
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O.")
    parser = argparse.ArgumentParser()
    parser.add_argument("volumes", type=Path)
    parser.add_argument("collection", type=Path)
    parser.add_argument("--out", type=Path, default=HERE)
    args = parser.parse_args()
    run(args.volumes, args.collection, args.out)
