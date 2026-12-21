"""Freeze routes with addresses only. Read no continuations for ranking."""

import sys
import json
import gzip
from pathlib import Path
from collections import defaultdict, Counter
from refrain import works, val, save, write, digest

HERE = Path(__file__).resolve().parent
START = {"هو", "لهو", "انت", "لانت"}
KNOWN = {"العلام", "المنان"}
LEX = set((HERE / "bridge-titles.txt").read_text().split())
assert len(LEX) == 191 and all(val(x) > 0 for x in LEX)
assert val("العلام") == val("المنان") == 172
ROLES = ["linked", "order", "other", "ordinary"]


def load(path):
    return json.loads(gzip.decompress(Path(path).read_bytes()))


def records(original):
    return {k: w for k, w in works(original) if k.startswith("BH")}


def catalogue(text):
    runs = []
    passed = defaultdict(set)
    for k, w in text.items():
        for i, x in enumerate(w):
            if x not in START:
                continue
            t = i + 1
            while t < len(w) and len(w[t]) >= 4 and w[t].startswith("ال"):
                t += 1
            if t >= i + 3:
                for a in w[i + 1 : t]:
                    passed[a].add(k)
            j = i + 1
            while j < len(w) and w[j] in LEX:
                j += 1
            if j >= i + 3:
                runs.append((k, i, j))
    vocab = {word for word, pins in passed.items() if len(pins) >= 3}
    assert len(vocab) == 231 and LEX <= vocab and len(runs) == 16202
    return runs, sorted(vocab - LEX)


def frame_index(text, runs):
    frames = defaultdict(lambda: defaultdict(list))
    for h, (k, i, j) in enumerate(runs):
        w = text[k]
        for q in range(i + 1, j):
            f = w[i:q] + ("_",) + w[q + 1 : j]
            frames[f][w[q]].append(h)
    return frames


def loc(runs, h, a):
    k, i, j = runs[h]
    return f"{k}/{i + 1}/{i + a + 1}"


def key(runs, h, a):
    return digest(loc(runs, h, a))


def common(text, runs, h, g):
    k, i, _ = runs[h]
    m, u, _ = runs[g]
    w, t = text[k], text[m]
    z = 0
    while z < min(i, u) and w[i - z - 1] == t[u - z - 1]:
        z += 1
    return z


def potential(runs, frames):
    for f, types in frames.items():
        byval = defaultdict(list)
        for a in types:
            byval[val(a)].append(a)
        for v, tt in byval.items():
            if len(tt) < 2:
                continue
            for a in tt:
                for h in types[a]:
                    k = runs[h][0]
                    rivals = [
                        g for b in tt if a != b for g in types[b] if runs[g][0] != k
                    ]
                    if rivals:
                        yield h, f.index("_"), rivals, f, types


def routes(text, runs, frames):
    free = [len(text[k]) - j for k, i, j in runs]
    logs = {0: [], 1: [], 16: []}
    for h, a, rivals, f, types in potential(runs, frames):
        k, i, j = runs[h]
        same = [(common(text, runs, h, g), g) for g in rivals]
        diff = None
        for n, ledger in logs.items():
            if free[h] < n:
                continue
            candidates = [(z, g) for z, g in same if free[g] >= n]
            if not candidates:
                continue
            hi = max(candidates)[0]
            top = sorted(g for z, g in candidates if z == hi)
            control = []
            if n and len(top) == 1:
                if diff is None:
                    v = val(text[k][i + a])
                    diff = [
                        (common(text, runs, h, g), g)
                        for b, ls in types.items()
                        if val(b) != v
                        for g in ls
                        if runs[g][0] != k and free[g] >= 1
                    ]
                usable = [(z, g) for z, g in diff if free[g] >= n]
                if usable:
                    mx = max(usable)[0]
                    control = sorted(
                        (g for z, g in usable if z == mx), key=lambda g: key(runs, g, a)
                    )
            ledger.append([h, a, len(candidates), hi, top, control])
    for ledger in logs.values():
        ledger.sort()
    return logs


