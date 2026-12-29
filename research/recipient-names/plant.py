"""Plant each of 100 random recipients' names in streams 1 to 5 and check that the code finds it."""
import json, random, sys
import common as c
D, rng, out = c.load(sys.argv[1]), random.Random(7), {}
for t in (1, 2, 3, 4, 5):
    found = 0
    for _ in range(100):
        while True:
            d = rng.choice(D)
            n = rng.choice(d["names"])
            room = len(d["paras"]) if t < 3 else len(d["words"])
            if room >= len(n) and not (t == 5 and len(n) > 12):
                break
        p = [list(x) for x in d["paras"]]
        if t < 3:
            at = rng.randrange(len(p) - len(n) + 1)
            for k, x in enumerate(n):
                w = p[at + k]
                w[0 if t == 1 else -1] = x + "اا" if t == 1 else "اا" + x
        else:
            flat = [(i, j) for i, x in enumerate(p) for j in range(len(x))]
            at = 0 if t == 5 else rng.randrange(len(flat) - len(n) + 1)
            for k, x in enumerate(n):
                i, j = flat[at + k]
                p[i][j] = "اا" + x if t == 4 else x + "اا"
        r = dict(d, paras=p, words=[w for x in p for w in x])
        found += n in c.hits(r, [n])[t]
    out[str(t)] = found
json.dump(out, open(c.HERE / "planted.json", "w"), indent=1)
print(out)
