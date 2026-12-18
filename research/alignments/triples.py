"""Control for pieces of source words preserved by an order, including transfer to the Hidden Words."""

from hashlib import sha256
from itertools import permutations
from pathlib import Path
import sys

import numpy as np

from sentences import get, normalize, HERE, save
from materials import holm, load
from unseen import strips, encode, models, scores

sys.path.insert(0, str(HERE.parent / "bilingual"))
from shared_addresses import read_parts  # noqa: E402


def preserved(p):
    fixed = [i for i in range(15) if p[i] == i]
    runs = [i for i in range(14) if p[i] + 1 == p[i + 1]]
    return fixed, runs


def reference(orders):
    slots = [1, 2, 3, 5, 11, 12, 13]
    keep = next(iter(orders.values()))
    assert all(
        [key[i] for i in slots] == [7, 8, 9, 5, 11, 12, 13] for key in orders.values()
    )
    target = ([5, 11, 12, 13], [1, 2, 11, 12])
    free = [i for i in range(15) if i not in slots]
    options = [keep[i] for i in free]
    perms = []
    for part in permutations(sorted(options)):
        temp = keep.copy()
        for a, b in zip(free, part):
            temp[a] = b
        if preserved(temp) == target:
            perms.append(temp)
    assert len(set(map(tuple, perms))) == len(perms)
    assert all(key in perms for key in orders.values())
    return np.asarray(perms, dtype="u1")


def ranks(rows, obs, perms, n, lookup):
    values = {name: [] for name in obs}
    for j in range(0, len(perms), 192):
        p = perms[j : j + 192]
        # rows are in question, block, and letter order
        unit = rows[:, :, p].transpose(2, 0, 1, 3)
        grade = scores(unit, n, lookup)
        for name, v in grade.items():
            values[name].extend(v.min(axis=2).mean(axis=1).tolist())
    return {
        k: dict(
            hits=sum(s >= obs[k] - 1e-12 for s in a),
            n=len(a),
            median=float(np.median(a)),
            best=float(max(a)),
            effect=float(obs[k] - np.median(a)),
        )
        for k, a in values.items()
    }


def analyze(folder, original, related, out):
    aq = strips(folder)
    abc, sizes, lookup = models(original, related, aq)
    auth = load(out / "unseen.json.gz")
    assert auth["alphabet"] == abc and auth["sizes"] == sizes
    rules = {
        label: [i - 1 for i in entry["common"]["chosen"]["positions"]]
        for label, entry in auth["forecasts"][0].items()
    }
    assert rules == {
        "BB": [14, 7, 8, 9, 2, 5, 0, 4, 10, 6, 3, 11, 12, 13, 1],
        "AB": [2, 7, 8, 9, 14, 5, 0, 4, 10, 6, 3, 11, 12, 13, 1],
    }
    choices = reference(rules)
    rng = np.random.default_rng(1154699)
    free = np.asarray([rng.permutation(15) for _ in range(9999)], dtype="u1")
    parts = read_parts(get(Path(folder), "hidden-words"))
    series = {"questions": aq}
    for language, records in parts.items():
        series[language] = {
            i: normalize(" ".join(body)).replace(" ", "")
            for i, (_, body) in enumerate(records, 1)
        }
    data = {}
    pv = {}
    for label, passages in series.items():
        for start in [0] if label == "questions" else [0, 30]:
            keys = [i for i, s in passages.items() if len(s) >= start + 30]
            s = "".join(passages[i][start : start + 30] for i in keys)
            assert not set(s) - set(abc)
            row = encode(s, abc).reshape(len(keys), 2, 15) - 1
            obs = {}
            raw = scores(row, len(abc), lookup)
            for lab, rule in rules.items():
                v = scores(row[:, :, rule], len(abc), {lab: lookup[lab]})[lab]
                obs[lab] = float(v.min(axis=1).mean())
                if label == "questions":
                    assert (
                        abs(obs[lab] - auth["forecasts"][0][lab]["common"]["value"])
                        < 1e-10
                    )
            held = ranks(row, obs, choices, len(abc), lookup)
            unheld = ranks(row, obs, free, len(abc), lookup)
            for k, v in held.items():
                key = f"{label}_{start + 1}_{k}"
                v["p"] = v["hits"] / v["n"]
                no = unheld[k]
                no["p"] = (no["hits"] + 1) / (no["n"] + 1)
                data[key] = dict(
                    numbers=keys,
                    sha256=sha256(s.encode()).hexdigest(),
                    actual=obs[k],
                    intact=float(raw[k].min(axis=1).mean()),
                    matched=v,
                    unrestricted=no,
                )
                if label != "questions":
                    pv[key] = v["p"]
    adj = holm(pv)
    for k, v in adj.items():
        data[k]["matched"]["holm"] = v
    return dict(seed=1154699, n=len(choices), experiments=data)


if __name__ == "__main__":
    out = Path(sys.argv[4])
    save(out / "triples.json.gz", analyze(*sys.argv[1:4], out))
