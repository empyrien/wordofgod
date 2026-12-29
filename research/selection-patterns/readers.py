"""Make local, deduplicated and unscored readings for independent Arabic or Persian readers."""

import argparse
import csv
from collections import defaultdict
from pathlib import Path

from sample_texts import table, tag

STAGES = {
    "Joins": ("placement",),
    "Cuts": ("choices", "fourth"),
    "Removed": ("removed",),
    "Opening": ("openinga", "openingb", "five", "rearranged"),
    "Next": (
        "furthershort",
        "prefixshort",
        "carriedshort",
        "columnshort",
        "ownshort",
        "unitshort",
        "phaseshort",
        "piecesshort",
        "sevenopen",
        "transfershort",
        "freeshort",
        "deepshort",
        "bestshort",
        "omitshort",
        "foldshort",
        "pairshort",
        "edgeshort",
        "cutshort",
    ),
    "Long": (
        "furtherlong",
        "prefixlong",
        "carriedlong",
        "columnlong",
        "ownlong",
        "unitlong",
        "phaselong",
        "pieceslong",
        "sevenfull",
        "transferlong",
        "freelong",
        "deeplong",
        "bestlong",
        "omitlong",
        "foldlong",
        "pairlong",
        "edgelong",
        "cutlong",
    ),
}
NOTE = """# Reading sheet

Read the original-language passages without consulting the key or another reader. You may
leave unfamiliar material blank. Work with the words in order, respecting even separate
particles. Do not silently supply, correct or move words. Beginning and ending in the
middle of a sentence are allowed. Can you follow one specific thought through the interior?

- 0 means no connected thought.
- 1 means a list, familiar formula or disconnected pieces.
- 2 means a promising stretch with a gap or a doubtful relationship.
- 3 means one unbroken intelligible discourse, with a defensible sense across the interior.

Please give a literal sense, cite two to four decisive words and explain how the thought
continues or where it breaks. Flag a recognized source. Record doubts about the manuscript,
vocalization, boundaries or missing context. These are exercises and excerpts. Please do
not quote any of them as authoritative text. Return UTF-8 CSVs to the organizer.
"""
ADMIN = """# Independent reading

Each folder contains separate packets for one panel. Assign different readers to each
packet where possible. In particular, keep people who see alternatives or opening
selections separate from those who read continuations. Give each reader just the instructions
and the packet assigned. Keep this organizer file and the key private. There are no model
grades on the reading sheets.

Use two independent judgments per passage at each length. Record all readings, including
uncertainty and disagreement. A top grade from both readers requires a separate comparison
of the meanings, verification against the originals and inspection of the cuts. A passage
that occurs in several trials is printed once per panel and stage and has several key rows.
For a small first panel, start with Joins. It contains 32 distinct passages in eight packets
per panel. After standalone assessments are returned, a separate pair of readers can compare
the texts in Relations. The Context packets compare the longer examples against their originals,
with eight everyday checks. Those two folders use categories of meaning. All the other folders
use fluency scores. The Close packets contain one Arabic passage each for a more demanding
check. They include separate editions of the same passage. Do not distribute the enclosing
folder or category names. A reader must not see multiple versions of the same underlying
passage. The neutral repeat duplicates the earlier sheets and does not require extra cards.

This material uses the public Partial Inventory and explicitly invented calibration exercises.
Keep working excerpts local.
"""


