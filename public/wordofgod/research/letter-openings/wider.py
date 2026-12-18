"""List paragraph openings of either author that begin with alif-lam-mim and go on. No sum is computed.

Usage: python3 wider.py COLLECTION wider.json judge-list.md
"""
import json
import random
import sys
from collections import defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path[:0] = [str(HERE.parent), str(HERE.parent / "partial-inventory")]
from header_review import PREFIX, letters
import inventory


def main():
    places, paragraphs = defaultdict(list), {"BB": 0, "BH": 0}
    for pin, _, raw in inventory.records(Path(sys.argv[1])):
        if pin[:2] not in paragraphs or pin == "BB00002":
            continue
        for n, paragraph in enumerate(inventory.paragraphs(raw), 1):
            words = [w for w in paragraph.split() if letters(w)]
            if not words:
                continue
            paragraphs[pin[:2]] += 1
            size = 1
            while len(letters(words[0])) == 1 and size < len(words) and len(letters(words[size])) == 1:
                size += 1
            form = "".join(map(letters, words[:size]))
            if form.startswith(PREFIX) and 4 <= len(form) <= 10:
                places[form].append(dict(pin=pin, paragraph=n, typed=" ".join(words[:size]), after=" ".join(words[size:size + 8])))
    forms = sorted(places)
    random.Random(171).shuffle(forms)
    rows = [dict(id=f"p{n:03d}", form=form, places=places[form]) for n, form in enumerate(forms, 1)]
    Path(sys.argv[2]).write_text(json.dumps(dict(paragraphs=paragraphs, words=rows), ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    lines = ["| id | word as typed | words that follow | times |", "| --- | --- | --- | --- |"]
    lines += [f"| {r['id']} | {r['places'][0]['typed']} | {' // '.join(p['after'] for p in r['places'][:2])} | {len(r['places'])} |" for r in rows]
    Path(sys.argv[3]).write_text("\n".join(lines) + "\n", encoding="utf-8")
    print(paragraphs, len(rows), "distinct words")


if __name__ == "__main__":
    main()
