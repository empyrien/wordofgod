"""Test the surface template and exact-order corpus segmentation in BB00005 ¶292."""

import json
import math
import random
import re
import sys
from collections import Counter, defaultdict
from fractions import Fraction
from functools import lru_cache
from hashlib import sha256
from itertools import product

from nine_frame import books
from read_streams import family

SOURCE = "BB00005"
PARAGRAPH = 292
PREFIX = "المت"
N = 9999
LETTERS = re.compile(r"[ء-غف-يپچژگکڭۀہی]+")
PARTICLES = frozenset(
    "ان إن انما كان اذا اذ لو لولا لما ما من في عن علي الي حتي ثم او ام بل لكن "
    "كلا لا لم لن هل قد لقد سوف ليت لعل الا ايا اي يا هلا كلما حيث و ف ب ك ل "
    "به بها له لها لهم لدي عند بر با بي تا که از را در".split()
)


def root(form, article=True):
    if form.startswith("ال") and len(form) == 5 and LETTERS.fullmatch(form):
        return form[2:]
    if not article and len(form) == 3 and LETTERS.fullmatch(form):
        return form
    return None


def judge(words, article=True):
    xyz = root(words[0], article)
    if xyz is None:
        return None
    x, y, z = xyz
    middle, third = words[1:]
    if not article:
        middle = middle.removeprefix("ال")
        third = third.removeprefix("ال")
    al = "ال" if article else ""
    a, b = al + "مت" + xyz, al + "م" + x + "ت" + y + z
    short = al + "مت" + x + "ا" + y
    full = short + z
    other_pairs = {"drop_X": al + "مت" + y + "ا" + z, "drop_Y": al + "مت" + x + "ا" + z}
    return dict(
        omission_counterfactuals={
            k: dict(prediction=v, match=third == v) for k, v in other_pairs.items()
        },
        root=xyz,
        middle_predictions=[a, b],
        middle_prefixed=middle == a,
        middle_infixed=middle == b,
        predicted_short=short,
        predicted_full=full,
        short_match=third == short,
        full_match=third == full,
        observed_third=third,
    )


def panel(words, at):
    indices = [i for i in range(len(words)) if at(i)[0] == PARAGRAPH]
    end = indices[-1] + 1
    cues = [
        i
        for i in indices
        if words[i] in {"تعالي", "وتعالي"} and words[i + 1 : i + 3] == ["مثل", "ذلك"]
    ]
    rows = []
    for i, j in zip(cues, [*cues[1:], end]):
        forms = words[i + 3 : j]
        eligible = len(forms) == 3
        rows.append(
            dict(
                cue=[SOURCE, *at(i)],
                cue_words=words[i : i + 3],
                locations=[[SOURCE, *at(p)] for p in range(i + 3, j)],
                words=forms,
                strict=judge(forms) if eligible else None,
                optional_article=judge(forms, False) if eligible else None,
                label="opening_tokenization_exception"
                if i == cues[0] and not eligible
                else ("three_tokens" if eligible else "other_width"),
            )
        )
    return rows


def shifts(rows, mode):
    data = [r[mode] for r in rows]
    expected = [r["predicted_short"] if r else None for r in data]
    observed = [r["observed_third"] if r else None for r in data]

    def scores(predictions, actual):
        return [
            dict(
                shift=s,
                comparable=sum(
                    a is not None and b is not None
                    for a, b in zip(predictions, actual[s:] + actual[:s])
                ),
                matches=sum(
                    a is not None and a == b for a, b in zip(predictions, actual[s:] + actual[:s])
                ),
            )
            for s in range(len(actual))
        ]

    return dict(
        all_cue_rows=scores(expected, observed),
        comparable_rows_only=scores([x for x in expected if x], [x for x in observed if x]),
        middle_prefixed=sum(bool(r and r["middle_prefixed"]) for r in data),
        middle_infixed=sum(bool(r and r["middle_infixed"]) for r in data),
    )


