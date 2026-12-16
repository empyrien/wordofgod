"""Cue transitions, number and name screens, and comparative lexical order."""

import json
import re
import sys
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

from circle_text import conjunctions
from end361 import collected, panels
from number_words import FO, NINE, SEV, all_original
from overlap import aligned
from rivers import AR, CUE
from stage import normalize

STRIP = re.compile(r"^(?:[وف](?=.{3,}))?(?:ال(?=.{3,}))?")
STOP = set(
    "الذي التي الذين التي هذا هذه ذلك تلك على الى كان كانت يكون تكون غير بعد قبل عند بين منها فيه بهم بها لهم لها هنا هناك حتي حتى كل انما وانما حيث منه فما كما لما الا كلا بلي اذا ليس ثم".split()
)
NUMBERS = {
    4: re.compile(
        r"(?:[وف])?(?:[بكل])?(?:ال|ل)?(?:" + FO + r"|چهار|چار|چهارم|چارم|رابع|رابعه|رابعة|اربعي)"
    ),
    7: re.compile(
        r"(?:[وف])?(?:[بكل])?(?:ال|ل)?(?:" + SEV + r"|هفت|هفتم|سابع|سابعه|سابعة|سبعي|سبع[هة]ا?)"
    ),
    9: re.compile(
        r"(?:[وف])?(?:[بكل])?(?:ال|ل)?(?:" + NINE + r"|نه|نهم|تاسع|تاسعه|تاسعة|تسعي|تسع[هة]ا?)"
    ),
}
RIVER = re.compile(r"(?:[وف])?(?:[بكل])?(?:ال|ل)?(?:انهار|نهر(?:ا|ي|ين|ان)?)")
STATION = re.compile(
    r"(?:[وف])?(?:[بكل])?(?:ال|ل)?(?:مقام(?:ات|ا|ي|ين|ان)?|مرتب[هة](?:ا)?|مراتب)"
)
DIGITS = re.compile(r"\d+|[\u0600-\u06ff]+")


def gloss(t, mode):
    if mode == "exact":
        return t
    t = STRIP.sub("", t, count=1)
    if mode == "content" and (len(t) < 3 or t in STOP):
        return None
    return t


def paths(a, b, step):
    """All coordinate paths with four or more distinct terms."""
    index = defaultdict(list)
    for q, t in enumerate(b):
        if t:
            index[t].append(q)

    def extend(i, j, ix, jx, used):
        if len(ix) >= 4:
            yield ix, jx, used
        for p in range(i + 1, min(i + step + 1, len(a))):
            t = a[p]
            if not t or t in used:
                continue
            for q in index.get(t, []):
                if q <= j:
                    continue
                if q > j + step:
                    break
                yield from extend(p, q, (*ix, p), (*jx, q), (*used, t))

    if len(a) >= 4 and len(b) >= 4:
        for i, t in enumerate(a):
            if t:
                for j in index.get(t, []):
                    yield from extend(i, j, (i,), (j,), (t,))


def reversals(k, words, at, reports, census):
    cues = [i for i, w in enumerate(words) if w in CUE]
    census[k[:2]]["cues"] += len(cues)
    for n, (i, j) in enumerate(zip(cues, cues[1:])):
        if j - i > 500:
            continue
        signs = "same_cue" if CUE[words[i]] == CUE[words[j]] else "opposite_cue"
        following = cues[n + 2] if n + 2 < len(cues) else len(words)
        first = i + 1
        natural = j + 1
        later = j + 81
        a = words[first : min(j, first + 80)]
        for place, start in [("adjacent", natural), ("displaced", later)]:
            b = words[start : min(following, start + 80)]
            if len(a) < 4 or len(b) < 4:
                continue
            for mode in ("exact", "affixes", "content"):
                aa = [gloss(t, mode) for t in a]
                bb = [gloss(t, mode) for t in b]
                for order, arm in [("same_order", bb), ("reversed_order", bb[::-1])]:
                    for span, step in [("contiguous", 1), ("gapped", 9)]:
                        key = "/".join([k[:2], signs, place, mode, order, span])
                        report = reports[key]
                        report["pairs"] += 1
                        found = Counter()
                        for ix, jx, seq in paths(aa, arm, step):
                            size = len(seq)
                            found[size] += 1
                            if place == "adjacent" and order == "reversed_order":
                                second = [start + len(b) - 1 - p for p in jx]
                                report["locations"].append(
                                    [
                                        k,
                                        at(i),
                                        at(j),
                                        [at(first + p) for p in ix],
                                        [at(p) for p in second],
                                        sha256(" ".join(seq).encode()).hexdigest()[:16],
                                    ]
                                )
                        if found:
                            report["matched_pairs"] += 1
                            report["alignments_by_length"].update(found)
                            report["pair_maximum"][max(found)] += 1


def number(t):
    if t.isdecimal():
        n = int(t)
        return n if n in NUMBERS else None
    for n, exp in NUMBERS.items():
        if exp.fullmatch(t):
            return n
    return None


def number_screen(k, words, at, out):
    numerals = [(i, number(t)) for i, t in enumerate(words)]
    numerals = [(i, n) for i, n in numerals if n is not None]
    terms = {"river": [], "station": [], "greatest_name": [], "baha_name_spelling": []}
    for i, t in enumerate(words):
        if RIVER.fullmatch(t):
            terms["river"].append(i)
        if STATION.fullmatch(t):
            terms["station"].append(i)
        if t in {"اسم", "واسم", "باسم", "لاسم", "الاسم", "والاسم"} and words[i + 1 : i + 2] in (
            ["اعظم"],
            ["الاعظم"],
        ):
            terms["greatest_name"].append(i)
        if t in {"بهاء", "بها", "البهاء", "وبهاء", "وبها", "والبهاء"}:
            terms["baha_name_spelling"].append(i)
    indices = [i for i, _ in numerals]
    for cat, candidates in terms.items():
        for j in candidates:
            a = bisect_left(indices, j - 80)
            b = bisect_right(indices, j + 80)
            for i, n in numerals[a:b]:
                out["near"][str(n) + "_" + cat].append(
                    [k, at(i), at(j), i - j, words[i], words[j]]
                )
        if candidates:
            for n in sorted({n for _, n in numerals}):
                out["record"][str(n) + "_" + cat].append(k)


