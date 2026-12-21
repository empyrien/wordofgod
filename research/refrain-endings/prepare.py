"""Build the blind input files and seal the continuations. Save only short derived samples in the public record."""

from collections import defaultdict, Counter
from pathlib import Path
import random
import re
import sys
from choose import c, LANGUAGES, SPLITS, manifest, select, digest

ARMS = ("end", "near", "mixed")


def tokens(raw):
    # Mapped positions refer to the earlier normalized tokens, before joining a standalone waw.
    paragraphs = [c.inv.normalize(p).split() for p in c.inv.paragraphs(raw)]
    full = []
    location = []
    para = defaultdict(list)
    i = 0
    unjoined = [
        (t, n, j) for n, w in enumerate(paragraphs, 1) for j, t in enumerate(w, 1)
    ]
    while i < len(unjoined):
        term, n, j = unjoined[i]
        start = n, j
        while term == "و" and i < len(unjoined) - 1:
            i += 1
            more, n, j = unjoined[i]
            term += more
            if more != "و":
                break
            # Handle arbitrarily many sequential waw tokens.
            while i < len(unjoined) - 1 and unjoined[i][0] == "و":
                i += 1
                more, n, j = unjoined[i]
                term += more
                if more != "و":
                    break
        i += 1
        full.append(term)
        location.append(
            "%d.%d" % start + (("-%d.%d" % (n, j)) if (n, j) != start else "")
        )
        if n == start[0]:
            para[n].append(len(full))
    original = " ".join(t for t, n, j in unjoined)
    assert " ".join(full) == re.sub(r"(?<!\S)و ", "و", original)
    return full, location, para


def intervals(seq):
    hits = defaultdict(list)
    for i, k in enumerate(zip(seq, seq[1:])):
        hits[k].append(i)
    best = []
    for places in hits.values():
        if len(places) < 5:
            continue
        spans = [[i + 3, j] for i, j in zip(places, places[1:]) if j - i >= 5]
        if len(spans) > len(best):
            best = spans
    return best if len(best) >= 4 else []


def source(folder, selected):
    lang, fam, ledger, exclude = manifest()
    pool = {
        t: sorted(
            [
                k
                for k in lang
                if k.startswith("BH")
                and k == fam[k]
                and k not in exclude
                and k not in selected
                and lang[k] == t
            ],
            key=lambda k: digest("plain21/" + k),
        )
        for t in LANGUAGES
    }
    # Keep at most the eight current best-ranked genuine fragments in each language.
    real = {t: [] for t in LANGUAGES}
    found = {}
    for k, info, raw in c.inv.records(folder, "BH"):
        if k in selected:
            seq, refs, ps = tokens(raw)
            assert len(seq) == ledger[k]["length"]
            assert intervals(seq) == ledger[k]["spans"]
            found[k] = (seq, refs)
        elif lang[k] in LANGUAGES and k not in exclude and fam[k] == k:
            t = lang[k]
            rank = digest("plain21/" + k)
            if len(real[t]) == 8 and rank > real[t][-1][0]:
                continue
            seq, refs, ps = tokens(raw)
            if not ps:
                continue
            indices = max(ps.values(), key=len)
            if len(indices) < 40:
                continue
            p = (len(indices) - 8) // 2
            loc = indices[p : p + 16]
            assert len(loc) == 16 and loc[-1] == loc[0] + 15
            real[t].append((rank, k, seq, refs, loc))
            real[t] = sorted(real[t])[:8]
    assert set(found) == set(selected)
    return found, real, ledger


def details(k, seq, refs, positions):
    assert len(positions) == 16
    return [
        dict(id=k, position=i, source=refs[i - 1], token=seq[i - 1]) for i in positions
    ]


def render(items):
    return " · ".join(
        " ".join(w["token"] for w in items[i : i + 2]) for i in range(0, len(items), 2)
    )


def choose_positions(spans, arm):
    p = []
    for start in [0, 4]:
        for x in [2, 0, 3, 1] if arm == "mixed" else [0, 1, 2, 3]:
            end = spans[start + x][1] - int(arm == "near")
            assert end - 1 >= spans[start + x][0]
            p.extend([end - 1, end])
    return p


def generate(folder, output):
    output.mkdir(exist_ok=True, parents=True)
    chosen = {row["pin"]: row for row in select() if row["selected"]}
    found, real, ledger = source(folder, chosen)
    streams = {}
    for k, row in chosen.items():
        w, loc = found[k]
        spans = ledger[k]["spans"]
        streams[k] = {a: details(k, w, loc, choose_positions(spans, a)) for a in ARMS}
    positives = {}
    for t in LANGUAGES:
        assert len(real[t]) == 8
        for rank, k, w, loc, indices in real[t]:
            streams[k] = {"plain": details(k, w, loc, indices)}
            positives[k] = t
    keys = []
    for panel, seed in enumerate([210051, 210052], 1):
        packets = [[], [], []]
        rng = random.Random(seed)
        for half in SPLITS:
            for t in LANGUAGES:
                kset = [
                    k
                    for k in chosen
                    if chosen[k]["language"] == t and chosen[k]["split"] == half
                ]
                rng.shuffle(kset)
                order = list(ARMS)
                rng.shuffle(order)
                for i, k in enumerate(kset):
                    for j, p in enumerate(packets):
                        p.append((k, order[(i + j) % 3]))
        for ix, t in enumerate(LANGUAGES):
            kset = [k for k in positives if positives[k] == t]
            rng.shuffle(kset)
            for i, k in enumerate(kset):
                packets[(i + ix) % 3].append((k, "plain"))
        for j, p in enumerate(packets):
            label = f"L{3 * (panel - 1) + j + 1}"
            rng.shuffle(p)
            rows = []
            assert len(p) == len({k for k, arm in p})
            for i, (k, arm) in enumerate(p):
                z = streams[k][arm]
                code = digest(f"position-21/{label}/{i}")[:9]
                phrase = render(z[:8])
                rows.append(dict(code=code, text=phrase))
                keys.append(
                    dict(
                        code=code,
                        reader=label,
                        panel=panel,
                        id=k,
                        language=positives[k]
                        if k in positives
                        else chosen[k]["language"],
                        half="plain" if k in positives else chosen[k]["split"],
                        version=arm,
                        digest=digest(phrase),
                        tail_digest=digest(render(z[8:])),
                    )
                )
            c.write(output / (label + ".csv"), rows)
    assert (
        len(keys)
        == len({x["code"] for x in keys})
        == 2 * (len(chosen) * 3 + len(positives))
    )
    c.write(output / "key.csv", keys)
    c.save(output / "full.json", streams)
    feasible = Counter()
    for k, row in chosen.items():
        unique = len({render(z[:8]) for z in streams[k].values()})
        feasible[row["split"], unique] += 1
    print("distinct", feasible, "items", Counter(x["reader"] for x in keys))


if __name__ == "__main__":
    generate(Path(sys.argv[1]), Path(sys.argv[2]))
