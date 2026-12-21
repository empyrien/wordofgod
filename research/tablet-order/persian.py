"""Test the Persian headwords, the combined roster and the original five-step cases."""

from persian_frame import F, Q, form
from materials import LEX, save, holm, documents, val
from interior import inner, train, choose, read, samples, order_test
from volumes import V
from language import packet, nearby
from grade import pages
from pathlib import Path
from collections import Counter
import numpy as np
import sys


def main(src, folder, ab, work):
    D = documents(src, folder, {"explore", "reserve", "train"})
    models, stats = train(src, ab)
    result = dict(train=stats)
    raw = {}
    short = []
    old = [v for k in sorted(D) if (v := inner(D[k], "fa"))]
    arrows, _, _ = choose(old, V)
    for side in ("pre", "post"):
        for k, v in read(old, arrows, side).items():
            if len(v["seq"]) != 5:
                continue
            z = v["seq"]
            alt = v["alt"]
            label = "short/" + side + "/" + k
            for role, seq in [
                ("ordered", z),
                ("shuffled", [z[j - 1] for j in (3, 1, 5, 2, 4)]),
                ("neighbor" if all(alt) else "reversed", alt if all(alt) else z[::-1]),
                ("prose", nearby(D, z, 5)),
            ]:
                short.append((label, role, seq))
    assert len(short) == 36
    result["short"] = packet(work, "short", short, 458131)
    seen = set()
    pvalues = {}
    blind = []
    trials = {}
    for tag, words in [("persian", set(F)), ("both", set(F) | LEX)]:
        group = [
            v
            for k in sorted(D)
            if (v := inner(D[k], "fa", lambda s: form(s, words)))
            and set(v["titles"]) & set(F)
        ]
        print(tag, len(group), flush=True)
        data = dict(works=group)
        names = sorted(words)
        valids = np.array([val(t) for t in names])
        without = valids.copy()
        without[names.index(Q[0])] = -1

        def mapping(rows, labels=names):
            return np.array(
                [[int(t in row["titles"]) for t in labels] for row in rows],
                dtype=np.int32,
            )

        edges = {}
        summary = {"n": len(group)}
        for method, key in [
            ("literal", None),
            ("number", valids),
            ("without_458", without),
        ]:
            edges[method], data[method], summary[method] = choose(group, key, mapping)
        changes = [
            (x, y) for x, y in edges["number"].items() if edges["literal"].get(x) != y
        ]
        summary["changes"] = len(changes)
        summary["needs_458"] = [
            (x, y) for x, y in changes if edges["without_458"].get(x) != y
        ]
        summary["all_458_changes"] = [
            (x, y)
            for x, y in edges["number"].items()
            if edges["without_458"].get(x) != y
        ]
        for side in ("pre", "post"):
            paths = {
                k: read(group, v, side) for k, v in edges.items() if k != "without_458"
            }
            paths["changed"] = {
                k: v
                for k, v in paths["number"].items()
                if v["all"][:6] != paths["literal"][k]["all"][:6]
            }
            for k in ("changed", "number", "literal"):
                a = tag + "/" + side + "/" + k
                items = paths[k]
                good = {x: d for x, d in items.items() if len(d["seq"]) >= 6}
                out, trial = order_test([v["seq"] for v in good.values()], models["fa"])
                trials[a] = trial
                if k == "changed":
                    for measure in ("mean", "maximum"):
                        pvalues[a + "/" + measure] = (
                            1.0 if not out else out[measure]["p"]
                        )
                chosen, rows = samples(D, good, tag, side + "/" + k, seen)
                blind.extend(rows)
                data[side + "/" + k] = good
                summary[side + "/" + k] = dict(
                    longest=max([0] + [len(u["all"]) for u in items.values()]),
                    prefix=Counter(len(u["seq"]) for u in items.values()),
                    eligible=len(good),
                    chosen=chosen,
                    test=out,
                )
                print(a, len(good), chosen, flush=True)
        print("edges", summary["changes"], "458", len(summary["needs_458"]))
        result[tag] = summary
        raw[tag] = data
    result["holm"] = holm(pvalues)
    print(result["holm"])
    result["blind"] = packet(work, "persian", blind, 458134)
    pages(Path(work), ["persian-titles", "persian", "short"], "farsi")
    save("persian.json", result)
    save("persian-ledger.json.gz", raw)
    save("persian-trials.json.gz", trials)


if __name__ == "__main__":
    main(*sys.argv[1:])
