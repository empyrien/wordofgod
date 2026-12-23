"""Run only the prespecified diagnostic with grammatical changes disabled.

Reuses the search's unconstrained *upper* limits. Every restricted path is also
a path in the original search. A low upper bound remains low after removing
options. All decisions near a threshold or maximum are computed afresh.
"""
import argparse
from pathlib import Path

import study
from corpus import read_array, read_json, write_json
from rule import Shapes, UNIT


def restricted(lab, image, folder, threshold):
    candidate = study.Pairing(lab, image)
    removed = sum(len(v[1]) for v in candidate.twins if v)
    candidate.twins = [(v[0], ()) if v and v[0] else None for v in candidate.twins]
    candidate.edge = {k for k in candidate.edge if candidate.twins[k]}
    panel = lab.panels["searched"]
    ceiling = read_array(folder / "limits.bin", "q")
    eligible = [p for p, cap in enumerate(ceiling) if cap >= threshold]
    results = study.settle(lab, candidate, panel, eligible)
    reached = study.passages(candidate, panel, results, threshold)
    maximum = study.crown(lab, candidate, panel, ceiling, results)
    if maximum:
        p = maximum["paragraph"]
        with candidate.reading(panel, panel.family[panel.record[p]]):
            maximum["text"] = study.describe(lab, panel, p, maximum["run"])
    total = study.counted(reached)
    score = maximum["run"]["score"] if maximum else 0
    return dict(B=score, C=total, choices_removed=removed, maximum=maximum, first_passages=reached)


def run(folder, target, settings=None):
    tests = read_json(folder / "tests.json")
    start = study.Run(folder, settings=settings)
    start.freeze()
    if all(tests[k]["p"] > .05 for k in ("B", "C")):
        print("Neither comparison called for this diagnostic.")
        return
    lab = study.Lab(start)
    level = int(UNIT * read_json(folder / "threshold.json")["T"])
    images = study.pairings(start)
    controls = []
    for i, image in enumerate(images):
        controls.append(restricted(lab, image, study.control_folder(folder, i), level))
        if (i + 1) % 10 == 0:
            print(f"completed {i+1} lexical controls", flush=True)
    real = restricted(lab, Shapes(), folder / "real", level)
    summary = {}
    for k in ("B", "C"):
        summary[k] = dict(primary_rank=tests[k]["p"], original=tests[k].get("score", tests[k].get("count")),
                          restricted=real[k], controls_at_least_as_high=sum(c[k] >= real[k] for c in controls))
    write_json(target, dict(summary=summary, threshold=level, real=real, controls=controls))
    print(summary)


if __name__ == "__main__":
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("run", type=Path)
    parser.add_argument("target", type=Path)
    args = parser.parse_args()
    run(args.run, args.target)
