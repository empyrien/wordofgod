"""Rebuild the two unlabelled reading packets after freezing opening selection."""

import json
import sys
from collections import defaultdict
from hashlib import sha256
from pathlib import Path

from crossing import HASHES, build, train, write

SHUFFLE = [3, 1, 4, 2, 7, 5, 8, 6]


def digest(s):
    return sha256(s.encode()).hexdigest()


def sheets(original, other, out, dest, load_corpus=build, extend=False):
    assert (
        tuple(sha256(Path(p).read_bytes()).hexdigest() for p in (original, other))
        == HASHES
    )
    out.mkdir(exist_ok=True)
    models = train((original, other))
    corpus, _ = load_corpus(original)
    selections = json.loads((dest / "crossing-selection.json").read_text())
    extra = set()
    if extend:
        used = {c["pin"] for c in selections[0] if "rank" in c}
        for k, n in sorted((c["pin"], c["n"]) for c in selections[0]):
            if k not in used and len(extra) < 3:
                extra.add((k, n))
                used.add(k)
    treatments = []
    lines = defaultdict(list)
    labels = {}
    for r, cases in enumerate(selections):
        scores = []
        for item in cases:
            if "rank" not in item and not (extend and r == 0):
                continue
            k, n, language = item["pin"], item["n"], item["language"]
            w = corpus[k, n]
            loc = [(n, j) for j in item["left"]] + [(n + 1, j) for j in item["right"]]
            words = [corpus[k, i][j - 1] for i, j in loc]
            if "rank" in item:
                edges = [
                    models[language].weight(x, y) for x, y in zip(words, words[1:])
                ]
                assert sum(edges[:3]) == item["opening"]
                scores.append(
                    dict(pin=k, n=n, lang=language, rank=item["rank"], edges=edges)
                )
            if r > 1:
                continue
            root = f"{r}.{k}.{n}"
            bit = int(digest("route/" + root), 16) % 2

            def add(side, role, text, source):
                key = digest("packet/" + root + role)[:8]
                assert key not in labels
                labels[key] = dict(
                    sheet=side,
                    role=role,
                    remainder=r,
                    pin=k,
                    n=n,
                    lang=language,
                    source=source,
                    sha256=digest(" ".join(text)),
                )
                lines[side].append(key + "\t" + " ".join(text))

            add(bit, "original", words, loc)
            add(
                1 - bit,
                "exchange",
                [words[i - 1] for i in SHUFFLE],
                [loc[i - 1] for i in SHUFFLE],
            )
            if r == 0 and ("rank" in item or (k, n) in extra):
                add(
                    int(digest("prose/" + root), 16) % 2,
                    "prose",
                    w[:8],
                    [(n, i) for i in range(1, 9)],
                )
        treatments.append(
            dict(
                remainder=r,
                selected=scores,
                mean_new_edge=sum(sum(s["edges"][3:]) for s in scores)
                / (4 * len(scores))
                if scores
                else None,
            )
        )
    hashes = []
    for i in range(2):
        order = sorted(lines[i], key=lambda s: digest("deck/" + s.split("\t")[0]))
        text = "\n".join(order) + "\n"
        (out / f"blind-{i}.tsv").write_text(text, encoding="utf8")
        hashes.append(digest(text))
    write(
        dict(hashes=hashes, labels=labels, scores=treatments),
        dest / "crossing-packets.json",
    )


if __name__ == "__main__":
    sheets(sys.argv[1], sys.argv[2], Path(sys.argv[3]), Path(sys.argv[4]))
