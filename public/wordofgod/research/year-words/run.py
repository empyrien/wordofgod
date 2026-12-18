"""Do words of a dated text add up to its year? Usage: python3 run.py COLLECTION {power|score}"""
import csv, json, random, re, sys, unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "acrostics"))
from streams import ABJAD, paragraphs, records, words_of

VALUES = (*range(1, 10), *range(10, 100, 10), *range(100, 1000, 100), 1000)
NAMES = ["opening line", "first 20 words", "last 20 words", "later short lines", "after a date word", "single word, year less 1200"]
DEALS, SEED = 9999, 20261214
DATE = re.compile(r"(1[23]\d\d)-(\d\d)")
BLOCKS = [(1260, 1266), (1277, 1289), (1290, 1293), (1294, 1297), (1298, 1301), (1302, 1305), (1306, 1309)]
EVENTS = (1260, 1269, 1280)


def one(text):
    words = words_of(text)
    assert len(words) == 1, text
    return words[0]


CUES = {one(w) for w in "تاريخ سنة السنة عام سال".split()}
KNOWN = tuple(words_of("هو الأقدس الأعظم الأبهى"))


def value(word):
    return sum(VALUES[c] for c in word)


def show(phrase):
    return " ".join("".join(ABJAD[c] for c in w) for w in phrase)


def runs(words, low, high):
    """Every run of low to high words with its sum, if the sum could be a year."""
    values = [value(w) for w in words]
    for i in range(len(words)):
        total = 0
        for j in range(i, min(len(words), i + high)):
            total += values[j]
            if total > 1330:
                break
            if j - i + 1 >= low and total >= 1240:
                yield tuple(words[i:j + 1]), total


def lines(parts):
    """Opening line, and later lines and half-lines of 2 to 12 words."""
    first = words_of(parts[0])
    opening = tuple(first) if 2 <= len(first) <= 12 else None
    later = set()
    for part in parts[1:]:
        for line in part.split("\n"):
            for piece in {line, *re.split(r"\s{5,}", line.strip())}:
                words = words_of(piece)
                if 2 <= len(words) <= 12:
                    later.add(tuple(words))
    return opening, later


def features(parts):
    """For each test, the set of (phrase, year it adds up to)."""
    opening, later = lines(parts)
    text = [w for p in parts for w in words_of(p)]
    out = [set() for _ in NAMES]
    if opening and opening != KNOWN:
        out[0].add((opening, sum(map(value, opening))))
    out[1] = {r for r in runs(text[:20], 2, 20) if r[0] != KNOWN}
    out[2] = set(runs(text[-20:], 2, 20))
    out[3] = {(p, sum(map(value, p))) for p in later}
    for i, word in enumerate(text):
        if word in CUES:
            for start in (i + 1, i + 2, i + 3):
                values = text[start:start + 8]
                for n in range(1, len(values) + 1):
                    phrase = tuple(values[:n])
                    out[4].add((phrase, sum(map(value, phrase))))
    out[5] = {((w,), value(w) + 1200) for w in (*(opening or ()), *text[-20:])}
    return [{(p, s) for p, s in group if 1240 <= s <= 1330} for group in out]


def block(year):
    return next((i for i, (a, b) in enumerate(BLOCKS) if a <= year <= b), None)


def load(folder):
    dated, every = [], []
    for pin, row, raw in records(Path(folder)):
        parts = [p for p in paragraphs(raw) if words_of(p)]
        if not parts:
            continue
        every.append((pin, *lines(parts)))
        date, m = row["Date"].strip(), DATE.match(row["Date"].strip())
        if m and "?" not in date and "ca" not in date and 1 <= int(m[2]) <= 12 and block(int(m[1])) is not None:
            dated.append((pin, int(m[1]), int(m[2]), features(parts)))
    return dated, every


def table(dated):
    """For each test: month cluster -> year -> number of different phrases with that sum."""
    out = []
    for t in range(len(NAMES)):
        cells = defaultdict(set)
        for pin, year, month, feats in dated:
            cells[pin[:2], year, month] |= feats[t]
        out.append({c: Counter(s for _, s in found) for c, found in cells.items()})
    return out


