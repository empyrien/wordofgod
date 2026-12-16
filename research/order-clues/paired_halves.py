"""Consecutive six-letter words, invocations and 120+120.
See paired-halves-plan.md. No masking claims. Counts by grammatical shape,
all possible initiators in the denominator even when not sensible Arabic.
"""

import sys, re
from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby, accumulate
from positions import val
from partners import ab
from end361 import panels
from number_lookup import write
from official_openings import parse
from circle_text import conjunctions
from stage import read
from balance_score import openiti

SRC = "لميلدولميولد"
SPEC = "وباقيا ببقائه"
KNOWN = {"BH00155", "AB03551"}
VERBS = "فانيا بانيا داعيا ناديا راضيا ساقيا ماضيا قاضيا".split()
NAMES = "غافر ساتر خالق واهب قاهر قادر عالم ذاكر راحم ساجد حاكم".split()


def prep(s):
    return "ب" + s[0] + s[2] + "ائه"


def moved(s):
    return s[0] + s[2] + "ا" + s[3]


def ed1(a, b):
    if len(a) == len(b):
        return sum(x != y for x, y in zip(a, b)) == 1
    if len(a) == len(b) + 1:
        return any(a[:i] + a[i + 1 :] == b for i in range(len(a)))
    return len(b) == len(a) + 1 and ed1(b, a)


def cls(k):
    return "Panj" if k == "BB00005" else k[:2]


def h(t):
    return sha256(t.encode()).hexdigest()[:12]


def get():
    return dict(
        counts=Counter(),
        inputs=set(),
        records=set(),
        correct_types=set(),
        correct_works=set(),
        successes=[],
        near=[],
        specific=defaultdict(Counter),
    )


def add(bucket, loc, word, out, expected, foils, special, env, trigger=True):
    n = bucket["counts"]
    n["opportunities"] += 1
    bucket["inputs"].add(word)
    bucket["records"].add(loc[0])
    if trigger:
        n["eligible_shape"] += 1
    if env:
        n["previous_cue"] += 1
    if word in special:
        bucket["specific"][word]["opportunities"] += 1
    exact = expected == out
    predicted = "".join(expected)
    actual = "".join(out)
    target = val(predicted)
    observed = val(actual)
    if target > 0 and observed > 0:
        delta = observed - target
        n["same_sum"] += int(delta == 0)
        n["one_to_five"] += int(1 <= abs(delta) <= 5)
    else:
        delta = None
    single = ed1(predicted, actual)
    n["one_edit"] += int(single)
    if exact:
        n["correct"] += 1
        n["correct_after_cue"] += int(env)
        if word in special:
            bucket["specific"][word]["correct"] += 1
        bucket["correct_types"].add(word)
        bucket["correct_works"].add(loc[0])
        bucket["successes"].append([*loc, word, *out])
    elif single or (delta is not None and abs(delta) <= 5):
        bucket["near"].append([*loc, word, " ".join(expected), h(" ".join(out)), delta, single])
    for tag, values in foils.items():
        n[tag + "_different"] += int(values != expected)
        n[tag] += int(out == values)
        n[tag + "_excluding_ties"] += int(out == values and values != expected)


def finish(d):
    for u in d.values():
        for v in u.values():
            for key in ("inputs", "records", "correct_types", "correct_works"):
                v[key] = len(v[key])
    return d


def first(b, k, p, w):
    for j, s in enumerate(w[:-1]):
        if len(s) == 6 and s.startswith("و"):
            label = "literal"
            x = s[1:]
        elif len(s) == 5:
            label = "no_waw"
            x = s
        else:
            continue
        if x[1] != "ا" or x[-2:] != "يا":
            continue
        a = x[0]
        c = x[2]
        y = prep(x)
        if val(y) > 0 and label == "literal":
            assert val(s) == val(y) == 18 + val(a) + val(c)
        incoming = w[j + 1]
        foils = {"suffix_k": ["ب" + a + c + "ائك"], "reverse": ["ب" + c + a + "ائه"]}
        for letter in "يوءؤ":
            foils["seat_" + letter] = [y.replace("ئ", letter)]
        prev = j >= 2 and w[j - 1].startswith("ب") and w[j - 2].endswith("ا")
        add(
            b[label][cls(k)],
            [k, p, j + 1],
            x,
            [incoming],
            [y],
            foils,
            VERBS + ["باقيا"],
            prev,
            incoming.startswith("ب"),
        )
        if k not in KNOWN:
            add(
                b[label + ".elsewhere"][cls(k)],
                [k, p, j + 1],
                x,
                [incoming],
                [y],
                {},
                VERBS + ["باقيا"],
                prev,
                incoming.startswith("ب"),
            )


def invocations(b, k, p, w, mode):
    # Check every occurrence, including internal cases, and both orientations.
    prev = -9
    recent = None
    for j in range(len(w) - 3):
        if w[j] != "يا":
            continue
        a = w[j + 1]
        if len(a) != 4:
            continue
        look = w[j + 2 : j + 4]
        for orient in (1, 2):
            if a[orient] != "ا" or a[3 - orient] == "ا":
                continue
            x, y, z = a[0], a[3 - orient], a[3]
            out = moved(a) if orient == 1 else x + "ا" + y + z
            check = ["يا", out]
            foils = {
                "same": ["يا", a],
                "initial": ["يا", "ا" + x + y + z],
                "final": ["يا", x + y + z + "ا"],
                "reverse": ["يا", z + y + "ا" + x],
            }
            tag = mode + (".direct" if orient == 1 else ".backward")
            # A preceding success may be followed by a new pair immediately or
            # after one word. The full name of the new pair is available.
            cue = j - prev in (4, 5)
            add(b[tag][cls(k)], [k, p, j + 1], a, look, check, foils, NAMES, cue, look[0] == "يا")
            if orient == 1:
                if look == check:
                    if cue:
                        b[tag][cls(k)].setdefault("chains", []).append(
                            [k, p, prev + 1, recent, j + 1, a]
                        )
                    recent = a
                    prev = j


