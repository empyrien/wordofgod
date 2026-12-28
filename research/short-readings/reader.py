"""Local independent-reader forms. One displayed text per length, two blinded panels."""

import argparse
import csv
from collections import defaultdict
from hashlib import sha256
from itertools import chain
from pathlib import Path

ROOT = Path(__file__).resolve().parent
STUDIES = ("places", "marks", "trail", "gain")
FIELDS = ["card", "passage", "score", "sense", "join_or_break", "recognized_source", "uncertainty"]
NOTE = """# Independent reading sheet

Assess the original Arabic or Persian in this folder. Return the filled CSV to the organizer.
You can leave a row blank when the language is outside your expertise. Use the other notes
field for any uncertainty. The numbers identify rows. Some readings may be fragments of a
longer sentence. They may be quotations or experimental selections. Do not infer authorship.

Read from beginning to end. Do not insert, rearrange, silently correct or borrow any words.
The edges may be open. Is there a single specific thought through the middle?

- 0 means no coherent thought.
- 1 means a list, formula or isolated pieces.
- 2 means a promising stretch with a doubtful transition or internal break.
- 3 means unbroken discourse through the whole passage.

Give a literal sense and cite two to four decisive words at a join or break. If you
award 3, say how the idea develops later on. Record any recognized source. Keep your
reading independent of the other packets, earlier results, commentary and translations.
Save your copy as UTF-8. Do not publish the excerpts as a passage from the Writings.
"""


def digest(t):
    return sha256(t.encode()).hexdigest()


def load(path):
    with path.open(encoding="utf-8-sig", newline="") as stream:
        return list(csv.DictReader(stream))


def table(f, fields, rows):
    with f.open("x", encoding="utf-8-sig", newline="") as stream:
        w = csv.writer(stream, lineterminator="\n")
        w.writerow(fields)
        w.writerows(rows)


def forms(decks, root, studies=STUDIES):
    root.mkdir(parents=True, exist_ok=False)
    key = []
    for length, label in [("Start", "Opening"), ("Long", "Full")]:
        texts = defaultdict(set)
        groups = defaultdict(set)
        for name in studies:
            section = name + length
            rows = {r["id"]: r for r in load(ROOT / "data" / (section + "-key.csv"))}
            shown = load(decks / (section + "-all.csv"))
            assert len(shown) == len(rows)
            for r in shown:
                original = rows[r["id"]]
                text = r["text"]
                assert digest(text) == original["sha256"]
                assert not text.startswith(("=", "+", "-", "@", "\n", "\r"))
                texts[text].add(r["id"])
                groups[text].add(original["group"])
        for panel in (1, 2):
            folder = root / "Readers" / (label + "-" + str(panel))
            folder.mkdir(parents=True)
            (folder / "Instructions.md").write_text(NOTE)
            # Distribute related passages, including repeated winners across studies.
            n = (len(texts) + 8) // 9
            batches = [[] for _ in range(n)]
            dealt = [set() for _ in range(n)]
            salt = f"outside/{label}/{panel}/"
            for s in sorted(texts, key=lambda q: (-len(groups[q]), digest(salt + q))):
                i = min(
                    range(n),
                    key=lambda j: (
                        len(groups[s] & dealt[j]),
                        len(batches[j]),
                        digest(salt + str(j) + s),
                    ),
                )
                code = "R" + digest(salt + "name/" + s)[:10]
                batches[i].append([code, s, "", "", "", "", ""])
                dealt[i] |= groups[s]
                for ident in sorted(texts[s]):
                    key.append([folder.name, f"{i + 1:02d}", code, ident, digest(s)])
            for i, rows in enumerate(batches, 1):
                table(folder / f"{i:02d}.csv", FIELDS, rows)
            assert len({r[0] for r in chain(*batches)}) == len(texts)
            print(folder.name, len(texts), "texts in", n, "sheets")
    table(root / "organizer-only.csv", ["panel", "sheet", "card", "source_id", "sha256"], key)
    (root / "Organizer.md").write_text("""# For the organizer

Give each reader just one folder in Readers or one CSV with its instructions.
Keep the two opening panels independent. Record both judgments before releasing
full readings to two different panels. A score of 3 from both readers is the first
threshold. Compare their actual interpretations and inspect the source contexts next.
Do not count a repeated display as another independent result. The private organizer
file relates each card to every occurrence of the same text. It has no scores.
The texts come from the public inventory. Keep these working copies local.
""")
    check(root)


def check(root):
    expected = {(r["panel"], r["card"]): r["sha256"] for r in load(root / "organizer-only.csv")}
    seen = set()
    for f in (root / "Readers").glob("*/*.csv"):
        for r in load(f):
            k = f.parent.name, r["card"]
            assert k not in seen and digest(r["passage"]) == expected[k]
            assert r["score"] in ("", "0", "1", "2", "3")
            seen.add(k)
    assert seen == set(expected)
    print("Checked every card and source digest")


if __name__ == "__main__":
    cli = argparse.ArgumentParser()
    cli.add_argument("decks", type=Path)
    cli.add_argument("destination", type=Path)
    cli.add_argument(
        "--petitions",
        action="store_true",
        help="Use the earlier cross-work Arabic decks (both types) instead",
    )
    a = cli.parse_args()
    if a.petitions:
        ROOT = ROOT.parent / "two-openings"
        forms(a.decks, a.destination, ("part1", "part2", "part3", "part4"))
    else:
        forms(a.decks, a.destination)
