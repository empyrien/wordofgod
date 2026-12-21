"""How often do the sums occur? All windows stay in one paragraph. No arbitrary letters."""

from collections import Counter, defaultdict
from itertools import chain
from hashlib import sha256
import re, sys
from pathlib import Path
from stage import normalize, read
from positions import val
from circle_text import joined, conjunctions, quran
from number_lookup import write
from number_words import all_original, raw_digits, both, H, CO
from paired import C1, C2, COMP
from two_totals import prefix, tracks, filtered, T, P

SPECIAL = {"BB00032", "BH00075", "BH02611"}
ORIGINAL = joined(C1 + C2)
MEASURE = joined(COMP)


def mentions(folder, proof=None):
    # Unanchored component matches are reviewed as candidates, not automatic assignments.
    forms = both(
        "(?:ا?لف[ا]?|هزار|يكهزار)",
        both(
            "(?:ما?[ئي]?ت[اي]ن|مات[اي]ن|دويست|دويصد|" + H + "[اي]ن)",
            "(?:" + both("اربع[هةا]?", "سبع[يو]ن") + "|هفتاد" + CO + "چهار)",
        ),
    )
    # Add a grouping with the two Arabic thousands/hundreds before the smaller figures.
    forms = (
        "(?:"
        + forms
        + "|"
        + both(
            both(
                "(?:ا?لف[ا]?|هزار|يكهزار)",
                "(?:ما?[ئي]?ت[اي]ن|مات[اي]ن|دويست|دويصد|" + H + "[اي]ن)",
            ),
            "(?:" + both("اربع[هةا]?", "سبع[يو]ن") + "|هفتاد" + CO + "چهار)",
        )
        + ")"
    )
    pat = re.compile(forms)
    for s in [
        "هزار و دویست و هفتاد و چهار",
        "ألف ومائتان وأربع وسبعون",
        "اربع وسبعين وماتين والف",
    ]:
        assert pat.fullmatch(joined(normalize(s))), s
    hits = []
    for k, i, r in all_original(folder):
        digit = bool(re.search(r"\d", r)) and T in raw_digits(r)
        if digit or any(s in r for s in ("هزار", "سبع", "اربع", "أربع", "هفت", "لف")):
            u = joined(normalize(r))
            m = pat.search(u)
            if m or digit:
                hits.append([k, i, "figures" if digit else "words"])
                if proof:
                    print(
                        "year",
                        k,
                        i,
                        r[:170] if not m else u[max(0, m.start() - 38) : m.end() + 38],
                        file=proof,
                    )
    return hits


def matches(x, target):
    # Sliding window on strictly positive values. Invalid tokens are barriers.
    total = 0
    left = 0
    for j, a in enumerate(x):
        if a <= 0:
            left = j + 1
            total = 0
            continue
        total += a
        while total > target:
            total -= x[left]
            left += 1
        if total == target:
            yield left, j + 1


def eligible(z):
    return [
        i for i, x in enumerate(z[:-2]) if x.startswith("و") and len(x) > 1 and z[i + 1] == "را"
    ] + (
        [len(z) - 2]
        if len(z) >= 2 and z[-2].startswith("و") and len(z[-2]) > 1 and z[-1] == "را"
        else []
    )


def phrase_frames(w):
    edges = eligible(w)
    for j, s in enumerate(w):
        if s != "را":
            continue
        stop = next((i for i in edges if i > j + 1), None)
        if stop:
            yield j + 1, stop


def frame_inference(k, n, w, proof):
    para = " ".join(w)
    folded = joined(para)
    if "بغيرحساب" not in folded:
        return []
    if "بميزانوحساب" not in folded and "قدرمعلوم" not in folded and "بميزانحساب" not in folded:
        return []
    familiar = MEASURE in folded
    limits = []
    for j, s in enumerate(w):
        if s == "بميزان":
            stop = next((p + 1 for p, a in enumerate(w) if a == "معين" and p > j), None)
            if stop and "بغيرحساب" not in "".join(w[j:stop]):
                limits.append((j, stop))
    if not limits:
        for i, j in phrase_frames(w):
            x = "".join(w[i:j])
            if "قدرمعلوم" in x or "بميزانوحساب" in x or "بميزانحساب" in x:
                limits.append((i, j))
    result = [[k, n, familiar, [[j + 1, s, val("".join(w[j:s]))] for j, s in limits]]]
    if proof:
        print("alternative", k, n, familiar, limits, para[:400], file=proof)
    return result


