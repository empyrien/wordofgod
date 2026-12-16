"""Test a dictionary of 361-name exchanges without reading the missing word."""

from collections import Counter, defaultdict
from pathlib import Path
import csv, hashlib, json, sys
from stage import ROOT, read
from positions import val
from exchange import glyphs

SOURCE = ROOT / "two-names" / "names.csv"
PRIOR = {17, 70, 31, 34}
COLUMNS = ["opening", "noun", "closing_1", "closing_2", "closing_3"]


def load():
    with SOURCE.open(encoding="utf8", newline="") as f:
        rows = {int(r["row"]): tuple(r[k] for k in COLUMNS) for r in csv.DictReader(f)}
    assert set(rows) == set(range(1, 362))
    return rows


def profile(row):
    z = tuple(map(val, row))
    assert min(z) > 0
    return z


def lookup(rows):
    classes = defaultdict(list)
    freq = Counter(v for row in rows.values() for v in row[2:])
    for j, w in rows.items():
        classes[profile(w)].append(j)
    result = {"new": {}, "known": {}}
    for group in classes.values():
        if len(group) != 2:
            continue
        i, j = group
        for a, b in ((i, j), (j, i)):
            for field in [2, 3, 4]:
                u, v = rows[a][field], rows[b][field]
                if freq[u] != 1 or len(u) != len(v) or glyphs(u) == glyphs(v):
                    continue
                which = "known" if {a, b} & PRIOR else "new"
                result[which]["ال" + u] = ["ال" + v, a, b, COLUMNS[field]]
    return result, dict(classes)


def frames(t, r):
    words = t.split()
    for i in range(r, len(words) - r):
        yield i + 1, tuple(words[i - r : i] + words[i + 1 : i + r + 1])


def train(cache, mappings, r):
    desired = set().union(*mappings.values())
    candidates = set()
    for k, i, t in read(cache):
        if k[:2] != "BH" or k[-1] in "89":
            continue
        w = t.split()
        for q, u in enumerate(w):
            if u in desired and r <= q < len(w) - r:
                candidates.add(tuple(w[q - r : q] + w[q + 1 : q + 1 + r]))
    counts = defaultdict(Counter)
    for k, i, t in read(cache):
        if k[:2] != "BH" or k[-1] in "89":
            continue
        w = t.split()
        for j, key in frames(t, r):
            if key in candidates:
                counts[key][w[j - 1]] += 1
    predictions = {}
    for task, lookup in mappings.items():
        out = {}
        for key, c in counts.items():
            found = sorted(set(c) & set(lookup))
            partners = {lookup[word][0] for word in found}
            if len(partners) != 1:
                continue
            target = partners.pop()
            out[key] = dict(
                predict=target,
                baseline=min(c, key=lambda u: (-c[u], u)),
                source=found,
                source_count=sum(c[u] for u in found),
                training_count=sum(c.values()),
                already_seen=c[target],
            )
        predictions[task] = out
    return predictions


def digest(key):
    return hashlib.sha256(" ".join(key).encode()).hexdigest()[:20]


def predict(cache):
    rows = load()
    mappings, classes = lookup(rows)
    out = {
        "table_sha256": hashlib.sha256(SOURCE.read_bytes()).hexdigest(),
        "profile_sizes": Counter(map(len, classes.values())),
        "dictionary": mappings,
        "tests": {},
    }
    for r in (2, 1):
        predictors = train(cache, mappings, r)
        plans = {
            task: dict(eligible_training_frames=len(p), frames={}, calls=[])
            for task, p in predictors.items()
        }
        for k, i, t in read(cache):
            if k[:2] != "BH" or k[-1] not in "89":
                continue
            for j, key in frames(t, r):
                for label, m in predictors.items():
                    if key not in m:
                        continue
                    f = digest(key)
                    d = plans[label]
                    assert f not in d["frames"] or d["frames"][f] == m[key]
                    d["frames"][f] = m[key]
                    d["calls"].append([k, i, j, f])
        for label, rr in plans.items():
            out["tests"][label + str(r)] = rr
    return out


def score(cache, ordered, proof=None):
    assert json.loads(json.dumps(predict(cache))) == ordered
    required = {tuple(c[:2]) for t in ordered["tests"].values() for c in t["calls"]}
    items = {(k, i): t.split() for k, i, t in read(cache) if (k, i) in required}
    result = {}
    for label, data in ordered["tests"].items():
        r = int(label[-1])
        count = Counter()
        q = defaultdict(list)
        block = defaultdict(list)
        examples = []
        text = set()
        for k, i, j, frame in data["calls"]:
            w = items[k, i]
            assert digest(w[j - 1 - r : j - 1] + w[j : j + r]) == frame
            answer = w[j - 1]
            d = data["frames"][frame]
            p = d["predict"]
            b = d["baseline"]
            text.add(k)
            new = not d["already_seen"]
            same = answer in d["source"]
            q[frame].append(p == answer)
            block[k, i].append(p == answer)
            for key, condition in [
                ("all", True),
                ("different_from_source", not same),
                ("unseen_in_frame", new),
                ("already_in_frame", not new),
            ]:
                if condition:
                    count[key] += 1
                    count[key + "_correct"] += int(p == answer)
                    count[key + "_baseline"] += int(b == answer)
            if p == answer or label == "new2":
                examples.append([k, i, j, answer, p == answer, b == answer])
            if proof:
                print(
                    label,
                    k,
                    i,
                    j,
                    frame,
                    p,
                    b,
                    answer,
                    " ".join(w[max(0, j - 6) : j + 5]),
                    sep="\t",
                    file=proof,
                )
        result[label] = dict(
            counts=count,
            works=len(text),
            frames=len(q),
            paragraphs=len(block),
            perfect_frames=sum(all(j) for j in q.values()),
            perfect_paragraphs=sum(all(j) for j in block.values()),
            primary_or_correct=examples,
        )
    return result


if __name__ == "__main__":
    task, cache, file = sys.argv[1:4]
    if task == "call":
        result = predict(cache)
        dest = file
        for n, t in result["tests"].items():
            print(n, len(t["frames"]), len(t["calls"]))
    elif task == "score":
        proof = open(sys.argv[5], "w", encoding="utf8") if len(sys.argv) > 5 else None
        result = score(cache, json.loads(Path(file).read_text(encoding="utf8")), proof)
        dest = sys.argv[4]
        for n, t in result.items():
            print(n, t["counts"], t["perfect_paragraphs"])
    else:
        raise ValueError(task)
    Path(dest).write_text(
        json.dumps(result, ensure_ascii=False, sort_keys=True, indent=None, separators=(",", ":"))
        + "\n",
        encoding="utf8",
    )
