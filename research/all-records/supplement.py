"""Apply four published vocabularies and windows to the excluded records."""

from collections import defaultdict, Counter
from pathlib import Path
import sys
import json
from inclusion import HERE, GROUPS, readings, write

for directory in ("eight-bearers", "orders-of-being", "two-addresses", "middle-zero"):
    sys.path.insert(0, str(HERE.parent / directory))
import bearer_census as throne  # noqa: E402
import being_inventory as steps  # noqa: E402
import scan as places  # noqa: E402
import zero_scan as zero  # noqa: E402


def dump(path, obj):
    path.write_text(
        json.dumps(obj, sort_keys=True, ensure_ascii=False, indent=2) + "\n",
        encoding="utf8",
    )


def plain(out, name, source, rows):
    with (HERE.parent / source).open(encoding="utf-8") as f:
        header = f.readline().strip().split(",")
    write(out / name, rows, header)


def compute(base, out):
    texts = [(pin, rows) for pin, _, rows in readings(base, sample="omitted")]
    assert {k for k, p in texts} == {k for k in GROUPS if GROUPS[k]["main"] != k}
    labels = steps.index_forms()
    labels_results = defaultdict(list)
    labelcounts = {
        key: defaultdict(Counter)
        for key in ("corpus", "full", "partial", "control", "overlaps")
    }
    addrs = {k: [] for k in places.FIELDS}
    addresscounts = defaultdict(Counter)
    results = []
    numbers = defaultdict(Counter)
    refcounts = defaultdict(Counter)
    rows = []
    zrows = defaultdict(list)
    seen = set()
    for pin, w, coords, sentences in throne.source_texts(texts):
        seen.add(pin)
        panel = pin[:2]
        found = throne.indexes(w)
        row = refcounts[panel]
        row.update(documents=1, tokens=len(w))
        for key in ("upright", "upright_plural", "divine_name"):
            row["lexical." + key] += len(found[key])
        rows.extend(throne.bearer_refs(pin, w, coords, found))
        rows.extend(throne.pronoun_refs(pin, w, coords, sentences, found))
        rows.extend(throne.upright_refs(pin, w, coords, found))
        throne.scan_graphics(pin, w, coords, row, rows)
        words = list(w)
        steps.study_record(pin, words, coords, labels, labels_results, labelcounts)
        ap = addresscounts[panel]
        ap.update(records=1, tokens=len(words))
        marks = places.index(words)
        places.dialogues(pin, words, coords, marks, ap, addrs)
        places.titles(pin, words, coords, marks, ap, addrs)
    for r in throne.preferred(rows):
        refcounts[r["pin"][:2]]["references." + r["query"]] += 1
        results.append(
            {
                key: r[key]
                for key in (
                    "pin",
                    "p",
                    "start",
                    "end_p",
                    "end",
                    "width",
                    "query",
                    "match",
                    "context",
                )
            }
        )
    write(out / "bearers.csv", results)
    for name in ("records", "full", "overlaps", "jinn-angel", "partial"):
        plain(
            out,
            "series-" + name + ".csv",
            "orders-of-being/" + name + ".csv",
            labels_results[name],
        )
    for name, fields in places.FIELDS.items():
        places.write_tsv(
            out / ("address-" + name + ".tsv"), [fields.split(), *sorted(addrs[name])]
        )
    for pin, words, at, digits in zero.numbered_texts(texts):
        seen.remove(pin)
        p = numbers[pin[:2]]
        p.update(records=1, tokens=len(words))
        spelled = list(zero.number_words(words))
        tagged = zero.index_words(words)
        numeric = sorted(n.begin for n in digits + spelled if not n.compound)
        anchors = list(zero.anchor_pairs(pin, words, at, tagged, numeric))
        zrows["anchors"].extend(anchors)
        p.update(anchor_pairs=len(anchors), precise=sum(r["precise"] for r in anchors))
        targets = sorted(
            [n for n in digits if n.n in zero.TARGETS] + spelled,
            key=lambda n: (n.begin, n.end),
        )
        for n in targets:
            r = zero.numeric_row(pin, words, at, tagged, n)
            zrows["targets"].append(r)
            p[f"target_{n.n}_{n.form}"] += 1
        for name, ns in (("predictions", targets), ("extensions", digits)):
            for a, near in zero.middle_pairs(ns, written_only=name == "extensions"):
                for b in near:
                    record = zero.pair_row(pin, words, at, tagged, a, b)
                    if name == "extensions":
                        record = {"middle": a.n // 10 % 10, **record}
                    zrows[name].append(record)
                    p[name] += 1
    assert not seen
    for name in ("predictions", "extensions", "anchors", "targets"):
        plain(
            out,
            "numeric-" + name + ".csv",
            "middle-zero/zero_" + name + ".csv",
            zrows[name],
        )
    for panel in ("BB", "BH"):
        assert (
            addresscounts[panel]["tokens"]
            == refcounts[panel]["tokens"]
            == numbers[panel]["tokens"]
            == labelcounts["corpus"][panel]["tokens"]
        )
        assert addresscounts[panel]["records"] == sum(
            1 for k, _ in texts if k.startswith(panel)
        )
    dump(
        out / "supplement.json",
        dict(
            bearers=refcounts,
            addresses=addresscounts,
            series=labelcounts,
            numbers=numbers,
        ),
    )
    return results


if __name__ == "__main__":
    compute(Path(sys.argv[1]), HERE)