def save(f, rows):
    with f.open("x", encoding="utf-8-sig", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerows(rows)


COMPARE = """# Two readings

Read A as written, then compare B. Both may be shortened. They can open or close in the
middle of a sentence. Do not repair a broken phrase by supplying words from B.
Indicate the most important change when going from B to A.

* 0 means a break inside A that prevents a coherent reading.
* 1 means the same claim or an abridgment with the same relationships.
* 2 means losing a restriction, condition, negation or reference changes the scope or force.
* 3 means a specific new intelligible relationship between surviving words, such as a
  different object for a verb. Simple generalization or reversal goes under 2.

These are categories. They do not express a preference. Quote the decisive join and
explain both readings briefly. Note uncertainties. Leave a case blank if outside your
expertise. Do not attribute these exercises to an author or quote them as scripture.
Return the UTF-8 CSV to the organizer.
"""


def comparisons(data, packets, dest, master):
    for study, label in (("meaning", "Context"), ("relations", "Relations")):
        rows = table(data, study + "-cases")
        texts = {r["id"]: r for r in table(packets, study + "-local")}
        assert len(rows) == len(texts)
        for panel in (1, 2):
            name = f"{label}-{panel}"
            folder = dest / "Readers" / name
            folder.mkdir(parents=True)
            (folder / "Instructions.md").write_text(COMPARE, encoding="utf8")
            sets = defaultdict(list)
            for row in rows:
                doc = texts[row["id"]]
                a, b = doc["shorter"], doc["reference"]
                assert a[0] not in "=+-@\t\r\n" and b[0] not in "=+-@\t\r\n"
                assert tag(a) == row.get("reading", row.get("selected_sha256"))
                assert tag(b) == row.get("context", row.get("comparison_sha256"))
                token = "R" + tag(name + "/" + row["id"])[:10]
                file = f"{int(row['pile']):02}.csv"
                sets[file].append((token, a, b, "", "", ""))
                master.append((name, file, token, study, row["item"], row["id"], tag(a + "\n" + b)))
            for file, group in sets.items():
                save(
                    folder / file,
                    [["card", "A", "B", "class", "evidence", "notes"], *sorted(group)],
                )
                with (folder / file).open(encoding="utf-8-sig") as stream:
                    assert [tuple(z.values()) for z in csv.DictReader(stream)] == sorted(group)
        print(label, len(rows), "comparisons in", len(sets), "packets per panel")


CLOSE = (
    NOTE
    + """
Check pronoun reference, agreement, conjunctions and the complements each verb needs.
Distinguish defensible ellipsis or personification from a forced repair. If the passage is
familiar, read it once more and mark anything you supplied from memory.
"""
)


def close_readings(data, packets, dest, master):
    rows = table(data, "collation-cases")
    text = {r["id"]: r["text"] for r in table(packets, "collation-local")}
    assert len(rows) == len(set(text.values())) == 12
    for panel in (1, 2):
        name = f"Close-{panel}"
        folder = dest / "Readers" / name
        folder.mkdir(parents=True)
        (folder / "Instructions.md").write_text(CLOSE, encoding="utf8")
        for j, row in enumerate(sorted(rows, key=lambda z: tag(name + "/" + z["id"])), 1):
            ident = row["id"]
            passage = text[ident]
            assert tag(passage) == row["sha256"] and passage[0] not in "=+-@\t\r\n"
            code = "C" + tag(name + "/" + ident)[:10]
            file = f"{j:02}.csv"
            entry = [code, passage, "", "", "", "", ""]
            save(
                folder / file,
                [["card", "passage", "score", "sense", "evidence", "recognized", "notes"], entry],
            )
            with (folder / file).open(encoding="utf-8-sig") as stream:
                assert [list(z.values()) for z in csv.DictReader(stream)] == [entry]
            master.append((name, file, code, "collation", "R05-03", ident, tag(passage)))
    print("Close", len(rows), "separate readings per panel")


def generate(data, packets, dest):
    dest.mkdir(parents=True, exist_ok=False)
    (dest / "Organizer.md").write_text(ADMIN, encoding="utf-8")
    master = [["panel", "file", "card", "study", "item", "original_id", "sha256"]]
    covered = [s for group in STAGES.values() for s in group]
    assert len(set(covered)) == len(covered)
    assert {p.name.removesuffix("-key.csv") for p in data.glob("*-key.csv")} <= set(covered)
    for stage, studies in STAGES.items():
        by = defaultdict(list)
        for study in studies:
            if not (data / (study + "-key.csv")).exists():
                continue
            original = {r["id"]: r["text"] for r in table(packets, study + "-local")}
            keyrows = table(data, study + "-key")
            assert len(keyrows) == len(original)
            for row in keyrows:
                text = original[row["id"]]
                assert tag(text) == row["sha256"] and text[0] not in "=+-@\r\n\t"
                by[text].append((study, row["item"], row["id"], row["pin"]))
        if not by:
            continue
        # Keep appearances of each work apart, including both outer-letter directions.
        mult = defaultdict(set)
        for s, refs in by.items():
            for _, _, _, pin in refs:
                mult[pin].add(s)
        n = max((len(by) + 8) // 9, max(map(len, mult.values())))
        for panel in (1, 2):
            name = stage + "-" + str(panel)
            folder = dest / "Readers" / name
            folder.mkdir(parents=True)
            (folder / "Instructions.md").write_text(NOTE, encoding="utf-8")
            batches = [[] for _ in range(n)]
            sources = [set() for _ in range(n)]
            sequence = sorted(by, key=lambda s: (-len(by[s]), tag(name + "/placement/" + s)))
            expected = {}
            for s in sequence:
                pins = {r[-1] for r in by[s]}
                j = min(
                    range(n),
                    key=lambda i: (len(pins & sources[i]), len(batches[i]), tag(name + s + str(i))),
                )
                ident = "R" + tag(name + "/anon/" + s)[:10]
                assert ident not in expected
                expected[ident] = s
                assert not pins & sources[j], "A reader would see two versions of one work"
                batches[j].append((ident, s))
                sources[j].update(pins)
                filename = f"{j + 1:02}.csv"
                master.extend(
                    (name, filename, ident, study, item, orig, tag(s))
                    for study, item, orig, p in by[s]
                )
            actual = {}
            for j, batch in enumerate(batches):
                path = folder / f"{j + 1:02}.csv"
                save(
                    path,
                    [["card", "passage", "score", "sense", "evidence", "recognized", "notes"]]
                    + [[key, s, "", "", "", "", ""] for key, s in sorted(batch)],
                )
                with path.open(encoding="utf-8-sig") as fd:
                    for row in csv.DictReader(fd):
                        assert not any(
                            row[k] for k in ["score", "sense", "evidence", "recognized", "notes"]
                        )
                        assert row["card"] not in actual
                        actual[row["card"]] = row["passage"]
            assert actual == expected and len(actual) == len(by)
        print(stage, len(by), "readings in", n, "packets per panel")
    comparisons(data, packets, dest, master)
    close_readings(data, packets, dest, master)
    save(dest / "organizer-only.csv", master)


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("packets", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument("--data", type=Path, default=Path(__file__).resolve().parent / "data")
    args = cli.parse_args()
    generate(args.data, args.packets, args.destination)
