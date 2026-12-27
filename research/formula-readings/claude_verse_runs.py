from bisect import bisect_left
from collections import Counter, defaultdict
from itertools import chain, pairwise
from math import log2
from re import findall


def find_verse_runs(texts, quran, keep=0.4, verse_bits=8.0, run_bits=24.0, hinge_cost=4.0,
                    max_gap=40, max_verses=25, formula_verses=4, decoys=5):
    """Find 3+ consecutive verses rewritten, in order, inside longer texts ("hinge chains").

    A proposed complement to n-gram and embedding search (novelty not checked):
    1. Weigh words. Common words and stock phrases are dropped, so formulas count for nothing.
    2. Attest verses. Where a verse's other words cluster, score in bits how much better "rewritten,
       keeping about `keep` of its words" explains the cluster than chance does.
    3. Chain attested verses in order. One unattested verse between two attested ones is a "hinge":
       it costs bits and needs room in the text, because omitting a verse is not revising it.
    4. Chain again backwards, in steps of 1 to `decoys` verses. Shared themes alone should give such
       runs about as often as forward ones, so they yield `chance_runs`: how many runs this strong
       to expect by chance in the whole corpus.
    Cost follows words plus index hits (at most `max_verses` per word), never texts x verses.
    Verse keys: (sura, ayah), "sura:ayah" or a running number (which hides sura borders).
    Returns runs, strongest first; overlapping runs are rival sources. `parts` holds (verse, status,
    start, end, bits, [(text position, verse position, word), ...]), 0-based, end exclusive.
    Parts are literary evidence: shared wording in shared order. A hinge is conjecture. Nothing here
    shows direction of borrowing, a common source or intent. Defaults are untuned starting points.
    """
    label = {tuple(map(int, ["0", *findall(r"\d+", str(k))]))[-2:]: k for k in quran}
    verses = {v: quran[k] for v, k in label.items()}
    freq = Counter(chain.from_iterable((*texts.values(), *verses.values())))
    total = freq.total()
    spread = Counter(w for ws in verses.values() for w in set(ws))
    pairs = Counter(p for ws in verses.values() for p in set(pairwise(ws)))
    reuse = Counter(p for ws in texts.values() for p in pairwise(ws) if p in pairs)
    stock = {p for p, n in pairs.items() if n >= formula_verses or reuse[p] >= max(8, 2e-5 * total)}
    seeds, base, reach, index = {}, {}, {}, defaultdict(list)
    for v, ws in verses.items():
        seeds[v], base[v], reach[v] = {}, 0.0, 2 * len(ws) + 6
        frozen = {j for i, p in enumerate(pairwise(ws)) if p in stock for j in (i, i + 1)}
        for i, w in enumerate(ws):
            q = 1 - (1 - freq[w] / total) ** reach[v]  # chance of meeting w within reach
            if i not in frozen and w not in seeds[v] and spread[w] <= max_verses and q < 0.2:
                seeds[v][w] = (i, min(10.0, log2(keep * (1 - q) / ((1 - keep) * q))))
                base[v] += log2((1 - keep) / (1 - q))
                index[w].append(v)

    def sightings(ws):  # best separate windows per verse: (first, last, verse, bits, positions)
        hits, found = defaultdict(list), []
        for i, w in enumerate(ws):
            for v in index.get(w, ()):
                hits[v].append(i)
        for v, ps in hits.items():
            recent, spots = {}, []
            for p in ps:
                recent[ws[p]] = p
                recent = {w: x for w, x in recent.items() if p - x < reach[v]}
                bits, used = base[v] + sum(seeds[v][w][1] for w in recent), sorted(recent.values())
                if bits >= verse_bits and len(used) >= min(2, len(seeds[v])):
                    if not spots or spots[-1][1] < used[0]:
                        spots.append((used[0], p, v, bits, used))
                    elif bits > spots[-1][3] + 1e-6:
                        spots[-1] = (used[0], p, v, bits, used)
            found += spots
        return sorted(found)

    def chains(ws, found, d):  # d = 1 follows the verses; d < 0 is a backward control
        ends, link, runs, taken = defaultdict(list), [], [], set()
        for i, (first, last, (s, a), bits, used) in enumerate(found):
            best = (bits, -1)
            for step in (1, 2):  # step 2 crosses a hinge
                mid, u = (s, a - d), (s, a - d * step)
                room = len(verses.get(mid, ())) * (step - 1)
                for j in reversed(ends.get(u, ()) if mid in verses else ()):
                    gap = first - found[j][1] - 1
                    if first - found[j][0] > max_gap + room + reach[u]:
                        break
                    if (found[j][0] < first and found[j][1] < last and abs(gap - room) <= max_gap
                            and (step == 1 or gap >= max(1, room // 3))):
                        twice = sum(seeds[s, a][ws[p]][1] for p in set(used) & set(found[j][4]))
                        cost = log2(1 + abs(gap - room)) + hinge_cost * (step - 1) + twice
                        best = max(best, (link[j][0] + bits - cost, j))
            ends[s, a].append(i)
            link.append(best)
        for i in sorted((i for i, x in enumerate(link) if x[0] >= run_bits), key=lambda i: -link[i][0]):
            path = [i]
            while link[path[0]][1] >= 0:
                path.insert(0, link[path[0]][1])
            if abs(found[i][2][1] - found[path[0]][2][1]) >= 2 * abs(d) and taken.isdisjoint(path):
                taken.update(path)
                runs.append((link[i][0], path))
        return runs

    results, control = [], []
    for name, ws in texts.items():
        found = sightings(ws)
        control += [bits for d in range(1, decoys + 1) for bits, _ in chains(ws, found, -d)]
        for bits, path in chains(ws, found, 1):
            parts = []
            for first, last, v, b, used in (found[i] for i in path):
                mid = (v[0], v[1] - 1)
                if parts and parts[-1][0] != label[mid]:
                    slot = range(parts[-1][3], first)
                    traces = [(p, seeds[mid][ws[p]][0], ws[p]) for p in slot if ws[p] in seeds[mid]]
                    parts.append((label[mid], "hinge", slot.start, first, -hinge_cost, traces))
                words = [(p, seeds[v][ws[p]][0], ws[p]) for p in used]
                parts.append((label[v], "attested", first, last + 1, round(b, 1), words))
            results.append({"text": name, "start": parts[0][2], "end": parts[-1][3], "bits": bits,
                            "parts": parts, "intent": "not assessed: wording cannot show it"})
    control.sort()
    for r in results:
        r["chance_runs"] = (1 + len(control) - bisect_left(control, r["bits"])) / decoys
    return sorted(results, key=lambda r: -r["bits"])


if __name__ == "__main__":
    # Synthetic tokens, not scripture. Not executed before delivery: expected values are hand-derived.
    FORMULA = ["glory", "lord", "mercy", "worlds", "ever"]
    Q = {(s, a): [f"s{s}a{a}w{i}" for i in range(6)] + FORMULA for s in (1, 2) for a in range(1, 9)}
    def pad(n): return [f"n{i * 7919 % 1009}" for i in range(n)]
    def redo(s, a, order=range(4)): return [w for i in order for w in (Q[s, a][i], f"new{i}")]
    T = {"background": pad(40_000),
         "full": pad(20) + redo(2, 4, (1, 0, 2)) + redo(2, 5, (5, 3, 2, 0)) + redo(2, 6) + FORMULA,
         "hinge": pad(50) + redo(1, 1, (2, 0, 3, 5)) + pad(9) + redo(1, 3, (0, 1, 4, 3)),
         # Negatives, each failing for one reason:
         "formula": (FORMULA + pad(4)) * 5,
         "reversed": redo(1, 3) + redo(1, 2) + redo(1, 1),
         "omitted": redo(1, 1) + redo(1, 3),
         "two_only": redo(1, 1) + redo(1, 2) + pad(30),
         "sura_border": redo(1, 7) + redo(1, 8) + redo(2, 1),
         "scattered": [w for a in (1, 2, 3) for kept in Q[1, a][:4] for w in (kept, *pad(35))]}
    runs = find_verse_runs(T, Q)
    assert {r["text"]: [p[:4] for p in r["parts"]] for r in runs} == {
        "full": [((2, 4), "attested", 20, 25), ((2, 5), "attested", 26, 33), ((2, 6), "attested", 34, 41)],
        "hinge": [((1, 1), "attested", 50, 57), ((1, 2), "hinge", 57, 67), ((1, 3), "attested", 67, 74)]}
    assert runs[0]["parts"][0][5] == [(20, 1, "s2a4w1"), (22, 0, "s2a4w0"), (24, 2, "s2a4w2")]
    assert [r["chance_runs"] for r in runs] == [0.2, 0.4]  # "reversed" outscores only "hinge"
    assert "formula" in {r["text"] for r in find_verse_runs(T, Q, formula_verses=99)}  # filter needed
    print(*runs, "self-test passed", sep="\n")
