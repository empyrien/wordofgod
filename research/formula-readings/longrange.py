"""python3.12 longrange.py data.json   (bank in source order: first 60% trains the model)
{"runs": [[volume, lang, [word, ...]], ...], "bank": {lang: [[word, ...], ...]}}"""
# Proposed and implemented by Claude Code. See longrange-plan.md for sampling limits.
import json, math, random, sys
from collections import Counter
import numpy as np

LO, MID, HI, SIDE = 5, 12, 40, 8  # lag limits, words per side of a cut; tune on bank only
B, REPS, RANK, VOCAB, ALPHA, OOV = 199, 200, 50, 2000, 0.01, -1
NEGATIVE = ("scramble", "blocks", "splice", "mixed")

def association(seen, expected, freq):
    g = np.log((seen + 0.5) / (expected + 0.5))
    g -= freq @ g  # centre columns, then rows, to cancel word-frequency effects
    g -= (g @ freq)[:, None]
    u, s, vt = np.linalg.svd(g, full_matrices=False)
    return np.pad((u[:, :RANK] * s[:RANK]) @ vt[:RANK], (0, 1))  # OOV scores 0

def fit(paras, longest):
    cut = len(paras) * 3 // 5
    count = Counter(w for p in paras[:cut] for w in p)
    words = sorted((w for w in count if count[w] > 1), key=lambda w: (-count[w], w))[:VOCAB]
    vocab = {w: k for k, w in enumerate(words)}
    encode = lambda p: [vocab.get(w, OOV) for w in p]
    near, far = np.zeros((2, len(words) + 1, len(words) + 1))
    for p in paras[:cut]:
        x = np.array(encode(p))
        for d in range(LO, min(HI + 1, len(x))):
            np.add.at(near if d <= MID else far, (x[:-d], x[d:]), 1)
    near, both = near[:-1, :-1], (near + far)[:-1, :-1]
    freq = np.array([count[w] for w in words]) / sum(count[w] for w in words)
    topic = association(both, np.outer(both.sum(1), both.sum(0)) / both.sum(), freq)
    order = association(near, (both + both.T) / 2 * near.sum() / both.sum(), freq)
    rest = [encode(p) for p in paras[cut:] if len(p) >= longest]
    return encode, topic, order, rest[::2], rest[1::2]  # last two: donors, plants

def block_shuffle(x, rnd):
    blocks = []
    while x:
        size = rnd.choice([s for s in (2, 3, 4) if s <= len(x) and len(x) - s != 1])
        blocks, x = blocks + [x[:size]], x[size:]
    rnd.shuffle(blocks)
    return sum(blocks, [])

def window(p, n, rnd):
    start = rnd.randrange(len(p) - n + 1)
    return p[start:start + n]

def run_p(x, model, rnd):
    _, topic, order, donors, _ = model
    rank = lambda s: np.mean(s >= s[0] - 1e-9)  # row 0 is the tested run
    i, j = np.triu_indices(len(x), LO)  # only pairs at least LO apart
    k = j - i <= MID
    rows = np.array([x] + [block_shuffle(x, rnd) for _ in range(B)])
    ps = [rank(order[rows[:, i[k]], rows[:, j[k]]].sum(1))]
    rows = np.array([x] + [window(rnd.choice(donors), len(x), rnd) for _ in range(B)])
    for cut in range(SIDE, len(x) - SIDE + 1):
        k = (i < cut) & (j >= cut)
        ps.append(rank(topic[rows[0, i[k]], rows[:, j[k]]].sum(1)))
    return max(ps)

def score(runs, models, rnd):
    ps = [run_p(x, models[lang], rnd) for lang, x in runs]
    t = -sum(math.log(p) for p in ps)  # Fisher's method, closed form
    return math.exp(-t) * sum(t**k / math.factorial(k) for k in range(max(1, len(ps))))

def control(kind, real, plants, rnd):  # uses only the real length and known-word count
    n, known = len(real), sum(w != OOV for w in real)
    x, y = (window(p, n, rnd) for p in rnd.sample(plants, 2))
    cut = rnd.randrange(SIDE, n - SIDE + 1)
    mixes = {"half": ("intact", "blocks"), "mixed": ("blocks", "splice")}
    kind = rnd.choice(mixes.get(kind, (kind,)))
    if kind == "scramble": rnd.shuffle(x)
    if kind == "blocks": x = block_shuffle(x, rnd)
    if kind == "splice": x = x[:cut] + y[cut:]
    spare = [k for k in range(n) if x[k] != OOV]
    for k in rnd.sample(spare, max(0, len(spare) - known)): x[k] = OOV
    return x

if __name__ == "__main__":
    data = json.load(open(sys.argv[1], encoding="utf-8"))
    raw = [(lang, words) for _, lang, words in data["runs"] if len(words) >= 2 * SIDE]
    longest = max((len(words) for _, words in raw), default=0)
    models = {lang: fit(data["bank"][lang], longest) for lang in sorted({r[0] for r in raw})}
    runs = [(lang, models[lang][0](words)) for lang, words in raw]
    print("usable runs:", len(runs), "words:", sum(len(x) for _, x in runs))
    passes = {}
    for kind in ("intact", "half") + NEGATIVE:
        rnd = random.Random(kind)
        sets = ([(lang, control(kind, x, models[lang][4], rnd)) for lang, x in runs] for _ in range(REPS))
        passes[kind] = sum(score(s, models, rnd) <= ALPHA for s in sets)
        print(f"{kind}: {passes[kind]}/{REPS}")
    if passes["intact"] < 0.8 * REPS or max(passes[k] for k in NEGATIVE) > 5:
        print("UNINFORMATIVE: gate failed, real score withheld")
        sys.exit(0)
    p = score(runs, models, random.Random("real"))
    print(f"p = {p:.3g}:", "long-range regularity" if p <= ALPHA else "not detected")
