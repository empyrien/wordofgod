"""Stage 2 of the article test: wider anchors, votes for blind readers. Usage: python3 stage2.py COLLECTION"""
import csv, json, re, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE))
import run
from run import inventory, tokens, numbers, candidates, seen_places, tabled, show, WINDOW

NAMES = {"اسم", "اسمه", "اسمها", "اسمي", "اسمك"}


def anchor(t):
    return isinstance(t, str) and ("عدد" in t or "حساب" in t or t in NAMES or t[0] in "وبفل" and t[1:] in NAMES)


def windows(folder):
    for pin, _, raw in inventory.records(folder):
        for k, text in enumerate(inventory.paragraphs(raw), 1):
            row = tokens(re.sub(r"^\W*\d+", " ", text))
            anchors = [i for i, t in enumerate(row) if anchor(t)]
            if not anchors:
                continue
            marks = sorted({j for i in anchors for j in range(max(0, i - WINDOW), min(len(row), i + WINDOW + 1))})
            segment = []
            for j in marks:
                if segment and j != segment[-1] + 1:
                    yield pin, k, [row[x] for x in segment]
                    segment = []
                segment.append(j)
            if segment:
                yield pin, k, [row[x] for x in segment]


def main(folder):
    seen = seen_places()
    old = {(r["author"], r["stem"], r["number"], r["form"]) for r in csv.DictReader(open(HERE / "votes.csv", encoding="utf-8"))}
    votes = defaultdict(list)
    for pin, k, window in windows(folder):
        if (pin, k) in seen or tabled(pin, k):
            continue
        nums = numbers(window)
        for token, stem, bare, full in candidates(window, set()):
            if stem == "له":
                continue
            for form, v in (("without", bare), ("with", full)):
                if v in nums and (pin[:2], stem, str(v), form) not in old:
                    votes[pin[:2], stem, v, form].append((pin, k, token, show(window)))
    rows = []
    for i, ((author, stem, v, form), places) in enumerate(sorted(votes.items(), key=lambda x: (x[1][0][0], x[1][0][1])), 1):
        pin, k, token, text = places[0]
        rows.append(dict(item=i, author=author, word=token, stem=stem, number=v, form=form, places=len(places),
                         pin=pin, paragraph=k, link=inventory.link(pin, k), window=text,
                         all_places="; ".join(f"{p} ¶{q}" for p, q, *_ in places)))
    with open(HERE / "stage2-votes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]))
        w.writeheader()
        w.writerows(rows)
    with open(HERE / "stage2-items.txt", "w", encoding="utf-8") as f:
        for r in rows:
            f.write(f"{r['item']}. Word: {r['word']}   Number: {r['number']}   Place: {r['pin']} ¶{r['paragraph']}\n   Passage: {r['window']}\n\n")
    print(len(rows), "votes;", sum(r["author"] == "BB" for r in rows), "of the Báb;",
          sum(r["form"] == "without" for r in rows), "without")


if __name__ == "__main__":
    main(Path(sys.argv[1]))
