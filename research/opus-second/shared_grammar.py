"""All controls borrow exactly the real grammatical options. See shared-grammar-plan.md."""
import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path

from corpus import read_json
from rule import KNOWN, Shapes, UNIT, options, profile
import study


def compose(lab, actual, shape):
    test = study.Pairing(lab, shape)
    empty = ((), ())
    changes = []
    edge = set()
    for original, (fake, true) in enumerate(zip(test.twins, actual.twins)):
        different = (fake or empty)[0]
        grammatical = (true or empty)[1]
        assert not (set(different) & set(grammatical))
        changes.append((different, grammatical) if different or grammatical else None)
        if any(lab.ref.families[v] == KNOWN for v in (*different, *grammatical)):
            edge.add(original)
    test.twins, test.edge = changes, edge
    return test


def crossings(lab, panel, choices, threshold):
    limits = study.scan(lab, choices, panel)
    assert len(limits) == len(panel.start)
    above = [p for p, v in enumerate(limits) if v >= threshold]
    found = study.settle(lab, choices, panel, above, threshold)
    by_family, hits = defaultdict(list), {}
    for pos, frame in found.items():
        run = study.reach(frame["steps"], threshold)
        if run:
            p = int(pos)
            hits[p] = run
            by_family[panel.family[panel.record[p]]].append(p)
    for family, paragraphs in by_family.items():
        with choices.reading(panel, family):
            for p in paragraphs:
                hit = hits[p]
                a, b = hit["start"], hit["end"]
                sequence = panel.text(p)
                # No eligible end earlier in the paragraph (without using any bound).
                before = profile(options(sequence[:b], choices.twins, lab.small), lab.ref.s, lab.names)[1]
                assert not before or before["score"] < threshold
                path, mask = hit["words"], hit["changed"]
                assert len(path) == b + 1 - a == len(mask)
                score, streak, kinds, used = 0, 0, [], set()
                for j, w in enumerate(path):
                    original = sequence[a + j]
                    assert mask[j] == (w != original)
                    if original == w:
                        streak += int(len(lab.names[w]) > 2)
                        assert streak < 3
                        kinds.append("-")
                    else:
                        streak = 0
                        x, y = choices.twins[original]
                        assert (w in x) != (w in y)
                        assert lab.ref.families[w] >= KNOWN
                        if w in x:
                            used.add(w)
                        kinds.append("L" if w in x else "G")
                    if j and (mask[j] or mask[j - 1]):
                        score += lab.ref.s(path[j - 1], w)
                assert len(used) >= 4 and kinds[0] == kinds[-1] == "L"
                assert score == hit["score"] and score >= threshold
                hit["kinds"] = "".join(kinds)
    return hits


def tally(panel, hits):
    overall, families = Counter(), defaultdict(set)
    for p in hits:
        _, family, author, *_ = panel.records[panel.record[p]]
        for group in ("all", author):
            overall[group] += 1
            families[group].add(family)
    return [value for group in ("all", "BB", "BH") for value in (overall[group], len(families[group]))]


def test(out, checked, destination):
    if not __debug__:
        raise SystemExit("Enable assertions")
    start = study.Run(out)
    start.freeze()
    lab = study.Lab(start)
    level = int(read_json(out / "threshold.json")["T"] * UNIT)
    restricted = read_json(checked / "lexical.json")
    assert level == restricted["threshold"]
    smaller = [restricted["real"]] + restricted["controls"]
    panel = lab.panels["searched"]
    actual = study.Pairing(lab, Shapes())
    data = []
    destination.mkdir(parents=True, exist_ok=False)
    with (destination / "paths.csv").open("x", encoding="utf-8", newline="") as f:
        rows = csv.writer(f, lineterminator="\n")
        rows.writerow("map pin family paragraph first last score changes words".split())
        for i, shape in enumerate([Shapes()] + study.pairings(start)):
            folder = study.control_folder(out, i - 1) if i else out / "real"
            old = {h["paragraph"]: h["run"] for h in read_json(folder / "passages.json")}
            bare = {h["paragraph"]: h["run"] for h in smaller[i]["first_passages"]}
            mixed = compose(lab, actual, shape)
            if not i:
                assert mixed.twins == actual.twins and mixed.edge == actual.edge
            result = crossings(lab, panel, mixed, level)
            assert set(bare) <= set(old) and set(bare) <= set(result)
            if not i:
                assert set(old) == set(result)
                for p, q in old.items():
                    assert all(result[p][k] == v for k, v in q.items())
            for p, hit in sorted(result.items()):
                pin, family, *_ = panel.records[panel.record[p]]
                a, b = [panel.place(panel.start[p] + hit[edge]) for edge in ("start", "end")]
                rows.writerow([i, pin, family, a["paragraph"], a["word"], b["word"], hit["score"],
                               hit["kinds"], " ".join(lab.names[w] for w in hit["words"])])
            data.append([i, *tally(panel, old), *tally(panel, bare), *tally(panel, result)])
            if i % 10 == 0:
                print("finished through", i, flush=True)
    fields = [f"{case}_{side}_{unit}" for case in ("original", "bare", "shared")
              for side in ("all", "BB", "BH") for unit in ("paragraphs", "families")]
    with (destination / "counts.csv").open("x", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["map"] + fields)
        out.writerows(data)
    with (destination / "rank.csv").open("x", encoding="utf-8", newline="") as f:
        out = csv.writer(f, lineterminator="\n")
        out.writerow(["measure", "real", "as_many_or_more", "comparisons"])
        for j, field in enumerate(fields, 1):
            out.writerow([field, data[0][j], sum(row[j] >= data[0][j] for row in data[1:]), len(data) - 1])


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("checks", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    test(args.run, args.checks, args.destination)
