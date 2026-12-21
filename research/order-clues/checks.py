"""Small rule checks and an optional independent recount of the four-word flanks."""

from collections import Counter, defaultdict
from itertools import combinations, permutations
from pathlib import Path
import json, sys
from struct import Struct
from tempfile import TemporaryDirectory
from hashlib import sha256

from stage import read
from positions import val, screen
from exchange import difference, EXCLUDE, encode, groups, observe
from choice import predict, majority
from twins import lookup, load, profile
from reproduce import FROZEN

HERE = Path(__file__).resolve().parent


def saved(file):
    return json.loads((HERE / (file + ".json")).read_text(encoding="utf8"))


def basic():
    for file, h in FROZEN.items():
        assert sha256((HERE / file).read_bytes()).hexdigest() == h
    names = ["عليمحمد", "حسينعلي"]
    assert list(map(screen, names + ["علينبيل", "محمد"])) == ["عدم", "حين", "علن", None]
    pairs = [
        tuple("".join(n[i - 1] for i in a) for n in names) for a in permutations(range(1, 8), 3)
    ]
    assert len(pairs) == 210 and pairs.count(("عدم", "حين")) == 1
    assert [val(x) for x in ["محمد", "نبيل", "هو", "علي", "عدم", "حين", "باب", "ظهور"]] == [
        92,
        92,
        11,
        110,
        114,
        68,
        5,
        1111,
    ]
    assert difference("محمد", "نبيل") == difference("النبيل", "المحمد") == EXCLUDE
    assert difference("علمه", "مننه") == difference("المنان", "العلام") != EXCLUDE
    assert difference("ه", "ة") == ((), ())
    assert majority(["محمد", "نبيل"]) == "نبيل"
    demo = [
        dict(pin="BH1", answer="محمد", right=["هو", "علي"]),
        dict(pin="BH2", answer="نبيل", right=["اي", "علي"]),
    ]
    assert predict(demo, demo[0], "right")["call"] == "محمد"
    assert predict(demo, demo[0], "values")["fallback"]  # هو and اي both give eleven
    assert predict(demo, dict(right=[]), "right")["fallback"]
    rows = load()
    assert profile(rows[17]) == profile(rows[70]) == (141, 140, 141, 141, 150)
    table, classes = lookup(rows)
    assert Counter(map(len, classes.values())) == {1: 307, 2: 22, 3: 2, 4: 1}
    assert len(table["new"]) == 84
    assert table == saved("twin-calls")["dictionary"]
    assert {17, 70, 31, 34}.isdisjoint(i for _, a, b, _ in table["new"].values() for i in [a, b])
    assert len(saved("twin-scores")["new2"]["primary_or_correct"]) == 60
    assert saved("choice-scores")["primary"]["n"] == 11


def fixture():
    with TemporaryDirectory() as d:
        path = Path(d) / "toy.tsv"

        def line(k, i, t):
            return f"BH{k:05d}\t{i}\t{t}\n"

        def frame(t):
            return "هذا في كل يوم " + t + " و كل يوم جيد"

        path.write_text(
            line(1, 1, frame("محمد"))
            + line(1, 2, frame("نبيل"))
            + line(1, 3, frame("محمد"))
            + line(2, 1, frame("محمد"))
            + line(3, 1, frame("محمد"))
            + line(3, 2, frame("م"))
            + line(4, 1, "هذا في كل يوم")
            + line(4, 2, "بديع و كل يوم جيد")
            + line(5, 1, frame("محمد").replace("يوم", "ليلة"))
            + line(5, 2, frame("نبيل").replace("يوم", "ليلة")),
            encoding="utf8",
        )
        counts, remaining, hits = observe(groups(encode(path, "BH"), 4), True)
        assert counts["word_pairs"] == counts["distinct_contexts"] == 1
        assert counts["counts"]["known_context_pairs"] == 1
        assert counts["matches"][0]["entries"][0]["example"] == (
            ("BH00002", 1, 5),
            ("BH00001", 2, 5),
        )
        assert remaining == hits == set()


