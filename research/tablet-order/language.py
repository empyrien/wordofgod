"""Fixed train split, prior pair scoring rule and local blind packet utilities."""

from materials import cache, family, documents, save, stable, tokens
from read_streams import lang, Pairs
import sys
from pathlib import Path
from collections import Counter
from random import Random
from itertools import permutations
import json


def fit(original, abpath, folder):
    models = [Pairs(), Pairs()]
    seen = set()
    n = Counter()
    targets = documents(original, folder, {"train"})
    for path, absource in [(original, False), (abpath, True)]:
        for k, p, text in cache(path, absource):
            if k != family(k) or (k.startswith("BH") and k not in targets):
                continue
            w = tokens(text)
            if len(w) < 12:
                continue
            label = lang(w)
            if label not in ("ar", "fa"):
                continue
            digest = stable(" ".join(w))
            if digest in seen:
                continue
            seen.add(digest)
            models[int(label == "fa")].add(w)
            n[(k[:2] + "." + label)] += len(w)
    return models, dict(
        tokens=n,
        paragraphs=len(seen),
        types=[len(m.pairs) for m in models],
        pairs=[m.total for m in models],
    )


def quality(models, words):
    return max(sum(m.weight(x, y) for x, y in zip(words, words[1:])) for m in models)


def compare(models, words):
    observed = quality(models, words)
    if len(words) <= 8:
        scores = [quality(models, w) for w in permutations(words)]
        mode = "all"
    else:
        rng = Random(181217)
        scores = [observed] + [
            quality(models, rng.sample(words, len(words))) for _ in range(9999)
        ]
        mode = "sample"
    return dict(
        raw=observed,
        reverse=quality(models, words[::-1]),
        rank=sum(x >= observed for x in scores),
        ties=scores.count(observed),
        count=len(scores),
        mode=mode,
    )


def packet(out, prefix, examples, seed):
    # inputs are (case, role, locations, ...). No labels carry a type, score or problem number.
    rng = Random(seed)
    rows = sorted(examples, key=lambda t: (str(t[0]), str(t[1])))
    rng.shuffle(rows)
    truth = {}
    for case, role, loci in rows:
        lab = f"{rng.randrange(16**6):06X}"
        assert lab not in truth and all(loci)
        truth[lab] = dict(
            case=case, role=role, loci=loci, text=" ".join(x[-1] for x in loci)
        )
    info = {}
    for j in (1, 2):
        order = list(truth)
        rng.shuffle(order)
        txt = "".join(f"{k}\t{truth[k]['text']}\n" for k in order)
        Path(out, f"{prefix}-{j}.tsv").write_text(txt, encoding="utf8")
        info[str(j)] = dict(sha=stable(txt), order=order)
    save(Path(out, prefix + "-key.json"), dict(order=info, items=truth))
    return dict(
        count=len(truth),
        sheets=info,
        commitment=stable(json.dumps(truth, ensure_ascii=False)),
    )


def intact(D, x, n):
    k, p, j, _, _, _ = x
    d = D[k]
    if len(d.paragraphs[p]) < n:
        return None
    start = min(max(j - 1 - n // 2, 0), len(d.paragraphs[p]) - n)
    return [d.word(p, i) for i in range(start, start + n)]


def nearby(D, seq, n):
    for x in seq:
        z = intact(D, x, n)
        if z:
            return z
    for x in seq:
        d = D[x[0]]
        for p in sorted(d.paragraphs, key=lambda i: (abs(i - x[1]), i)):
            z = intact(D, d.word(p, 0), n)
            if z:
                return z
    raise ValueError("No intact comparison in these works")


if __name__ == "__main__":
    _, stats = fit(*sys.argv[1:])
    print(stats)
