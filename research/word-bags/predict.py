"""Predict spellings using unordered numeric queries. Takes no answer file."""
import argparse
from collections import defaultdict
import json
from pathlib import Path

from make_challenge import load_score, PAGES

letters = load_score("book-pointers")
pages = load_score("healing-key").pages


def index(paragraphs, queries):
    matches = {q: defaultdict(list) for q in queries}
    for loc, words in paragraphs:
        values = list(map(letters.value, words))
        for i, four in enumerate(zip(values, values[1:], values[2:], values[3:])):
            if None in four:
                continue
            key = tuple(sorted(four))
            if key in matches:
                phrase = " ".join(words[i:i+4])
                matches[key][phrase].append(f"{loc}:{i+1}")
    return matches


def predict(matches):
    phrases = sorted(matches)
    first = sorted({p.split()[0] for p in phrases})
    return dict(first=first[0] if len(first) == 1 else None,
                ordered=phrases[0] if len(phrases) == 1 else None,
                alternatives=dict(sorted(matches.items())))


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("challenges", "volume", "collection"):
        parser.add_argument(name, type=Path)
    args = parser.parse_args()
    rows = json.loads(args.challenges.read_text())
    real = [tuple(r["values"]) for r in rows]
    decoys = [tuple(sorted(real[(i+k) % len(real)][k] for k in range(4))) for i in range(len(real))]
    queries = set(real + decoys)
    corpora = dict(full=pages(args.volume),
                   withheld=((page, words) for page, words in pages(args.volume) if page not in PAGES),
                   additional=letters.tablets(args.collection))
    result = {}
    for name, corpus in corpora.items():
        matches = index(corpus, queries)
        result[name] = {
            label: [dict(id=row["id"], values=q, **predict(matches[q])) for row, q in zip(rows, qs)]
            for label, qs in (("real", real), ("decoys", decoys))
        }
    print(json.dumps(dict(decoys_overlapping_real=len(set(real) & set(decoys)), results=result),
                     ensure_ascii=False, indent=2))


if __name__ == "__main__":
    main()
