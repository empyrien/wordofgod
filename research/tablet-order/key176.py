"""Use the twenty fixed epistle invocations for an out-of-series ordering check."""

from materials import ROOT, load, save, val, documents, family, cache
from volumes import official
from archive import pages
from mirrors import SKIP
from collections import defaultdict, Counter
from itertools import combinations
from language import packet, nearby
from interior import scramble
import sys

AA, MM = "الاقدم", "المهيمن"
SEAL = "العزيز"


def both_spellings(D):
    frames = defaultdict(lambda: defaultdict(list))
    counts = defaultdict(lambda: defaultdict(list))
    for k, d in D.items():
        for p, row in d.paragraphs.items():
            w = tuple(x[0] for x in row)
            for i, a in enumerate(w):
                if a not in {AA, MM, "و" + AA, "و" + MM}:
                    continue
                start = a.removeprefix("و")
                loc = [k, p, i + 1]
                if i + 1 < len(w) and w[i + 1] == SEAL:
                    counts["two_joined"][start].append(loc)
                    if a == start:
                        counts["two"][start].append(loc)
                        if (
                            i >= 2
                            and w[i - 1] == "الله"
                            and w[i - 2] in ("بسم", "وبسم")
                        ):
                            counts["four_joined"][start].append(loc)
                            if w[i - 2] == "بسم":
                                counts["four"][start].append(loc)
                if a != start:
                    continue
                for j in range(1, 7):
                    if i >= j and len(w) > i + j:
                        tag = " ".join(w[i - j : i] + ("…",) + w[i + 1 : i + j + 1])
                        frames[tag][a].append(loc)
    matches = {}
    summary = {}
    for n in range(1, 7):
        covered = Counter()
        for g, r in frames.items():
            if len(g.split()) != 2 * n + 1:
                continue
            x = {k for k, p, i in r.get(AA, [])}
            y = {k for k, p, i in r.get(MM, [])}
            if not x or not y:
                continue
            nwork = len(x) * len(y) - len(x & y)
            if nwork > 0:
                matches[g] = r
                covered["frames"] += 1
                covered["comparisons"] += nwork
        summary[n] = dict(covered)
    return dict(
        counts={
            label: {u: len(counts[label][u]) for u in [AA, MM]}
            for label in ("four", "four_joined", "two", "two_joined")
        },
        width=summary,
    ), dict(positions=counts, matching=matches)


def source(src):
    data = load(ROOT / "order-clues/epistle-openings.json")["openings"]
    originals = {(k, p): s.split() for k, p, s in cache(src) if k.startswith("BB")}
    terms = {}
    for n, row in data.items():
        p, j = row["at"]
        sequence = originals[row["id"], p][j - 1 :]
        assert sequence == row["words"], (n, sequence, row)
        terms[int(n)] = tuple(sequence)
    assert (
        len(terms) == 20
        and terms[5] == ("بسم", "الله", AA, SEAL)
        and terms[16] == ("بسم", "الله", MM, SEAL)
    )
    out = {}
    for mode in ("complete", "four"):
        h = terms if mode == "complete" else {n: v[:4] for n, v in terms.items()}
        g = {}
        for i, j in combinations(h, 2):
            a, b = h[i], h[j]
            same = sum(map(val, a)) == sum(map(val, b))
            delta = sum(x != y for x, y in zip(a, b)) if len(a) == len(b) else None
            if delta in (0, 1) or same:
                g[f"{i}-{j}"] = dict(distance=j - i, same=same, changes=delta)
        out[mode] = dict(
            entries={i: [sum(map(len, t)), sum(map(val, t))] for i, t in h.items()},
            related=g,
            sections={
                n: [
                    code
                    for code, q in g.items()
                    if q["same"] and int(code.split("-")[1]) <= n
                ]
                for n in [18, 19, 20]
            },
        )
    return terms, out


def numeric(w, by_value):
    return tuple(map(val, w)) if by_value else tuple(w)


def masks(terms):
    index = defaultdict(lambda: defaultdict(list))
    for lab, offset, num in [
        ("full", 0, False),
        ("literal", 2, False),
        ("number", 2, True),
    ]:
        for j, w in terms.items():
            key = numeric(w[offset:], num)
            index[lab, len(key)][key].append(j)
    return index


def locate(D, terms):
    index = masks(terms)
    found = defaultdict(lambda: defaultdict(list))
    opening = defaultdict(list)
    for k, d in D.items():
        start = 0
        for p, row in d.paragraphs.items():
            w = tuple(x[0] for x in row)
            numeric_w = numeric(w, True)
            for lab, n in index:
                are = index[lab, n]
                v = numeric_w if lab == "number" else w
                for a in range(len(w) - n + 1):
                    g = v[a : a + n]
                    if g not in are:
                        continue
                    for j in are[g]:
                        for kind in (
                            ["all"]
                            + (["starts"] if a == 0 else [])
                            + (["head"] if start + a + n <= 12 else [])
                            + (["tail"] if start + a >= d.length - 12 else [])
                        ):
                            found[lab + "/" + kind][j].append([k, p, a + 1, n])
            for i, t in enumerate(w):
                if start + i < 12:
                    opening[k].append(t)
            start += len(w)
    return found, opening


