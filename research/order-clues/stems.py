"""Compare frozen stem paths and calibrate written-letter segmentation."""

from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import accumulate, product
import json
from pathlib import Path
import random
import sys

from distance_cases import excerpts
from nine_frame import books
from two_radicals import (
    N, PARTICLES, alternate_orders, regression, report, segment, vocabulary,
)

HERE = Path(__file__).resolve().parent
TARGET = "BH00181"


def seed(tag):
    return int.from_bytes(sha256(f"stems/1/{tag}".encode()).digest()[:8], "big")


def order_measures(a, b):
    """Score ordered occurrences as subsequences and consecutive runs."""
    subsequence = [0] * (len(b) + 1)
    run = [0] * (len(b) + 1)
    best = 0
    for x in a:
        previous, previous_run = subsequence, run
        subsequence, run = [0], [0]
        for j, y in enumerate(b, 1):
            if x == y:
                subsequence.append(previous[j - 1] + 1)
                run.append(previous_run[j - 1] + 1)
                best = max(best, run[-1])
            else:
                subsequence.append(max(previous[j], subsequence[-1]))
                run.append(0)
    return subsequence[-1], best


def load_paths(paths):
    frozen = json.loads((HERE / "slots-paths.json").read_text())["detailed"]
    eligible = [x for x in frozen["range_2_to_6"] if x["longest"]["distinct"] >= 12]
    core, = [x for x in eligible if x["pin"] == TARGET]
    full, = [x for x in frozen["exact_6_final_8"]
             if x["pin"] == TARGET and x["longest"]["length"] == 24
             and x["longest"]["positions"][:-1] == core["longest"]["positions"]]
    assert len(eligible) == 10 and full["longest"]["distances"] == [6] * 22 + [8]
    wanted = defaultdict(list)
    for row in [full, *eligible]:
        wanted[row["pin"]].append(row)
    tokens = Counter()
    for k, words, at in books(paths):
        if k.startswith("AB"):
            tokens.update(words)
        for item in wanted.get(k, ()):
            p = item["longest"]
            picked = [words[i - 1] for i in p["positions"]]
            assert p["locations"] == [list(at(i - 1)) for i in p["positions"]]
            assert all(len(w) == 6 and w.startswith(item["prefix"]) for w in picked)
            ids = {}
            assert p["forms"] == [ids.setdefault(w, len(ids) + 1) for w in picked]
            item["tails"] = [w[-3:] for w in picked]
    assert full["tails"][:-1] == core["tails"]
    return [full, *eligible], tokens


def order_test(target, references):
    rows = []
    for length in (24, 23):
        a = target[:length]
        for ref in references:
            b = ref["tails"]
            common = dict(Counter(a) & Counter(b))
            lcs, run = order_measures(a, b)
            rows.append(dict(length=length, pin=ref["pin"], first=ref["first"],
                             prefix=ref["prefix"], common=common, overlap=sum(common.values()),
                             lcs=lcs, longest_run=run, tails=b))
    active = [r for r in rows if r["overlap"] >= 4]
    result = dict(comparisons=rows, eligible=len(active), draws=0)
    if not active:
        return result
    rng_seed = seed("joint-order")
    rng = random.Random(rng_seed)
    frequencies = Counter()
    for _ in range(N):
        perm = list(range(24))
        rng.shuffle(perm)
        permuted = {24: [target[i] for i in perm], 23: [target[i] for i in perm if i < 23]}
        scores = [order_measures(permuted[r["length"]], r["tails"]) for r in active]
        frequencies[max(a for a, _ in scores), max(b for _, b in scores)] += 1
    for r in active:
        r["max_adjusted_lcs_p"] = (1 + sum(n for (lcs, _), n in frequencies.items()
                                            if lcs >= r["lcs"])) / (N + 1)
        r["max_adjusted_run_p"] = (1 + sum(n for (_, run), n in frequencies.items()
                                            if run >= r["longest_run"])) / (N + 1)
    maxima = dict(lcs=max(r["lcs"] for r in active), longest_run=max(r["longest_run"] for r in active),
                  lcs_p=min(r["max_adjusted_lcs_p"] for r in active),
                  longest_run_p=min(r["max_adjusted_run_p"] for r in active))
    result.update(draws=N, seed=rng_seed, observed_maxima=maxima,
                  joint_null=[dict(lcs=k[0], longest_run=k[1], draws=n)
                              for k, n in sorted(frequencies.items())])
    return result


def reading_test(rows, weights):
    width = 3 * len(rows)
    results = []
    for row in rows:
        for column, letters in enumerate(zip(*row["tails"]), 1):
            text = "".join(letters)
            observed = segment(text, weights, True)
            data = dict(pin=row["pin"], first=row["first"], prefix=row["prefix"],
                        length=len(text), column=column, letters=text, draws=0,
                        **report(observed, len(text)))
            results.append(data)
            if observed[1] is None:
                continue
            alternatives = alternate_orders(text, weights)
            assert alternatives[0]["probability_product"] == str(observed[1])
            rng_seed = seed(f"reading/{row['pin']}/{row['first']}/{len(text)}/{column}")
            rng = random.Random(rng_seed)
            counts = Counter()
            examples = Counter()
            for _ in range(N):
                letters = list(text)
                rng.shuffle(letters)
                paths, score, _, _ = segment("".join(letters), weights)
                counts[paths] += 1
                examples[score] += 1
            as_good = sum(n for score, n in examples.items()
                          if score is not None and score >= observed[1])
            p = (as_good + 1) / (N + 1)
            data.update(draws=N, seed=rng_seed, legal_chain_histogram=counts,
                        total_legal_shuffle_chains=sum(k*v for k,v in counts.items()),
                        shuffles_with_legal_chain=N-counts[0], null_at_least_observed=as_good,
                        raw_p=p, bonferroni_p=min(1, width*p),
                        version_bonferroni_p=min(1, (width-3)*p), alternatives=alternatives)
    return dict(columns_searched=width, columns=results)


