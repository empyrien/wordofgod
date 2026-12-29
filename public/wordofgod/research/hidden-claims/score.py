"""Score the readers' codes and the two letter tests.
Usage: python3 score.py COLLECTION [--power]. With --power, random texts stand in for the targets and no code is read."""
import csv, json, math, random, sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
import inventory

LETTERS = "ابتثجحخدذرزسشصضطظعغفقكلمنهوي"
FOLD = str.maketrans({"ة": "ه", "ء": None, "ؤ": "و", "ئ": "ي", "پ": "ب", "چ": "ج", "ژ": "ز", "گ": "ك"})
UNIT, WINDOW, CONTROLS, DEALS = 60, 12, 40, 9999


def letters(word):
    return "".join(c for c in word.translate(FOLD) if c in LETTERS)


def load(folder):
    """Every text as a list of words, without words that keep no letter."""
    out = {}
    for pin, _, raw in inventory.records(folder):
        out[pin] = [w for w in (letters(x) for x in inventory.normalize("\n".join(inventory.paragraphs(raw))).split()) if w]
    return out


def model(texts):
    """Letter triples of running text without spaces, add one half."""
    three, two = Counter(), Counter()
    for words in texts.values():
        s = "".join(words)
        three.update(s[i:i + 3] for i in range(len(s) - 2))
        two.update(s[i:i + 2] for i in range(len(s) - 2))
    return {a + b + c: math.log((three[a + b + c] + .5) / (two[a + b] + .5 * len(LETTERS))) for a in LETTERS for b in LETTERS for c in LETTERS}


def best(string, logp):
    """Best mean over WINDOW letters, forward or backward, with the run itself."""
    top = (-99.0, "")
    for s in (string, string[::-1]):
        v = [logp[s[i:i + 3]] for i in range(len(s) - 2)]
        n = WINDOW - 2
        if len(v) < n:
            continue
        total = sum(v[:n])
        for i in range(len(v) - n + 1):
            if i:
                total += v[i + n - 1] - v[i - 1]
            if total / n > top[0]:
                top = (total / n, s[i:i + WINDOW])
    return top


def stream(words, end):
    return "".join(w[-1 if end == "last" else 0] for w in words)


def rank(value, others):
    return (sum(o < value for o in others) + .5 * sum(o == value for o in others) + .5) / (len(others) + 1)


def p_mean(ranks, rng):
    n, seen, m = CONTROLS + 1, sum(ranks), len(ranks)
    return (1 + sum(sum((rng.randrange(n) + .5) / n for _ in range(m)) >= seen - 1e-9 for _ in range(DEALS))) / (DEALS + 1)


def controls(author, size, pool, texts, rng):
    long = [p for p in pool[author] if len(texts[p]) >= size]
    out = []
    for p in rng.sample(long, CONTROLS):
        a = rng.randrange(len(texts[p]) - size + 1)
        out.append((p, texts[p][a:a + size]))
    return out


def fisher(a, b, c, d):
    n, r, k = a + b + c + d, a + b, a + c
    def h(x):
        return math.comb(r, x) * math.comb(n - r, k - x) / math.comb(n, k)
    return min(1.0, sum(h(x) for x in range(max(0, k - n + r), min(r, k) + 1) if h(x) <= h(a) * (1 + 1e-9)))


def kappa(pairs):
    n = len(pairs)
    same = sum(a == b for a, b in pairs) / n
    x, y = Counter(a for a, _ in pairs), Counter(b for _, b in pairs)
    e = sum(x[k] * y[k] for k in x) / n / n
    return round(same, 3), round((same - e) / (1 - e), 3) if e < 1 else 1.0


def wilson(k, n):
    if not n:
        return None
    z, p = 1.96, k / n
    m, s, d = p + z * z / 2 / n, z * math.sqrt(p * (1 - p) / n + z * z / 4 / n / n), 1 + z * z / n
    return [round((m - s) / d, 3), round((m + s) / d, 3)]