def collect(h, D, lab):
    ways = {}
    previous = {}
    nexts = {}
    summary = {}
    for i in range(1, 21):
        refs = h.get(i, [])
        families = {q[0] for q in refs}
        summary[i] = [len(refs), len(families)]
        if len(refs) != 1:
            continue
        k, p, j, n = refs[0]
        ways[i] = k
        d = D[k]
        par = list(d.paragraphs)
        u = par.index(p)
        previous[i] = (
            d.word(p, j - 2)
            if j > 1
            else d.word(par[u - 1], len(d.paragraphs[par[u - 1]]) - 1)
            if u
            else None
        )
        nexts[i] = d.word(p, j + n - 1) or (
            d.word(par[u + 1], 0) if u + 1 < len(par) else None
        )
    longest = []
    starts = []
    for i in ways:
        slots = []
        j = i
        while j in ways and ways[j] not in {ways[x] for x in slots}:
            slots.append(j)
            j += 1
        if len(slots) > len(longest):
            longest = slots
        if len(slots) >= 6:
            starts.append(slots)
    return dict(counts=summary, unique=ways, longest=longest, six=starts), [
        (lab, side, [store[i] for i in steps])
        for steps in starts
        for side, store in (
            [("after", nexts)]
            if lab.startswith("full")
            else [("before", previous), ("after", nexts)]
        )
    ]


def transition(found, opening, terms):
    p = load("volumes-records.json.gz")
    p["archive"] = pages(load("archive-records.json.gz"), 4)
    p["supplement"] = pages(load("lhkm-records.json.gz"), 4)
    for key, bs in p.items():
        for b, trace in bs.items():
            assert all(r["pin"] in opening for _, r in trace if r)
    inv = {}
    for t, by_title in found.items():
        inv[t] = defaultdict(set)
        for j, loc in by_title.items():
            for k, *_ in loc:
                inv[t][k].add(j)
    visits = Counter()
    allhits = defaultdict(list)
    for panel, books in p.items():
        for b, trace in books.items():
            for (_, x), (_, y) in zip(trace, trace[1:]):
                if not x or not y:
                    continue
                visits[panel] += 1
                for first, second in [(x, y), (y, x)]:
                    k, q = first["pin"], second["pin"]
                    for lab in ("literal", "number"):
                        slots = [
                            j
                            for j, w in terms.items()
                            if any(
                                numeric([z], lab == "number")
                                == numeric(w[2:3], lab == "number")
                                for z in opening[k]
                            )
                        ]
                        for channel, a, c in [
                            ("all", "all", "all"),
                            ("head", "head", "head"),
                            ("tail", "tail", "tail"),
                            ("head_tail", "head", "tail"),
                            ("tail_head", "tail", "head"),
                            ("partial", None, "tail"),
                        ]:
                            left = inv[lab + "/" + a].get(k, set()) if a else slots
                            right = inv[lab + "/" + c].get(q, set())
                            for step in sorted(set(left) & {v - 1 for v in right}):
                                allhits[lab + "/" + channel].append(
                                    [panel, b, k, q, step, 1 if first == x else -1]
                                )
    return dict(
        pairs=visits, summary={k: Counter(x[4] for x in z) for k, z in allhits.items()}
    ), allhits


def main(src, folder, brl, work):
    all_docs = documents(src, folder)
    D = {k: d for k, d in all_docs.items() if k == family(k) and not d.marked}
    published = official(brl)
    terms, details = source(src)
    res = dict(epistles=details, terms=terms)
    data = {}
    for code, group in [
        ("BH", D),
        ("official", published),
        ("including_extracts", all_docs),
    ]:
        info, entries = both_spellings(group)
        res[code] = info
        data[code] = entries
        print(code, info, flush=True)
    needed = set(
        r["pin"]
        for panel in [
            *load("volumes-records.json.gz").values(),
            load("archive-records.json.gz"),
            load("lhkm-records.json.gz"),
        ]
        for trace in panel.values()
        for _, r in trace
        if r
    )
    extra = {
        k: v for k, v in (all_docs | published).items() if k in needed and k not in D
    }
    found, start = locate(D | extra, terms)
    res["graph"], data["graph"] = transition(found, start, terms)
    print(res["graph"], flush=True)
    results = {}
    reading = []
    for tag in (
        "full/all",
        "full/starts",
        "literal/all",
        "literal/head",
        "literal/tail",
        "number/all",
        "number/head",
        "number/tail",
    ):
        for subset, ban in [("base", set()), ("skip", SKIP)]:
            label = tag + "/" + subset
            positions = {
                i: [q for q in v if q[0] in D and family(q[0]) not in ban]
                for i, v in found[tag].items()
            }
            output, selected = collect(positions, D, label)
            results[label] = output
            reading.extend(selected)
            if subset == "base":
                print(
                    label,
                    output["longest"],
                    output["counts"][5],
                    output["counts"][6],
                    output["counts"][16],
                    flush=True,
                )
    data["all"] = found
    res["positions"] = results
    samples = []
    for lab, side, items in reading:
        if not all(items):
            continue
        z = items[:12]
        for role, seq in [
            ("ordered", z),
            ("shuffled", scramble(z)),
            ("reversed", z[::-1]),
            ("prose", nearby(D, z, len(z))),
        ]:
            samples.append((lab + "/" + side, role, seq))
    res["blind"] = packet(work, "paired", samples, 176471)
    print("readings", len(samples))
    save("epistles.json", res)
    save("epistles-records.json.gz", data)


if __name__ == "__main__":
    main(*sys.argv[1:])
