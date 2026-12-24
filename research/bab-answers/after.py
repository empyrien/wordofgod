"""Checks made after the tests. Usage: python3 after.py COLLECTION"""
import csv, json, random, re, sys
from collections import Counter
from names import Path
import score
from tests import fisher, upper

HERE = Path(__file__).resolve().parent
OLD = HERE.parent / "asked-sentences"
score.HERE = HERE
texts = score.corpus(Path(sys.argv[1])); grams = score.index(texts)
df = Counter(w for ps in texts.values() for w in set(" ".join(ps).split()))
rng, out = random.Random(19), {}
run = lambda t, n: {tuple(w[k:k + n]) for w in [score.norm(t).split()] for k in range(len(w) - n + 1)}

# The stricter comparison of ../asked-sentences/after.py: explanations are dealt out among the sources
for reader in (1, 2):
    use = []
    for c in score.load(reader)[0]:
        pin = score.source(c["sentence"], c["text"], texts, grams)[1]
        words = {w for w in score.norm(c["explanation"]).split() if len(w) > 2 and df[w] < len(texts) / 10} - set(score.norm(c["sentence"]).split())
        if pin and words:
            text = " ".join(texts[pin])
            use.append((c["id"], set(text.split()), words, bool(run(c["explanation"], 5) & run(text, 5))))
    for name, part in {"all": use, "source does not share the explanation": [u for u in use if not u[3]]}.items():
        m = [[len(y[2] & x[1]) / len(y[2]) for y in part] for x in part]
        k, order, hits, total = len(part), list(range(len(part))), 0, 0
        got = sum(m[i][i] for i in range(k))
        for _ in range(score.N):
            rng.shuffle(order); s = sum(m[i][j] for i, j in enumerate(order)); hits += s >= got - 1e-9; total += s
        out[f"surroundings, reader {reader}, {name}"] = {"cases": k, "share": round(got / k, 3), "dealt": round(total / score.N / k, 3), "p": round((hits + 1) / (score.N + 1), 4)}

# Read by hand: whose answer is it?
IMAM = ["B009", "B015", "B080"]
FALSE_NAME = ["B090"]  # «الها», a god, was taken for the letter Há’
out["answers of an Imam that he quotes"] = IMAM
n = len([i for i in json.loads((HERE / "result.json").read_text(encoding="utf-8"))["the Báb"]["unnamed"] if i not in IMAM] + FALSE_NAME)
out["his own answers, sentence names no letter"] = {"letters": 1, "cases": n, "upper 95%": upper(1, n), "p against 1 of 31": round(fisher(1, n, 1, 31), 3)}

cases, both, places = score.load(1)
with (HERE / "answers.csv").open("w", encoding="utf-8", newline="") as fh:
    w = csv.writer(fh, lineterminator="\n"); w.writerow("id text paragraph sentence key how_1 how_2 whose note link".split())
    for c in cases:
        i, p = c["id"], places[c["id"]]
        w.writerow([i, p["text"], p["paragraph"], c["sentence"], c["key"], *(b[i]["how"] for b in both), "an Imam, quoted" if i in IMAM else "the Báb", c["note"], p["link"]])

# The rule of B011, tried on Bahá’u’lláh’s 39 answered sentences: the pronoun ه is the letter Há’, God’s command.
trial = []
for r in csv.DictReader((OLD / "cases.csv").open(encoding="utf-8")):
    words = [x for x in score.norm(r["sentence"]).split() if len(x) > 2 and x.endswith("ه") or x == "هو"]
    said = [x for x in score.norm(r["explanation"]).split() if re.fullmatch(r"(?:و|ف|ب|ل)?(?:ال)?(?:ها|امر|امره|مشيه|مشيت|باب)", x)]
    if words:
        trial.append([r["id"], " ".join(words), " ".join(said)])
out["trial of the Há’ rule"] = {"sentences with a final ه or هو": len(trial), "answers with Há’, command, will or gate": [t for t in trial if t[2]], "all": trial}
(HERE / "after.json").write_text(json.dumps(out, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
out["trial of the Há’ rule"].pop("all")
print(json.dumps(out, ensure_ascii=False, indent=1))