def searches(cache, extra, proof):
    coverage = defaultdict(Counter)
    hits = defaultdict(lambda: defaultdict(list))
    scopes = defaultdict(Counter)
    doubles = []
    special = []
    vocab = defaultdict(Counter)
    data = defaultdict(Counter)
    matches30 = defaultdict(lambda: defaultdict(set))
    lengths = [len(x) for x in COMP.split()]
    sources = chain(read(cache), read(extra))
    for k, n, t in sources:
        a = k[:2]
        z = conjunctions(t)
        w = z.split()
        x = [val(s) for s in w]
        coverage[a]["tokens"] += len(w)
        coverage[a]["unknown"] += sum(v < 0 for v in x)
        scopes_here = [a]
        if k in SPECIAL:
            scopes_here.append(k)
        if k == "BH02611" and n == 4:
            scopes_here.append(k + ".4")
        for u, v in zip(w, x):
            if v == 170:
                vocab[a][u] += 1
        for j, s in matches(x, T):
            y = w[j:s]
            query = "".join(y)
            pair = prefix(" ".join(y)) == P
            for key in scopes_here:
                hits[key][query].append(
                    (
                        k,
                        n,
                        j + 1,
                        len(y),
                        pair,
                        len(query) == 38
                        and 19 in (sum(map(len, y[:i])) for i in range(1, len(y))),
                    )
                )
            if pair:
                doubles.append(
                    [
                        k,
                        n,
                        j + 1,
                        len(y),
                        len(query),
                        "prayer"
                        if query == ORIGINAL
                        else "measure"
                        if query == MEASURE
                        else "other",
                    ]
                )
                if proof:
                    print("two", k, n, j + 1, " ".join(y), file=proof)
        unmerged = t.split()
        for j, s in matches(list(map(val, unmerged)), T):
            y = unmerged[j:s]
            scopes[a]["literal_total"] += 1
            if len(y) >= 2 and val(y[0]) + val(y[1]) == P:
                scopes[a]["literal_both"] += 1
                if proof:
                    print("literal", k, n, j + 1, " ".join(y), file=proof)
        if "حساب" in z:
            special.extend(frame_inference(k, n, w, proof))
        # Total and first-two distribution for ordinary seven-word windows.
        lens = list(map(len, w))
        inv = 0
        sx = 0
        ln = 0
        for j, v in enumerate(x):
            if v < 0:
                inv = j + 1
            sx += v
            ln += lens[j]
            if j >= 7:
                sx -= x[j - 7]
                ln -= lens[j - 7]
            start = j - 6
            if start < inv:
                continue
            early = x[start] + x[start + 1]
            flags = [a]
            if k == "BH02611":
                flags.append(k)
            if k == "BH02611" and n == 4:
                flags.append(k + ".4")
            if w[start] == "بميزان":
                flags.append(a + ".mizan")
            if w[start + 1] in ("وحساب", "حساب"):
                flags.append(a + ".hisab")
            if ln == 30:
                flags.append(a + ".30")
                if lens[start : j + 1] == lengths:
                    flags.append(a + ".lengths")
                if a == "BH":
                    data["all"][early, sx] += 1
                    if k != "BH02611":
                        data["other"][early, sx] += 1
                        matches30["other"][early, sx].add(
                            sha256(" ".join(w[start : j + 1]).encode()).digest()[:16]
                        )
            for label in flags:
                m = scopes[label]
                m["n"] += 1
                if sx == T:
                    m["total"] += 1
                if early == P:
                    m["prefix"] += 1
                if sx == T and early == P:
                    m["both"] += 1
        if "را" in w:
            for j, s in phrase_frames(w):
                phrase = " ".join(w[j:s])
                total = val(joined(phrase))
                first = prefix(phrase)
                if total < 0:
                    continue
                for suffix in ["frame"] + (["frame7"] if s - j == 7 else []):
                    lab = a + "." + suffix
                    scopes[lab]["n"] += 1
                    if total == T:
                        scopes[lab]["total"] += 1
                    if first == P:
                        scopes[lab]["prefix"] += 1
                    if total == T and first == P:
                        scopes[lab]["both"] += 1
                if joined(phrase).startswith("".join(COMP.split()[:-1])) and s - j == 7:
                    coverage[a]["forecast_slots"] += 1
                    if proof:
                        print("slot", k, n, j + 1, w[j:s], file=proof)

    def tally(items):
        return dict(
            n=len(items),
            occurrences=sum(len(v) for v in items.values()),
            by_length=dict(sorted(Counter(len(u) for u in items).items())),
            two=sum(any(t[-2] for t in ls) for ls in items.values()),
            by_words=dict(
                sorted(Counter(min(t[3] for t in ls) for ls in items.values()).items())
            ),
            hints={
                size: dict(
                    unique=sum(len(u) == size for u in items),
                    both=sum(len(u) == size and any(t[-2] for t in v) for u, v in items.items()),
                    ends=sum(len(u) == size and u[0] == q[0] and u[-1] == q[-1] for u in items),
                    ends_and_both=sum(
                        len(u) == size
                        and u[0] == q[0]
                        and u[-1] == q[-1]
                        and any(t[-2] for t in v)
                        for u, v in items.items()
                    ),
                )
                for size, q in [(30, MEASURE), (38, ORIGINAL)]
            },
            split=sum(any(t[-1] for t in v) for v in items.values()),
        )

    data["other_distinct"] = Counter({k: len(v) for k, v in matches30["other"].items()})
    return dict(
        coverage=coverage,
        searches={a: tally(v) for a, v in sorted(hits.items())},
        scopes=dict(sorted(scopes.items())),
        two=doubles,
        contrast=special,
        words170={a: [len(v), sum(v.values()), v["معين"]] for a, v in sorted(vocab.items())},
    ), data


