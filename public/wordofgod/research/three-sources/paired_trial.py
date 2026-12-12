"""Score locked predictions and compare equally sized windows in unaltered texts."""
from collections import Counter, defaultdict
from pathlib import Path
import sys
from forecast import committed, choose, load_keys
import keys, paired_plant as plant, windows
from keys import train, HERE, encode

SEED = 33971897744615675317469861176181917778114183330989760829483355760365955433282


def save(name, raw):
    dest = HERE / name
    if sys.argv[2:] == ["--create"]:
        with dest.open("xb") as f:
            f.write(raw)
    else:
        assert dest.read_bytes() == raw, name


def calibration(folder, models):
    cases, key = plant.generate(keys, folder, SEED)
    for x in (cases, key):
        committed(plant.encode(x))
    pred = choose(cases, models)
    assert encode(pred) == (HERE/"predictions.json").read_bytes()
    counts = defaultdict(lambda:defaultdict(Counter))
    labels = Counter()
    for i, d in sorted(cases.items()):
        labels[d["label"]] += 1
        answer = key["keys"][i]
        side, pos = answer["side"], answer["positions"]
        clean = "B" if side == "A" else "A"
        w = d[side]
        truth = [w[p] for p in pos]
        guesses = pred[i]["guesses"]
        for mode in ("total", "cue"):
            g = guesses[side][mode]
            other = guesses[clean][mode]
            path = list(g["path"] or [])
            chosen = [w[j] for j in path]
            correct = pred[i]["decisions"][mode] == side
            for group in ("all", d["lang"]):
                c = counts[group][mode]
                c["cases"] += 1
                c["positions"] += path == pos
                c["words"] += chosen == truth
                c["first"] += chosen[:1] == truth[:1]
                c["side"] += correct
                c["tie"] += g["score"] == other["score"]
                c["side_and_words"] += correct and chosen == truth
                c["clean_hit"] += bool(other["paths"])
                c["planted_paths"] += g["paths"]
                c["clean_paths"] += other["paths"]
    return dict(counts=counts, labels=labels), key


if __name__ == "__main__":
    folder = Path(sys.argv[1])
    models = train(folder)
    calib, key = calibration(folder, models)
    print("Calibration", calib, flush=True)
    result, csv, matches = windows.score(folder, load_keys(), models)
    print("Paired tests", result, flush=True)
    save("answers.json", plant.encode(key))
    save("pairs.csv", csv)
    save("matches.json", encode(matches))
    save("results.json", encode(dict(calibration=calib, windows=result)))