def corpus_windows(k, words, at, counts, hits):
    part = k[:2]
    counts[part]["works"] += 1
    counts[part]["words"] += len(words)
    counts[part]["windows"] += max(0, len(words) - 2)
    for i, first in enumerate(words[:-2]):
        head = first.removeprefix("و")
        if len(head) != 5 or not head.startswith("ال") or root(head) is None:
            continue
        middle, third = words[i + 1 : i + 3]
        tail = third.removeprefix("و")
        flags = [head != first, middle.startswith("و"), third != tail]
        d = judge([head, middle.removeprefix("و"), tail])
        short_shape = (
            len(tail) == 7
            and tail.startswith(PREFIX)
            and tail[-2] == "ا"
            and LETTERS.fullmatch(tail)
        )
        d["short_shape"] = bool(short_shape)
        for label, include, middle_word in [
            ("strict", not flags[0] and not flags[2], middle),
            ("joined_allowed", True, middle.removeprefix("و")),
            ("joined_endpoint_only", flags[0] or flags[2], middle.removeprefix("و")),
        ]:
            if not include:
                continue
            c = counts[part]
            c[label + "/first_shape"] += 1
            for key in ("short_shape", "short_match", "full_match"):
                if d[key]:
                    c[label + "/" + key] += 1
                    for index, name in enumerate(("middle_prefixed", "middle_infixed")):
                        c[label + "/" + key + "/" + name] += (
                            middle_word == d["middle_predictions"][index]
                        )
        if short_shape or d["full_match"]:
            hits.append(
                dict(
                    loc=[k, *at(i)],
                    last=[k, *at(i + 2)],
                    family=family(k),
                    joined=flags,
                    words=words[i : i + 3],
                    **d,
                )
            )


def vocabulary(tokens):
    totals = Counter()
    for word, count in tokens.items():
        if len(word) >= 2 and LETTERS.fullmatch(word):
            totals[len(word)] += count + 1
    weights = {
        word: Fraction(count + 1, totals[len(word)])
        for word, count in tokens.items()
        if len(word) >= 2 and LETTERS.fullmatch(word)
    }
    return weights, totals


def segment(text, weights, details=False):
    """Count complete paths and compare maximal products, exactly, before taking logs."""
    n = len(text)
    if n < 8:
        return (0, None, 0, ())
    edges = [
        [(j, text[i:j], weights[text[i:j]]) for j in range(i + 2, n + 1) if text[i:j] in weights]
        for i in range(n)
    ]

    @lru_cache(None)
    def visit(i, needed, four, content):
        if i == n:
            return (
                (1, Fraction(1), 1, ()) if not needed and four and content else (0, None, 0, ())
            )
        count = ties = 0
        best = None
        order = ()
        for j, word, weight in edges[i]:
            paths, suffix, winners, rest = visit(
                j, max(0, needed - 1), four or len(word) == 4, content or word not in PARTICLES
            )
            count += paths
            if not paths:
                continue
            score = suffix * weight
            if best is None or score > best:
                best, ties = score, winners
                order = (word, *rest) if details else ()
            elif score == best:
                ties += winners
                if details:
                    order = min(order, (word, *rest))
        return count, best, ties, order

    return visit(0, 3, False, False)


def report(result, length):
    count, best, ties, order = result
    return dict(
        legal=count,
        score=None
        if best is None
        else (math.log(best.numerator) - math.log(best.denominator)) / length,
        best_probability_product=str(best) if best is not None else None,
        best_ties=ties,
        best_order=order,
    )


def alternate_orders(text, weights, limit=10):
    """Give reproducible top alternatives for the complete observed run."""

    @lru_cache(None)
    def ranked(i, needed, four, content):
        if i == len(text):
            return [(Fraction(1), ())] if not needed and four and content else []
        choices = []
        for j in range(i + 2, len(text) + 1):
            word = text[i:j]
            if word in weights:
                rest = ranked(
                    j,
                    max(0, needed - 1),
                    four or len(word) == 4,
                    content or word not in PARTICLES,
                )
                choices.extend((score * weights[word], (word, *order)) for score, order in rest)
        return sorted(choices, key=lambda p: (-p[0], p[1]))[:limit]

    return [
        dict(
            order=order,
            probability_product=str(score),
            score=(math.log(score.numerator) - math.log(score.denominator)) / len(text),
        )
        for score, order in ranked(0, 3, False, False)
    ]


def stretches(rows):
    start = 0
    roots = [r["strict"]["root"] if r["strict"] else None for r in rows]
    for end, value in enumerate([*roots, None]):
        if value is None:
            if end > start:
                yield start, roots[start:end]
            start = end + 1


def shuffle_test(text, weights, name, column):
    seed = int.from_bytes(sha256(f"two-radicals/1/{name}/{column}".encode()).digest()[:8], "big")
    rng = random.Random(seed)
    n = len(text)
    observed = segment(text, weights, True)
    distribution = Counter()
    total_paths = at_least = matching_score = best_order_ties = max_occurrences = 0
    max_result = (0, None, 0, ())
    max_string = None
    for _ in range(N):
        letters = list(text)
        rng.shuffle(letters)
        perm = "".join(letters)
        paths, score, ties, order = segment(perm, weights, True)
        distribution[paths] += 1
        total_paths += paths
        if score is None:
            continue
        if observed[1] is not None:
            at_least += score >= observed[1]
            matching_score += score == observed[1]
        if max_result[1] is None or score > max_result[1]:
            max_result = paths, score, ties, order
            max_string = perm
            max_occurrences = 1
            best_order_ties = ties
        elif score == max_result[1]:
            max_occurrences += 1
            best_order_ties += ties
            if (order, perm) < (max_result[3], max_string):
                max_result, max_string = (paths, score, ties, order), perm
    return dict(
        seed=seed,
        draws=N,
        observed=report(observed, n),
        length=n,
        total_legal_shuffle_chains=total_paths,
        legal_chain_count_histogram=distribution,
        shuffles_with_legal_chain=N - distribution[0],
        as_good_or_better=at_least if observed[1] else None,
        equal_to_observed=matching_score if observed[1] else None,
        empirical_p=(at_least + 1) / (N + 1) if observed[1] else None,
        max_score_draws=max_occurrences,
        max_score_tied_orders_over_draws=best_order_ties,
        max_score_example=report(max_result, n),
        max_score_letters=max_string,
    )


