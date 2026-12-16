"""Dependence and lexical comparisons for clauses-check-plan."""

import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from itertools import permutations, product
from math import factorial, prod

import numpy as np

from circle_text import conjunctions
from four_clauses import B, T, report, tally
from kawthar import data, load
from number_lookup import write
from paired_halves import original
from positions import val
from partners import alpha, idx as letter_index

SKY = ("شموس", "اقمار", "نجوم")
SKY_SINGULAR = ("شمس", "قمر", "نجم")
VERBS = ("اظلم", "خسف", "سقط")
RANK = ("اسفلهم", "اسفلكم", "اعليهم", "اعليكم", "اعلاهم", "اعلاكم")
PRIOR = "ابدهويلمق"


def counts(text):
    return Counter(alpha[letter_index[c]] for c in text if c != " ")


def score(e):
    n = list(map(abs, e))
    m = max(n)
    exact = n.count(0)
    joint = exact >= 2 and sum(n) <= 11
    return (exact == 4, m <= 5, m <= 7, joint, joint and m <= 7, n[1:3] == [0, 0])


def signatures(rows, letters, projected):
    columns = [tuple(row[c] for row in rows) for c in letters]
    values = [val(c) for c in letters]
    if not values:
        return {(0,) * projected: Counter({(0, 0, 0, 0): 1})}
    matrix = np.asarray(columns, dtype=np.int32).T
    seen = defaultdict(Counter)
    ps = np.asarray(list(permutations(values)), dtype=np.int32)
    for row, mult in zip(*np.unique(ps @ matrix.T, return_counts=True, axis=0)):
        seen[tuple(row[:projected])][tuple(row[projected:])] += int(mult)
    return seen


def key_model(differences, constraints, fixed):
    ranks = [tuple(c for c in alpha[i:i + 9] if c not in fixed) for i in (0, 9)]
    moving = set().union(*map(set, ranks))
    rows = constraints + differences
    nc = len(constraints)
    left, right = (signatures(rows, group, nc) for group in ranks)
    expected = tuple(sum(row[c] * val(c) for c in moving) for row in constraints)
    others = tuple(sum(n * val(c) for c, n in row.items() if c not in moving)
                   for row in differences)
    total = 0
    scores = Counter()
    variations = Counter()
    for k, one in left.items():
        complement = tuple(a - b for a, b in zip(expected, k))
        if complement not in right:
            continue
        for (a, m), (b, n) in product(one.items(), right[complement].items()):
            difference = tuple(map(int, (x + y + z for x, y, z in zip(a, b, others))))
            variations[difference] += m * n
            total += m * n
    names = ("exact", "five", "seven", "two_L1_11", "two_L1_11_seven", "middle_pair")
    for d, n in variations.items():
        scores.update({k: n * passed for k, passed in zip(names, score(d))})
    return {
        "moving_ones_and_tens": ranks,
        "fixed_hundreds_and_thousands": True,
        "unconditioned_assignments": prod(factorial(len(r)) for r in ranks),
        "eligible_assignments": total,
        "scores": scores,
        "distinct_differences": len(variations),
        "canonical_difference_assignments": variations[tuple(a - b for a, b in zip(B, T))],
    }


def keys(bh, q):
    by_clause = [" ".join(bh[29][j:j + 3]) for j in range(13, 13 + 45 * 3, 3)]
    source = list(map(counts, by_clause[:4]))
    target = list(map(counts, q))
    assert tuple(map(val, (''.join(t.split()) for t in by_clause[:4]))) == B
    diff = []
    common = []
    for a, b in zip(source, target):
        common.append(dict(a & b))
        a.subtract(b)
        diff.append(Counter({c: n for c, n in a.items() if n}))
    earlier = ["وباقيا", "ببقائه"] + by_clause[30:34]
    assert all(w in bh[28] for w in earlier[:2])
    prior_rows = list(map(counts, earlier))
    all_rows = prior_rows + target
    held = set().union(*map(set, all_rows))
    return {
        "source_phrases": by_clause[:4],
        "target_verses": q,
        "common": common,
        "differences": diff,
        "shared_letters_by_count": [sum(x.values()) for x in common],
        "prior_values": [val(w.replace(" ", "")) for w in earlier],
        "prior_constraints_letters": ["".join(c for c in alpha if any(c in row for row in z))
                                     for z in (prior_rows, all_rows)],
        "fixed_120_letters": key_model(diff, [], set(PRIOR)),
        "fixed_letters_prior_and_q112": key_model(diff, [], held),
        "fixed_prior_values": key_model(diff, prior_rows, set()),
        "fixed_prior_and_q112_values": key_model(diff, all_rows, set()),
    }


