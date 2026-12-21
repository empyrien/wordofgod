"""Do consecutive amounts in the same unit yield a nearby named letter pair?
All table entries are lexical candidates. No machine parsing of alif/alf.
"""

from collections import Counter, defaultdict
from itertools import product
import re
import sys

from geometry import ABC, abjad
from sources import save, table, works

VALUES = {c: abjad(i) for i, c in enumerate(ABC)}
NAMES = "الف باء جيم دال هاء واو زاء حاء طاء ياء كاف لام ميم نون سين عين فاء صاد قاف راء شين تاء ثاء خاء ذال ضاد ظاء غين".split()
assert len(NAMES) == len(ABC)
LABELS = dict(zip(NAMES, ABC))
LABELS.update(زاي="ز", زين="ز")
# The main list uses full names. Short Arabic/Persian letter names
# without hamza can also be particles. Tabulate those separately.
SHORT = {k.rstrip("ء"): v for k, v in LABELS.items() if k.endswith("ء")}
NUMS = {
    1: "واحد واحدة واحده واحدا احد احدي يك يكي",
    2: "اثنان اثنين اثنتان اثنتين اثنتي اثني اثنا دو",
    3: "ثلاثة ثلاثه ثلاث ثلث ثلثة ثلثه سه",
    4: "اربع اربعة اربعه چهار",
    5: "خمس خمسة خمسه پنج",
    6: "ست ستة سته شش",
    7: "سبع سبعة سبعه هفت",
    8: "ثمان ثماني ثمانية ثمانيه هشت",
    9: "تسع تسعة تسعه نه",
    10: "عشر عشرة عشره ده",
    20: "عشرون عشرين بيست",
    30: "ثلاثون ثلاثين ثلثون ثلثين سي",
    40: "اربعون اربعين چهل",
    50: "خمسون خمسين پنجاه",
    60: "ستون ستين شصت",
    70: "سبعون سبعين هفتاد",
    80: "ثمانون ثمانين هشتاد",
    90: "تسعون تسعين نود",
    100: "مائة مائه مئة مئه مايه صد",
    200: "مائتان مائتين مئتان مئتين دويست",
    300: "سيصد",
    400: "چهارصد",
    500: "پانصد",
    600: "ششصد",
    700: "هفتصد",
    800: "هشتصد",
    900: "نهصد",
    1000: "الف الفا هزار",
}
for num in range(3, 10):
    for unit in NUMS[num].split():
        if unit.startswith(("ث", "ا", "خ", "س", "ت")) and not unit.endswith(("ة", "ه")):
            NUMS[num * 100] += " " + " ".join(
                unit + suffix for suffix in ("مائة", "مائه", "مئة", "مئه")
            )
QUANT = {token: n for n, group in NUMS.items() for token in group.split()}
assert set(QUANT.values()) == set(VALUES.values())
STEPS = re.compile(
    r"^[وفبلك]?(?:ال|ل)?(?:خطو[هة]|خطوات|خطوتي|خطوتين|گام|گامي|گامها)(?:ه|ي|ها|ك|كم|نا|ان|هم|ا)?$"
)
EXPLICIT = re.compile(r"ضرب|مضروب|يضرب|اضرب|ضارب|مضرب|قسمة|مقسوم|تقسيم|حاصل")


def token_forms(items):
    return {p + word: v for word, v in items.items() for p in ("", "و", "ف")}


NUMWORD = token_forms(QUANT)


def letter_forms(short):
    lut = LABELS | SHORT if short else LABELS
    return {
        p + a + s: (g, bool(a))
        for s, g in lut.items()
        for p in ("", "و", "ف", "ب", "ل", "وب", "فب")
        for a in ("", "ال")
    }


FORMS = letter_forms(True)
LONG = letter_forms(False)


def pairs(w):
    """Require joined or standalone waw, but not a bare repeated token."""
    for i, token in enumerate(w[:-1]):
        if token not in FORMS:
            continue
        a, art1 = FORMS[token]
        j = i + 1
        if w[j] == "و":
            j += 1
            if j == len(w):
                continue
            tail = w[j]
        elif w[j].startswith("و") and len(w[j]) > 1:
            tail = w[j][1:]
        else:
            continue
        base = tail.removeprefix("ال")
        if base not in LABELS and base not in SHORT:
            continue
        b = (LABELS | SHORT)[base]
        typ = "definite" if art1 and tail.startswith("ال") else "full"
        if base in SHORT or token not in LONG:
            typ = "short"
        yield i, j, a + b, typ


def match(m, n, pair):
    a, b = map(VALUES.get, pair)
    return [
        z
        for z, yes in (
            ("product", m == a * b and n == a),
            ("product_letters_reversed", m == a * b and n == b),
            ("product_measures_reversed", n == a * b and m == a),
            ("both_reversed", n == a * b and m == b),
            ("sum", m == a + b and n == a),
            ("sum_other", m == a + b and n == b),
            ("difference", m == abs(a - b) and n == a),
            ("difference_other", m == abs(a - b) and n == b),
        )
        if yes
    ]


