"""Reattach the masked excerpts by ID and replay the frozen judgments.

The saved responses include the human-language assessments, without another
copy of the source columns. Rerunning the search reconstructs those columns.
Run against the completed original packet, before or after its own judge step.
"""
import argparse
from collections import Counter
import csv
from pathlib import Path
from tempfile import TemporaryDirectory
from hashlib import sha256

from corpus import read_json
import packet

ROOT = Path(__file__).resolve().parent / "readings"


def rows(path):
    with path.open(encoding="utf-8", newline="") as handle:
        return list(csv.reader(handle, delimiter="\t"))


def reduce_sheet(blank, filled, upto, destination):
    first, second = rows(blank), rows(filled)
    assert first[0] == second[0]
    assert [r[:upto] for r in first[1:]] == [r[:upto] for r in second[1:]]
    columns = second[0][:1] + second[0][upto:]
    kept = [r[:1] + r[upto:] for r in second[1:]]
    with destination.open("x", encoding="utf-8", newline="") as f:
        csv.writer(f, delimiter="\t", lineterminator="\n").writerows([columns] + kept)


def restore(blank, ratings, upto, place):
    labels, *sheets = rows(blank)
    cols, *judgments = rows(ratings)
    assert labels[:1] + labels[upto:] == cols
    assert [q[0] for q in sheets] == [j[0] for j in judgments]
    assert len(set(j[0] for j in judgments)) == len(judgments)
    restored = [q[:upto] + j[1:] for q, j in zip(sheets, judgments)]
    with place.open("w", encoding="utf-8", newline="") as handle:
        csv.writer(handle, delimiter="\t", lineterminator="\n").writerows([labels] + restored)
    return place


def order_checks(run, result):
    cards = read_json(run / "packet/key/sets.json")
    ids = read_json(run / "packet/key/items.json")
    for card in cards:
        shown = [row["text"] for row in card["orders"]]
        assert len(set(shown)) == len(shown)
        for alternative in shown[1:]:
            assert Counter(alternative.split()) == Counter(shown[0].split())
            for edge in (0, -1):
                assert alternative.split()[edge] == shown[0].split()[edge]
        name = card["name"]
        judgment = result["sets"][name]
        assert judgment["readable"] == (len(shown) == 3)
        rated = True
        for reader in ("1", "2"):
            marks = {}
            for row in rows(run / f"packet/judged/reader-{reader}.tsv")[1:]:
                group, which = ids[reader][row[0]]
                if group == name:
                    assert row[1] == shown[which]
                    marks[which] = int(row[-1])
            assert set(marks) == set(range(len(shown)))
            rated &= (len(marks) == 3 and marks[0] >= 3 and marks[0] > max(marks[1], marks[2]))
        assert judgment["rated"] == rated
        assert judgment["reads"] == (rated and judgment["same_assertion"] and not judgment["ambiguous"])
    by_name = {s["name"]: s for s in cards}
    next_path = run / "packet/next"
    lookup = read_json(next_path / "key.json")["items"]
    confirms = Counter()
    for reader in ("1", "2"):
        for row in rows(next_path / f"reader-{reader}-returned.tsv")[1:]:
            key = lookup[reader][row[0]]
            card = by_name[key["set"]]
            assert result["sets"][key["set"]]["reads"] and not card["whole_run"]
            assert row[1] == card["orders"][0]["text"]
            assert row[2:5] == [by_name[t]["next"]["text"] for t in key["options"]]
            assert len(set(row[2:5])) == 3
            right = "ABC"[row[2:5].index(card["next"]["text"])]
            assert right == key["right"]
            if row[-3] == right and row[-2] == "yes" and row[-1].strip():
                confirms[key["set"]] += 1
    for name, score in result["sets"].items():
        assert score["goes_on"] == (confirms[name] == 2)
    return len(cards)


def persist(folder, filename, data, saving):
    path = folder / filename
    if saving:
        with path.open("xb") as file:
            file.write(data)
    elif path.read_bytes() != data:
        raise ValueError(f"Different artifact: {path}")


def main():
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("run", type=Path)
    p.add_argument("--save", type=Path, help="write reduced responses after the final verdict")
    args = p.parse_args()
    if not __debug__:
        raise SystemExit("Verification requires assertions.")
    run = args.run
    config = read_json(run / "frozen.json")
    extra = bool(config.get("followup"))
    if extra:
        import followup
        packet.go_on = followup.go_on
    root = args.save or (ROOT / "followup" if extra else ROOT)
    sheets = run / "packet"
    scored, later = sheets / "judged", sheets / "next"
    if args.save:
        root.mkdir(exist_ok=False, parents=True)
    with TemporaryDirectory() as tmp:
        def handle(original, filled, name, start):
            if args.save:
                reduce_sheet(original, filled, start, root / name)
            return restore(original, root / name, start, Path(tmp) / name)
        first = [handle(sheets / f"reader-{r}.tsv", scored / f"reader-{r}.tsv",
                        f"reader-{r}.tsv", 2) for r in (1, 2)]
        sizes = packet.judge(run, *first)
        third = handle(scored / "third.tsv", scored / "third-returned.tsv", "third.tsv", 3)
        alternative = None
        if sizes["next_best"]:
            alternative = handle(scored / "next-best.tsv", scored / "next-best-returned.tsv",
                                 "next-best.tsv", 4)
        packet.judge(run, *first, third, alternative)
        second = [handle(later / f"reader-{r}.tsv", later / f"reader-{r}-returned.tsv",
                         f"continuation-{r}.tsv", 5) for r in (1, 2)]
        outcome = packet.verdict(run, *second, config["plan"]["genuine_least"])
        n = order_checks(run, outcome)
        persist(root, "verdict.json", (sheets / "verdict.json").read_bytes(), args.save)
        hashes = [f"{sha256(p.read_bytes()).hexdigest()}  {p.relative_to(sheets).as_posix()}"
                  for p in sorted(sheets.rglob("*")) if p.is_file()]
        persist(root, "packet.sha256", ("\n".join(hashes) + "\n").encode(), args.save)
        for name in ["third", "next-best"] if sizes["next_best"] else ["third"]:
            reasons = root / (name + "-reasons.tsv")
            if not args.save or reasons.is_file():
                response = dict(rows(root / (name + ".tsv"))[1:])
                detail = rows(reasons)[1:]
                assert len(response) == len(detail)
                assert response == {k: yes for k, yes, why in detail if why.strip()}
        print(f"Verified {n} sets and the recorded judgments.")


if __name__ == "__main__":
    main()
