"""Assemble masked sheets and grade the held-out wording. See refrain-plan.md."""

from collections import Counter, defaultdict
import json
import sys
from pathlib import Path
from refrain import write, load, digest, works, halves, masks, SETS
from crossing_grade import gate, overlap

READERS = (("day", "night"), ("north", "south"), ("leaf", "petal"))
ROLES = ["joint", "reordered", "structure", "prose"]


def key(k, j):
    return digest(f"match-17/{k}/{j}")


def positions(row):
    k = row["pin"]
    seq = row["read"]
    s, m = masks(row)
    alternative = []
    for pool in halves(s, row["cut"]):
        alternative += sorted(sorted(pool, key=lambda j: (j in m, key(k, j)))[:4])
    return [
        seq,
        [seq[j - 1] for j in (3, 1, 4, 2, 7, 5, 8, 6)],
        alternative,
        list(range(seq[0], seq[0] + 8)),
    ]


def packet(path, folder, raw, show=False):
    pool = {
        r["pin"]: (label, r)
        for label in SETS[:2]
        for r in load(folder, label)
        if "rank" in r
    }
    labels = {}
    sheets = defaultdict(list)
    direct = {}
    for k, w in works(path):
        if k not in pool:
            continue
        label, r = pool[k]
        rotation = int(digest("rotate/" + k), 16) % 3
        s, m = masks(r)
        for v, loc in enumerate(positions(r)):
            sheet = (rotation + v) % 3 if v < 3 else (r["rank"] - 1) % 3
            uid = digest("item-17/" + k + "/" + str(v))[:8]
            assert uid not in labels and len(loc) == 8 and max(loc) <= len(w)
            phrase = " ".join(w[j - 1] for j in loc)
            if show:
                print(uid, k, label, ROLES[v], loc, phrase, sep="\t")
            labels[uid] = dict(
                pin=k,
                group=label,
                role=ROLES[v],
                sheet=sheet,
                words=loc,
                joint=sum(j in s and j in m for j in loc),
                adjacent=sum(b == a + 1 for a, b in zip(loc, loc[1:])),
                digest=digest(phrase),
            )
            sheets[sheet].append(uid + "\t" + phrase)
            if v == 0:
                direct[k] = phrase
    if show:
        return
    assert set(direct) == set(pool)
    raw.mkdir(exist_ok=True)
    hashes = []
    for sheet in range(3):
        lines = sorted(sheets[sheet], key=lambda line: digest("order17/" + line[:8]))
        text = "\n".join(lines) + "\n"
        (raw / f"deck{sheet}.tsv").write_text(text, encoding="utf8")
        hashes.append(digest(text))
    write(dict(labels=labels, hashes=hashes), folder / "refrain-packets.json")


def grade(folder, raw=None):
    packet = json.loads((folder / "refrain-packets.json").read_text())
    labels = packet["labels"]
    if raw is not None:
        ratings = defaultdict(dict)
        for i, pair in enumerate(READERS):
            assert digest((raw / f"deck{i}.tsv").read_text()) == packet["hashes"][i]
            for name in pair:
                for line in (raw / f"{name}.tsv").read_text().splitlines():
                    uid, kind, a, b, gloss = line.split("\t", 4)
                    a, b = int(a), int(b)
                    assert (kind in ["P", "F"] and 1 <= a <= b <= 8) or (
                        kind in ["L", "N"] and a == b == 0
                    )
                    assert labels[uid]["sheet"] == i and name not in ratings[uid]
                    ratings[uid][name] = [kind, a, b, gloss]
        assert set(ratings) == set(labels)
        write(ratings, folder / "refrain-votes.json")
    ratings = json.loads((folder / "refrain-votes.json").read_text())
    result = {}
    for label in SETS[:2]:
        result[label] = {}
        for role in ROLES:
            counts = Counter()
            by_key = {}
            for uid, row in labels.items():
                if row["role"] != role or row["group"] != label:
                    continue
                v = ratings[uid]
                assert set(v) == set(READERS[row["sheet"]])
                a, b = overlap(v)
                counts[b - a + 1 if a else 0] += 1
                if gate(v):
                    by_key[uid] = [a, b]
            result[label][role] = dict(lengths=counts, pass_ids=by_key)
            print(label, role, sum(counts.values()), by_key)
    write(result, folder / "refrain-grade.json")


if __name__ == "__main__":
    if sys.argv[1] == "grade":
        grade(Path(sys.argv[2]), Path(sys.argv[3]) if len(sys.argv) > 3 else None)
    else:
        packet(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]), "--show" in sys.argv)