def original(paths):
    for seq in (read(paths[0]), read(paths[1]), openiti(paths[2])):
        yield from seq


def tests(paths):
    b = defaultdict(lambda: defaultdict(get))
    a = defaultdict(lambda: defaultdict(get))
    for k, p, s in original(paths):
        w = conjunctions(s).split()
        first(a, k, p, w)
        if "يا" not in s:
            continue
        # Preserve the declared strict reading, inventory spacing, and a
        # sensitivity allowing attached يا before exactly four letters.
        invocations(b, k, p, w, "strict")
        invocations(b, k, p, s.split(), "raw")
        flex = re.sub(r"(?<!\S)يا(?=\S{4}(?:\s|$))", "يا ", s).split()
        invocations(b, k, p, flex, "split")
    return {"participles": finish(a), "invocations": finish(b)}


def bands(paths):
    # Same restrictions as the first pass. The weights are computed separately
    # for all three ways of treating the hamza on a seat and a literal yāʾ.
    tbl = defaultdict(lambda: defaultdict(Counter))
    sam = defaultdict(lambda: defaultdict(list))
    relevant = defaultdict(list)
    joins = []
    for k, grp in groupby(panels(*paths), key=lambda q: q[0]):
        au = k[:2]
        quoted = []
        mentioned = []
        pos = 0
        for _, p, w in grp:
            t = "".join(w)
            starts = list(accumulate(map(len, w), initial=0))
            flags = set(starts)
            before = dict(zip(starts, range(len(starts))))
            for m in re.finditer(r"لميلد(?:ولميولد)?|لميولد", t):
                quoted.append(
                    [pos + next(i for i, s in enumerate(starts) if s > m.start()) - 1, p, m[0]]
                )
            for m in re.finditer(r"باقيا(?:ببقا[ئءي]ه)?", t):
                mentioned.append(
                    [pos + next(i for i, s in enumerate(starts) if s > m.start()) - 1, p, m[0]]
                )
            pos += len(w)
            if "ببقائه" in w:
                for i in range(len(w) - 1):
                    if " ".join(w[i : i + 2]) == SPEC:
                        relevant[au].append([k, p, i + 1])
            nums = list(accumulate((ab.get(c, -100000) for c in t), initial=0))
            for i in starts[:-1]:
                if i + 12 not in flags:
                    continue
                u = nums[i + 6] - nums[i]
                v = nums[i + 12] - nums[i + 6]
                if not (0 < u < 205 and 0 < v < 205):
                    continue
                r = t[i : i + 6]
                s = t[i + 6 : i + 12]
                for seat in (0, 10, 1, 6):
                    x = (
                        u
                        + (seat - 10) * r.count("ئ")
                        + (seat - 6) * r.count("ؤ")
                        + (seat - 1) * r.count("ء")
                    )
                    y = (
                        v
                        + (seat - 10) * s.count("ئ")
                        + (seat - 6) * s.count("ؤ")
                        + (seat - 1) * s.count("ء")
                    )
                    if not seat:
                        x, y = u, v
                    if not (115 <= x <= 125 and 115 <= y <= 125):
                        continue
                    name = ("seat" + str(seat)) if seat else "written"
                    tag = str(x) + "," + str(y)
                    rec = tbl[au][name]
                    rec[tag] += 1
                    if x == y:
                        rec["equal"] += 1
                        rec["equal_other_than_identity"] += int(r != s)
                        if len(sam[au][name]) < 160:
                            sam[au][name].append(
                                [k, p, before[i] + 1, x, r == s, i + 6 in flags, h(r + s)]
                            )
                    if (u, v) == (120, 120) and x == y == 120 and r + s == SRC:
                        rec["verse"] += 1
        for x, i, phrase in quoted:
            for y, j, c in mentioned:
                if abs(x - y) <= 100:
                    joins.append([k, i, j, phrase, c, y - x])
    return {"grid": tbl, "same_examples": sam, "phrase": relevant, "within100": joins}


def run(paths, brl):
    assert prep("باقيا") == "ببقائه" and moved("حانن") == "حنان"
    verify = []
    for ids, u in parse(brl):
        for n, w in enumerate(u, 1):
            for j, s in enumerate(w):
                if " ".join(w[j : j + 2]) == SPEC:
                    verify.append([ids[n - 1] if len(ids) == len(u) else ids[0], n, j + 1])
    assert ["534037040", 7, 182] in verify
    return dict(
        note="Locations by normalized word, 1-based within paragraph. Groups BB and Panj disjoint in prediction counts. 'raw' retains isolated conjunctions. 'split' also detaches vocative from a four-letter form. Tests are over all eligible inputs. The extra cue is a preceding hit 4 or 5 positions back in the same row, or a preceding pair ending alif plus a word starting ba. The forecast on the current input still needs its first word. Bands are joined-waw whole windows, seats in {10,1,6} applied also to independent hamza and waw-seat. Main convention uses the individual written seat. Hashes use concatenated letters except that near records keep the gap between the two predicted words. Locations in the distance screen do not require word boundaries. Maximum 160 equal samples per group and role.",
        official=verify,
        **tests(paths),
        **bands(paths),
    )


if __name__ == "__main__":
    write(run(sys.argv[1:4], sys.argv[4]), sys.argv[5])