def walk(runs, logs):
    out = defaultdict(set)
    for h, a, n, s, top, c in logs:
        if len(top) == 1:
            out[h].add(top[0])
    single = {h: next(iter(t)) for h, t in out.items() if len(t) == 1}
    walks = {}
    for skip in (False, True):
        nxt = {}
        prior = {}
        for h in reversed(range(len(runs))):
            k, i, j = runs[h]
            nxt[h] = prior.get(k)
            if not skip or h in single:
                prior[k] = h
        paths = []
        for start in sorted(single):
            h = start
            seen = {runs[h][0]}
            legs = []
            while h in single and runs[single[h]][0] not in seen:
                g = single[h]
                seen.add(runs[g][0])
                legs.append([h, g])
                h = nxt[g]
            reason = (
                "repeat"
                if h in single
                else "end"
                if h is None
                else "ambiguous"
                if h in out
                else "no_unique_step"
            )
            paths.append([legs, reason])
        walks["skip" if skip else "next"] = paths
    return walks


def sample(runs, ledger):
    used = set()
    pick = []
    for h, a, n, s, top, c in sorted(ledger, key=lambda row: key(runs, row[0], row[1])):
        if len(top) != 1 or not c:
            continue
        g, d = top[0], c[0]
        pins = {runs[j][0] for j in (h, g, d)}
        if len(pins) != 3 or pins & used:
            continue
        used.update(pins)
        pick.append([h, a, g, d])
        if len(pick) == 24:
            break
    return pick


def address(runs, indices):
    return [[runs[h][0], runs[h][2] + offset] for h, offset in indices]


def locs(runs, pick):
    h, a, g, d = pick

    def alt(t):
        return [(t if j % 2 else h, j) for j in range(1, 17)]

    true = alt(g)
    return [
        address(runs, indices)
        for indices in [
            true,
            [true[q - 1] for q in [3, 1, 4, 2, 7, 5, 8, 6]],
            alt(d),
            [(g, j) for j in range(1, 17)],
        ]
    ]


def packets(text, runs, chosen, out, raw):
    raw.mkdir(exist_ok=True)
    labels = {}
    sheets = defaultdict(list)
    hashes = []
    for nr, pick in enumerate(chosen):
        for r, coords in enumerate(locs(runs, pick)):
            t = " ".join(text[k][i - 1] for k, i in coords[:8])
            uid = digest(f"bridge-read1/{nr}/{r}")[:10]
            assert uid not in labels
            sheet = (nr + r) % 4
            labels[uid] = dict(
                number=nr + 1,
                role=ROLES[r],
                sheet=sheet,
                words=coords[:8],
                digest=digest(t),
            )
            sheets[sheet].append(uid + "\t" + t)
    for j in range(4):
        doc = (
            "\n".join(sorted(sheets[j], key=lambda s: digest("sort-1/" + s[:10])))
            + "\n"
        )
        hashes.append(digest(doc))
        (raw / f"blind{j}.tsv").write_text(doc, encoding="utf8")
    write(dict(labels=labels, hashes=hashes), out / "bridge-packets.json")


def main(path, out, raw):
    text = records(path)
    runs, excluded = catalogue(text)
    frames = frame_index(text, runs)
    logs = routes(text, runs, frames)
    paths = walk(runs, logs[1])
    chosen = sample(runs, logs[16])
    count = {}
    for n, ledger in logs.items():
        count[n] = dict(
            slots=len(ledger),
            unique=sum(len(t) == 1 for h, a, b, s, t, c in ledger),
            one_with_control=sum(bool(c) for h, a, b, s, t, c in ledger),
            initially_unique=sum(b == 1 for h, a, b, s, t, c in ledger),
            ties=Counter(len(t) for h, a, b, s, t, c in ledger),
        )
    walks = {
        m: dict(lengths=Counter(len(e) for e, r in p), stops=Counter(r for e, r in p))
        for m, p in paths.items()
    }
    summary = dict(
        BH=len(text),
        runs=len(runs),
        works=len({k for k, i, j in runs}),
        slots=sum(j - i - 1 for k, i, j in runs),
        frames=len(frames),
        coverage=count,
        walks=walks,
        sample=chosen,
        excluded=excluded,
    )
    assert [count[i]["unique"] for i in (0, 1, 16)] == [250, 225, 211]
    print("Slots", summary["slots"], "sample", len(chosen), "walks", walks)
    out.mkdir(exist_ok=True)
    save(
        dict(runs=[[k, i + 1, j] for k, i, j in runs], links=logs, walks=paths),
        out / "bridge-ledger.json.gz",
    )
    write(summary, out / "bridge-selection.json")
    packets(text, runs, chosen, out, raw)


if __name__ == "__main__":
    main(sys.argv[1], Path(sys.argv[2]), Path(sys.argv[3]))
