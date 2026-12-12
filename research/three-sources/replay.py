"""Apply the fixed BB initials to earlier insertions selected for value alone."""
from collections import defaultdict, Counter
from pathlib import Path
import json, sys
from forecast import load_keys, find, best
from paired_trial import save
from keys import encode, train, HERE
import model, wide_generator, wide
from wide_score import SEED


def replay(folder):
    ks = load_keys()
    cases, key = wide_generator.generate(model, folder, SEED)
    for obj in (cases, key):
        wide.committed(wide_generator.encode(obj))
    models = train(folder)
    earlier = json.loads((model.HERE/"wide-predictions.json").read_bytes())
    stats = defaultdict(lambda:defaultdict(Counter))
    out = {}
    for i, d in sorted(cases.items()):
        k = ks.get(d["name"])
        answer = key["keys"][i]
        pos = answer["positions"]
        truth = [d["words"][j] for j in pos]
        fits = k is not None and set(k["cue"]) <= set("".join(truth))
        row = dict(name=d["name"], cue=k and k["cue"], fits=fits, language=d["lang"])
        out[i] = row
        for mode, old in (("value", "distinct"), ("supplied", "three_letters"), ("sourced", None)):
            cue = dict(value=model.abjad(d["name"]), cue=d["partial"] if mode == "supplied" else "")
            if mode == "sourced":
                cue = k
            def read(w):
                rows = find(w, cue, models[d["lang"]]) if cue else []
                return list(best([r for r in rows if r[2]])["path"] or [])
            path = read(d["words"])
            if old:
                assert earlier[i][old]["path"] == path
            hit = bool(read(answer["clean"]))
            selection = [d["words"][j] for j in path]
            row[mode] = dict(path=path, words=selection == truth, clean_hit=hit)
            for group in ("all", "available" if k else "missing", d["lang"]):
                r = stats[group][mode]
                r["cases"] += 1
                r["eligible"] += mode != "sourced" or fits
                r["attempts"] += bool(path)
                r["first"] += selection[:1] == truth[:1]
                r["words"] += selection == truth
                r["positions"] += path == pos
                r["clean_hit"] += hit
    return dict(counts=stats, cases=out)


if __name__ == "__main__":
    result = replay(Path(sys.argv[1]))
    save("replay.json", encode(result))
    print(result["counts"]["all"], result["counts"]["available"])