def unit_at(words, at):
    a = max(0, min(at - UNIT // 2, len(words) - UNIT))
    return words[a:a + UNIT]


def main():
    places = {r["id"]: r for r in csv.DictReader((HERE / "places.csv").open(encoding="utf-8"))}
    texts = load(Path(sys.argv[1]))
    logp = model(texts)
    sampled = {r["text"] for r in places.values()}
    pool = {a: sorted(p for p in texts if p[:2] == a and p not in sampled) for a in ("BB", "BH")}
    if "--power" in sys.argv:
        return power(texts, logp, pool)

    one, two = ({j["id"]: j for f in (f"read-A{n}.jsonl", f"read-B{n}.jsonl") for j in map(json.loads, (HERE / f).read_text(encoding="utf-8").splitlines()) if j} for n in (1, 2))
    assert set(one) == set(two) == set(places)
    result = {"agreement_claim": kappa([(one[i]["claim"], two[i]["claim"]) for i in places])}
    claims = [i for i in places if one[i]["claim"] == two[i]["claim"] == "yes"]
    result["either_reader"] = sum("yes" in (one[i]["claim"], two[i]["claim"]) for i in places)
    for key in ("where", "which", "told", "means"):
        result["agreement_" + key] = kappa([(one[i][key], two[i][key]) for i in claims])
    for a in ("BB", "BH"):
        mine = [i for i in claims if places[i]["text"][:2] == a]
        result[a] = {"places": sum(r["text"][:2] == a for r in places.values()), "claims": len(mine), "texts": len({places[i]["text"] for i in mine})}
        for key in ("where", "which", "told", "means"):
            result[a][key] = dict(Counter(one[i][key] if one[i][key] == two[i][key] else "readers differ" for i in mine).most_common())
        result[a]["letters_first"], result[a]["letters_second"] = (sum(r[i]["means"] == "letters" for i in mine) for r in (one, two))
    cell = {a: [i for i in claims if places[i]["text"][:2] == a and one[i]["means"] == two[i]["means"]] for a in ("BB", "BH")}
    k = {a: sum(one[i]["means"] == "letters" for i in v) for a, v in cell.items()}
    p = {"authors": fisher(k["BB"], len(cell["BB"]) - k["BB"], k["BH"], len(cell["BH"]) - k["BH"])}
    result["test_authors"] = {a: {"letters": k[a], "of": len(cell[a]), "interval": wilson(k[a], len(cell[a]))} for a in k}

    targets, used = [], set()
    for i in sorted(claims, key=lambda i: (places[i]["text"], int(places[i]["paragraph"]), i)):
        if one[i]["which"] == two[i]["which"] == "this" and places[i]["text"] not in used:
            used.add(places[i]["text"]); targets.append(i)
    rng = random.Random(20261213)
    rows = []
    for i in targets:
        words = texts[places[i]["text"]]
        mark = [letters(x) for x in (places[i]["before"].split()[-6:] + [places[i]["word"]] + places[i]["after"].split()[:6])]
        mark = [w for w in mark if w]
        at = next(k for k in range(len(words)) if words[k:k + len(mark)] == mark)
        unit = unit_at(words, at)
        row = {"id": i, "text": places[i]["text"], "words": len(unit)}
        if len(unit) >= WINDOW:
            cs = controls(row["text"][:2], len(unit), pool, texts, rng)
            for end in ("first", "last"):
                score, run = best(stream(unit, end), logp)
                row[end] = {"rank": round(rank(score, [best(stream(c, end), logp)[0] for _, c in cs]), 4), "score": round(score, 3), "run": run}
        rows.append(row)
    scored = [r for r in rows if "first" in r]
    for end in ("first", "last"):
        if len(scored) >= 10:
            ranks = [r[end]["rank"] for r in scored]
            p[end] = p_mean(ranks, rng)
            result["test_" + end] = {"targets": len(ranks), "mean_rank": round(sum(ranks) / len(ranks), 3)}
    order, worst = sorted(p, key=p.get), 0
    for n, name in enumerate(order):
        worst = max(worst, min(1, p[name] * (len(order) - n)))
        result["test_" + name] |= {"p": round(p[name], 4), "adjusted": round(worst, 4)}
    (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    (HERE / "targets.json").write_text(json.dumps(rows, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with (HERE / "claims.csv").open("w", encoding="utf-8", newline="") as fh:
        w = csv.writer(fh, lineterminator="\n")
        keys = ("where", "which", "told", "means", "hidden", "quote")
        w.writerow(["id", "text", "paragraph"] + [f"{k}_{n}" for k in keys for n in (1, 2)] + ["link"])
        for i in sorted(claims, key=lambda i: (places[i]["text"], int(places[i]["paragraph"]))):
            w.writerow([i, places[i]["text"], places[i]["paragraph"]] + [r[i][k] for k in keys for r in (one, two)] + [places[i]["link"]])
    print(json.dumps(result, ensure_ascii=False, indent=1))


def power(texts, logp, pool):
    """Thirty stand-in targets by Bahá’u’lláh. A phrase is planted in the first letters of some."""
    rng, out = random.Random(7), {}
    longs = [p for p in pool["BH"] if len(texts[p]) >= UNIT]
    for size in (12, 20):
        for share in (0, .1, .25, .5):
            hits, rounds = 0, 100
            for _ in range(rounds):
                ranks = []
                for t in range(30):
                    s = stream(controls("BH", UNIT, pool, texts, rng)[0][1], "first")
                    if t < round(30 * share):
                        src = "".join(texts[rng.choice(longs)]); a = rng.randrange(len(src) - size); b = rng.randrange(len(s) - size)
                        s = s[:b] + src[a:a + size] + s[b + size:]
                    v = best(s, logp)[0]
                    ranks.append(rank(v, POOLED(rng, texts, logp, pool)))
                m = sum(ranks) / 30  # normal approximation of the uniform ranks
                hits += .5 * math.erfc((m - .5) / math.sqrt(1 / 12 / 30) / math.sqrt(2)) < .05 / 3
            out[f"{size} letters in {share:.0%} of 30"] = hits / rounds
            print(size, share, hits / rounds, flush=True)
    (HERE / "power.json").write_text(json.dumps(out, indent=1) + "\n", encoding="utf-8")


CACHE = []
def POOLED(rng, texts, logp, pool):
    """Forty scores out of 2,000 precomputed comparison units, to save time."""
    while len(CACHE) < 2000:
        CACHE.extend(best(stream(c, "first"), logp)[0] for _, c in controls("BH", UNIT, pool, texts, rng))
    return rng.sample(CACHE, CONTROLS)


if __name__ == "__main__":
    main()
