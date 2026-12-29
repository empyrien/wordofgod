"""Checks made after the tests, not planned. Usage: python3 after.py COLLECTION"""
import csv, json, random, re, sys
from collections import Counter, defaultdict
from pathlib import Path

sys.dont_write_bytecode = True
HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE))
import score
from score import inventory

claims = list(csv.DictReader((HERE / "claims.csv").open(encoding="utf-8")))
out = {}

# 1. One vote for each text, and a stricter count by the investigator's reading in context:
# H052 and H055 only say that something is in a letter and do not read one.
WEAK = {"H052", "H055"}
for name, drop in (("by_text", set()), ("by_text_strict", WEAK)):
    votes = defaultdict(list)
    for c in claims:
        if c["means_1"] == c["means_2"]:
            votes[c["text"]].append(c["means_1"] == "letters" and c["id"] not in drop)
    k = {a: (sum(any(v) for t, v in votes.items() if t[:2] == a), sum(t[:2] == a for t in votes)) for a in ("BB", "BH")}
    (a, n), (b, m) = k["BB"], k["BH"]
    out[name] = {"BB": [a, n], "BH": [b, m], "p": round(score.fisher(a, n - a, b, m - b), 4)}

# 2. The refrain of the commentary on Joseph
places = {r["id"]: r for r in csv.DictReader((HERE / "places.csv").open(encoding="utf-8"))}
joseph = [c for c in claims if c["text"] == "BB00002"]
out["joseph"] = {"claims": len(joseph), "with_the_rhyme_word_mastura": sum(places[c["id"]]["word"] == "مستورا" for c in joseph)}

# 3. Power of the letter tests with the 13 targets there were
texts = score.load(Path(sys.argv[1])); logp = score.model(texts)
sampled = {r["text"] for r in places.values()}
pool = {"BH": sorted(p for p in texts if p[:2] == "BH" and p not in sampled)}
longs = [p for p in pool["BH"] if len(texts[p]) >= 400]
rng = random.Random(11); bank = []
while len(bank) < 2000:
    bank.extend(score.best(score.stream(c, "first"), logp)[0] for _, c in score.controls("BH", score.UNIT, pool, texts, rng))
null = sorted(sum((rng.randrange(41) + .5) / 41 for _ in range(13)) for _ in range(9999))
cut = null[int(9999 * (1 - .05 / 3))]
out["power_13"] = {}
for size in (12, 20):
    for planted in (0, 1, 3, 7, 13):
        hits = 0
        for _ in range(200):
            total = 0
            for t in range(13):
                s = score.stream(score.controls("BH", score.UNIT, pool, texts, rng)[0][1], "first")
                if t < planted:
                    src = "".join(texts[rng.choice(longs)]); a = rng.randrange(len(src) - size); b = rng.randrange(len(s) - size)
                    s = s[:b] + src[a:a + size] + s[b + size:]
                total += score.rank(score.best(s, logp)[0], rng.sample(bank, 40))
            hits += total > cut
        out["power_13"][f"{size} letters in {planted} of 13"] = hits / 200

# 4. Eight Váhids: which of the numbers 1 to 19, taken alone or times 19, can be made to say Bahá?
ways = {"abjad of بها": 8, "abjad of بهاء": 9, "digits 1 5 2": 152, "digits 2 5 1": 251}
out["baha"] = {n: hit for n in range(1, 20) if (hit := [w for w, v in ways.items() if v in (n, 19 * n)])}
digits = str.maketrans("۰۱۲۳۴۵۶۷۸۹٠١٢٣٤٥٦٧٨٩", "01234567890123456789")
use = Counter(); 
for pin, _, raw in inventory.records(Path(sys.argv[1])):
    use[pin[:2]] += bool(re.search(r"(?<!\d)152(?!\d)", "\n".join(inventory.paragraphs(raw)).translate(digits)))
out["texts_with_the_number_152"] = dict(use)
(HERE / "after.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
print(json.dumps(out, ensure_ascii=False, indent=1))
