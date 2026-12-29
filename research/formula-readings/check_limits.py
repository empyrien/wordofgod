"""Independent reproduction of both letter tests.
python3 -B research/formula-readings/check_limits.py RAW QURAN_JSON SIMPLE_CLEAN RESULTS
"""

import csv
import json
import sys
from bisect import bisect_right
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

RAW, JSON_EDITION, SIMPLE, OLD = map(Path, sys.argv[1:])
LETTERS = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
AB = dict(
    zip(
        LETTERS,
        [
            1,
            2,
            3,
            4,
            5,
            6,
            7,
            8,
            9,
            10,
            20,
            30,
            40,
            50,
            60,
            70,
            80,
            90,
            100,
            200,
            300,
            400,
            500,
            600,
            700,
            800,
            900,
            1000,
        ],
    )
)
QAB = AB | dict.fromkeys("أإآٱء", 1) | {"ى": 10, "ئ": 10, "ؤ": 6, "ة": 5}
RAB = AB | {"ء": 1, "ة": 5, "پ": 2, "چ": 3, "ژ": 7, "گ": 20, "ؤ": 6, "ئ": 10, "ٴ": 1}
FOLD = str.maketrans("أإآٱؤئءىة", "ااااويايه")
UNIT = "قلهواللهاحداللهالصمدلميلدولميولدولميكنلهكفوااحد"
OPEN = "بسماللهالرحمنالرحيم"
SPELLS = "الف باء جيم دال هاء واو زاي حاء طاء ياء كاف لام ميم نون سين عين فاء صاد قاف راء شين تاء ثاء خاء ذال ضاد ظاء غين".split()
NAMED = dict(zip(LETTERS, [sum(QAB[c] for c in x) for x in SPELLS]))


def fold(s):
    return s.translate(FOLD)


def verse_text(s):
    return ["".join(c for c in w if c in QAB) for w in s.split()]


def qurans():
    a = defaultdict(list)
    b = defaultdict(list)
    for sura in json.loads(JSON_EDITION.read_text()):
        for verse in sura["verses"]:
            a[sura["id"]].append(verse_text(verse["text"]))
    for line in SIMPLE.read_text().splitlines():
        if line[:1].isdigit():
            ch, v, s = line.split("|")
            tokens = s.split()
            if int(ch) not in (1, 9) and int(v) == 1:
                assert fold("".join(tokens[:4])) == OPEN
                tokens = tokens[4:]
            b[int(ch)].append(tokens)
    yield "json", a
    yield "simple", b


def table(name):
    with (OLD / (name + ".csv")).open() as f:
        return list(csv.DictReader(f))


def cap(s):
    return max((AB[c] for c in s), default=0)


def gather(words, mapping):
    return [sum(mapping[c] for c in w) for w in words], [cap(fold(w)) for w in words]


