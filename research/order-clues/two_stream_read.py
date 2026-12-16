"""Recreate every selected reading and grade masked decisions. See two-streams-reading-plan.md."""

from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path
import sys
from two_streams import METHOD, SETS, SWAP, rows, key, write
from intact_spans import load
from read_screen import load as read_json

NAMES = (
    ("meadow", "cloudbank"),
    ("lake", "riverbank"),
    ("star", "drum"),
    ("orange", "cherry"),
    ("air", "sky"),
)


def words(paths, series):
    need = {(r["pin"], r["n"]) for r in series}
    need.update((r["pin"], r["control"]["n"]) for r in series if "control" in r)
    z = {(k, n): w for _, k, n, w in rows(*paths) if (k, n) in need}
    assert set(z) == need
    return z


def choices(series, table):
    idx = {r["pin"]: r for r in series}
    used = set()
    for c in SETS:
        for k, m in table[c]["leading"]:
            yield "top", idx[k], m
            used.add((k, m))
        if c in ("BB", "BH"):
            for k in table[c]["control_leaders"]:
                yield "ordinary", idx[k], "control"
    for r in series:
        if r["pin"].startswith("IT") and (r["pin"], r["main"]) not in used:
            yield "additional", r, r["main"]


def variants(label, r, m, texts):
    k = r["pin"]
    t = r["control"] if m == "control" else r["paths"][m]
    n = t.get("n", r["n"])
    w = texts[k, n]
    pos = t["positions"]
    yield "actual", n, pos
    yield "swap", n, [pos[i] for i in SWAP]
    yield "other", n, [pos[i] for i in t["best_other"]]
    if label == "top":
        if len(r["paths"]) > 1:
            match = METHOD[METHOD.index(m) ^ 1]
            yield "parallel", n, r["paths"][match]["positions"]
        if len(t["tail"]) >= 4:
            yield "tail", n, t["tail"]
    assert max(pos) <= len(w)


def sheets(paths, folder):
    p = Path(folder)
    p.mkdir(exist_ok=True, parents=True)
    series = load("two-streams-ledger.json.gz")
    table = read_json("two-streams.json")["collections"]
    texts = words(paths, series)
    sources = {}
    manifest = []
    for label, r, m in choices(series, table):
        k = r["pin"]
        offset = int(key("twin-case", label, k, m), 16) % len(NAMES)
        local = {}
        for j, (role, n, pos) in enumerate(variants(label, r, m, texts)):
            raw = " ".join(texts[k, n][i - 1] for i in pos)
            log = dict(pin=k, path=m, group=label, role=role, n=n, positions=pos)
            stamp = sha256(raw.encode()).hexdigest()
            if stamp not in local:
                u = key("twin-id", label, k, m, j)[:10].upper()
                assert u not in sources
                names = list(NAMES[(j + offset) % len(NAMES)])
                local[stamp] = u, names
                sources[u] = raw
            u, names = local[stamp]
            manifest.append(dict(uid=u, labels=names, sha256=stamp, **log))
    files = {}
    for pair in NAMES:
        for name in pair:
            found = {r["uid"] for r in manifest if name in r["labels"]}
            order = sorted(found, key=lambda u: key("twin-order", name, u))
            blob = "".join(u + "\t" + sources[u] + "\n" for u in order).encode()
            (p / (name + ".tsv")).write_bytes(blob)
            files[name] = sha256(blob).hexdigest()
    return dict(sheets=files, rows=manifest)


def vote(text):
    u, grade, start, end, gloss, note = text.split("\t")
    return u, dict(category=grade, start=int(start), end=int(end), gloss=gloss, notes=note)


def ratings(folder, manifest, prior=None):
    p = Path(folder)
    plan = read_json(manifest)
    all_votes = {}
    for name, h in plan["sheets"].items():
        raw = (p / (name + ".tsv")).read_bytes()
        assert sha256(raw).hexdigest() == h
        tokens = {s.split("\t")[0]: s.split("\t")[1].split() for s in raw.decode().splitlines()}
        if prior:
            vs = prior["reports"][name]
        else:
            a = [vote(line) for line in (p / (name + "-votes.tsv")).read_text().splitlines()]
            vs = dict(a)
            assert len(vs) == len(a)
        assert set(vs) == set(tokens), (name, set(vs) ^ set(tokens))
        for uid, row in vs.items():
            g = row["category"]
            assert g in ("L", "N", "F", "P") and row["gloss"] and row["notes"]
            i, j = row["start"], row["end"]
            assert (i == 0 and j == 0) if g == "N" else 1 <= i < j <= len(tokens[uid]), (
                name,
                uid,
                row,
            )
        all_votes[name] = vs
    detail = []
    totals = defaultdict(lambda: defaultdict(Counter))
    for v in plan["rows"]:
        u = v["uid"]
        x, y = [all_votes[a][u] for a in v["labels"]]
        a, b = max(x["start"], y["start"]), min(x["end"], y["end"])
        edge = sum(a <= j < b for j in [2, 4, 6])
        span = max(0, b - a + 1) if a else 0
        ok = all(t["category"] in ("F", "P") for t in (x, y))
        metrics = dict(
            n=1,
            connected=int(ok),
            common6=int(span >= 6),
            gate=int(ok and span >= 6 and edge >= 2),
            whole=int(ok and span == len(v["positions"])),
        )
        desc = v["group"] if v["group"] != "top" else "top/" + v["pin"][:2]
        totals[desc][v["role"]].update(metrics)
        detail.append(
            dict(
                uid=u,
                group=desc,
                pin=v["pin"],
                role=v["role"],
                grades=x["category"] + y["category"],
                span=span,
                edges=edge,
                **metrics,
            )
        )
    out = dict(reports=all_votes, summary=totals, details=detail)
    if prior:
        assert out == prior
    return out


if __name__ == "__main__":
    if sys.argv[1] == "--rate":
        write(ratings(sys.argv[2], sys.argv[3]), sys.argv[4])
    elif sys.argv[1] == "--check":
        ratings(sys.argv[2], sys.argv[3], read_json(sys.argv[4]))
    else:
        write(sheets(sys.argv[1:4], sys.argv[4]), sys.argv[5])