# Deliberately repeat the weight definition here. No rolling hash, NumPy grouping,
# project glyph indices, or difference helper in the independent corpus recount.
LETTERS = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
MASS = dict(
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
ALIAS = str.maketrans("ءةپچژگؤئ", "اهبجزكوي")


def alt_delta(a, b):
    left, right = Counter(a.translate(ALIAS)), Counter(b.translate(ALIAS))
    return tuple(
        sorted(
            [
                "".join(sorted((left - right).elements())),
                "".join(sorted((right - left).elements())),
            ]
        )
    )


def total(word):
    return sum(MASS[g] for g in word.translate(ALIAS))


def recount(path, author):
    pack = Struct("<8I").pack
    dictionary = {}
    first = {}
    repeats = defaultdict(set)
    for k, _, t in read(path):
        if k[:2] != author:
            continue
        words = t.split()
        ids = [dictionary.setdefault(word, len(dictionary)) for word in words]
        key_prefix = int(k[2:]) << 32
        for i in range(4, len(words) - 4):
            if len(words[i]) < 2:
                continue
            key = pack(*ids[i - 4 : i], *ids[i + 1 : i + 5])
            item = key_prefix + ids[i]
            base = first.setdefault(key, item)
            if base != item:
                repeats[key].add(item)
    lex = list(dictionary)
    all_pairs = set()
    equal_pairs = Counter()
    unique = set()
    matches = set()
    contexts = 0
    comparisons = 0
    for key, entries in repeats.items():
        entries.add(first[key])
        sources = defaultdict(set)
        for e in entries:
            w = lex[e % (1 << 32)]
            if all(c in MASS for c in w.translate(ALIAS)):
                sources[w].add(e >> 32)
        usable = False
        for a, b in combinations(sorted(sources), 2):
            if len(a) != len(b) or len(sources[a] | sources[b]) < 2:
                continue
            diff = alt_delta(a, b)
            if not diff[0]:
                continue
            all_pairs.add((a, b))
            comparisons += 1
            usable = True
            unique.add(diff)
            if total(a) == total(b):
                matches.add(diff)
                equal_pairs[a, b] += 1
        contexts += int(usable)
    expected = saved("exchange")[author]["4"]
    assert comparisons == expected["counts"]["eligible_context_pairs"]
    assert contexts == expected["distinct_contexts"]
    assert len(all_pairs) == expected["word_pairs"]
    assert len(unique) == expected["differences_all"]
    excluded = {alt_delta("محمد", "نبيل")}
    assert len(unique - excluded) == expected["differences_without_known"]
    assert len(matches - excluded) == expected["equal_without_known"]
    assert equal_pairs == {
        tuple(e["words"]): e["contexts"] for d in expected["matches"] for e in d["entries"]
    }
    print(
        author,
        contexts,
        "contexts,",
        len(unique - excluded),
        "differences,",
        len(matches - excluded),
        "equal after removal",
        flush=True,
    )


def cadence_checks():
    from math import comb
    from cadence import distribution

    # Validate the exact randomization calculation by brute force for small problems.
    for a, b, c in [(0, 0, 0), (1, 3, 1), (4, 2, 2), (3, 0, 2)]:
        w = "x" * a + "y" * b + "?" * c
        for i in range(len(w) + 1):
            brute = Counter(
                sum(v == ("x" if j in s else "y") for j, v in enumerate(w))
                for s in combinations(range(len(w)), i)
            )
            assert distribution(a, b, c, i) == brute
    first_call = saved("cadence-scores")["forced"]["BH"]["A"]["first"]
    assert first_call["ratio"] == "1/" + str(comb(39, 6))
    assert first_call["correct"] == 34 and first_call["best_constant"] == 28
    assert val("العلام") == val("المنان") == 172
    assert val("الجواد") == val("الوهاب") == 45
    assert val("العلام") + val("ل") != val("المنان") + val("ن")
    later = saved("other-scores")
    assert all(
        r[-2] == r[7] for r in later["actual"] if r[0].startswith("BH") and r[5].endswith("-172")
    )
    assert later["tests"]["BH"]["3-172"]["first"]["ratio"] == "3/406"


def direct_regex(cache):
    import re

    # Independent statement of the two productive contexts. Anchor a known surface
    # cue and permit at most one separate waw, using lookahead for overlapping calls.
    pattern = re.compile(
        r"(?=(?<!\S)(\S*(?:ام|ان)) (?:و )?((?:و?انك انت)|(?:و?انه هو)) المقتدر العزيز (\S+))"
    )
    locations = []
    reported = saved("other-scores")["actual"]
    excluded = set(saved("cadence-calls")["excluded"])
    for k, n, t in read(cache):
        if not k.startswith("BH") or k in excluded:
            continue
        for m in pattern.finditer(t):
            cue, formula, word = m.groups()
            pos = 1 + t.count(" ", 0, m.start(3))
            locations.append((k, n, pos, cue, formula.split()[0], word))
    official = [
        tuple(r[:5] + [r[-1]])
        for r in reported
        if r[0].startswith("BH") and r[5].endswith("-172")
    ]
    assert sorted(locations) == sorted(official)
    print(
        "All",
        len(locations),
        "two-name contexts and exceptions independently matched",
        flush=True,
    )


if __name__ == "__main__":
    if not __debug__:
        raise SystemExit("Run without -O to enable checks")
    if len(sys.argv) not in (1, 3):
        raise SystemExit("checks.py [original.tsv commentary.tsv]")
    basic()
    fixture()
    cadence_checks()
    print("Rule checks passed", flush=True)
    if len(sys.argv) == 3:
        direct_regex(sys.argv[1])
        for a in ("BB", "BH", "AB"):
            recount(sys.argv[1 if a != "AB" else 2], a)