def deals(dated, count):
    rng = random.Random(SEED)
    groups = defaultdict(list)
    for c in sorted({(pin[:2], y, m) for pin, y, m, _ in dated}):
        groups[c[0], block(c[1])].append(c)
    for _ in range(count):
        new = {}
        for members in groups.values():
            years = [c[1] for c in members]
            rng.shuffle(years)
            new.update(zip(members, years))
        yield new


def count(cells, years, move=0):
    return sum(sums[years[c] + move] for c, sums in cells.items())


def holm(ps):
    order, out, top = sorted(range(len(ps)), key=ps.__getitem__), [0] * len(ps), 0
    for rank, i in enumerate(order):
        top = max(top, min(1, ps[i] * (len(ps) - rank)))
        out[i] = top
    return out


def main():
    for phrase, want in (("خاك مصلى", 791), ("حين", 68), ("مستغاث", 2001)):
        assert sum(map(value, words_of(phrase))) == want, phrase
    dated, every = load(sys.argv[1])
    cells = table(dated)
    chance = [[] for _ in NAMES]
    for new in deals(dated, DEALS):
        for t, group in enumerate(cells):
            chance[t].append(count(group, new))
    for group in chance:
        group.sort()
    authors = Counter(pin[:2] for pin, *_ in dated)
    if sys.argv[2] == "power":
        out = {"texts": dict(authors), "months": len(cells[0]), "tests": {}}
        for name, group in zip(NAMES, chance):
            critical = group[int(len(group) * (1 - .05 / 7))] + 1
            out["tests"][name] = {"mean": round(sum(group) / len(group), 2), "needed": critical,
                                  "additional hits for 80% power": critical - group[int(len(group) * .2)]}
        (HERE / "power.json").write_text(json.dumps(out, indent=1) + "\n")
        print(json.dumps(out, indent=1))
        return
    true = {c: c[1] for c in cells[0]}
    results, ps = [], []
    for name, group, dealt in zip(NAMES, cells, chance):
        seen = count(group, true)
        p = (1 + sum(x >= seen for x in dealt)) / (len(dealt) + 1)
        moved = {d: count(group, true, d) for d in range(-10, 11)}
        results.append({"test": name, "hits": seen, "chance": round(sum(dealt) / len(dealt), 2), "p": p, "moved": moved})
        ps.append(p)
    phrases = {p for _, opening, later in every for p in (later | ({opening} if opening else set()))}
    sums = Counter(sum(map(value, p)) for p in phrases)
    seen, rng = sum(sums[y] for y in EVENTS), random.Random(SEED)
    dealt = [sum(sums[y + rng.choice([d for d in range(-30, 31) if d])] for y in EVENTS) for _ in range(DEALS)]
    p = (1 + sum(x >= seen for x in dealt)) / (DEALS + 1)
    results.append({"test": "event years", "phrases": len(phrases), "hits": seen, "each": {y: sums[y] for y in EVENTS},
                    "chance": round(sum(dealt) / DEALS, 2), "p": p})
    ps.append(p)
    for row, adjusted in zip(results, holm(ps)):
        row["adjusted"] = round(adjusted, 4)
        row["passes"] = adjusted <= .05 and ("moved" not in row or row["moved"][0] == max(row["moved"].values()))
    (HERE / "result.json").write_text(json.dumps(results, indent=1) + "\n")
    with open(HERE / "hits.csv", "w", newline="") as f:
        out = csv.writer(f)
        out.writerow(["test", "pin", "year", "month", "phrase"])
        for t, name in enumerate(NAMES):
            for pin, year, month, feats in dated:
                for phrase, total in sorted(feats[t]):
                    if total == year:
                        out.writerow([t + 1, pin, year, month, show(phrase)])
    for row in results:
        print(row)


if __name__ == "__main__":
    main()