def checkhighest(edition, chapters):
    output = defaultdict(Counter)
    seen = defaultdict(set)
    bounds = Counter()
    chapters_a = []
    named = []
    ranges = []
    words_a = []
    names_a = []
    for ch, verses in chapters.items():
        words = [w for verse in verses for w in verse]
        vals, caps = gather(words, QAB)
        compact = fold("".join(words))
        offsets = [0]
        for verse in verses:
            offsets.append(offsets[-1] + len(verse))

        def record(i, j, highest, tail, number_q, total, scope):
            say = words[i] == "قل"
            keys = ["all"]
            if highest <= 100:
                keys += ["up_to_qaf"]
            if highest == 100:
                keys += ["qaf_max"]
                if number_q == 1:
                    keys += ["qaf_once"]
                if say:
                    keys += ["say_qaf"]
                    if tail <= 90:
                        keys += ["say_qaf_up_to_sad"]
                    if tail == 90:
                        keys += ["say_qaf_sad"]
            if total == 1002:
                keys += ["sum_1002"]
                if highest == 100:
                    keys += ["sum_1002_qaf"]
                    if say and tail == 90:
                        keys += ["sum_1002_both"]
            if (
                "sum_1002" in keys
                or "sum_1002_qaf" in keys
                or (scope == "verses" and "say_qaf" in keys)
            ):
                ranges.append(
                    (
                        edition,
                        scope,
                        ch,
                        i + 1,
                        j,
                        bisect_right(offsets, i),
                        bisect_right(offsets, j - 1),
                        int(say),
                        highest,
                        tail,
                        total,
                        number_q,
                    )
                )
            for k in keys:
                for place in ["begin", "any"] if i == 0 else ["any"]:
                    output[scope, place][k] += 1
                    seen[scope, place, k].add(ch)

        for row, i in enumerate(offsets[:-1]):
            hi = tail = q = total = 0
            for end in range(row + 1, len(offsets)):
                j = offsets[end]
                new = offsets[end - 1]
                hi = max(hi, max(caps[new:j]))
                tail = max(tail, max(caps[max(i + 1, new) : j], default=0))
                q += sum(fold(w).count("ق") for w in words[new:j])
                total += sum(vals[new:j])
                record(i, j, hi, tail, q, total, "verses")
        for i, j in exactspans(vals, 1002):
            record(
                i,
                j,
                max(caps[i:j]),
                max(caps[i + 1 : j], default=0),
                sum(fold(w).count("ق") for w in words[i:j]),
                1002,
                "words_at_1002",
            )
        hi = max(caps)
        bounds[hi] += 1
        rank = [x for x, v in AB.items() if hi == v][0]
        added = words if ch in (1, 9) else ["بسم", "الله", "الرحمن", "الرحيم"] + words
        chapters_a.append(
            (
                edition,
                ch,
                len(words),
                len(compact),
                sum(vals),
                hi,
                LETTERS.index(rank) + 1,
                compact.count(rank),
                int(words[0] == "قل"),
                max(caps[1:]),
                compact.count("ق"),
                compact.count("ص"),
                cap(fold("".join(added))),
                max(NAMED[c] for c in compact),
                max(NAMED[c] for c in fold("".join(words[1:]))),
            )
        )
        if ch == 112:
            cum = 0
            for z, (w, v, m) in enumerate(zip(words, vals, caps)):
                cum += v
                words_a.append(
                    (
                        edition,
                        z + 1,
                        bisect_right(offsets, z),
                        v,
                        cum,
                        m,
                        fold(w).count("ق"),
                        fold(w).count("ص"),
                    )
                )
            for term in ("الله", "احد", "الصمد", "هو"):
                names_a.append(
                    (
                        edition,
                        term,
                        " ".join(str(i + 1) for i, w in enumerate(words) if fold(w) == term),
                        sum(QAB[c] for c in term),
                        cap(term),
                        max(NAMED[c] for c in term),
                    )
                )
        if words[0] == "قل":
            named.append((ch, hi, max(caps[1:]), sum(vals)))
    for row in table("highest-summary"):
        if row["edition"] != edition:
            continue
        scope, place, k = row["units"], row["starts"], row["test"]
        assert (int(row["ranges"]), int(row["chapters"])) == (
            output[scope, place][k],
            len(seen[scope, place, k]),
        ), row
    prior = [
        tuple(int(v) if k != "edition" else v for k, v in row.items())
        for row in table("highest-chapters")
        if row["edition"] == edition
    ]
    assert chapters_a == prior
    for name, computed in [
        ("highest-ranges", ranges),
        ("highest-words", words_a),
        ("highest-names", names_a),
    ]:
        old = [
            tuple(str(v) for v in row.values()) for row in table(name) if row["edition"] == edition
        ]
        new = [tuple(str(v) for v in row) for row in computed]
        assert set(old) == set(new) and len(old) == len(new), (
            name,
            "difference",
            set(old) - set(new),
            set(new) - set(old),
        )
    thresholds = [
        (
            edition,
            i + 1,
            c,
            v,
            NAMED[c],
            bounds[v],
            sum(n for k, n in bounds.items() if k <= v),
            sum(m == v for _, m, _, _ in named),
        )
        for i, (c, v) in enumerate(AB.items())
    ]
    expected = [
        tuple(str(v) for v in row.values())
        for row in table("highest-thresholds")
        if row["edition"] == edition
    ]
    assert expected == [tuple(map(str, row)) for row in thresholds]
    print(edition, "highest distribution", sorted(bounds.items()), "chapters start قل", named)
    print(
        edition, "max name value 111 or lower chapters", [a[1] for a in chapters_a if a[-2] <= 111]
    )


def exactspans(values, target):
    i = 0
    total = 0
    for j, v in enumerate(values):
        if v <= 0:
            i = j + 1
            total = 0
            continue
        total += v
        while total > target:
            total -= values[i]
            i += 1
        if total == target:
            yield i, j + 1


