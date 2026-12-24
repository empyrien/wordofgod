"""Controls first, then the eight tests. python3 run.py COLLECTION controls|tests"""
import csv, json, math, random, sys
from collections import Counter, defaultdict
import common as c

DEALS, SEED, ALPHA = 9999, 20261212, .05
folder, stage = sys.argv[1], sys.argv[2]
D = c.load(folder)
N = len(D)
ALL = sorted({n for d in D for n in d["names"]})
pairs = lambda names: tuple(a + b for a, b in zip(names, names[1:]) if len(a + b) >= 6)
PAIRS = sorted({p for d in D for p in pairs(d["names"])})
TESTS = ["A", "B", "B2"] if stage == "controls" else [1, 2, 3, 4, 5, 6, 7, 8]
H = {t: [] for t in TESTS}
for d in D:
    h = c.hits(d, ALL)
    if 8 in H:
        s = c.streams(d)
        h[8] = {p for p in PAIRS if any(p in s[t] for t in (1, 2, 3, 4))}
    for t in TESTS:
        H[t].append(h[t])
W = {}
for t in TESTS:
    rate = Counter(n for x in H[t] for n in x)
    W[t] = {n: 1.0 if t == 8 else -math.log(k / N) for n, k in rate.items()}
LABEL = {t: [pairs(d["names"]) if t == 8 else d["names"] for d in D] for t in TESTS}
S = {t: [{n: W[t][n] for n in x} for x in H[t]] for t in TESTS}
LIVE = {t: [i for i in range(N) if S[t][i]] for t in TESTS}

def total(t, deal):
    s, lab = S[t], LABEL[t]
    return sum(s[i].get(n, 0.0) for i in LIVE[t] for n in lab[deal[i]])

groups = defaultdict(list)
for i, d in enumerate(D):
    groups[d["stratum"]].append(i)
groups = list(groups.values())
rng = random.Random(SEED)
own = list(range(N))
seen = {t: total(t, own) for t in TESTS}
null = {t: [] for t in TESTS}
for _ in range(DEALS):
    deal = own[:]
    for g in groups:
        x = g[:]
        rng.shuffle(x)
        for i, j in zip(g, x):
            deal[i] = j
    for t in TESTS:
        null[t].append(total(t, deal))
p = {t: (1 + sum(x >= seen[t] - 1e-9 for x in null[t])) / (DEALS + 1) for t in TESTS}
order, adj, top = sorted(TESTS, key=lambda t: p[t]), {}, 0
for k, t in enumerate(order):
    top = max(top, min(1, p[t] * (len(TESTS) - k)))
    adj[t] = top
out, rows = {}, []
for t in TESTS:
    m = [(i, n) for i in LIVE[t] for n in LABEL[t][i] if n in S[t][i]]
    mean = sum(null[t]) / DEALS
    sd = (sum((x - mean) ** 2 for x in null[t]) / DEALS) ** .5
    out[str(t)] = dict(texts_that_hit=len({i for i, _ in m}), hits=len(m), different_recipients=len({D[i]["names"] for i, _ in m}),
                       score=round(seen[t], 2), chance_mean=round(mean, 2), chance_sd=round(sd, 2), p=p[t],
                       adjusted_p=round(adj[t], 4) if stage == "tests" else None)
    rows += [(t, D[i]["pin"], " ".join(D[i]["names"]), n, round(S[t][i][n], 2)) for i, n in m]
result = dict(texts=N, by_author=Counter(d["pin"][:2] for d in D), names=len(ALL), deals=DEALS, results=out)

if stage == "tests":
    sens = {}
    rng = random.Random(SEED + 1)
    for t in (1, 2, 3, 4, 5):
        cut = sorted(null[t])[-max(1, int(DEALS * ALPHA / 8))]
        size = (lambda d: len(d["paras"])) if t < 3 else (lambda d: len(d["words"]))
        # what a planted name adds: the text's own rarest name that fits and is not already a hit
        gain = [[(W[t].get(n) or math.log(N)) for n in d["names"] if len(n) <= size(d) and n not in S[t][i]] for i, d in enumerate(D)]
        gain = [g for g in gain if g]
        k = 1
        while True:
            wins = sum(rng.choice(null[t]) + sum(rng.choice(g) for g in rng.sample(gain, k)) > cut for _ in range(200))
            if wins >= 160 or k >= len(gain):
                break
            k += max(1, k // 20)
        sens[str(t)] = dict(texts_long_enough=len(gain), planted_needed=k, share=round(k / len(gain), 4))
    result["sensitivity"] = sens
json.dump(result, open(c.HERE / f"{stage}.json", "w"), ensure_ascii=False, indent=1)
with open(c.HERE / f"{stage}-hits.csv", "w", newline="", encoding="utf-8") as f:
    w = csv.writer(f)
    w.writerow(["test", "pin", "recipient_names", "name_found", "weight"])
    w.writerows(rows)
print(json.dumps(result, ensure_ascii=False, indent=1))
