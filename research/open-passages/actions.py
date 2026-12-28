"""A permissive upper bound on the length of a chain of actions.
python3 -B actions.py RAW OUT PRIVATE
"""

import sys
from collections import Counter
from hashlib import sha256
from pathlib import Path

from strips import PIN, records, source_map, tag, write

ENDS = {
    (1, 3): ("ناهم",),
    (1, 2): ("ناكم",),
    (2, 1): ("تمونا", "وننا"),
    (3, 1): ("ونا", "وننا"),
    (2, 3): ("تموهم", "ونهم"),
    (3, 2): ("ونكم",),
}


def limit(paras):
    # lengths[i] = longest chain ending in i as the recipient
    lengths = [0] * 4
    for choices in paras:
        prev = lengths.copy()
        for a, b in choices:
            lengths[b] = max(lengths[b], prev[a] + 1)
    return max(lengths)


def main(raw, out, priv):
    assert limit([[(1, 2), (2, 3), (3, 1)]]) == 1
    assert limit([[(1, 2), (2, 3)], [(2, 3)], [(3, 1)]]) == 3
    assert limit([[(1, 2)], [], [(3, 1)]]) == 1
    assert sha256((raw / "records.tsv").read_bytes()).hexdigest() == PIN["records.tsv"]
    assert (
        sha256((raw / "forms-index.tsv").read_bytes()).hexdigest()
        == "d478db1865cf2487ab338ea490c4dc0f12c21919a032b38d723e7366c51e46bb"
    )
    out.mkdir(exist_ok=True, parents=True)
    priv.mkdir(exist_ok=True, parents=True)
    lookup = {
        int(i): [q for q, terms in ENDS.items() if w.endswith(terms)]
        for i, _, w in map(str.split, (raw / "forms-index.tsv").read_text().splitlines())
    }
    detail = []
    census = Counter()
    pool = {}
    for p, f, lang, stops, w in records(raw, ("BB", "BH")):
        pos = []
        choices = []
        start = 0
        for k, b in enumerate(stops, 1):
            cur = set()
            for j in range(start, b):
                if lookup[w[j]]:
                    pos.append((j, k, start, b))
                    cur.update(lookup[w[j]])
            if cur:
                choices.append(cur)
            start = b
        n = limit(choices)
        census[p[:2], n] += 1
        if pos:
            detail.append([p, f, len(w), len(pos), len(choices), n])
        if n >= 12:
            pool[p] = pos
    print(sorted(census.items()))
    print(len(pool), sum(map(len, pool.values())))
    write(out, "actions-works", "work family words candidates paragraphs maximum", sorted(detail))
    write(
        out,
        "actions-lengths",
        "author maximum records",
        [[*k, n] for k, n in sorted(census.items())],
    )
    if pool:
        source = source_map(raw, set(pool))
        prompts = []
        key = []
        for p, sites in sorted(pool.items()):
            display = source[p][2]
            for i, j, a, b in sites:
                item = tag(f"verbs/{p}/{i}")[:9]
                key.append([item, p, j, i + 1])
                prompts.append(
                    " ".join(
                        [
                            item,
                            *display[max(i - 8, a) : i],
                            "[" + display[i] + "]",
                            *display[i + 1 : min(i + 9, b)],
                        ]
                    )
                )
        write(priv, "context-key", "id work paragraph word", sorted(key))
        (priv / "contexts.txt").write_text("\n".join(sorted(prompts)) + "\n")


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