def control_segment(text, weights, minimum_four):
    if not minimum_four:
        return segment(text, weights, True)

    @lru_cache(None)
    def search(i, required, long, content):
        if i == len(text):
            return (1, Fraction(1), 1, ()) if not required and long and content else (0, None, 0, ())
        total = ties = 0
        best = None
        order = ()
        for end in range(i + 2, len(text) + 1):
            word = text[i:end]
            if word not in weights:
                continue
            n, suffix, n_tied, rest = search(end, max(0, required - 1), long or len(word) >= 4,
                                              content or word not in PARTICLES)
            total += n
            if not n:
                continue
            score = weights[word] * suffix
            if best is None or score > best:
                best, ties, order = score, n_tied, (word, *rest)
            elif score == best:
                ties += n_tied
                order = min(order, (word, *rest))
        return total, best, ties, order
    return search(0, 3, False, False)


def actual_score(words, weights, minimum_four):
    if (len(words) < 3 or any(len(w) < 2 or w not in weights for w in words)
            or not any(w not in PARTICLES for w in words)):
        return None
    if not any(len(w) == 4 or (minimum_four and len(w) > 4) for w in words):
        return None
    value = Fraction(1)
    for word in words:
        value *= weights[word]
    return value


def calibration(weights):
    rows, totals = [], defaultdict(Counter)
    for language, cases in excerpts(HERE / "distance-prose.tsv").items():
        for uid, kind, words, _ in cases:
            ends = tuple(accumulate(map(len, words)))
            k = sum(pos <= 24 for pos in ends)
            complete = words[:k]
            whole_end = ends[k - 1] if k else 0
            for endpoint, length in (("first_24", 24), ("last_whole", whole_end)):
                text = "".join(words)[:length]
                exact_boundary = whole_end == length
                for relaxed in (False, True):
                    result = control_segment(text, weights, relaxed)
                    actual = actual_score(complete, weights, relaxed) if exact_boundary else None
                    config = endpoint + ("/four_or_more" if relaxed else "/exact_four")
                    preferred = actual is not None and actual == result[1]
                    data = dict(id=uid, language=language, kind=kind, configuration=config,
                                length=length, actual_complete_word_lengths=[len(w) for w in complete],
                                endpoint_is_true_boundary=exact_boundary,
                                legal_chain_exists=result[0]>0, complete_chains=result[0],
                                actual_tokens_attested=(exact_boundary and all(w in weights for w in complete)),
                                actual_boundaries_available=actual is not None,
                                actual_boundaries_preferred=preferred,
                                actual_boundaries_uniquely_preferred=preferred and result[2]==1,
                                actual_probability_product=str(actual) if actual is not None else None,
                                best_probability_product=str(result[1]) if result[1] is not None else None,
                                best_score=report(result, length)["score"], best_ties=result[2],
                                best_order_lengths=[len(w) for w in result[3]])
                    rows.append(data)
                    for group in (config, config + "/" + language):
                        totals[group]["passages"] += 1
                        for field in ("endpoint_is_true_boundary", "legal_chain_exists",
                                      "actual_tokens_attested", "actual_boundaries_available", "actual_boundaries_preferred",
                                      "actual_boundaries_uniquely_preferred"):
                            totals[group][field] += data[field]
    return dict(totals=totals, cases=rows)


def oracle():
    regression()
    for n in range(1, 5):
        for a in product("ab", repeat=n):
            for b in product("ab", repeat=n):
                def subsequences(v):
                    return {tuple(x for x, ok in zip(v, flags) if ok)
                            for flags in product((False, True), repeat=n)}
                true_lcs = max(map(len, subsequences(a) & subsequences(b)))
                true_run = max((j-i for i in range(n) for j in range(i+1, n+1)
                                if any(a[i:j] == b[k:k+j-i] for k in range(n))), default=0)
                assert order_measures(a, b) == (true_lcs, true_run)
    for s in ("aaaaaaaaaa", "abcdefghikg", "abcd", "منفيلنمنفي"):
        words = {s[i:j]: Fraction((j-i) % 2 + 1, 9) for i in range(len(s))
                 for j in range(i+2, len(s)+1)}
        scored = []
        for flags in product((False, True), repeat=len(s)-1):
            ends = [0, *[i for i, flag in enumerate(flags, 1) if flag], len(s)]
            candidate = tuple(s[i:j] for i,j in zip(ends, ends[1:]))
            score = actual_score(candidate, words, True)
            if score is not None:
                scored.append((score, candidate))
        scored.sort(key=lambda p: (-p[0], p[1]))
        expected = (0, None, 0, ())
        if scored:
            top, order = scored[0]
            expected = len(scored), top, sum(s == top for s, _ in scored), order
        assert control_segment(s, words, True) == expected


def run(paths):
    oracle()
    rows, tokens = load_paths(paths)
    full, *others = rows
    references = [r for r in others if r["pin"] != TARGET]
    weights, totals = vocabulary(tokens)
    data = [{key: row[key] for key in ("pin", "family", "prefix", "first", "tails")}
            | {key: row["longest"][key] for key in ("positions", "locations", "distinct")}
            for row in rows]
    return dict(paths=data, lexicon=dict(types=len(weights), denominators=totals),
                shared_order=order_test(full["tails"], references),
                reading=reading_test(rows, weights), calibration=calibration(weights))


if __name__ == "__main__":
    payload = run(sys.argv[1:4])
    with open(sys.argv[4], "w", encoding="utf-8") as file:
        json.dump(payload, file, ensure_ascii=False, indent=2)
        file.write("\n")