def index_forms():
    forms = [""]
    vals = [-1]
    with (RAW / "forms-index.tsv").open() as f:
        for line in f:
            k, v, t = line.rstrip("\n").split("\t")
            assert int(k) == len(forms)
            actual = sum(RAB[c] for c in t) if all(c in RAB for c in t) else -1
            assert int(v) == actual
            vals.append(actual)
            forms.append(fold(t))
    return forms, vals


def records():
    for edition, chapters in qurans():
        for ch, verses in chapters.items():
            offsets = []
            start = 0
            for verse in verses:
                start += len(verse)
                offsets.append(start)
            words = [w for v in verses for w in v]
            yield (
                edition,
                f"Q{ch}",
                f"Q{ch}",
                "ar",
                offsets,
                list(map(fold, words)),
                [sum(QAB[c] for c in w) for w in words],
            )
    forms, vals = index_forms()
    with (RAW / "records.tsv").open() as f:
        for line in f:
            if line[:2] not in ("BB", "BH"):
                continue
            ident, fam, lang, _, n, *tail = line.split()
            n = int(n)
            boundaries = list(map(int, tail[:n]))
            wordids = list(map(int, tail[n + 1 :]))
            assert len(wordids) == int(tail[n])
            yield (
                ident[:2],
                ident,
                fam,
                lang,
                boundaries,
                [forms[x] for x in wordids],
                [vals[x] for x in wordids],
            )


def quote_spans(words):
    whole = "".join(words)
    at = {0: 0}
    j = 0
    for i, w in enumerate(words):
        j += len(w)
        at[j] = i + 1
    start = 0
    while True:
        pos = whole.find(UNIT, start)
        if pos < 0:
            break
        start = pos + 1
        end = pos + len(UNIT)
        if pos in at and end in at:
            yield at[pos], at[end], "exact"
        elif end in at and pos - 1 in at and whole[pos - 1] in "وف":
            yield at[pos - 1], at[end], "attached " + whole[pos - 1]
        elif end in at and pos - 2 in at and whole[pos - 2 : pos] == "وق":
            yield at[pos - 2], at[end], "attached " + whole[pos - 2 : pos]
        else:
            yield pos, end, "internal"


