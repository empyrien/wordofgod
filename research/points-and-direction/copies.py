"""Check typed copies. A matched part of a shared prayer doesn't date a text."""

from collections import Counter, defaultdict
import json
from pathlib import Path
from hashlib import sha256
import sys
from complete import start_words, next_run, closing
from crossed import doubles
from echo import titles
from sources import HERE, inv, pack, save, table, works
from voice import head, follow, utterances


def reference(folder):
    for n, meta in json.loads((HERE.parent / "calendar-turn/sources.json").read_bytes()).items():
        f = Path(folder) / meta["url"].rsplit("/", 1)[1]
        assert sha256(f.read_bytes()).hexdigest() == meta["sha256"]
        raw = f.with_name(f.name + ".txt").read_bytes()
        assert sha256(raw).hexdigest() == meta["utf8"]
        lines = raw.decode("utf-8-sig").split("\n")
        yield pack("V" + n.zfill(3), ((i, inv.normalize(t)) for i, t in enumerate(lines, 1)))


def candidates(x):
    w = x.w
    for ps, s, j, p, h in utterances(w):
        if p == "name" or j[0] != "و" or w[ps[1] + 1 : ps[1] + 2] != ["ثم"]:
            continue
        a, b = ps[:2]
        u = b + 2
        f = follow(w, u, False) if u < len(w) else None
        success = f and w[u] == follow(w, a)[2] and f[2] == head(w[a])
        last = f[0] if f else min(u + 1, len(w) - 1)
        yield p + "_" + s[:2], a, last, int(bool(success)), " ".join(w[u : last + 1])
    q = list(titles(w))
    for i, j, rule in start_words(w):
        if w[j] != "القول" or w[i] not in ("ليكمل", "ليتم", "ويتم", "وليتم", "وليكمل"):
            continue
        n, ps = next_run(q, j, 15)
        e = ps[-1] if ps else j
        yield "cue", i, e, int(n == "1234"), w[i] + " " + closing(w, e)
    # Match positions numerically once, also across text lines.
    pairs = [r for r in doubles(x) if r[1] in ("12", "34") and r[4] == "cross"]
    if not pairs:
        return
    target = {q for r in pairs for q in r[2].split()}
    ids = {x.loc(i): i for i in range(len(w)) if x.loc(i) in target}
    for r in pairs:
        a, _, _, b = [ids[t] for t in r[2].split()]
        if r[6]:
            yield "tight" + r[1], a, b, 1, r[7]
        for u in pairs:
            if r[1] == u[1]:
                continue
            e, *_, f = [ids[t] for t in u[2].split()]
            if 0 < e - b <= 21 and f - a < 100:
                yield "twice", a, f, 1, r[3] + " " + u[3]


def events(x):
    w = x.w
    for tag, a, b, hit, words in candidates(x):
        left = tuple(head(t) for t in w[max(0, a - 44) : a] if t != "و")[-24:]
        right = tuple(head(t) for t in w[b + 1 : b + 45] if t != "و")[:24]
        yield tag, x.key, x.loc(a), x.loc(b), hit, words, left[::-1], right


def common(a, b):
    for n, (s, t) in enumerate(zip(a, b)):
        if s != t:
            return n
    return min(len(a), len(b))


def main(path, folder):
    known = defaultdict(list)
    rows = []
    sizes = {}
    for x in works(path):
        for r in events(x):
            known[r[0]].append(r)
    for x in reference(folder):
        sizes[x.key] = len(x.w)
        for tag, k, a, b, hit, words, left, right in events(x):
            choices = []
            for _, u, loc, _, ok, _, other_left, r in known[tag]:
                f = common(left, other_left)
                g = common(right, r)
                choices.append((f + g, f, g, u, loc, ok))
            best = max(choices, default=(0, 0, 0, "-", "-", "-"))
            rows.append(
                [
                    k,
                    a,
                    b,
                    tag,
                    hit,
                    words,
                    *best,
                    sum(c[:3] == best[:3] for c in choices),
                    int(max(best[1:3]) >= 8),
                ]
            )
    table(
        "copies.csv",
        "volume start end tag hit outcome both left right other position other_hit ties anchor",
        rows,
    )
    save("copies.json", dict(words=sizes, source_sites={k: len(v) for k, v in known.items()}))
    print(len(rows), Counter(r[3] for r in rows))


if __name__ == "__main__":
    main(*sys.argv[1:])
