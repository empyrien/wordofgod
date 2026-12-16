"""Blind reading of one documentary or experimental state per case.
Generate packets locally. Keep the public key separate from the packets.
"""

from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import sys

from stage import read
from circle_text import conjunctions
from read_streams import family, lang
from stride_controls import key
from araf_clauses import initial, rank4
from araf_quotes import Q
from number_lookup import write
from read_screen import load

SKIP = {family(k) for k in ["BB00003", "BB00080", "BB00525", "BH00033", "BH00094"]}
SHEETS = [
    ("fern", "lark"),
    ("heath", "kestrel"),
    ("ivory", "otter"),
    ("maple", "ash"),
    ("cedar", "jasper"),
    ("thrush", "pearl"),
    ("wren", "oak"),
    ("elm", "flax"),
]
V = "ABCD"


def deltas(x, start, n):
    return (x[:start] + x[start + n :], start)


def historical(cache):
    wanted = {("BB00080", 14), ("BB00080", 20), ("BB00525", 2), ("BB00003", 4197)}
    words = {
        (p, i): conjunctions(t.replace("شييء", "شيء")).split()
        for p, i, t in read(cache)
        if (p, i) in wanted
    }
    a = initial("ACBED")
    b = words["BB00003", 4197]
    assert len(b) == 44 and b[29] == "ساجدون"
    sets = [("BB00003", 4197, "first", [(a, 30), (b, 29), deltas(a, 30, 30), deltas(a, 22, 30)])]
    opening = "وبعد فاشهد ان لا".split()
    last = "الا اياه".split()
    a = opening + rank4("H") + last
    b = opening + rank4("C") + last
    assert deltas(a, 13, 12)[0] == b
    sets.append(
        ("BB00003", 4217, "fourth", [(a, 13), (b, 13), deltas(a, 15, 12), deltas(a, 7, 12)])
    )
    x = words["BB00080", 14]
    a = x[x.index("فانكم") :]
    b = words["BB00525", 2]
    assert len(a) == 39 and len(b) == 30 and b[20:] == a[29:] and b[:17] == a[:17]
    sets.append(("BB00080", 14, "point", [(a, 20), (b, 20), deltas(a, 17, 9), deltas(a, 18, 9)]))
    # Split the joined token in the electronic version using the other witnesses.
    x = words["BB00080", 20]
    assert x[:23] == Q[:12] + ["معبوداالا"] + Q[14:]
    margin = Q[11:15]
    a = Q + ["لكن", "لا", "علي", "ما", "عرفت", "الله", "من", "قبل"]
    b = a[:11] + a[15:]

    def move(n):
        return (b[:n] + margin + b[n:], n)

    assert move(11)[0] == a and b[20] == "لكن" and b[15] == "محبوبا"
    sets.append(("BB00080", 20, "margin", [move(11), (b, 11), move(20), move(16)]))
    return sets


