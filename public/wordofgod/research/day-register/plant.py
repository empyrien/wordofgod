"""How many planted names for each day would tests 4 and 5 have noticed? Usage: python3 plant.py COLLECTION"""
import json, random, sys
from score import DAYS, HERE, HIDDEN, SEED, book, evaluate, overlapping, rates


def main():
    _, groups = book(sys.argv[1])
    words = {d: " ".join(p).split() for d, p in groups.items()}
    size = {d: len(w) for d, w in words.items()}
    rng, out = random.Random(SEED), {}
    for test, f in (("4 first letters", 0), ("5 last letters", -1)):
        stream = {g: "".join(w[f] for w in words[g]) for g in DAYS}
        base = {d: {g: sum(overlapping(n, stream[g]) for n in names) for g in DAYS} for d, names in HIDDEN.items()}
        found = {}
        for k in (1, 2, 3, 5, 8, 12, 20):
            hits = 0
            for _ in range(100):
                table = {}
                for d, names in HIDDEN.items():
                    s = stream[d]
                    for _ in range(k):
                        n = rng.choice(names)
                        i = rng.randrange(len(s) - len(n))
                        s = s[:i] + n + s[i + len(n):]
                    table[d] = rates({**base[d], d: sum(overlapping(n, s) for n in names)}, size)
                hits += evaluate(table, rng, 1999)[2] <= .05 / 5
            found[k] = hits
            if hits >= 80:
                break
        out[test] = found
    (HERE / "planted.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")
    print(out)


if __name__ == "__main__":
    main()
