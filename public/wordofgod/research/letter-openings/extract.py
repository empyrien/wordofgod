"""List the first word after every full invocation in the Báb's texts, without computing any sum.

Usage: python3 extract.py COLLECTION candidates.json judge-list.md
"""
import json
import random
import re
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "partial-inventory")]
from header_review import letters
import inventory

INVOCATION = ["بسم", "الله", "الرحمن", "الرحيم"]
SKIP = {"BB00002"}


def main():
    collection, out, listing = map(Path, sys.argv[1:4])
    places, texts, invocations, dropped = defaultdict(list), 0, 0, []
    for pin, _, raw in inventory.records(collection, "BB"):
        if pin in SKIP:
            continue
        texts += 1
        words = [(n, word, letters(word)) for n, p in enumerate(inventory.paragraphs(raw), 1) for word in p.split()]
        words = [w for w in words if w[2]]
        for i in range(len(words) - 4):
            if [w[2] for w in words[i:i + 4]] != INVOCATION:
                continue
            invocations += 1
            j = i + 4
            group = [words[j]]
            # Join letters typed apart.
            while len(group[-1][2]) == 1 and len(group[0][2]) == 1 and j + len(group) < len(words) and len(words[j + len(group)][2]) == 1:
                group.append(words[j + len(group)])
            form = "".join(w[2] for w in group)
            if not 2 <= len(form) <= 10:
                dropped.append([pin, words[j][0], form])
                continue
            after = " ".join(w[1] for w in words[j + len(group):j + len(group) + 8])
            places[form].append(dict(pin=pin, paragraph=words[j][0], typed=" ".join(w[1] for w in group), after=after))
    forms = sorted(places)
    random.Random(20261212).shuffle(forms)
    rows = [dict(id=f"w{n:03d}", form=form, places=places[form]) for n, form in enumerate(forms, 1)]
    out.write_text(json.dumps(dict(texts=texts, invocations=invocations, dropped_by_length=dropped, words=rows), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    lines = ["| id | word as typed | words that follow | times |", "| --- | --- | --- | --- |"]
    for row in rows:
        seen = row["places"][:2]
        lines.append(f"| {row['id']} | {seen[0]['typed']} | {' // '.join(p['after'] for p in seen)} | {len(row['places'])} |")
    listing.write_text("\n".join(lines) + "\n", encoding="utf-8")
    print("texts", texts, "invocations", invocations, "dropped", len(dropped), "distinct words", len(rows))


if __name__ == "__main__":
    main()