def candidates(cache, include_others=False):
    counts = Counter()
    best = {}
    for k, n, t in read(cache):
        g = family(k)
        if g in SKIP:
            continue
        w = conjunctions(t).split()
        if len(w) < 16:
            continue
        for h in range(4, min(12, len(w) // 4) + 1):
            for i in range(len(w) - 4 * h + 1):
                if w[i] != w[i + h] or w[i] != w[i + 2 * h] or w[i] != w[i + 3 * h]:
                    continue
                if not w[i + 1] == w[i + 1 + h] == w[i + 1 + 2 * h] == w[i + 1 + 3 * h]:
                    continue
                four = [tuple(w[s : s + h]) for s in range(i, i + 4 * h, h)]
                if len(set(four)) != 4:
                    continue
                changes = [j + 1 for j, (x, y) in enumerate(zip(four[1], four[2])) if x != y]
                if len(changes) < 2:
                    continue
                counts[k[:2]] += 1
                rank = key("margin-balance", k, n, i + 1, h)
                if g not in best or best[g][0] > rank:
                    left = min(i, 3)
                    excerpt = w[i - left : i + 4 * h + 3]
                    best[g] = (rank, k, n, i + 1, h, left, changes, excerpt)
    groups = defaultdict(list)
    for r in sorted(best.values()):
        groups[r[1][:2]].append(r)
    selected = sum([groups[side][:12] for side in ("BB", "BH")], [])
    rest = sorted(x for v in groups.values() for x in v[12:])
    selected += rest[: max(0, 24 - len(selected))]
    totals = dict(eligible=counts, families={k: len(v) for k, v in groups.items()})
    if include_others:
        return sorted(selected), totals, rest[max(0, 24 - len(selected)) :]
    return sorted(selected), totals


def more(cache, exclude):
    # Two originals and two word permutations in each sheet pair, in distinct families.
    pool = {}
    for k, n, t in read(cache):
        g = family(k)
        if g in exclude:
            continue
        w = conjunctions(t).split()
        if len(w) < 48:
            continue
        r = key("margin-filler", k, n)
        if g not in pool or r < pool[g][0]:
            pool[g] = (r, k, n, w[:48])
    return sorted(pool.values())[:32]


def sheets(cache, folder):
    root = Path(folder)
    root.mkdir(parents=True, exist_ok=True)
    paper = {lab: {} for p in SHEETS for lab in p}
    records = []

    def save(plate, kind, tag, k, n, pair, info):
        w, join = pair
        assert 0 < join < len(w)
        u = key("margin-id", kind, tag, k, n, plate)[:9].upper()
        labels = SHEETS[plate]
        s = " ".join(w)
        for lab in labels:
            paper[lab][u] = s
        records.append(
            dict(
                uid=u,
                plate=plate + 1,
                labels=list(labels),
                case=tag,
                pin=k,
                family=family(k),
                paragraph=n,
                category=kind,
                words=len(w),
                join=join,
                sha256=sha256(s.encode()).hexdigest(),
                **info,
            )
        )

    cases, table = candidates(cache)
    table["selected"] = Counter(t[1][:2] for t in cases)
    for i, (_, k, n, pos, h, pre, d, w) in enumerate(cases):
        rows = [
            (w, pre + 2 * h),
            deltas(w, pre + 2 * h, h),
            deltas(w, pre + h, h),
            deltas(w, pre + h + d[0], h),
        ]
        assert len({tuple(t) for t, j in rows}) == 4
        for j, entry in enumerate(rows):
            save(
                i % 2 * 4 + (i // 2 + j) % 4,
                V[j],
                "parallel",
                k,
                n,
                entry,
                dict(start=pos, width=h, left=pre, changed=d, language=lang(w)),
            )
    for i, (k, n, tag, rows) in enumerate(historical(cache)):
        assert len({tuple(t) for t, j in rows}) == 4
        for j, entry in enumerate(rows):
            save(i % 2 * 4 + (i // 2 + j) % 4, V[j], tag, k, n, entry, {})
    excluded = SKIP | {family(t[1]) for t in cases}
    for i, (_, k, n, w) in enumerate(more(cache, excluded)):
        m = (21, 23, 30, 33, 27, 31, 39, 41)[i % 8]
        w = w[:m]
        if i % 2:
            w = [w[j] for j in sorted(range(m), key=lambda j: key("margin-permute", k, n, j))]
        save(
            i // 4, "shuffle" if i % 2 else "ordinary", "filler", k, n, (w, m // 2), dict(start=1)
        )
    assert len(set(z["uid"] for z in records)) == len(records)
    checks = {}
    for label, items in paper.items():
        raw = "".join(
            uid + "\t" + items[uid] + "\n"
            for uid in sorted(items, key=lambda u: key("margin-sort", label, u))
        ).encode()
        assert len(items) == len(set(items.values()))
        assert len(items) == len({t["family"] for t in records if label in t["labels"]})
        (root / (label + ".tsv")).write_bytes(raw)
        checks[label] = sha256(raw).hexdigest()
    return dict(coverage=table, sheets=checks, rows=records)


def rate(folder, manifest, prior=None):
    root = Path(folder)
    a = load(manifest)
    reports = {}
    for name, h in a["sheets"].items():
        raw = (root / (name + ".tsv")).read_bytes()
        assert sha256(raw).hexdigest() == h
        source = dict(line.split("\t") for line in raw.decode().splitlines())
        if prior:
            v = prior["reports"][name]
        else:
            v = {}
            for line in (root / (name + "-votes.tsv")).read_text().splitlines():
                uid, category, i, j, bad, gloss, notes = line.split("\t")
                assert uid not in v
                gaps = [] if bad == "-" else [int(p) for p in bad.split(",")]
                v[uid] = dict(
                    category=category,
                    start=int(i),
                    end=int(j),
                    breaks=gaps,
                    gloss=gloss,
                    notes=notes,
                )
        assert set(v) == set(source)
        for u, r in v.items():
            n = len(source[u].split())
            assert r["category"] in "NLFP" and len(r["category"]) == 1
            assert r["gloss"] and r["notes"] and all(0 < b < n for b in r["breaks"])
            if r["category"] == "N":
                assert r["start"] == r["end"] == 0
            else:
                assert 1 <= r["start"] < r["end"] <= n, (name, u, n, r)
        reports[name] = v
    detail = []
    summaries = defaultdict(lambda: defaultdict(Counter))
    for row in a["rows"]:
        uid = row["uid"]
        r = [reports[label][uid] for label in row["labels"]]
        g = row["join"]

        def ok(u):
            return u["start"] <= g < u["end"] and g not in u["breaks"]

        hit = all(map(ok, r))
        whole = all(t["start"] == 1 and t["end"] == row["words"] and not t["breaks"] for t in r)
        frag = hit and all(t["category"] in ("F", "P") for t in r)
        assert not whole or hit
        a0 = dict(
            cross=int(hit),
            whole=int(whole),
            connected=int(frag),
            flagged=int(any(g in t["breaks"] for t in r)),
        )
        detail.append(
            dict(
                uid=uid,
                case=row["case"],
                pin=row["pin"],
                category=row["category"],
                pair="".join(t["category"] for t in r),
                **a0,
            )
        )
        label = row["case"] if row["case"] in ("parallel", "filler") else "document"
        summaries[label][row["category"]].update(n=1, **a0)
        if label == "parallel":
            summaries[row["pin"][:2]][row["category"]].update(n=1, **a0)
    output = dict(reports=reports, summary=summaries, details=detail)
    if prior:
        assert output == prior
    return output


if __name__ == "__main__":
    if sys.argv[1] == "--rate":
        write(rate(*sys.argv[2:4]), sys.argv[4])
    elif sys.argv[1] == "--check":
        rate(*sys.argv[2:4], load(sys.argv[4]))
    else:
        write(sheets(*sys.argv[1:3]), sys.argv[3])
