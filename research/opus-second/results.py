"""Link the reader judgments and control choices to each selected place."""
import argparse
from collections import Counter, defaultdict
import csv
from pathlib import Path

from corpus import digest, read_json
from printed import table


def report(run, other, assessment, folder):
    from availability import closed
    judged, withheld = closed(run, other, assessment)
    path = assessment / "packet"
    def content(path):
        with path.open(encoding="utf-8", newline="") as f:
            return {row[0]: row[1:] for row in list(csv.reader(f, delimiter="\t"))[1:]}
    sources = read_json(run / "panels/searched/records.json")
    positions = {pin: (family, author, lang) for pin, family, author, lang, *_ in sources}
    results, answers, passages, overlaps = [], [], [], defaultdict(list)
    for packet_dir in [run / "packet", other / "packet"]:
        def load(name):
            return read_json(packet_dir / name)
        cards = load("key/sets.json")
        verdict = judged if packet_dir == other / "packet" else {}
        keys = load("key/items.json")
        next_ = read_json(path / "next/key.json")["items"] if verdict else {}
        for card in cards:
            name, kind = card["name"], card["kind"]
            start, last = card["from"], card["to"]
            family, author, lang = positions[start["pin"]]
            rights, success = [], 0
            state = verdict.get(name)
            overlaps[card["paragraph"], card["first"], tuple(card["words"])].append(name)
            later = card["next"]
            if state is None:
                reason = "withheld because of " + " and ".join(withheld[name]) if name in withheld else "missing assessment"
                results.append([name, kind, card["pairing"], card.get("target", ""), card.get("restricted", 0),
                                author, lang, family, start["pin"], start["paragraph"], start["word"], last["word"],
                                len(card["words"]), sum(card["changed"]), card.get("score") or 0,
                                "", "", "", "", "", "", "", int(bool(later.get("words"))), later.get("gain", ""),
                                "", "", "", reason])
                for r in ("1", "2"):
                    answers.extend([name, r, i, k, "", ""] for i, (label, k) in keys[r].items() if label == name)
                continue
            decision = digest("third id", name)[:8]
            for r in ("1", "2"):
                marks = content(path / f"judged/reader-{r}.tsv")
                choices = content(path / f"next/reader-{r}-returned.tsv")
                for i, (label, k) in keys[r].items():
                    if label == name:
                        assert int(marks[i][-1]) == state["ratings"][r][str(k)]
                        assert marks[i][0] == card["orders"][k]["text"]
                        answers.append([name, r, i, k, marks[i][-1], marks[i][-2]])
                for token, choice in next_[r].items():
                    if choice["set"] != name:
                        continue
                    pick = choices[token][-3]
                    good = pick == choice["right"] and choices[token][-2] == "yes"
                    success += int(good)
                    rights.append([name, r, token, *choice["options"], choice["right"], pick, int(good)])
            assert state["goes_on"] == (success == 2)
            passages += rights
            later = card["next"]
            rows = state["ratings"]
            results.append([name, kind, card["pairing"], card.get("target", ""), card.get("restricted", 0),
                            author, lang, family, start["pin"], start["paragraph"], start["word"], last["word"],
                            len(card["words"]), sum(card["changed"]), card.get("score") or 0, decision,
                            *[" ".join(str(rows[r][str(n)]) for n in range(len(rows[r]))) for r in ("1", "2")],
                            *[int(state[k]) for k in ("rated", "same_assertion", "ambiguous", "reads")],
                            int(bool(later.get("words"))), later.get("gain", ""), len(rights) // 2,
                            success, int(state["goes_on"]),
                            state.get("no_continuation") or later.get("missing", "")])
    assert all(len(row) == 28 for row in results)
    table(folder / "sets.csv",
          "id kind map matched_to restricted author language family pin paragraph from to length changed score "
          "third_id reader_1 reader_2 favored same_assertion ambiguous reads next_available gain "
          "next_tested chosen_correctly both_continue stop", results)
    table(folder / "item-ids.csv", "set reader item order score familiar", sorted(answers))
    table(folder / "later.csv", "set reader id A B C right chosen affirmed", passages)
    table(folder / "overlap.csv", "first same_place_same_words", (
        [names[0], also] for names in overlaps.values() for also in names[1:]))
    print("Verified", len(results), "sets.", dict(Counter(row[1] for row in results)))


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("other", type=Path)
    parser.add_argument("assessment", type=Path)
    parser.add_argument("destination", type=Path)
    args = parser.parse_args()
    report(args.run, args.other, args.assessment, args.destination)
