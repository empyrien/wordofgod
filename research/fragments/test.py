"""Recreate the sealed control, check the forecast, and compare ordered guesses."""
from collections import Counter
from hashlib import sha256
import json
from pathlib import Path
from random import Random
import sys

sys.dont_write_bytecode = True
import sample
import plant
from learn import HERE, design, extract, matrix, best, encode

SEED = "802ec04e58a7a534782ccba8554b1cafdfadb9347c271c4045e54171cd064028"


def check_commitment(obj):
    blob = (json.dumps(obj, sort_keys=True, ensure_ascii=False, separators=(',', ':')) + '\n').encode()
    assert sha256(blob).hexdigest() in (HERE / "protocol.md").read_text()


def count_rules():
    count = 0
    for start in range(19):
        paths = Counter({start: 1})
        for j in range(4):
            paths = {b: sum(n for a, n in paths.items() if b >= a-9) for b in range(19)}
        count += sum(n for a, n in paths.items() if a <= start+9)
    return count


def score(model, words):
    return sum(model.weight(x, y) for x, y in zip(words, words[1:]))


def evaluate(rows, model, rule, key=None):
    phases = []
    recovered = 0
    for pin, row in rows:
        pts = [sum(score(model, words) for words in extract(row, rule, s)) for s in range(95)]
        phases.append(pts)
        if key is not None:
            recovered += sum(x == y for x, y in zip(extract(row, rule), extract(row, key)))
        model.cache.clear()
    observed = sum(row[0] for row in phases)
    scale = 20 * len(rows) * 1e6
    r = Random(49991)
    ge = sum(sum(v[r.randrange(95)] for v in phases) >= observed for _ in range(9999))
    result = dict(mean=observed/scale, shifted_mean=sum(map(sum, phases))/(95*scale),
                  at_least_observed=ge, p=(ge+1)/10000)
    if key is not None:
        result.update(key=key, exact_key=list(rule)==key, recovered=recovered, total=5*len(rows))
    return result


def flexibility(rows, model, rule):
    examples = {}
    rng = Random(995)
    totals = Counter()
    wins = ties = losses = 0

    def save(label, pin, positions, row):
        words = [row[i] for i in positions]
        value = score(model, words)
        totals[label] += value
        record = dict(pin=pin, positions=[x+1 for x in positions], words=" ".join(words),
                      sum=value/1e6)
        if label not in examples or (-record["sum"], pin) < (-examples[label]["sum"], examples[label]["pin"]):
            examples[label] = record
        return value

    for pin, row in rows:
        shuffled = []
        for i in range(0, 95, 19):
            block = row[i:i+19]
            rng.shuffle(block)
            shuffled.extend(block)
        save("fixed", pin, [i*19+a for i,a in enumerate(rule)], row)
        values = []
        for label, x in (("flexible", row[:95]), ("shuffled", shuffled)):
            val, path = best(matrix(x, model))
            positions = [i*19+a for i,a in enumerate(path)]
            assert min(b-a for a,b in zip(positions,positions[1:]+[positions[0]+95])) >= 10
            assert val == save(label, pin, positions, x)
            values.append(val)
        wins += values[0] > values[1]
        losses += values[0] < values[1]
        ties += values[0] == values[1]
        model.cache.clear()
    return dict(wins=wins, ties=ties, losses=losses, examples=examples,
                mean={k:v/(4e6*len(rows)) for k,v in totals.items()})


def run(folder):
    challenge, key = plant.generate(sample, folder, SEED)
    check_commitment(challenge)
    check_commitment(key)
    result, pool, models = design(folder, challenge)
    assert encode(result) == (HERE / "forecast.json").read_bytes()
    out = {"rules": count_rules()}
    for lang, model in models.items():
        rows = [(k,w) for k,(i,c,w) in pool.items() if i==2 and c==lang]
        actual = result[lang]["original"]["offsets"]
        positive = result[lang]["planted"]["offsets"]
        changed = [(k,challenge[k]) for k,_ in rows]
        out[lang] = dict(validation=len(rows), by_prefix=Counter(k[:2] for k,w in rows),
                         original=evaluate(rows, model, actual),
                         planted=evaluate(changed, model, positive, key["keys"][lang]),
                         choice=flexibility(rows, model, actual))
    return out


if __name__ == "__main__":
    out = run(Path(sys.argv[1]))
    f = HERE / "results.json"
    if sys.argv[2:] == ["--create"]:
        with f.open("xb") as dest:
            dest.write(encode(out))
    else:
        assert encode(out) == f.read_bytes()
    print(encode(out).decode())
