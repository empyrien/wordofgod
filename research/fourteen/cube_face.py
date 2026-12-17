"""Keep the original failure separate. Search for a fourth value later in a paragraph."""

from pathlib import Path
import sys
import csv
from collections import defaultdict
import json
from cube_words import PERMS, rows, records, paragraphs, normalize, abjad

HERE = Path(__file__).resolve().parent
SITE = "BH02691"
FACE = (1000, 1001, 1010, 1011)


def attach(words):
    stream = iter(words)
    for token in stream:
        yield token + next(stream, "") if token == "و" else token


def main(folder):
    old = json.loads((HERE / "cube-words.json").read_text())["authors"]
    with (HERE.parent / "text-families" / "components.csv").open(encoding="utf8") as f:
        family = {r["pin"]: r["main"] for r in csv.DictReader(f)}

    def group(k):
        return family.get(k, k)

    index = defaultdict(list)
    for j, axes in enumerate(PERMS):
        for d, seq in enumerate(rows(axes), 1):
            for i in range(len(seq) - 3):
                index[seq[i : i + 3]].append((j, d, i + 1, seq[i + 3]))
    out = {}
    for auth, prev in old.items():
        results = {
            variant: dict(
                covered=[],
                orders=[dict(axes=axes, eligible=0, completed=[]) for axes in PERMS],
            )
            for variant in ("original", "attached")
        }
        for k, _, raw in records(folder, auth):
            if k in prev["excluded"]:
                continue
            for n, para in enumerate(paragraphs(raw), 1):
                words = normalize(para).split()
                if k == SITE and n == 6:
                    actual = para.split()
                    assert [normalize(z) for z in actual] == words
                    marked = []
                    for p in [5, 6, 7, 8, 14, 18, 19, 21]:
                        token = actual[p - 1]
                        extra = sum(
                            abjad(normalize(token[i - 1]))
                            for i, ch in enumerate(token)
                            if ch == "ّ"
                        )
                        v = abjad(words[p - 1])
                        marked.append([p, token, v, v + extra])
                    out["site"] = marked
                for variant, result in results.items():
                    a = list(
                        map(abjad, words if variant == "original" else attach(words))
                    )
                    if len(a) < 3:
                        continue
                    if set(FACE).issubset(a):
                        hit = [
                            [p for p, x in enumerate(a, 1) if x == num] for num in FACE
                        ]
                        first = [ar[0] for ar in hit]
                        result["covered"].append([k, n, hit, first == sorted(first)])
                    for pos, triple in enumerate(zip(a, a[1:], a[2:])):
                        for order, d, start, next_value in index.get(triple, ()):
                            line = result["orders"][order]
                            line["eligible"] += 1
                            try:
                                q = a.index(next_value, pos + 3)
                            except ValueError:
                                continue
                            line["completed"].append(
                                [k, n, pos + 1, d, start, q + 1, next_value]
                            )
        for result in results.values():
            for line in result["orders"]:
                line["families"] = sorted({group(hit[0]) for hit in line["completed"]})
                line["other_families"] = len(set(line["families"]) - {group(SITE)})
        out[auth] = results
    return out


if __name__ == "__main__":
    print(json.dumps(main(Path(sys.argv[1])), indent=2, ensure_ascii=False))
