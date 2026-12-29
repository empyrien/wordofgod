"""Score the readers' substances against the four keys and against random divine names.

python3 score.py COLLECTION
"""
import csv, json, random, re, sys
from collections import Counter
from pathlib import Path
HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory
from predict import normalize
VALUES = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ", [*range(1, 10), *range(10, 100, 10), *range(100, 1001, 100)]))
VALUES.update({"پ": 2, "چ": 3, "ژ": 7, "گ": 20, "ة": 5, "ى": 10, "ؤ": 6, "ئ": 10})
KEYS = {"A": ("المقيت", 0), "B": ("الكشيف", 0), "C": ("المليك", 0), "D": ("المتكارم", 3)}
DRAWS = 99_999


def abjad(word):
    return sum(VALUES.get(c, 0) for c in normalize(word))


def allowed(key, less):
    return {abjad(key) - less, abjad(key.removeprefix("ال")) - less}


def pool(folder):
    seen = Counter()
    for pin, _, raw in inventory.records(Path(folder), "BB"):
        for p in inventory.paragraphs(raw):
            seen.update(re.findall(r"(?<!\S)(?:[وبفل]?اسم[هك]?) (ال\w{2,})", normalize(p)))
    return sorted(w for w in seen)


def first(lists, values):
    """Rank, substance and name of the first match in one reader's list, or None."""
    for n, s in enumerate(lists, 1):
        for name in s["arabic"] + s["persian"]:
            if abjad(name) in values:
                return n, s["meaning"], name
    return None


def main():
    readers = [json.loads((HERE / f"reader-{i}.json").read_text(encoding="utf-8")) for i in (1, 2)]
    names = pool(sys.argv[1])
    share = lambda blank, values: sum(1 / m[0] for r in readers if (m := first(r[blank], values)))
    table = {b: [share(b, allowed(n, less)) for n in names] for b, (_, less) in KEYS.items()}
    real = {b: share(b, allowed(k, less)) for b, (k, less) in KEYS.items()}
    total = sum(real.values())
    rng = random.Random(20261213)
    high = sum(sum(rng.choice(table[b]) for b in KEYS) >= total - 1e-12 for _ in range(DRAWS))
    raw = {b: (1 + sum(x >= real[b] - 1e-12 for x in table[b])) / (1 + len(names)) for b in KEYS}
    adjusted, worst = {}, 0
    for i, b in enumerate(sorted(raw, key=raw.get)):
        worst = max(worst, min(1, raw[b] * (4 - i))); adjusted[b] = worst
    out = {"divine_names_in_the_pool": len(names), "score": round(total, 4), "p": (1 + high) / (1 + DRAWS), "blanks": {}}
    for b, (key, less) in KEYS.items():
        hits = [first(r[b], allowed(key, less)) for r in readers]
        out["blanks"][b] = {"key": key, "values": sorted(allowed(key, less)), "score": round(real[b], 4),
            "first_match": [dict(zip(("rank", "substance", "name"), h)) if h else None for h in hits],
            "share_of_names_with_any_match": round(sum(x > 0 for x in table[b]) / len(names), 3),
            "p": round(raw[b], 5), "p_adjusted": round(adjusted[b], 5),
            "every_match": [[dict(rank=n, substance=s["meaning"], name=x) for n, s in enumerate(r[b], 1) for x in s["arabic"] + s["persian"] if abjad(x) in allowed(key, less)] for r in readers]}
    (HERE / "result.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    print(json.dumps(out, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
