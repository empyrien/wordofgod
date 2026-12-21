"""Descriptive controls for the four-name and color passages."""

import argparse
from bisect import bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from itertools import chain, permutations
from hashlib import sha256
from pathlib import Path
import re

import numpy as np

from circle_text import BASMALA, conjunctions, quran
from end361 import collected, panels
from number_lookup import write
from number_words import (
    A,
    H,
    FO,
    NINE,
    SEV,
    SIX,
    TH,
    both,
    either,
    group as grouped_number,
    cat,
    all_original,
)
from positions import val
from seventh import GOALS, PRODUCT, banks, divisors, phrase, sums, ways
from stage import normalize
from water_name import FIRST, SECOND, FOURTH, V, NAMES, qt

WITNESSES = {
    "BB00014": 119,
    "BB00007": 764,
    "BB00022": 61,
    "BB00054": 23,
}
EXCLUDED = {*WITNESSES, "BB00421"}
KNOWN = {"BB00175", "BB00005", "BB00003", "BH00020"}
FORMULA = set("اسم باسم لاسم واسم وباسم فاسم فباسم".split())
COLORS = dict(
    white="ابيض بيضاء بيضه",
    yellow="اصفر صفراء صفره",
    green="اخضر خضراء خضره",
    red="احمر حمراء حمره",
)
PREFIXES = ("", "و", "ف", "ب", "وب", "فب", "ل", "ول")
COLOR_FORMS = {
    p + a + w: label
    for label, words in COLORS.items()
    for w in words.split()
    for a in ("", "ال")
    for p in PREFIXES
}
MARKERS = {
    "mnemonic": ("صراط علي حق",),
    "disconnected_letters": (
        "الحروف المقطعات",
        "حروف المقطعات",
        "اسماء المقطعات",
        "المقطعات",
        "حروف مقطعات",
        "حروف التهجي",
        "حروف الفواتح",
    ),
    "fourteen_letters": (
        "اربعه عشر حرفا",
        "اربعة عشر حرفا",
        "اربع عشرة من الحروف",
        "اربعة عشر من الحروف",
        "چهارده حرف",
    ),
    "seven_division": (
        "سبع",
        "السبع",
        "السبع من",
        "قسم",
        "قسمة",
        "القسمة",
        "مقسوم",
        "اقسم",
        "علي سبعة",
        "علي السبعة",
        "هفت يك",
        "تقسيم",
    ),
    "subtraction": (
        "طرح",
        "اطرح",
        "الطرح",
        "مطروح",
        "نقص",
        "انقص",
        "ناقص",
        "كسر",
        "اسقط",
        "الاسقاط",
    ),
    "multiplication": ("ضرب", "اضرب", "الضرب", "مضروب", "حاصل ضرب"),
    "fire": ("نار", "النار", "اتش"),
    "water": ("ماء", "الماء", "مياه", "المياه", "اب"),
    "air": ("هواء", "الهواء", "باد"),
    "earth": ("تراب", "التراب", "ارض", "الارض", "خاك"),
    "epithet": ("المتكبر", "متكبر"),
}
NOTE = (
    "All coordinates are 1-based joined-waw tokens within paragraphs or verses. "
    "Color and name orders count earliest completable subsequence per start and order, "
    "with total inclusive widths 40 or 60. Paragraph and book modes are independent. "
    "Pair distance is the difference of positions; a marker can be up to 120 positions "
    "from either member in the same record. Token matches include homographs. "
    "Numbers are surface-form candidates requiring reading; they are not quotations or attributions. "
    "No significance calculation was performed."
)


class Hits:
    def __init__(self, limit=8):
        self.limit = limit
        self.groups = {}

    def add(self, label, k, loc, detail=None):
        key = k[:2] if not k.startswith("Q.") else "Q"
        row = self.groups.setdefault(key, {}).setdefault(
            label, dict(count=0, records=set(), coordinates=[], _hash=sha256())
        )
        row["count"] += 1
        row["records"].add(k)
        item = [k, loc] if detail is None else [k, loc, detail]
        row["_hash"].update((repr(item) + "\n").encode())
        if len(row["coordinates"]) < self.limit or k in EXCLUDED | KNOWN:
            if len(row["coordinates"]) < self.limit * 4:
                row["coordinates"].append(item)

    def result(self):
        return {
            group: {
                label: dict(
                    count=r["count"],
                    records=len(r["records"]),
                    coordinates=r["coordinates"],
                    sha256=r["_hash"].hexdigest(),
                )
                for label, r in rows.items()
            }
            for group, rows in self.groups.items()
        }


