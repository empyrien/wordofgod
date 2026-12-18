"""Find possible old copies by matching short pieces on either side, after scoring."""

import sys
from collections import defaultdict, Counter
from screen import lines, prior, collapse, HERE, store
from forecast import load
from extra import OUT

FILE = HERE / "parallels.json.gz"


def scan(folder, old):
    cases = load(OUT)["more"]["rows"]
    table = defaultdict(list)
    for k, n, w in lines(folder):
        if any(k == v for v, *_ in cases):
            table[k] += w
    phrases = {
        str(k): "".join(map(collapse, table[k][p - 43 : p + 41]))
        for k, n, i, p, *_ in cases
    }
    phrases["213a"] = "فيكلالاحوالعلياظهارامرهاعلاءكلمته"
    phrases["213b"] = "قصدتالمقامالاعليالافقالابهياليانحضرت"
    size = 16

    def pieces(s):
        return {s[j : j + size] for j in range(len(s) - size + 1)}

    index = {k: pieces(s) for k, s in phrases.items()}
    counts = defaultdict(Counter)
    for key, _, text in prior(old):
        lookup = pieces(text)
        for k, s in index.items():
            n = len(s & lookup)
            if n:
                counts[k][key] = n
    return {k: [len(s), counts[k].most_common(5)] for k, s in index.items()}


if __name__ == "__main__":
    a = scan(*sys.argv[1:3])
    store(FILE, a, "--save" in sys.argv)
    print(a)
