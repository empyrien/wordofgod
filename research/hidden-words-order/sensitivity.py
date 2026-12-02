"""Descriptive checks agreed after the primary lexical score."""
from collections import Counter
import argparse
import json
import math
from pathlib import Path
from score import parse_source, read_parts, similarities


def tally(passages, offset=0, remove_common=0, length_only=False):
    docs = [{w for w in body if len(w) >= 4} for _, body in passages]
    frequencies = Counter(w for doc in docs for w in doc)
    excluded = sorted(frequencies, key=lambda w: (-frequencies[w], w))[:remove_common]
    docs = [doc.difference(excluded) for doc in docs]
    weights = {w: 1 + math.log((1+len(docs))/(1+freq)) for w, freq in frequencies.items()}

    def similarity(left, right):
        if length_only:
            return -abs(len(passages[left][1]) - len(passages[right][1]))
        return similarities(docs[left], docs[right], weights)["lexical"]

    wins = losses = ties = 0
    for a in range(offset, len(docs)-3, 4):
        b, c, d = a+1, a+2, a+3
        diff = similarity(a,b) + similarity(c,d) - similarity(a,c) - similarity(b,d)
        if abs(diff) <= 1e-12:
            ties += 1
        elif diff > 0:
            wins += 1
        else:
            losses += 1
    return {"wins":wins, "losses":losses, "ties":ties, "omitted_types":excluded}


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("xhtml", type=Path)
    opt = parser.parse_args()
    parts = read_parts(parse_source("hidden_words",opt.xhtml))
    results = {lang:{"offsets":[tally(rows,offset=o) for o in range(4)],
                    "remove_top_ten":tally(rows,remove_common=10),
                    "length_only":tally(rows,length_only=True)} for lang,rows in parts.items()}
    print(json.dumps(results,ensure_ascii=False,indent=2))