def q_references(files):
    result = {}
    for spelling, source, pointed in (("simple", files[0], files[2]), ("uthmani", files[1], files[1])):
        words, raw = load(source, pointed, spelling)
        values = {k: sum(v) for k, v in data(words, raw, False, "written").items()}
        refs = []
        for key in words:
            chap, verse = map(int, key.split("."))
            seq = [f"{chap}.{v}" for v in range(verse, verse + 4)]
            if all(s in words for s in seq):
                refs.append((chap, verse, tuple(values[s] for s in seq), sum(len(words[s]) for s in seq)))
        result[spelling] = refs
        if spelling == "simple":
            q = [" ".join(words[f"112.{i}"]) for i in range(1, 5)]
            assert all(sum(val(c) for c in v if c != " ") == z for v, z in zip(q, T))
    return q, result


def windows(block):
    words = [s for _, _, _, w in block for s in w]
    lens = np.array([len(w) for _, _, _, w in block])
    ends = lens.cumsum()
    if len(words) < 12:
        return
    left = np.repeat(ends, lens) - np.arange(len(words))
    values = np.array([val(w) for w in words])
    bad = np.r_[0, (values < 0).cumsum()]
    cs = np.r_[0, values.cumsum()]
    j = np.flatnonzero((left[:-11] >= 12) & (bad[12:] == bad[:-12]))
    v = np.column_stack([cs[j + 3 * (i + 1)] - cs[j + 3 * i] for i in range(4)])
    lex = {}
    ids = np.asarray([lex.setdefault(s, len(lex)) for s in words])
    same = np.logical_and.reduce([ids[j + 1] == ids[j + k] for k in (4, 7, 10)])
    kull = same & (ids[j + 1] == lex.get("كل", -1))
    within = lens[np.searchsorted(ends, j, side="right")] - left[j]
    heading = same & ((within < 3) | (ids[j + 1] != ids[j - 2]))
    eligible = {
        "all": np.ones(len(j), dtype=bool), "repeated": same, "kull": kull,
        "head": heading, "head_kull": heading & kull,
    }

    def locate(i):
        p = bisect_right(ends, j[i])
        return [*block[p][:2], int(j[i] - (ends[p - 1] if p else 0) + 1)]

    yield v, eligible, locate


def prepare_queries(refs):
    base = np.asarray([r[2] for r in refs], dtype=np.int32)
    idxs = np.asarray([i for i, r in enumerate(refs) if 12 <= r[3] <= 18])
    assert all(i in idxs for i, r in enumerate(refs) if r[:2] in ((106, 1), (112, 1)))
    order = list(permutations(range(4)))
    pool = {}
    for group, ids in (
        ("all", np.arange(len(base))),
        ("short_12_to_18", idxs),
    ):
        matrix = base[ids]
        pool[group] = matrix, ids, matrix.sum(axis=1)
    return order, pool


def best_update(z, name, error, denom, ref, source, row, locate):
    loc = locate(row)
    hit = [int(error), int(denom), *ref[:2], loc, source[row].tolist(), list(ref[2])]
    old = z.get(name)
    if old is None or (error * old[1], hit) < (old[0] * denom, old):
        z[name] = hit