def checklimits():
    totals = defaultdict(Counter)
    docs = defaultdict(set)
    variants = defaultdict(set)
    dist = defaultdict(Counter)
    highest = defaultdict(list)
    positions = []
    quotations = []
    streams = []
    all_quote = []
    for panel, work, fam, lang, bounds, words, vals in records():

        def mark(label):
            totals[panel][label] += 1
            docs[panel, label].add(work)

        for i, j, kind in quote_spans(words):
            if kind == "internal":
                all_quote.append((panel, work, i, j, kind, None))
                continue
            all_quote.append((panel, work, i + 1, j, kind, sum(vals[i:j])))
            if kind != "exact":
                continue
            mark("quoted")
            if sum(vals[i:j]) == 1002:
                mark("quoted_sum")
            quotations.append(
                (
                    panel,
                    work,
                    fam,
                    i + 1,
                    j,
                    bisect_right(bounds, i) + 1,
                    j - i,
                    sum(vals[i:j]),
                    int(i >= 4 and "".join(words[i - 4 : i]) == OPEN),
                )
            )
        maxes = [max((RAB.get(c, 0) for c in w), default=0) for w in words]
        qs = [w.count("ق") for w in words]
        ss = [w.count("ص") for w in words]
        stream = []
        for i, j in exactspans(vals, 1002):
            mark("sum")
            if max(maxes[i:j]) > 100:
                continue
            mark("limit")
            if sum(qs[i:j]) == 0:
                continue
            mark("maximum")
            s = "".join(words[i:j])
            nq = sum(qs[i:j])
            ns = sum(ss[i:j])
            first = int(ns > 0 and s.index("ق") < s.index("ص"))
            positions.append(
                (
                    panel,
                    work,
                    fam,
                    lang,
                    bisect_right(bounds, i) + 1,
                    i + 1,
                    j,
                    len(s),
                    j - i,
                    nq,
                    ns,
                    first,
                    int(s == UNIT),
                    int(any(UNIT[n : n + 10] in s for n in range(len(UNIT) - 9))),
                    sha256(s.encode()).hexdigest(),
                )
            )
            if ns == 0:
                continue
            mark("double")
            if s == UNIT:
                mark("known")
            if nq == ns == 1:
                mark("once")
                if first:
                    mark("once_order")
            if first:
                mark("first_q")
            if len(s) >= 47:
                mark("long")
            if j < len(words):
                mark("with_next")
                stream.append(j + 1)
            highest[panel].append((work, i + 1, j, len(s), int(s == UNIT)))
        if stream:
            streams.append(
                (
                    panel,
                    work,
                    fam,
                    len(stream),
                    len(set(stream)),
                    int(len(stream) >= 24),
                    " ".join(map(str, stream)),
                )
            )
        # Enumerate only runs fully bounded by the ceiling and valid-word condition.
        begin = 0
        while begin < len(words):
            if vals[begin] <= 0 or maxes[begin] > 100:
                begin += 1
                continue
            end = begin
            while end < len(words) and vals[end] > 0 and maxes[end] <= 100:
                end += 1
            for i in range(begin, end):
                n = nq = ns = 0
                for j in range(i, end):
                    n += vals[j]
                    if n > 1102:
                        break
                    nq += qs[j]
                    ns += ss[j]
                    if n < 902 or not (nq and ns):
                        continue
                    s = "".join(words[i : j + 1])
                    dist[panel, n]["hits"] += 1
                    variants[panel, n, "all"].add(s)
                    if len(s) >= 47:
                        dist[panel, n]["long"] += 1
                        variants[panel, n, "long"].add(s)
            begin = end
    for row in table("limits-counts"):
        p, k = row["panel"], row["condition"]
        assert (totals[p][k], len(docs[p, k])) == (int(row["n"]), int(row["works"])), (
            row,
            totals[p][k],
            len(docs[p, k]),
        )
    for name, computed in [
        ("limits-positions", positions),
        ("limits-quotes", quotations),
        ("limits-streams", streams),
    ]:
        old = [tuple(str(v) for v in row.values()) for row in table(name)]
        new = [tuple(str(v) for v in row) for row in computed]
        assert set(old) == set(new) and len(old) == len(new), (
            name,
            "difference",
            set(old) - set(new),
            set(new) - set(old),
        )
    for p in totals:
        ranking = {
            n: (
                dist[p, n]["hits"],
                len(variants[p, n, "all"]),
                dist[p, n]["long"],
                len(variants[p, n, "long"]),
            )
            for n in range(902, 1103)
        }
        for row in table("limits-comparison"):
            if row["panel"] != p:
                continue
            n = int(row["total"])
            vals = ranking[n]
            ranks = [sum(others[i] >= v for others in ranking.values()) for i, v in enumerate(vals)]
            assert list(vals) + ranks == [int(x) for x in list(row.values())[2:]], (
                row,
                vals,
                ranks,
            )
        print(
            p,
            totals[p],
            "target counts",
            ranking[1002],
            "max followers",
            max([z[3] for z in streams if z[0] == p], default=0),
        )
    print("FULL QUOTES (including attached conjunction and internal matches)", all_quote)
    print("Two bounds at 1002", highest)


if __name__ == "__main__":
    for ed, chapters in qurans():
        checkhighest(ed, chapters)
    checklimits()

    # Second, broader definition: retrieve the unchanged middle and inspect up to
    # 15 chars on each side. This detects many orthographic and introductory variants.
    middle = "اللهالصمدلميلدولميولدولميكنله"
    needle = UNIT.index(middle)
    counts = Counter()
    for panel, w, f, l, bounds, words, vals in records():
        compact = "".join(words)
        offsets = [0]
        for word in words:
            offsets.append(offsets[-1] + len(word))
        at = 0
        while True:
            k = compact.find(middle, at)
            if k < 0:
                break
            at = k + 1
            # compare beginning (with and without explicit command) and ending
            start = k - needle
            left = compact[max(0, start) : k]
            right = compact[k + len(middle) : k + len(middle) + 15]
            i = bisect_right(offsets, max(0, start)) - 1
            if left.endswith("قلهواللهاحد") and right.startswith("كفوااحد"):
                tag = "exact compact"
            elif left.endswith("هواللهاحد") and right.startswith("كفوااحد"):
                tag = "omits command"
            else:
                tag = "middle/variant candidate"
            print(panel, w, bisect_right(bounds, i) + 1, i + 1, tag)
            counts[panel, tag] += 1
    print(counts)
    assert counts == Counter(
        {(k, "exact compact"): v for k, v in [("BB", 5), ("json", 1), ("simple", 1)]}
    )
