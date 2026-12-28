"""Extract the first five words of nineteen and prepare anonymized reading packets.
Run: python3 -B strips.py RAW OUT PRIVATE. Never add PRIVATE or RAW to the repository.
"""

import sys
from bisect import bisect_left
from collections import Counter, defaultdict
from csv import writer
from hashlib import sha256
from pathlib import Path

WIDTH = 19
KEEP = 5
N = 8 * WIDTH
PIN = {
    "records.tsv": "e1141bb374f0a9eb302bfa351c832d3c75b15e62f1cddd8c172ecc3289d5ffc0",
    "forms.tsv": "b6629eee412452b48af66984b2614ed89eeb96bb9cf98182b3f5d6499ba1e4d0",
}


def tag(t):
    return sha256(t.encode()).hexdigest()


def write(d, name, fields, rows):
    with (d / (name + ".csv")).open("w", encoding="utf-8", newline="") as f:
        w = writer(f, lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(rows)


def records(raw, panels=("BB", "BH", "AB")):
    with (raw / "records.tsv").open() as fp:
        for line in fp:
            if line[:2] not in panels:
                continue
            p, f, lang, spl, paragraphs, *data = line.split()
            k = int(paragraphs)
            stops = list(map(int, data[:k]))
            words = tuple(map(int, data[k + 1 :]))
            assert len(words) == int(data[k])
            assert not words or len(words) == stops[-1]
            yield p, f, lang, stops, words


def reference(raw):
    pairs = set()
    triples = set()
    for _, _, _, stops, w in records(raw, ("AB",)):
        a = 0
        for b in stops:
            v = w[a:b]
            pairs.update(zip(v, v[1:]))
            triples.update(zip(v, v[1:], v[2:]))
            a = b
    return pairs, triples


def strength(w, pairs, triples):
    return tuple(
        int(w[i - 1 : i + 1] in pairs)
        + int(w[i - 2 : i + 1] in triples)
        + int(w[i - 1 : i + 2] in triples)
        for i in (5, 10, 15)
    )


def places(a, phase):
    return [a + phase + i * WIDTH + j for i in range(8) for j in range(KEEP)]


def screen(raw):
    pairs, triples = reference(raw)
    counts = Counter()
    summary = defaultdict(Counter)
    best = {}
    matched = defaultdict(Counter)
    for p, f, lang, stops, w in records(raw, ("BB", "BH")):
        g = (p[:2], lang)
        counts[g, "sources"] += 1
        if len(w) < N:
            continue
        counts[g, "eligible"] += 1
        for a in range(0, len(w) - N + 1, N):
            row = {}
            for phase in range(WIDTH - KEEP + 1):
                key = (g, phase)
                s = summary[key]
                s["tried"] += 1
                v = tuple(w[i] for i in places(a, phase)[:20])
                if len(set(v)) < 14:
                    continue
                q = strength(v, pairs, triples)
                rank = (min(q), sum(q))
                row[phase] = rank
                s["kept"] += 1
                s["total"] += rank[1]
                s["supported"] += int(rank[0] > 0)
                if phase not in (0, 7):
                    continue
                tie = tag(f"stanza1/{p}/{a + 1}/{phase}")
                item = (-rank[0], -rank[1], tie, p, f, a, phase, q)
                z = (g, phase, f)
                if z not in best or best[z] > item:
                    best[z] = item
            if 0 in row:
                for phase, r in row.items():
                    if phase:
                        matched[g, phase]["trials"] += 1
                        matched[g, phase]["higher"] += row[0] > r
                        matched[g, phase]["same"] += row[0] == r
                        matched[g, phase]["lower"] += row[0] < r
    table = []
    for (g, phase), s in sorted(summary.items()):
        r = matched[g, phase]
        table.append(
            [
                *g,
                phase,
                counts[g, "sources"],
                counts[g, "eligible"],
                *[s[k] for k in ("tried", "kept", "total", "supported")],
                *[r[k] for k in ("trials", "higher", "same", "lower")],
            ]
        )
    winners = {}
    for author in ("BB", "BH"):
        for l in ("ar", "fa"):
            for phase in (0, 7):
                panel = sorted(
                    v for (g, t, f), v in best.items() if g == (author, l) and t == phase
                )
                for i, v in enumerate(panel[:2], 1):
                    winners[(author, l, i, phase)] = v
    return table, winners


def displays(raw, ids):
    alltexts = {}
    with (raw / "forms.tsv").open() as fp:
        for line in fp:
            if line[:7] not in ids:
                continue
            p, k, *vs = line.rstrip("\n").split("\t")
            alltexts.setdefault(p, []).extend(vs)
    return alltexts


def source_map(raw, ids):
    data = displays(raw, ids)
    contents = {}
    for p, f, l, c, w in records(raw):
        if p in data:
            assert len(data[p]) == len(w)
            contents[p] = (c, w, data[p])
    assert set(contents) == ids
    return contents


def panels(cards, stage, count, private, out, rotate=False):
    # Separate any variants of the same opening so a reader cannot solve the puzzle by sorting them.
    public = []
    answers = []
    parts = [[] for _ in range(count)]
    grouped = defaultdict(list)
    for q in cards:
        grouped[q[0]].append(q)
    for serial, (batch, qs) in enumerate(sorted(grouped.items())):
        for deck, q in enumerate(sorted(qs, key=lambda s: tag(stage + batch + s[1]))):
            assert deck < count
            if rotate:
                deck = (deck + serial) % count
            _, condition, p, positions, v = q
            code = tag(f"packet/{stage}/{batch}/{condition}")[:8]
            text = " ".join(v)
            public.append(
                [
                    code,
                    deck + 1,
                    batch,
                    condition,
                    p,
                    " ".join(str(k + 1) for k in positions),
                    tag(text),
                ]
            )
            parts[deck].append((code, text))
            answers.append([code, text])
    for i, group in enumerate(parts, 1):
        for r in (1, 2):
            rank = lambda k: tag(f"order/{stage}/{i}/{r}/{k[0]}")
            (private / f"{stage}-{i}-{r}.txt").write_text(
                "".join(f"{k} {v}\n" for k, v in sorted(group, key=rank))
            )
    write(out, stage + "-key", "id packet group kind work positions sha256", sorted(public))
    write(private, stage + "-all", "id text", sorted(answers))


def main(raw, out, private):
    out.mkdir(exist_ok=True, parents=True)
    private.mkdir(exist_ok=True, parents=True)
    for name, digest in PIN.items():
        assert sha256((raw / name).read_bytes()).hexdigest() == digest
    table, winners = screen(raw)
    write(
        out,
        "phases",
        "author language offset works long_enough attempts eligible support_sum all_supported paired primary_higher tied primary_lower",
        table,
    )
    sources = source_map(raw, {x[3] for x in winners.values()})
    opening = []
    continuation = []
    location = []
    for (author, l, i, t), (_, _, tie, p, f, a, phase, q) in sorted(winners.items()):
        batch = f"{author}-{l}-{i}"
        stops, w, forms = sources[p]
        idx = places(a, phase)
        ix = idx[:20]
        assert len(idx) == 40 and len({w[i] for i in ix}) >= 14
        kind = "rival" if phase else "first"
        coords = " ".join(str(bisect_left(stops, j + 1) + 1) for j in idx)
        location.append([batch, kind, p, f, a + 1, phase, *q, coords, tie])

        def add(cards, what, ps):
            cards.append((batch, what, p, ps, [forms[k] for k in ps]))

        add(opening, kind, ix)
        add(continuation, kind, idx)
        if not phase:
            add(opening, "words", sorted(ix, key=lambda j: tag(f"scramble/{batch}/{j}")))
            add(opening, "pieces", ix[10:15] + ix[:5] + ix[15:] + ix[5:10])
            add(opening, "prose", list(range(a, a + 20)))
            add(continuation, "prose", list(range(a, a + 40)))
    write(
        out,
        "selected",
        "group kind work family start offset join1 join2 join3 paragraphs tiebreak",
        location,
    )
    panels(opening, "open", 5, private, out)
    panels(continuation, "next", 3, private, out)
    print(
        f"{len(winners)} choices / {len(opening)} masked starts / {len(continuation)} masked continuations"
    )


if __name__ == "__main__":
    main(*map(Path, sys.argv[1:]))