def comparison(block, refs, prepared, out):
    from scipy.spatial import cKDTree

    order, pool = prepared
    for source, masks, locate in windows(block):
        for name, mask in masks.items():
            ix = np.flatnonzero(mask)
            if not len(ix):
                continue
            v = source[ix]
            tree = cKDTree(v)
            z = out.setdefault(name, {})
            sv = np.sort(v.sum(axis=1))
            # All denominators count the full Cartesian grid even for very unequal scales.
            for group, (matrix, ids, qsum) in pool.items():
                stats = z.setdefault(group, {"counts": Counter(), "near": [], "permuted": {}})
                ct = stats["counts"]
                ct["target_windows"] = len(matrix)
                ct["source_windows"] += len(v)
                ct["comparison_grid"] += len(v) * len(matrix)
                for distance in (11, 50, 100):
                    ct[f"within_{distance}_by_total"] += int((
                        sv.searchsorted(qsum + distance, side="right")
                        - sv.searchsorted(qsum - distance, side="left")
                    ).sum())
                # Use all target lengths for identical order and for the permutation scan.
                # A qualifying comparison is at most 11 in L1, or 7 per coordinate.
                # The cube query covers both including cases in the L1 band outside the cube.
                named = {refs[i][0] for i in ids if refs[i][:2] in {(106, 1), (112, 1)}}
                for perm in order:
                    query = matrix[:, perm]
                    candidates = tree.query_ball_point(query, 11, p=np.inf)
                    perm_name = "".join(str(i + 1) for i in perm)

                    scores = stats["permuted"].setdefault(perm_name, Counter())
                    for chapter in sorted(named):
                        stats.setdefault("named_chapters", {}).setdefault(
                            str(chapter), {}
                        ).setdefault(perm_name, Counter())
                    for qid in np.flatnonzero(np.fromiter(map(bool, candidates), dtype=bool)):
                        matches = candidates[qid]
                        flags = tally(abs(v[matches] - query[qid]))
                        hits = report(flags)
                        # The standalone middle-pair screen is independent of other columns.
                        hits.pop("middle_pair")
                        scores.update(hits)
                        ref = refs[ids[qid]]
                        if ref[:2] in {(106, 1), (112, 1)}:
                            stats["named_chapters"][str(ref[0])][perm_name].update(hits)
                        if perm_name == "1234":
                            for m in np.flatnonzero(flags[2] | flags[3]):
                                row = int(ix[matches[m]])
                                stats["near"].append(
                                    [*refs[ids[qid]][:2], locate(row), source[row].tolist()]
                                )
                # Query the first two points, because the discovered pair is
                # excluded when asking for the closest other result.
                nearest, indices = tree.query(matrix, k=min(2, len(v)), p=1)
                nearest = nearest.reshape(len(matrix), -1)
                indices = indices.reshape(len(matrix), -1)
                for col in range(indices.shape[1]):
                    distances = nearest[:, col]
                    for qid in [int(distances.argmin()), int((distances / qsum).argmin())]:
                        r = refs[ids[qid]]
                        row = int(ix[indices[qid, col]])
                        discovery = r[:2] == (112, 1) and locate(row) == ["BH00155", 29, 14]
                        if discovery:
                            # Exclude the discovery and re-rank the other query targets.
                            d = distances.copy()
                            d[qid] = np.inf
                            ids_to_check = [int(d.argmin()), int((d / qsum).argmin())]
                        else:
                            ids_to_check = [qid]
                        for idx in ids_to_check:
                            new_row = int(ix[indices[idx, col]])
                            e = distances[idx]
                            if refs[ids[idx]][:2] == (112, 1) and locate(new_row) == ["BH00155", 29, 14]:
                                continue
                            best_update(stats, "closest_absolute", e, 1, refs[ids[idx]],
                                        source, new_row, locate)
                            best_update(stats, "closest_normalized", e, qsum[idx], refs[ids[idx]],
                                        source, new_row, locate)


def rank_scan(words, work, para, bucket, positions):
    for i, w in enumerate(words):
        if w in RANK or w.lstrip("و") in RANK:
            positions[w.lstrip("و")].append((para, i + 1))
        if not i:
            continue
        u = words[i - 1]
        if (val(u), val(w)) in ((216, 231), (231, 216)):
            bucket["weights"][f"{val(u)} {val(w)}"] += 1
            bucket["weight_spellings"][u + " " + w] += 1
        if (
            len(u) == len(w) == 6 and u[:-2] == w[:-2]
            and {u[-2:], w[-2:]} == {"هم", "كم"}
        ):
            bucket["pronoun_pairs"][u + " " + w] += 1


def sky_scan(words, work, p, z):
    forms = {n: (i, n in SKY) for terms in (SKY, SKY_SINGULAR) for i, n in enumerate(terms)}
    hits = []
    for j, w in enumerate(words):
        for s in (w, w[1:] if w[:1] in "وفبكل" else w):
            if s.removeprefix("ال") in forms:
                n = s.removeprefix("ال")
                hits.append((j, n, *forms[n]))
                break
    for (j, s, a, _), (k, t, b, _) in zip(hits, hits[1:]):
        if (a, b) != (0, 1):
            continue
        third = next((row for row in hits if row[0] > k), None)
        z["noun_pair_continuations"][third[1] if third else "no_next_sky_noun"] += 1
        if k + 3 < len(words) and k - j == 3:
            z["fixed_stride_continuations"][words[k + 3] if words[k + 3] in forms else "other"] += 1
    for a, b, c in zip(hits, hits[1:], hits[2:]):
        j, k, l = a[0], b[0], c[0]
        if len({a[2], b[2], c[2]}) != 3 or l - j > 32:
            continue
        arranged = [a[1], b[1], c[1]]
        list_only = l - j == 2
        verbs = [words[h - 2] if h >= 2 and words[h - 1] == "كل" else None for h in (j, k, l)]
        exact = arranged == list(SKY) and verbs == ["و" + v for v in VERBS] and k - j == l - k == 3
        # Keep only individual lexemes and coordinates, not the intervening text.
        z["near_noun_triples"].append(
            [work, p, [j + 1, k + 1, l + 1], arranged, verbs, list_only, exact]
        )