def regression():
    def brute(text, weights):
        legal = []
        for cuts in product((False, True), repeat=len(text) - 1):
            breaks = [0, *(i for i, cut in enumerate(cuts, 1) if cut), len(text)]
            terms = tuple(text[a:b] for a, b in zip(breaks, breaks[1:]))
            if (
                len(terms) >= 3
                and all(len(t) >= 2 and t in weights for t in terms)
                and any(len(t) == 4 for t in terms)
                and any(t not in PARTICLES for t in terms)
            ):
                legal.append((math.prod(weights[t] for t in terms), terms))
        if not legal:
            return 0, None, 0, ()
        best = max(v for v, _ in legal)
        choices = [p for v, p in legal if v == best]
        return len(legal), best, len(choices), min(choices)

    for text in (
        "abcdefgh",
        "aaaaaaaaaa",
        "منفيانعن",
        "منفيانعناذا",
        "abcdefghijk",
        "mmmmmmmm",
        "abc",
    ):
        tokens = Counter(
            {text[i:j]: 1 for i in range(len(text)) for j in range(i + 2, len(text) + 1)}
        )
        weights, _ = vocabulary(tokens)
        for lexicon in (
            weights,
            {word: Fraction(1, 7) for word in weights},
            {p: Fraction(1, 7) for p in PARTICLES | {"منفي", "انعن"}},
        ):
            assert segment(text, lexicon, True) == brute(text, lexicon), text


def run(paths):
    regression()
    counts = defaultdict(Counter)
    hits = []
    lexicons = {name: Counter() for name in ("AB", "BB+BH")}
    target = None
    for k, words, at in books(paths):
        part = k[:2]
        if k == SOURCE:
            target = panel(words, at)
        if part != "IT":
            lexicons["AB" if part == "AB" else "BB+BH"].update(words)
        corpus_windows(k, words, at, counts, hits)

    groups = list(stretches(target))
    focus = max(groups, key=lambda row: len(row[1]))
    reading = {}
    for name, frequencies in lexicons.items():
        weights, totals = vocabulary(frequencies)
        columns = {}
        for ix, col in enumerate("XYZ"):
            letter_rows = [r["strict"]["root"][ix] if r["strict"] else None for r in target]
            segment_runs = []
            for start, roots in groups:
                seq = "".join(root[ix] for root in roots)
                observed = []
                for a in range(len(seq)):
                    for b in range(a + 1, len(seq) + 1):
                        sub = seq[a:b]
                        result = segment(sub, weights, True)
                        observed.append(
                            dict(
                                first_row=start + a + 1,
                                last_row=start + b,
                                length=len(sub),
                                **report(result, len(sub)),
                            )
                        )
                segment_runs.append(
                    dict(first_row=start + 1, letters=seq, observed_stretches=observed)
                )
            seq = "".join(root[ix] for root in focus[1])
            columns[col] = dict(
                letters_with_holes=letter_rows,
                runs=segment_runs,
                observed_full_run_orders=alternate_orders(seq, weights),
                null=shuffle_test(seq, weights, name, col),
            )
        reading[name] = dict(
            types=len(weights), token_totals_with_add_one=totals, columns=columns
        )
    groups = defaultdict(list)
    for h in hits:
        groups[h["family"]].append(h)
    catalogue = {
        key: dict(
            candidates=len(rows),
            short=sum(r["short_match"] for r in rows),
            full=sum(r["full_match"] for r in rows),
            works=sorted({r["loc"][0] for r in rows}),
        )
        for key, rows in groups.items()
        if len(rows) >= 3
    }
    return dict(
        target=target,
        shifts={k: shifts(target, k) for k in ("strict", "optional_article")},
        corpus_counts=counts,
        corpus_hits=hits,
        families_with_three_candidates=catalogue,
        particles=sorted(PARTICLES),
        focus_first_row=focus[0] + 1,
        reading=reading,
    )


if __name__ == "__main__":
    result = run(sys.argv[1:4])
    with open(sys.argv[4], "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
