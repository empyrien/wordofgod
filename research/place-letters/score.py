"""Run the two tests of protocol.md once.

python3 score.py COLLECTION   writes result.json, recipients.csv and same-text.csv
"""
import collections, csv, json, random, sys
from pathlib import Path
from towns import HERE, load, matches, plain, surname
DEALS = 99_999


def permute(codes, towns, strata, rng):
    """Observed hits, mean of the deals and one-sided p. codes[i] is a list of letter-group sets, scored as pairs or units."""
    memo = {}

    def hit(c, t):
        if (c, t) not in memo:
            memo[c, t] = sum(any(any(matches(l, x) for x in t) for l in g) for g in c)
        return memo[c, t]
    seen = sum(map(hit, codes, towns))
    groups = collections.defaultdict(list)
    for i, s in enumerate(strata):
        groups[s].append(i)
    total = above = 0
    for _ in range(DEALS):
        n = 0
        for ids in groups.values():
            deal = [towns[i] for i in ids]
            rng.shuffle(deal)
            n += sum(hit(codes[i], t) for i, t in zip(ids, deal))
        total += n
        above += n >= seen
    return seen, total / DEALS, (above + 1) / (DEALS + 1)


def main():
    rng = random.Random(20261213)
    rows = [r for r in load(Path(sys.argv[1])) if r[0].startswith("BH")]
    people = collections.defaultdict(lambda: [set(), set(), []])
    for pin, row, w, c in rows:
        t = surname(row["Recipient"])
        if t:
            p = people[row["Recipient"].strip()]
            p[0] |= {l for _, l in c}; p[1] |= t; p[2].append(pin)
    names = sorted(people)
    a = permute([(frozenset(people[n][0]),) for n in names], [frozenset(people[n][1]) for n in names], [0] * len(names), rng)
    texts = sorted(((pin, len(w), frozenset(l for _, l in c), plain(w)) for pin, _, w, c in rows), key=lambda r: (r[1], r[0]))
    strata = [5 * i // len(texts) for i in range(len(texts))]
    b = permute([tuple(frozenset([l]) for l in sorted(t[2])) for t in texts], [t[3] for t in texts], strata, rng)
    small = min(a[2], b[2]); big = max(a[2], b[2])
    adj = {small: min(1, 2 * small), big: max(min(1, 2 * small), big)}
    out = {"surname": {"units": len(names), "hits": a[0], "expected": round(a[1], 2), "p": a[2], "adjusted_p": adj[a[2]]},
           "same_text": {"units": sum(len(t[2]) for t in texts), "texts": len(texts), "hits": b[0], "expected": round(b[1], 2), "p": b[2], "adjusted_p": adj[b[2]]},
           "deals": DEALS}
    (HERE / "result.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    with (HERE / "recipients.csv").open("w", newline="", encoding="utf-8") as f:
        o = csv.writer(f, lineterminator="\n"); o.writerow("recipient towns letters fits texts".split())
        for n in names:
            l, t, pins = people[n]
            o.writerow([n, " ".join(sorted(t)), " ".join(sorted(l)), int(any(matches(x, y) for x in l for y in t)), " ".join(pins)])
    with (HERE / "same-text.csv").open("w", newline="", encoding="utf-8") as f:
        o = csv.writer(f, lineterminator="\n"); o.writerow("text words letters towns_written_out town_that_fits".split())
        for pin, n, ls, t in sorted(texts):
            for l in sorted(ls):
                o.writerow([pin, n, l, " ".join(sorted(t)), " ".join(x for x in sorted(t) if matches(l, x))])
    print(json.dumps(out, indent=1))


if __name__ == "__main__":
    main()