def literal_forecasts(files, paths, bh):
    # For each pair already seen in the run, test whether its next
    # three words recur exactly after the first six in a different work.
    source = bh[29][13:13 + 45 * 3]
    pairs = {
        tuple(source[j:j + 6]): (j // 3 + 1, tuple(source[j + 6:j + 9]))
        for j in range(0, len(source) - 6, 3)
    }
    heads = {q[0] for q in pairs}
    outcomes = defaultdict(lambda: defaultdict(lambda: [0, 0, []]))
    sky = defaultdict(lambda: {
        "noun_pair_continuations": Counter(), "fixed_stride_continuations": Counter(),
        "near_noun_triples": [],
    })

    def check(work, p, w):
        for i, token in enumerate(w[:-8]):
            if token not in heads:
                continue
            phrase = tuple(w[i:i + 6])
            if phrase not in pairs:
                continue
            number, continuation = pairs[phrase]
            result = outcomes[work[:2]][number]
            same = tuple(w[i + 6:i + 9]) == continuation
            result[0] += 1
            result[1] += int(same)
            result[2].append([work, p, i + 1, same])

    for work, p, text in original(paths):
        if work != "BH00155":
            check(work, p, conjunctions(text).split())
    for label, s, r in (("QS", files[0], files[2]), ("QU", files[1], files[1])):
        q, _ = load(s, r, "simple" if label == "QS" else "uthmani")
        chapters = defaultdict(list)
        for tag, words in q.items():
            c = int(tag.split(".")[0])
            chapters[c].extend(words)
        for chap, words in chapters.items():
            check(label + str(chap), chap, words)
            sky_scan(words, label + str(chap), chap, sky[label])
    return {
        "clause_pair_continuations_outside_discovery": outcomes,
        "clause_pairs_with_a_known_third": len(pairs),
        "quran_sky_within_chapter": sky,
    }


def run(args):
    from four_clauses import batches

    q112, refs = q_references(args[:3])
    qprep = {s: prepare_queries(r) for s, r in refs.items()}
    bh = {}
    grid = {s: {} for s in refs}
    lexical = defaultdict(lambda: {
        "weights": Counter(), "weight_spellings": Counter(), "pronoun_pairs": Counter(),
        "rank_distances": defaultdict(Counter), "rank_minimum_examples": {},
        "noun_pair_continuations": Counter(), "fixed_stride_continuations": Counter(),
        "near_noun_triples": [],
    })
    work_ranks = {}
    for author, block in batches(args[3:]):
        z = lexical[author]
        for work, p, _, words in block:
            if work == "BH00155" and p in (28, 29):
                bh[p] = words
            positions = work_ranks.setdefault(work, defaultdict(list))
            rank_scan(words, work, p, z, positions)
            if any("شمس" in w or "شموس" in w for w in words):
                sky_scan(words, work, p, z)
        for spelling, r in refs.items():
            comparison(block, r, qprep[spelling], grid[spelling].setdefault(author, {}))
    for work, positions in work_ranks.items():
        z = lexical[work[:2]]
        for a, b in permutations(RANK, 2):
            for p, i in positions.get(a, []):
                for q, j in positions.get(b, []):
                    if (q, j) <= (p, i):
                        continue
                    variant = a + " " + b
                    histogram = z["rank_distances"][variant]
                    key = str(j - i) if q == p else "cross_paragraph"
                    histogram[key] += 1
                    if q == p:
                        example = [j - i, work, p, i, j]
                        best = z["rank_minimum_examples"].get(variant)
                        if best is None or example < best:
                            z["rank_minimum_examples"][variant] = example
    return {
        "note": (
            "Paragraph-contained 12-token windows of three-word clauses in joined-conjunction "
            "spelling. The grid excludes negative/unassigned valuations. Near comparisons use "
            "fixed thresholds 5, 7 and two exact with L1<=11. Distances by sum of both texts "
            "use inclusive limits. Closest other uses ordinary order, absolute L1 or L1 divided "
            "by target sum. Rank distances allow attached waw, while weight pairs use the "
            "literal words. Sky near triples use successive recognized nouns within 32 words."
        ),
        "keys": keys(bh, q112), "grid": grid, "lexical": lexical,
        "additional_language_controls": literal_forecasts(args[:3], args[3:], bh),
    }


if __name__ == "__main__":
    write(run(sys.argv[1:7]), sys.argv[7])
