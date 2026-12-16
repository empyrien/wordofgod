"""Predict every eligible span from another PI record. Never compare with the target span here."""

from collections import Counter, defaultdict
from pathlib import Path
import json, sys
from number_lookup import write
from official_openings import partial, parse
from overlap import h


def rows(data):
    for t in ("8", "5", "3"):
        for j, r in enumerate(data["comparisons"][t]["items"]):
            if 5 <= r["n"] <= 60 and r["width"] > 0:
                yield t, j, r


def endpoints(r, y):
    # Each verified cut in y corresponds to some displacement in 0..width.
    # The common endpoint is already given by the repeated word(s) in y.
    # The repeated hash is never the one for the inserted span.
    w = r["width"]
    a = r["possible_short"]
    return [
        j
        for j in range(max(w, max(a)), min(len(y), min(a) + w) + 1)
        if h(y[j - w : j]) == r["repeated"]
    ]


def contexts(folder, src, data):
    words, _, _ = partial(folder)
    lib = {}
    for ids, blocks in parse(src):
        text = sum(blocks, ())
        for a in ids:
            lib[a] = text
    sites = []
    need = set()
    for t, j, r in rows(data):
        y = words[r["pin"]] if r["longer"] == "BRL" else lib[r["reference"]]
        assert len(y) == r["short_width"]
        valid = endpoints(r, y)
        m = min(2, r["width"])
        end = y[valid[0] - m : valid[0]] if len(valid) == 1 else ()
        if end:
            need.add(end)
        sites.append((t, j, r, y, valid, end))
    return words, sites, need


def collect(words, need):
    # index all pairs of identical one- or two-word endings with a separation of 5 to 60
    found = defaultdict(list)
    last = {p[-1] for p in need}
    for k, w in words.items():
        if len(w) < 6:
            continue
        prev = defaultdict(list)
        for j, tok in enumerate(w, 1):
            if tok not in last:
                continue
            for m in (1, 2):
                if j < m:
                    continue
                end = w[j - m : j]
                if end not in need:
                    continue
                for i in reversed(prev[end]):
                    if j - i > 60:
                        break
                    if j - i >= 5:
                        found[end].append((k, i, j))
                prev[end].append(j)
    return found


def side(w, i, z, y, b, m):
    a = 0
    while i - a > m and b - a > m and w[i - a - m - 1] == y[b - a - m - 1]:
        a += 1
    c = 0
    while z + c < len(w) and b + c < len(y) and w[z + c] == y[b + c]:
        c += 1
    return (a, c)


def rank(y, b, end, pool, words):
    if not pool:
        return dict(n=0)
    m = len(end)
    counts = Counter()
    top = {}
    for k, i, z in pool:
        w = words[k]
        u = w[i:z]
        a, c = side(w, i, z, y, b, m)
        counts[u] += 1
        rec = (a + c, k, i, a, c)
        if u not in top or rec[0] > top[u][0] or (rec[0] == top[u][0] and rec[1:3] < top[u][1:3]):
            top[u] = rec

    def best(baseline):
        scores = counts if baseline else {p: r[0] for p, r in top.items()}
        s = max(scores.values())
        winners = [u for u in scores if scores[u] == s]
        call = dict(score=s, tied=len(winners))
        if len(winners) == 1:
            u = winners[0]
            _, k, i, a, c = top[u]
            call.update(
                id=k,
                start=i + 1,
                n=len(u),
                before=a,
                after=c,
                count=counts[u],
                sequence=h(u),
                first3=h(u[:3]),
                body=h(u[:-m]),
            )
        return call

    return dict(
        n=len(pool),
        documents=len({v[0] for v in pool}),
        strings=len(top),
        context=best(False),
        frequency=best(True),
    )


def run(folder, src, report):
    data = json.loads(Path(report).read_text())
    words, sites, need = contexts(folder, src, data)
    pairs = collect(words, need)
    result = []
    for t, j, r, y, valid, end in sites:
        k = r["pin"]
        o = dict(
            flank=int(t),
            row=j,
            pin=k,
            longer=r["longer"],
            n=r["n"],
            width=r["width"],
            ends=valid,
            clue=" ".join(end),
        )
        if end:
            b = valid[0]
            pool = [item for item in pairs[end] if item[0] != k]
            for label, candidates in (
                ("length", [item for item in pool if item[2] - item[1] == r["n"]]),
                ("unknown", pool),
            ):
                o[label] = rank(y, b, end, candidates, words)
        result.append(o)
    return dict(
        note="Rows use zero-based indices in overlap.json for each flank. Start is the one-based first predicted word in a separate PI record. Ends are token counts to the rightmost repeated ending in the shorter text. Before and after count additional consecutive matching words, excluding the endpoint. Hashes are SHA256 of normalized tokens with spaces. No choice between tied spellings. Different catalogue records may be the same work. BH09735 already examined.",
        items=result,
    )


if __name__ == "__main__":
    write(run(*sys.argv[1:4]), sys.argv[4])
