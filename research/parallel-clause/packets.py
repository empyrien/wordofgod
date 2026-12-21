"""Build blinded packets in a private scratch directory and a minimal public key."""

from pathlib import Path
from collections import Counter
import sys
import hashlib
from frames import c, inventory, DEV, ASK, PREP
import random

CAL = (
    ("و عندئذ □ كل شيء بفضلك", "S", "و نطق الحجر ايضا بحمدك و ثنائك"),
    ("و عندها □ كل شيء بامرك", "S", "و قام الخلق من بعد سباتهم جميعا"),
    ("انك وحدك □ كل شيء بيدك", "O", "و صورت كل انسان في احسن صورة"),
    ("انت وحدك □ كل شيء بحكمتك", "O", "و جعلت للعالم شمسا و قمرا منيرا"),
)


def digest(s):
    return hashlib.sha256(s.encode()).hexdigest()


def kind(item):
    return item["suffix"], item["free"]


def distance(a, b):
    return (
        int(a["address"] != b["address"]),
        int(a["prep"] != b["prep"]),
        int(a["echo"] != b["echo"]),
        abs(a["shared"] - b["shared"]),
        b["rank"],
    )


def anonymize(raw):
    g, k, n, i, e, w = raw
    # i is the zero-based index of كل. The preceding word's one-based index is i.
    tag = f"{k}/{n}/{i}"
    front = (["□"] * max(0, 3 - i)) + w[max(0, i - 3) : i - 1] + ["□"] + w[i : e + 1]
    after = w[e + 1 : e + 8]
    ref = w[max(0, i - 19) : e + 1]
    return dict(
        id=tag,
        group=g,
        record=k,
        paragraph=n,
        word=i,
        rank=digest("role21/" + tag),
        short=front,
        after=after,
        reference=ref,
        answer=w[i - 1],
        address=int(bool(ASK.intersection(w[: i - 1] + w[i:]))),
        suffix=w[e][-1],
        free=int(w[e + 1] == "و"),
        echo=int("كل" in after),
        shared=len(set(after) & set(front)),
        prep=w[i + 2] if w[i + 2] in PREP else w[i + 2][0],
    )


def fingerprints(r):
    w = r["short"] + r["after"]
    return {tuple(w[3:10])} | {
        tuple(w[j : j + 8]) for j in range(len(w) - 7) if "□" not in w[j : j + 8]
    }


def select(base, update):
    census = Counter()
    candidates = [anonymize(r) for r in inventory(base, update, census, expanded=True)]
    prior = set()
    records = set()
    eligible = []
    for r in sorted(candidates, key=lambda a: a["rank"]):
        if r["record"] in DEV:
            r["status"] = "development"
            prior |= fingerprints(r)
    for r in sorted(candidates, key=lambda a: a["rank"]):
        if "status" in r:
            continue
        if r["record"] in records:
            r["status"] = "same work"
        elif prior & fingerprints(r):
            r["status"] = "shared wording"
        else:
            prior |= fingerprints(r)
            records.add(r["record"])
            eligible.append(r)
    pairs = []
    while eligible:
        a = eligible.pop(0)
        potential = [
            b for b in eligible if kind(a) == kind(b) and a["after"] != b["after"]
        ]
        if not potential:
            a["status"] = "unmatched"
            continue
        b = min(potential, key=lambda row: distance(a, row))
        eligible.remove(b)
        a["status"] = b["status"] = "paired"
        a["pair"] = b["pair"] = len(pairs) + 1
        pairs.append((a, b))
    return candidates, pairs, census


def save_packets(directory, rows, pairs):
    directory.mkdir(exist_ok=True, parents=True)
    key = []
    for p, seed in enumerate([210031, 210032]):
        draw = random.Random(seed)
        readers = [[], [], []]
        for group in pairs:
            order = ["local", "real", "borrowed"]
            draw.shuffle(order)
            for a, b in (group, group[::-1]):
                for j, condition in enumerate(order):
                    segment = (
                        a["short"]
                        + (
                            {"local": [], "real": a["after"], "borrowed": b["after"]}[
                                condition
                            ]
                        )
                    )
                    readers[j].append((a["id"], condition, " ".join(segment)))
        for j, reader in enumerate(readers):
            label = f"R{p * 3 + j + 1}"
            reader.extend(
                (f"check{i + 1}", "check", x + " " + z)
                for i, (x, y, z) in enumerate(CAL)
            )
            deliver(directory, label, reader, key)
    root = [r for r in rows if r["status"] == "paired"]
    for label in ["G1", "G2", "C"]:
        items = []
        for r in root:
            if label == "C":
                raw = r["reference"] + ["│"] + r["after"]
            else:
                raw = r["reference"]
            cursor = len(r["reference"]) - len(r["short"]) + 2
            assert raw[cursor] == r["answer"]
            raw = raw.copy()
            raw[cursor] = "⟨" + raw[cursor] + "⟩"
            items.append((r["id"], "annotate", " ".join(raw)))
        deliver(directory, label, items, key)
    c.save(directory / "key.json", key)
    c.save(directory / "items.json", rows)
    return key


def deliver(directory, label, items, key):
    rng = random.Random("order21/" + label)
    rng.shuffle(items)
    packet = []
    for i, (uid, condition, source) in enumerate(items):
        code = digest(f"blind21/{label}/{i}")[:8]
        packet.append({"code": code, "text": source})
        key.append(
            dict(
                reader=label,
                code=code,
                id=uid,
                condition=condition,
                sha256=digest(source),
            )
        )
    assert len({x["code"] for x in packet}) == len(packet)
    c.write(directory / (label + ".csv"), packet)


def run(base, update, directory):
    candidates, pairs, census = select(base, update)
    key = save_packets(directory, candidates, pairs)
    print(census)
    print(len(pairs), "pairs", Counter(x["status"] for x in candidates))
    print(
        Counter(
            (x["address"], x["suffix"], x["free"])
            for x in candidates
            if x["status"] == "paired"
        )
    )
    c.save(
        directory / "stats.json",
        dict(census=census, status=Counter(x["status"] for x in candidates)),
    )
    c.write(directory / "packets.csv", key)
    fields = "id rank group status pair suffix free prep address echo shared".split()
    c.write(
        directory / "screen.csv",
        [{k: r.get(k, "") for k in fields} for r in candidates],
    )


if __name__ == "__main__":
    run(*(Path(x) for x in sys.argv[1:]))