def number_patterns(products):
    units = {
        1: "واحد|احد",
        2: "اثنان|اثنين|اثنا|اثني",
        3: TH,
        4: FO,
        5: "خمس[ةه]?",
        6: SIX,
        7: SEV,
        8: "ثماني?[ةه]?",
        9: NINE,
    }
    tens = {
        2: "عشر[يو]ن",
        3: "ثلا?ث[يو]ن",
        4: "اربع[يو]ن",
        5: "خمس[يو]ن",
        6: "ست[يو]ن",
        7: "سبع[يو]ن",
        8: "ثمان[يو]ن",
        9: "تسع[يو]ن",
    }
    pu = "يك دو سه چهار پنج شش هفت هشت نه".split()
    pt = "بيست سي چهل پنجاه شصت هفتاد هشتاد نود".split()
    ph = "صد دويست سيصد چهارصد پانصد ششصد هفتصد هشتصد نهصد".split()

    @lru_cache(maxsize=None)
    def arabic(n):
        th, tail = divmod(n, 1000)
        if th > 1:
            forms = [arabic(th) + A, cat(arabic(th), A)]
            if th == 2:
                forms.append("الف[اي]ن|الفا")
            return (
                grouped_number(either(*forms), arabic(tail // 100 * 100), arabic(tail % 100))
                if tail >= 100 and tail % 100
                else (both(either(*forms), arabic(tail)) if tail else either(*forms))
            )
        if th:
            return both(A, arabic(tail)) if tail else A
        h, tail = divmod(n, 100)
        if h:
            base = H if h == 1 else "م(?:ا|ئ|ا?ئ?)ت[اي]ن" if h == 2 else cat(units[h], H)
            return both(base, arabic(tail)) if tail else base
        t, u = divmod(n, 10)
        if t == 1:
            return cat(units[u], "عشر[ةه]?") if u else "عشر[ةه]?"
        if t:
            return both("(?:ال)?" + either(units[u]), "(?:ال)?" + tens[t]) if u else tens[t]
        return either(units[u])

    def persian(n):
        a, n = divmod(n, 1000)
        b, n = divmod(n, 100)
        small = (
            "ده يازده دوازده سيزده چهارده پانزده شانزده هفده هجده نوزده".split()[n - 10]
            if 10 <= n < 20
            else None
        )
        t, u = divmod(n, 10)
        return cat(
            *(
                x
                for x in (
                    (persian(a) + "هزار") if a else "",
                    ph[b - 1] if b else "",
                    small or (pt[t - 2] if t >= 2 else ""),
                    pu[u - 1] if u and not small else "",
                )
                if x
            )
        )

    return {
        n: re.compile(r"(?:[وفب]?ال|[وفب])?" + either(arabic(n), persian(n))) for n in products
    }


def exact_indexes(words):
    at = defaultdict(list)
    starts = defaultdict(list)
    for label, forms in MARKERS.items():
        for form in forms:
            parts = conjunctions(normalize(form)).split()
            for p in PREFIXES:
                starts[p + parts[0]].append((label, parts[1:]))
    for i, word in enumerate(words):
        for label, tail in starts.get(word, ()):
            if words[i + 1 : i + 1 + len(tail)] == tail:
                if not at[label] or at[label][-1] != i:
                    at[label].append(i)
    return at


def nearest(index, a, b, radius=120):
    off = bisect_right(index, a - radius - 1)
    return off < len(index) and index[off] <= b + radius


def orders(items, labels, widths, push, at):
    """Find one earliest completion for each indexed start, order, span and boundary."""
    position = defaultdict(list)
    for i, label in items:
        position[label].append(i)
    for order in sorted(set(permutations(labels))):
        for a in position[order[0]]:
            z = [a]
            for name in order[1:]:
                arr = position[name]
                p = bisect_right(arr, z[-1])
                if p == len(arr) or arr[p] - a >= max(widths):
                    break
                z.append(arr[p])
            if len(z) != 4:
                continue
            for width in widths:
                if z[-1] - a < width:
                    push(order, width, z, at(z[-1])[0] == at(a)[0])


@lru_cache(maxsize=None)
def variations(word):
    return tuple(
        (form, "article" if form.startswith("ال") else "bare", pref)
        for pref in PREFIXES
        if word.startswith(pref) and (form := word[len(pref) :]) and val(form) in FACTORS
    )


FACTORS = set(divisors(PRODUCT))
FIGURES = re.compile(r"(?<!\d)(?:\d{1,3}[٬,،\u2009 \u202f]\d{3}|\d+)(?!\d)")


def number_scan(folder, pats, hits):
    for k, para, raw in all_original(folder):
        for m in FIGURES.finditer(raw):
            value = int(re.sub(r"\D", "", m[0]))
            if value in pats:
                pos = len(conjunctions(normalize(raw[: m.start()])).split()) + 1
                hits.add("figure_" + str(value), k, [[para, pos]], m[0])
                yield k, para, pos, "figure_" + str(value)


NUMBER_START = re.compile(
    r"^[وفب]?(?:ال)?(?:واح|احد|اثن|ثلا?ث|اربع|خمس|ست|سبع|ثمان|تسع|عشر|ما|مئ|مء|مه|مة|الف|اف|الاف|الوف|يك|دو|سه|چه|پن|شش|هف|هش|نه|بيس|سي|چهل|شص|شس|نود|صد|هزا|ده|ياز|دوا|سيز|شان|هج|نوز)"
)


def written(words, pats):
    for i, t in enumerate(words):
        # A spelled number must start on a whole token and fit inside 10 tokens.
        if not NUMBER_START.match(t):
            continue
        s = t
        matches = {}
        for j in range(i, min(i + 10, len(words))):
            if j != i:
                s += words[j]
            for value, r in pats.items():
                if r.fullmatch(s):
                    matches[value] = j
        for value, j in matches.items():
            yield i, j, value


def is_formula(words, i):
    return i >= 2 and words[i - 2] in FORMULA and words[i - 1] == "الله"


def marker_labels(markers, a, b):
    return sorted(label for label, index in markers.items() if nearest(index, a, b))


def pairs(k, words, at, markers, hits):
    candidates = [(i, variations(w)) for i, w in enumerate(words) if variations(w)]
    works = set()
    for ii, (a, left) in enumerate(candidates):
        for jj in range(ii + 1, len(candidates)):
            b, right = candidates[jj]
            if b - a > 120:
                break
            formula = is_formula(words, a) and is_formula(words, b)
            for l, al, lp in left:
                x = val(l)
                for r, ar, rp in right:
                    y = val(r)
                    if x * y != PRODUCT or (not formula and {x, y} != {49, 99}):
                        continue
                    hitspec = [[l, r], [lp, rp]]
                    loc = [at(a), at(b)]
                    labels = marker_labels(markers, a, b)
                    order = f"{x}>{y}"
                    form = f"{al}>{ar}_" + ("prefixed" if lp or rp else "unprefixed")
                    if {x, y} == {49, 99}:
                        hits.add(order + "_" + form, k, loc, hitspec)
                        for label in labels:
                            hits.add(order + "_" + form + "_" + label, k, loc, hitspec)
                    if formula:
                        hits.add("formula_" + order + "_" + form, k, loc, hitspec)
                        for label in labels:
                            hits.add("formula_" + order + "_" + label, k, loc, hitspec)
    for i, w in enumerate(words):
        if is_formula(words, i) and w in (SECOND, V[0]):
            works.add(w)
    if works:
        for w in sorted(works):
            hits.add("work_formula_member_" + w, k, [])
    if len(works) == 2:
        hits.add("work_both_exact_formula_members", k, [])


def recovery(corpus):
    result = {}
    for group in ["BB", "BH"]:
        use = {k: words for k, words in corpus.items() if k.startswith(group)}
        for label, remove in chain(
            [("all", set()), ("leave_five_out", EXCLUDED)],
            ((k, {k}) for k in sorted(EXCLUDED)),
        ):
            items = sorted(set().union(*(v for k, v in use.items() if k not in remove)))
            values = defaultdict(list)
            for term in items:
                values[val(term)].append(term)
            targets = {}
            for q in range(684, 703):
                p = 7 * q
                solutions = [
                    [a, b]
                    for x in divisors(p)
                    if x * x <= p
                    for a in values[x]
                    for b in values[p // x]
                    if x != p // x or a <= b
                ]
                targets[str(q)] = {"count": len(solutions), "solutions": solutions}
            result[group + "_" + label] = {"types": len(items), "targets": targets}
    return result


def comparable_banks(cache, subsets):
    """Count positive divisors giving any 14-letter total, weighted by spelling types."""
    results = {}
    for key, words in banks(cache):
        freq = Counter(words.values())
        values = np.array(sorted(freq), dtype=np.int64)
        weights = np.array([freq[int(x)] for x in values], dtype=np.int64)
        spectrum = np.zeros(int(values[-1]) ** 2 + 1, dtype=np.int64)
        for i, (v, f) in enumerate(zip(values, weights)):
            spectrum[v * values[i:]] += f * weights[i:]
            spectrum[v * v] -= f * (f - 1) // 2
        by_total = {q: int(spectrum[q::q].sum()) for q in subsets}
        results[key] = {
            "spelling_types": len(words),
            "unordered_with_repeat": int(spectrum.sum()),
            "pair_divisor_count": sum(by_total.values()),
            "pair_divisor_set_count": sum(n * subsets[q] for q, n in by_total.items()),
            "target_693": by_total[693],
            "target_693_times_seven": int(spectrum[PRODUCT]) if len(spectrum) > PRODUCT else 0,
            "first_and_last_attainable_totals": [min(subsets), max(subsets)],
        }
        assert results[key]["unordered_with_repeat"] == len(words) * (len(words) + 1) // 2
    return results


def scan(args, pats, banks5):
    color_hits, name_hits, joint, pair_hits, phrase_hits, number_hits, formula_members = (
        Hits() for _ in range(7)
    )
    transfer = Hits()
    witness = {}
    coverage = defaultdict(Counter)
    after = {}
    ending = defaultdict(Counter)
    verses = quran(args.quran, "simple")
    for coordinate, tokens in verses.items():
        sura, verse = coordinate.split(".")
        if verse == "1" and sura not in {"1", "9"} and tokens[:4] == BASMALA.split():
            del tokens[:4]
    figures = defaultdict(list)
    for k, para, pos, label in number_scan(Path(args.collection), pats, number_hits):
        figures[k].append((para, pos, label))
    for k, words, ends, at in collected(
        chain(
            panels(args.local, args.ab, args.prayers),
            qt(verses),
        )
    ):
        group = "Q" if k.startswith("Q.") else k[:2]
        coverage[group].update(records=1, tokens=len(words), nonempty_paragraphs=len(ends))
        this_after = {
            w for i, w in enumerate(words) if w.startswith("ال") and is_formula(words, i)
        }
        if this_after:
            after[k] = this_after
            for i, w in enumerate(words):
                if w in (SECOND, V[0]) and is_formula(words, i):
                    tag = "included_work" if k in EXCLUDED else "outside_five_works"
                    formula_members.add(tag + "/" + w, k, [at(i)], words[i - 2])
        markers = exact_indexes(words)
        for start, stop, n in written(words, pats):
            if at(start)[0] == at(stop)[0]:
                number_hits.add(
                    f"words_{n}", k, [at(start), at(stop)], " ".join(words[start : stop + 1])
                )
                markers[f"words_{n}"].append(start)
        if k in figures:
            offsets = {at(i)[0]: i for i in [0, *ends[:-1]]}
            for p, pos, label in figures[k]:
                if p in offsets:
                    # Digits themselves are gone from the joined-token stream.
                    absolute = offsets[p] + pos - 1
                    if absolute < len(words) and at(absolute)[0] == p:
                        markers[label].append(absolute)
        for label in markers:
            markers[label] = sorted(set(markers[label]))
        pairs(k, words, at, markers, pair_hits)
        if k.startswith("BH"):
            t = [(i, w) for i, w in enumerate(words) if w in (SECOND, V[0])]
            for i, word in t:
                for tag in ("all", "formula") if is_formula(words, i) else ("all",):
                    transfer.add(tag + "_member_" + word, k, [at(i)])
                    for label in marker_labels(markers, i, i):
                        transfer.add(tag + "_member_" + word + "_" + label, k, [at(i)])
            for tag in ("all", "formula"):
                ordered = [(i, w) for i, w in t if tag == "all" or is_formula(words, i)]
                for left, right in [(V[0], SECOND), (SECOND, V[0])]:
                    l = [i for i, w in ordered if w == left]
                    r = [i for i, w in ordered if w == right]
                    order = left + ">" + right
                    for a in l:
                        p = bisect_right(r, a)
                        if p == len(r):
                            break
                        b = r[p]
                        transfer.add(tag + "_same_record_" + order, k, [at(a), at(b)])
                        if b - a <= 120:
                            transfer.add(tag + "_within120_" + order, k, [at(a), at(b)])
                        if b - a == (3 if tag == "formula" else 1):
                            transfer.add(tag + "_adjacent_" + order, k, [at(a), at(b)])
                        for marker in (
                            "disconnected_letters",
                            "fourteen_letters",
                            "water",
                            "air",
                        ):
                            index = markers.get(marker, [])
                            if index:
                                transfer.add(
                                    tag + "_record_" + order + "_" + marker, k, [at(a), at(b)]
                                )
                                if b - a <= 120 and nearest(index, a, b):
                                    transfer.add(
                                        tag + "_near_" + order + "_" + marker, k, [at(a), at(b)]
                                    )
                                    if (
                                        marker in {"water", "air"}
                                        and all(
                                            nearest(markers.get(s, []), a, b)
                                            for s in ("water", "air")
                                        )
                                        and marker == "water"
                                    ):
                                        transfer.add(
                                            tag + "_near_" + order + "_both_elements",
                                            k,
                                            [at(a), at(b)],
                                        )
            if k == "BH00020":
                witness[k] = {"exact_two_ya": [at(i) for i, w in t if w == V[0]]}

        color_items = [(i, COLOR_FORMS[w]) for i, w in enumerate(words) if w in COLOR_FORMS]
        color_positions = []
        color_runs = {}

        def save_colors(order, width, z, para):
            label = ">".join(order) + f"/{width}"
            color_runs[label, z[-1]] = z
            color_hits.add(label + "/book", k, list(map(at, z)))
            if para:
                color_hits.add(label + "/paragraph", k, list(map(at, z)))
            if width == 60 and order == tuple(COLORS):
                color_positions.append(z)

        orders(color_items, tuple(COLORS), (60,), save_colors, at)
        for (label, _), z in color_runs.items():
            color_hits.add(label + "/latest_start_per_end", k, list(map(at, z)))
        zitems = [(i, NAMES[w]) for i, w in enumerate(words) if w in NAMES]
        exact_items = [(i, w) for i, w in zitems if w == words[i]]
        for third in V:
            fixed = (FIRST, SECOND, third, FOURTH)

            def save_names(order, width, z, para, exact):
                label = third + "/" + ">".join(order) + f"/{width}"
                prefix = "exact/" if exact else "variants/"
                loc = list(map(at, z))
                detail = [words[i] for i in z]
                name_hits.add(prefix + label + "/book", k, loc, detail)
                if para:
                    name_hits.add(prefix + label + "/paragraph", k, loc, detail)
                if width == 60 and order == fixed and third != SECOND:
                    for colors in color_positions:
                        lo, hi = min(z[0], colors[0]), max(z[-1], colors[-1])
                        if hi - lo < 120:
                            joint.add(
                                prefix + third + "/within120",
                                k,
                                [loc, list(map(at, colors))],
                                hi - lo + 1,
                            )
                            if hi - lo < 60:
                                joint.add(
                                    prefix + third + "/within60",
                                    k,
                                    [loc, list(map(at, colors))],
                                    hi - lo + 1,
                                )
                if (
                    not exact
                    and width == 60
                    and order == fixed
                    and k in WITNESSES
                    and at(z[0])[0] == WITNESSES[k]
                ):
                    rec = witness.setdefault(k, {})
                    rec.setdefault("matching_name_runs", []).append(
                        {
                            "names": list(zip(loc, detail)),
                            "formula_first_tokens": [
                                words[i - 2 : i] if i >= 2 else [] for i in z
                            ],
                            "outside_names_local_markers": {
                                label: [
                                    at(j)
                                    for j in ms
                                    if z[0] - 120 <= j <= z[-1] + 120 and j not in z
                                ]
                                for label, ms in markers.items()
                                if label not in {"multiplication"}
                                and any(z[0] - 120 <= j <= z[-1] + 120 and j not in z for j in ms)
                            },
                        }
                    )

            orders(zitems, fixed, (40, 60), lambda *x: save_names(*x, False), at)
            orders(exact_items, fixed, (40, 60), lambda *x: save_names(*x, True), at)

        for i, w in enumerate(words):
            if len(w) == 5 and len(set(w)) == 5:
                letters = "".join(sorted(w))
                if letters in banks5:
                    is_end = (
                        i >= 3
                        and words[i - 3 : i] == ["صراط", "علي", "حق"]
                        and at(i - 3)[0] == at(i)[0]
                    )
                    ending[group + "_all"][w] += 1
                    if not is_end:
                        ending[group + "_exclude_every_exact_phrase"][w] += 1
                    else:
                        phrase_hits.add("matching_five_set", k, [at(i)], w)
                    if k not in EXCLUDED and not is_end:
                        ending[group + "_exclude_five_works_and_exact_phrase"][w] += 1
            if i >= 3 and words[i - 3 : i] == ["صراط", "علي", "حق"] and at(i - 3)[0] == at(i)[0]:
                phrase_hits.add("all_exact_phrase_followers", k, [at(i)], w)
        if k in {*WITNESSES, *KNOWN, "BB00421"}:
            rec = witness.setdefault(k, {})
            rec["whole_record_markers"] = {
                label: {"count": len(v), "first_positions": [at(i) for i in v[:8]]}
                for label, v in sorted(markers.items())
            }
            if k in WITNESSES:
                para = WITNESSES[k]
                rec["witness_paragraph_markers"] = {
                    label: [at(i) for i in v if at(i)[0] == para][:32]
                    for label, v in markers.items()
                    if any(at(i)[0] == para for i in v)
                }
    return dict(
        coverage=coverage,
        colors=color_hits.result(),
        names=name_hits.result(),
        joint_colors_names=joint.result(),
        pairs=pair_hits.result(),
        transfer=transfer.result(),
        continuation_counts=ending,
        phrase_coordinates=phrase_hits.result(),
        numbers=number_hits.result(),
        witness_records=witness,
        formula_member_positions=formula_members.result(),
        formula_recovery=recovery(after),
    )


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    for name in ("local", "ab", "prayers", "collection", "quran", "output"):
        parser.add_argument(name)
    args = parser.parse_args()
    subset = sums()[14]
    p = phrase(subset)
    attested = {val(q) for x in (FIRST, SECOND, FOURTH, *V) for q in (x, x[2:])}
    prior = json_load("seventh.json")
    products = {49, 99, 693, 4851, 973, 623}
    for q in prior["quartets"].values():
        products.update(q["first_pair"])
    pats = number_patterns(sorted(products))
    for n, t in [
        (99, "تسعة وتسعون"),
        (49, "التسع والاربعين"),
        (693, "ستمائة وثلاثة وتسعون"),
        (4851, "چهار هزار و هشتصد و پنجاه و يك"),
        (973, "تسعمائة وثلاثة وسبعون"),
        (623, "ستمائة وثلاثة وعشرون"),
    ]:
        assert pats[n].fullmatch(normalize(t).replace(" ", "")), (n, t)
    out = scan(args, pats, {"".join(sorted(t)) for t in p["five_sets"]})
    divisor_controls = comparable_banks(args.local, subset)
    for k, stats in divisor_controls.items():
        assert stats["target_693_times_seven"] == prior["banks"][k]["pairs_4851"]
    for group in ("BB", "BH"):
        all_books = out["formula_recovery"][group + "_all"]
        assert all_books["types"] == prior["banks"][group + "_after"]["types"]
        assert (
            all_books["targets"]["693"]["count"] == prior["banks"][group + "_after"]["pairs_4851"]
        )
    for k, para in WITNESSES.items():
        expected = [
            r
            for r in json_load("water-name.json")["candidate"]["BB"]["four"]
            if r[0] == k and r[4] and r[5] == 60
        ]
        found = out["witness_records"][k]["matching_name_runs"]
        for _, _, start, third, deltas, _, _ in expected:
            assert any(
                [a for a, _ in run["names"]] == [(para, start + d) for d in [0, *deltas]]
                for run in found
            ), (k, third)
    out.update(
        note=NOTE,
        tested_numbers=sorted(products),
        named_targets=GOALS,
        arithmetic=prior["quartets"],
        fourteen_letters=p,
        all_divisors_by_vocabulary=divisor_controls,
        factors=divisors(PRODUCT),
        hidden_value_tests={
            str(x): {str(y): ways(x * y, subset, attested) for y in (89, 99, 139)}
            for x in (49, 89, 99, 139)
        },
    )
    write(out, args.output)


def json_load(filename):
    import json

    return json.loads(Path(__file__).with_name(filename).read_text(encoding="utf-8"))


if __name__ == "__main__":
    main()
