"""Account for the competing words and the changed placement of a verse in print."""

from collections import Counter, defaultdict
from itertools import product, permutations
from pathlib import Path
import sys
from joined import KNOWN, library, verdict, variations
from materials import save, load, cache, stable, family
from two_scales import num

ANCHORS = {
    "BH00232": "271306135",
    "BH00746": "810412462",
    "BH02198": "769850145",
    "BH00512": "543005617",
    "BH11652": "222954981",
}


def rivals(original, bases, omit):
    freqs = defaultdict(Counter)
    for k, n, t in cache(original):
        lab = k[:2]
        row = Counter(s[2:] for s in t.split() if len(s) == 6 and s.startswith("ال"))
        freqs[lab].update(row)
        if lab == "BH" and family(k) not in omit:
            freqs["other_BH"].update(row)
    out = {}
    for r in bases:
        positions = variations(r)
        alts = sorted({"".join(p) for p in permutations("ا" + r)} - set(positions))
        row = {}
        for lab, vals in freqs.items():
            real = {v: vals[v] for v in alts if vals[v]}
            row[lab] = dict(
                positions=dict(zip(positions, [vals[p] for p in positions])), other=real
            )
        out[r] = dict(positions=positions, other=len(alts), sites=row)
    return out


def pages(folder):
    sheets = list(library(folder))
    starts = {}
    for k, aid in ANCHORS.items():
        idx = [i for i, (v, a, t) in enumerate(sheets) if a == aid]
        assert len(idx) == 1
        pos = idx[0]
        vol, _, intro = sheets[pos]
        assert intro.endswith(("العلي العالي الاعلي", "البهي الباهي الابهي"))
        words = []
        runs = []
        for name, key, t in sheets[pos + 1 :]:
            if t:
                assert name == vol and not key.startswith("p")
                p = t.split()[: 38 - len(words)]
                words.extend(p)
                runs.append([key, len(p)])
                if len(words) == 38:
                    break
        assert len(words) == 38
        starts[k] = (vol, runs, words)
    return starts


def compare_pages(folder, original, continuation):
    sites = continuation["sites"]
    text = pages(folder)
    w = defaultdict(list)
    for k, n, t in cache(original):
        if k in text and len(w[k]) < 38 and n > sites[k]["invocation"]:
            w[k].extend(t.split()[: 38 - len(w[k])])
    sources = {}
    for key, (vol, runs, v) in text.items():
        diffs = [j for j, (a, b) in enumerate(zip(v, w[key]), 1) if a != b]
        sources[key] = dict(
            anchor=ANCHORS[key],
            volume=vol,
            parts=runs,
            changed_positions=diffs,
            same_joined="".join(v) == "".join(w[key]),
            sha256=stable(" ".join(v)),
        )
    scores = []
    skip = []
    for comparison in continuation["comparisons"]:
        a, b = comparison["keys"]
        if not (a in text and b in text):
            skip.append([a, b])
            continue
        row = [verdict(text[a][2][i : i + 19], text[b][2][i : i + 19]) for i in (0, 19)]
        scores.append(dict(keys=[a, b], blocks=row))
    return dict(editions=sources, scores=scores, absent=skip)


def inspect(rows):
    out = {}
    for name in ["letters", "value", "initial", "terminal"]:
        at = []
        for j in (0, 1):
            blocks = [r["blocks"][j][name] for r in rows]
            now = {}
            for tag in ["same", "offset", "exact_written"]:
                if tag == "exact_written":
                    if name in ("letters", "value"):
                        continue
                    a = [e["written_identity"]["shifts"] for e in blocks]
                else:
                    a = [[w[tag] for w in d["shifts"]] for d in blocks]
                score = [sum(t) for t in zip(*a)]
                now[tag] = dict(
                    observed=score[0],
                    all_rotations=score,
                    at_least=sum(n >= score[0] for n in score),
                    elsewhere=sum(score[1:]) / 18,
                    highest_individual=max(n[0] for n in a),
                )
            at.append(now)
        out[name] = at
    return out


def controls():
    readings = {}
    for root in KNOWN:
        short, mid, last = root, variations(root)[1], variations(root)[0]
        v = [num(w) for w in (short, mid, last)]
        options = {
            "double_first": [10, 0, 0],
            "phonetic_final_alif": [0, 0, -9],
            "hamza_separate": [0, 0, 1],
        }
        cases = {}
        for bits in product([False, True], repeat=3):
            tags = [lab for lab, b in zip(options, bits) if b]
            vals = [u + sum(options[t][j] for t in tags) for j, u in enumerate(v)]
            cases["+".join(tags) or "written"] = vals
        readings[root] = cases
    readings["rival"] = {s: num(s) for s in ("باهي", "باقي", "ابهي")}
    assert readings["rival"] == {"باهي": 18, "باقي": 113, "ابهي": 18}
    return readings


def run(folder, original, out):
    joined = load(out / "joined.json.gz")
    samples = joined["continuation"]
    js = joined["sets"]["articles"]
    pairs = list(js["tables"]["BB"]["events"]["pair"])
    removed = {d["family"] for d in samples["sites"].values()}
    alternatives = rivals(original, sorted(pairs), removed)
    compare = compare_pages(folder, original, samples)
    diffs = controls()
    assert (
        len(pairs) == 18
        and len(samples["comparisons"]) == 10
        and len(compare["scores"]) == 6
    )
    return dict(
        words=alternatives,
        omit=sorted(removed),
        editions=compare,
        across=dict(PI=inspect(samples["comparisons"]), BRL=inspect(compare["scores"])),
        counts=diffs,
    )


if __name__ == "__main__":
    dest = Path(sys.argv[3])
    save(dest / "alternatives.json.gz", run(*sys.argv[1:3], dest))