def named_clusters(k, words, at, out):
    names = {"كافور": "K", "زنجبيل": "Z", "سلسبيل": "S", "رحيق": "R", "تسنيم": "T"}
    hits = []
    for i, t in enumerate(words):
        name = AR.get(t) or names.get(gloss(t, "affixes"))
        if name:
            hits.append((i, name))
    if not hits:
        return
    for key, span in (("80", 80), ("240", 240), ("whole_record", len(words) + 1)):
        record = out[key][k[:2]]
        for start, (i, _) in enumerate(hits):
            order = {}
            for j, name in hits[start:]:
                if j - i >= span:
                    break
                order.setdefault(name, j)
                if len(order) == 9:
                    break
            record["windows_by_distinct_count"][len(order)] += 1
            if len(order) >= 5:
                record["five_or_more"].append(
                    [k, "".join(order), [at(j) for j in order.values()]]
                )
            if key == "whole_record":
                break


def raw_number_screen(folder):
    near = defaultdict(list)
    records = defaultdict(dict)
    last = None
    words = []
    positions = []

    def flush(k):
        for i, t in enumerate(words):
            if not t.isdecimal() or number(t) is None:
                continue
            n = number(t)
            records[n].setdefault(k, []).append([*positions[i], t])
            for j in range(max(0, i - 80), min(i + 81, len(words))):
                for label, rx in [("river", RIVER), ("station", STATION)]:
                    if rx.fullmatch(words[j]):
                        near[f"{n}_{label}"].append(
                            [k, positions[i], positions[j], i - j, t, words[j]]
                        )

    for k, para, raw in all_original(Path(folder)):
        if k != last:
            flush(last)
            words = []
            positions = []
            last = k
        tokens = DIGITS.findall(raw)
        normalized = conjunctions(
            " ".join(t if t.isdecimal() else normalize(t) for t in tokens)
        ).split()
        words.extend(normalized)
        positions.extend((para, i + 1) for i in range(len(normalized)))
    flush(last)
    return {"near": near, "record_digit_positions": records}


def order_counts(inventory, official):
    counts = Counter()
    hits = defaultdict(list)
    phrases = {
        "noun_verb": ("ومنها", "نهر", "يجري"),
        "verb_noun": ("ومنها", "يجري", "نهر"),
    }
    for k, brl_id, a, b in aligned(inventory, official, counts):
        for witness, words in [("PI", a), ("BRL", b)]:
            for i, t in enumerate(words):
                if t != "ومنها":
                    continue
                triple = tuple(words[i : i + 3])
                for label, phrase in phrases.items():
                    if triple == phrase:
                        hits[witness + "_" + label].append([k, brl_id, i + 1])
    return {"counts": counts, "exact_lexical_hits": hits}


def run(cache, more, it, inventory, official):
    transitions = defaultdict(
        lambda: {
            "pairs": 0,
            "matched_pairs": 0,
            "alignments_by_length": Counter(),
            "pair_maximum": Counter(),
            "locations": [],
        }
    )
    census = defaultdict(Counter)
    numbers = {"near": defaultdict(list), "record": defaultdict(list)}
    clusters = defaultdict(
        lambda: defaultdict(
            lambda: {
                "windows_by_distinct_count": Counter(),
                "five_or_more": [],
            }
        )
    )
    exposed = {}
    for k, words, _, at in collected(panels(cache, more, it)):
        census[k[:2]]["works"] += 1
        reversals(k, words, at, transitions, census)
        number_screen(k, words, at, numbers)
        named_clusters(k, words, at, clusters)
        if k == "BH01787":
            exposed[k] = {
                "dar_maqami": [
                    at(i)
                    for i, t in enumerate(words)
                    if t in {"در", "ودر"} and words[i + 1 : i + 2] == ["مقامي"]
                ],
                "for_drinkers": [
                    at(i)
                    for i, t in enumerate(words)
                    if t in {"للشاربين", "وللشاربين", "فللشاربين"}
                ],
            }
        if k == "BH00084":
            exposed[k] = {
                "introducers": [
                    at(i)
                    for i, t in enumerate(words)
                    if at(i)[0] in range(15, 21) and t == "ومنها"
                ],
                "candidate_names": [
                    [at(i), t]
                    for i, t in enumerate(words)
                    if gloss(t, "affixes") in {"كافور", "زنجبيل", "سلسبيل", "رحيق", "تسنيم"}
                ],
                "triad_tetrad": [
                    [at(i), t]
                    for i, t in enumerate(words)
                    if gloss(t, "affixes") in {"تثليث", "تربيع"}
                ],
            }
    return {
        "cue_census": census,
        "transitions": transitions,
        "numbers": numbers,
        "original_digits": raw_number_screen(inventory),
        "clusters": clusters,
        "target_frame_positions": exposed,
        "lexical_order": order_counts(Path(inventory), official),
    }


if __name__ == "__main__":
    result = run(*sys.argv[1:-1])
    Path(sys.argv[-1]).write_text(
        json.dumps(result, sort_keys=True, ensure_ascii=False, separators=(",", ":")) + "\n"
    )