def find_joins(w, pair_rows, quantities):
    """Latest two per same following token. A whole-work sensitivity may
    have many opportunities, so update histories as each pair arrives."""
    memory = defaultdict(list)
    next_n = 0
    for i, j, pair, typ in pair_rows:
        while next_n < len(quantities) and quantities[next_n][0] + 1 < i:
            p, m = quantities[next_n]
            memory[w[p + 1]].append((p, m))
            next_n += 1
        for unit, history in memory.items():
            if len(history) < 2:
                continue
            (p, m), (q, n) = history[-2:]
            narrow = i - p <= 2000 and i - q <= 500
            yield (p, q, i, j, m, n, pair, typ, unit, int(narrow), match(m, n, pair))


def main(collection, extra):
    freq = defaultdict(Counter)
    candidates = Counter()
    matches = Counter()
    closings, hits, evidence, steps, all_pairs, check, words = [], [], [], [], [], [], []
    actual_units = defaultdict(set)
    allunits = defaultdict(set)
    for x in works(collection, extra):
        w, who = x.w, x.author
        pp = list(pairs(w))
        quantities = [(i, NUMWORD[t]) for i, t in enumerate(w[:-1]) if t in NUMWORD]
        for i, t in enumerate(w):
            if STEPS.fullmatch(t):
                prev = w[i - 1] if i else "-"
                steps.append(
                    [
                        x.key,
                        x.loc(i),
                        prev,
                        t,
                        NUMWORD.get(prev, ""),
                        int(prev in ("اول", "الاولي", "الاول", "نخستين")),
                        int(
                            any(
                                v in ("ازيد", "اقل", "تقريبا", "تقريب", "نحو")
                                for v in w[max(i - 4, 0) : i + 6]
                            )
                        ),
                    ]
                )
        for i, j, pair, typ in pp:
            prefix = w[i - 1] if i else ""
            hukm = prefix in ("حكم", "الحكم", "وحكم", "فحكم", "بحكم")
            freq[who + "/" + typ][pair] += 1
            if pair.startswith("ك") or hukm:
                closings.append([x.key, x.loc(i), x.loc(j), pair, typ, int(hukm), prefix])
            if typ == "definite" or x.key in ("BH00058", "BH00071", "BH01536"):
                all_pairs.append((x.key, x.loc(i), x.loc(j), pair, typ))
            if pair in ("كن", "نك") and typ != "short":
                lo, hi = max(0, i - 100), min(len(w), j + 101)
                nums = [(n, w[n]) for n in range(lo, hi) if NUMWORD.get(w[n]) in (20, 50, 70, 1000)]
                op = [(n, w[n]) for n in range(lo, hi) if EXPLICIT.search(w[n])]
                if nums or op:

                    def term(ls):
                        return " ".join(x.loc(p) + "=" + t for p, t in ls)

                    evidence.append([x.key, x.loc(i), pair, term(nums), term(op)])
        # Independent of the letter-pair grammar: any order for 20 and 50.
        n = [(j, m) for j, m in quantities if m in (20, 50)]
        for (j, m), (k, y) in zip(n, n[1:]):
            if k - j <= 100 and m != y:
                scope = w[max(0, j - 100) : k + 101]
                words.append(
                    [
                        x.key,
                        x.loc(j),
                        x.loc(k),
                        m,
                        y,
                        int(any(NUMWORD.get(t) == 1000 for t in scope)),
                        int(any(EXPLICIT.search(t) for t in scope)),
                    ]
                )
        for p, q, i, j, m, n, pair, typ, unit, narrow, flags in find_joins(w, pp, quantities):
            for label in ("work", "near") if narrow else ("work",):
                key = "/".join((who, typ, label))
                candidates[key] += 1
                allunits[key].add(x.key)
                for tag in flags:
                    matches[key + "/" + tag] += 1
                    actual_units[key + "/" + tag].add(x.key)
            row = [
                x.key,
                x.loc(p),
                x.loc(q),
                x.loc(i),
                x.loc(j),
                m,
                n,
                pair,
                typ,
                unit,
                i - p,
                i - q,
                narrow,
                " ".join(flags),
            ]
            if flags:
                hits.append(row)
            if narrow or x.key in ("BH00058", "BH00071", "BH01536"):
                check.append(row)
    heads = "id count1 count2 letter1 letter2 first later pair type next_word gap1 gap2 near fits"
    table("amount-hits.csv", heads, hits)
    table("amount-candidates.csv", heads, check)
    table("steps.csv", "id position previous step value ordinal broad_approx", steps)
    table("kaf.csv", "id first second pair type after_hukm previous", closings)
    table("arithmetic.csv", "id position pair terms operators", evidence)
    table("twenty-fifty.csv", "id a b first second thousand operator", words)
    table("definite.csv", "id a b pair type", all_pairs)
    terms = {}
    for target in (1000,):
        terms[target] = [
            [a + b, VALUES[a], VALUES[b]]
            for a, b in product(ABC, repeat=2)
            if VALUES[a] * VALUES[b] == target
        ]
    # Preserve every nonzero flag. Unlisted tests have zero hits.
    save(
        "amounts.json",
        dict(
            counts=candidates,
            works={k: len(v) for k, v in allunits.items()},
            matches=matches,
            hit_works={k: len(v) for k, v in actual_units.items()},
            by_pair=freq,
            products=terms,
        ),
    )
    print(len(hits), len(check), len(steps), len(closings), len(all_pairs), len(evidence), len(words))


if __name__ == "__main__":
    main(*sys.argv[1:])
