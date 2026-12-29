"""The planned comparison again, with the article dropped. Added afterwards, see addendum.md. Usage: python3 article.py COLLECTION"""
import json, random, sys
from collections import defaultdict
from pathlib import Path
from figures import HERE, SEED, deal, groups, places, value


def bare(word):
    return word[2:] if word.startswith("ال") and len(word) > 3 and word != "الله" else word


def sums(p):
    out = defaultdict(list)
    for g in groups(p):
        v = [value(bare(w)) for w in g]
        if None not in v:
            out[sum(v)].append(" ".join(g))
    return out


def main():
    rows, _ = places(Path(sys.argv[1]))
    rng, result = random.Random(SEED), {}
    for author in ("BB", "BH"):
        pick = [r for r in rows if r["author"] == author]
        table = [sums(r) for r in pick]
        result[author] = deal(pick, table, rng)
        result[author]["found"] = [dict(pin=r["pin"], paragraph=r["paragraph"], number=r["number"], words=t[r["number"]])
                                   for r, t in zip(pick, table) if r["number"] in t]
    (HERE / "article.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False))


if __name__ == "__main__":
    main()
