"""Readings of the three inner tracks. The sūra and numerical totals are hidden in the main search."""

from collections import Counter, defaultdict
from pathlib import Path
from sys import argv
import numpy as np
from sentences import HERE, save
from materials import load, holm
from caption import cleanq, spans
from rows import num, letters
from blind_letters import shuffle
from ottoman import mix

Q = "اومن كان ميتا فاحييناه"
OTHER = "الي ثمره اذا اثمر وينعه"
T = letters(Q)
U = letters(OTHER)
DRAWS = 9999
SEED = 612219


def bank(path):
    db = spans(path, False)
    lookup = defaultdict(list)
    for w, v in db.items():
        lookup["".join(w)].append((" ".join(w), v))
    assert (
        len(db) == 12154
        and len(lookup) == 12152
        and sum(map(len, db.values())) == 13180
    )
    return dict(sorted(lookup.items()))


def decode(name):
    if name == "Tehran":
        raw = load(HERE / "savuj-letters.json")
    else:
        raw = {k: v[name[0]] for k, v in load(HERE / "ottoman-letters.json").items()}
    result = {}
    for k, y in raw.items():
        perm = shuffle(k) if name == "Tehran" else mix(k, name)
        assert sorted(perm) == list(range(1, len(y["primary"]) + 1))
        cells = []
        for j in range(1, len(perm) + 1):
            i = perm.index(j)
            g = y["primary"][i]
            c = cleanq(g)
            alternatives = [cleanq(w) for w in [g, *y["other"].get(str(i + 1), [])]]
            cells.append(
                dict(
                    j=j,
                    panel=i + 1,
                    shape=g,
                    uncertain=i + 1 in y["uncertain"],
                    primary=c if len(c) == 1 else "",
                    options=sorted({q for q in alternatives if len(q) == 1}),
                )
            )
        result[k] = cells
    return result


def rules(calls, mode):
    votes = {}
    for k, cells in calls.items():
        votes[k] = [Counter(t[mode]) for t in cells[:19]]
    votes["together"] = [sum(c, Counter()) for c in zip(*votes.values())]
    return votes


def score(letters, votes):
    return sum(counter.get(c, 0) for c, counter in zip(letters, votes))


def rotations(s, votes):
    return [
        [
            score("".join(s[(i * step + offset) % 19] for i in range(19)), votes)
            for offset in range(19)
        ]
        for step in (1, -1)
    ]


def indicators(texts, bank, votes, targets):
    pairs = sorted(((score(t, votes), t) for t in texts), key=lambda row: -row[0])
    maximum = pairs[0][0]
    secondary = next((s for s, t in pairs if s < maximum), None)
    ordered = {}
    for t in targets:
        level = score(t, votes)
        ordered[t] = dict(
            matches=level,
            better=sum(x > level for x, _ in pairs),
            tied=sum(x == level for x, _ in pairs),
        )
    n = sum(sum(c.values()) for c in votes)
    return dict(
        valid=n,
        best=maximum,
        unmatched=n - maximum,
        best_all=[bank[t] for level, t in pairs if level == maximum],
        runner_up=secondary,
        tested=ordered,
    )


def shuffle_max(texts, votes, perms):
    # m[i,j,s] = contribution when position i in candidate s faces reading j.
    alphabet = sorted(set("".join(texts)))
    ix = {c: i for i, c in enumerate(alphabet)}
    code = np.array([[ix[c] for c in t] for t in texts])
    weights = np.array([[v[c] for c in alphabet] for v in votes], dtype=np.int8)
    m = weights[:, code.T].transpose(1, 0, 2).copy()
    correct = m[np.arange(19), np.arange(19)].sum(axis=0)
    assert all(int(a) == score(t, votes) for a, t in zip(correct, texts))
    result = Counter()
    for j in range(0, len(perms), 64):
        row = perms[j : j + 64]
        tally = m[0, row[:, 0]].copy()
        for i in range(1, 19):
            tally += m[i, row[:, i]]
        result.update(tally.max(axis=1).tolist())
    return result


def main(qpath, out):
    db = bank(qpath)
    vals = {t: num(t) for t in db}
    total = [t for t in db if vals[t] in [784, 2370]]
    first = {
        str(n) + suffix: [
            db[t] for t in db if t[:n] == T[:n] and (suffix == "" or t[-1] == T[-1])
        ]
        for n in (4, 5)
        for suffix in ("", "+19")
    }
    assert T in db and U in db
    info = dict(
        dictionary=dict(
            words=12154,
            distinct=len(db),
            positions=sum(len(v) for a in db.values() for w, v in a),
        ),
        first=first,
        arithmetic={
            str(v): [db[t] for t in total if vals[t] == v] for v in [784, 2370]
        },
        seed=SEED,
        draws=DRAWS,
    )
    rng = np.random.default_rng(SEED)
    perms = rng.permuted(np.broadcast_to(np.arange(19), (DRAWS, 19)), axis=1)
    pvalues = {}
    for name in ["Tehran", "Ankara", "Konya"]:
        calls = decode(name)
        info[name] = dict(readings=calls)
        for mode in ("primary", "options"):
            records = {}
            for k, votes in rules(calls, mode).items():
                res = indicators(db, db, votes, (T, U))
                res["restrict_784"] = indicators(
                    [s for s in total if vals[s] == 784], db, votes, [T]
                )
                res["rotations"] = rotations(T, votes)
                if mode == "primary":
                    hist = shuffle_max(list(db), votes, perms)
                    res["maxima"] = sorted(hist.items())
                    for label, cut in (
                        ("best", res["best"]),
                        ("forecast", res["tested"][T]["matches"]),
                    ):
                        hits = sum(n for val, n in hist.items() if val >= cut)
                        key = f"{name}/{k}/{label}"
                        pvalues[key] = (1 + hits) / (1 + DRAWS)
                        res[label + "_tail"] = dict(hits=hits, p=pvalues[key])
                records[k] = res
            info[name][mode] = records
    assert len(pvalues) == 22
    for label, p in holm(pvalues).items():
        name, k, key = label.split("/")
        info[name]["primary"][k][key + "_tail"]["holm"] = p
    save(out / "letters.json", info)


if __name__ == "__main__":
    main(*map(Path, argv[1:]))