def capacity(simple, data):
    # Enumerate all distinct seven-word keys of the observed length, no sampling error.
    q = quran(simple, "simple")
    out = {}
    for trim in [False, True]:
        bank = tracks(q, trim)
        for kind in ["end", "all"]:
            names = filtered(q, bank, kind)
            first = defaultdict(Counter)
            last = Counter()
            for s in names:
                v = val(joined(s))
                first[prefix(s)][v] += 1
                last[v] += 1

            def solve(p, t):
                return sum(n * last.get(t - v, 0) for v, n in first.get(p, {}).items())

            assert (
                solve(P, T)
                == {(False, "end"): 1, (False, "all"): 84, (True, "end"): 2, (True, "all"): 119}[
                    trim, kind
                ]
            )
            key = ("flexible_" if trim else "literal_") + kind
            out[key] = {}
            computed = {k: solve(*k) for k in data["all"]}
            for label, cnt in data.items():
                c = Counter()
                for pair, n in cnt.items():
                    candidates = computed[pair]
                    c["total"] += n
                    c["found"] += n * (candidates > 0)
                    c["unique"] += n * (candidates == 1)
                    c["at_most_ten_positive"] += n * (0 < candidates <= 10)
                    c["gives_target"] += n * (pair == (P, T))
                out[key][label] = c
    return out


if __name__ == "__main__":
    proof = open(sys.argv[6], "w", encoding="utf8") if len(sys.argv) > 6 else None
    result, inputs = searches(sys.argv[2], sys.argv[3], proof)
    result["capacity"] = capacity(sys.argv[4], inputs)
    result["mentions"] = mentions(Path(sys.argv[1]), proof)
    if proof:
        proof.close()
    write(result, sys.argv[5])
