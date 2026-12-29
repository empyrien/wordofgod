"""Frozen inclusive-form search. BB, BH and AB.
python3 -B /path/inclusive_form.py RAW COLLECTION OUT PRIVATE
Stdlib only. Release only coordinates, context hashes and aggregate outcomes.
"""

import csv
import json
import random
import re
import sys
import tarfile
import unicodedata
from collections import Counter, defaultdict
from hashlib import sha256
from pathlib import Path

AUTHORS = ("BB", "BH", "AB")
EXCLUDED = {
    ("BB00001", 576),
    ("BB00005", 1150),
    ("BB00054", 23),
    ("BB00677", 40),
    ("BB00001", 575),
    ("BB00289", 11),
    ("BB00014", 52),
    ("BB00005", 1422),
    ("BB00001", 1120),
}
PREFIX = r"[وف]?(?:[بكل]?(?:ال)?|لل)"
FIRST = re.compile(
    PREFIX
    + r"(?:حقيق(?:ت|ة|ه|ات)|هيكل|كلم(?:ة|ه|ت|ات)|كل|اسم|مقام|رتب(?:ة|ه|ت|ات)|جامع(?:ة|ه|ت|ات)?|صور(?:ة|ه|ت|ات)|نفس|امر)"
)
SECOND = re.compile(PREFIX + r"(?:جمع|جامع(?:ة|ه|ت|ات)?|كل)")
BROAD = re.compile(PREFIX + r"(?:اجتمع|تجمع|يجتمع|مجتمع|مجموع|تذوت|گردامد)")
ADD = re.compile(
    r"[وف]?(?:زاد|ازداد|ازدادت|زادت|يزيد|تزيد|اضاف|اضيف|يضاف|افزود|افزوده|افزودند|افزايد|زد|زده|زدند)"
)
ONE = re.compile(PREFIX + r"(?:واحد(?:ة|ه|ا)?|احد|احدى|يك|يكي)")
FOLD = str.maketrans("آأإٱیکىۀ", "اااايكيه")
SMALL_AR = {
    1: "احد احدي واحد واحده واحدة واحدا",
    2: "اثنا اثني اثنان اثنين اثنتا اثنتي اثنتان اثنتين اثن اثنت",
    3: "ثلاث ثلاثة ثلاثه ثلث ثلثة ثلثه",
    4: "اربع اربعة اربعه",
    5: "خمس خمسة خمسه",
    6: "ست ستة سته",
    7: "سبع سبعة سبعه",
    8: "ثمان ثماني ثمانيه ثمانية ثمن ثمنيه ثمنية",
    9: "تسع تسعة تسعه",
    10: "عشر عشرة عشره عشرا",
}
SMALL_FA = (
    "يك دو سه چهار پنج شش هفت هشت نه ده يازده دوازده سيزده چهارده پانزده شانزده هفده هجده نوزده"
).split()
TENS_AR = "عشرون عشرين ثلاثون ثلاثين ثلثون ثلثين اربعون اربعين خمسون خمسين ستون ستين سبعون سبعين ثمانون ثمانين تسعون تسعين".split()
LARGE_FA = "بيست سي چهل پنجاه شصت هفتاد هشتاد نود صد دويست سيصد چهارصد پانصد ششصد هفتصد هشتصد نهصد هزار ميليون".split()
HUNDREDS = "مائة مائه مءة مءه مئة مئه ماية مايه مائتين مائتان مئتين مئتان الف الفان الفين الاف مليون مليونين".split()
LARGE = set(TENS_AR + LARGE_FA + HUNDREDS)
BASE = {}
for num, forms in SMALL_AR.items():
    for token in forms.split():
        BASE[token] = num
for num, token in enumerate(SMALL_FA, 1):
    BASE[token] = num
TEENS = {
    k + a: v + 10
    for k, v in BASE.items()
    if k in " ".join(SMALL_AR.values()).split() and v < 10
    for a in ("عشر", "عشرة", "عشره", "عشرا")
}
TEEN_TAIL = {"عشر", "عشرة", "عشره", "عشرا"}


# Definite articles and a conjunction may attach. One unambiguous attached
# Arabic preposition, or the common attached Persian به, is permitted.
def core(w):
    for pre in (
        "وبال",
        "فبال",
        "وال",
        "فال",
        "بال",
        "كال",
        "لل",
        "ال",
        "وبه",
        "وب",
        "فب",
        "به",
        "و",
        "ف",
        "ب",
    ):
        if w.startswith(pre) and w[len(pre) :] in BASE.keys() | TEENS.keys() | LARGE:
            return w[len(pre) :]
    return w


def tokenize(text):
    chars = []
    for char in unicodedata.normalize("NFKC", text).translate(FOLD):
        if unicodedata.category(char).startswith("M") or char in "ـ\u200c\u200d":
            continue
        chars.append(char if char.isalpha() and "ARABIC" in unicodedata.name(char, "") else " ")
    return "".join(chars).split()


def restored(paragraphs):
    words, pmap, normal, coord, stops = [], [], [], [], []
    for number, para in enumerate(paragraphs, 1):
        for segment in re.split(r"(\d+)", para):
            if segment.isdecimal():
                words.append(segment)
                pmap.append(number)
                coord.append((len(normal), 1))
            else:
                for word in tokenize(segment):
                    words.append(word)
                    pmap.append(number)
                    normal.append(word)
                    coord.append((len(normal), 0))
        stops.append(len(normal))
    return words, pmap, normal, coord, stops


def archive_records(collection, raw):
    # The prepared revision and collection snapshot must agree; archive bytes
    # are also independently hashed before reading. Do not use any catalogue's
    # text exclusions: prepared records are the explicit inclusion list.
    snap = json.loads(
        (Path(__file__).resolve().parents[1] / "partial-inventory" / "snapshot.json").read_text()
    )
    prep = json.loads((raw / "prepared.json").read_text())
    assert prep["revision"] == snap["commit"]
    for name, digest in snap["sha256"].items():
        if not name.startswith("original-"):
            continue
        path = collection / name
        with path.open("rb") as stream:
            assert sha256(stream.read()).hexdigest() == digest, name
        with tarfile.open(path) as archive:
            for item in archive:
                if item.isfile() and item.name.endswith(".txt"):
                    pin = Path(item.name).stem
                    if pin[:2] in AUTHORS:
                        text = (
                            archive.extractfile(item)
                            .read()
                            .decode("utf-8-sig")
                            .replace("\r\n", "\n")
                            .replace("\r", "\n")
                        )
                        yield (
                            pin,
                            [
                                p.strip()
                                for p in re.split(r"\n[\t ]*\n+", text.strip())
                                if p.strip()
                            ],
                        )


def number_events(words, errors):
    # Recognize full compounds before components. Larger cardinal expressions
    # act as barriers so that two desired numbers cannot leap over them.
    cr = [core(w) for w in words]
    n = len(words)
    # Unambiguous form at the token level; clear alternative uses remain an audit.
    events = []
    i = 0
    while i < n:
        w = cr[i]
        if words[i].isdecimal():
            v = int(words[i])
            kind = (
                "western-digit"
                if all(c in "0123456789" for c in words[i])
                else "eastern-digit"
                if all(c in "٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹" for c in words[i])
                else "mixed-digit"
            )
            events.append((i, i + 1, v, kind))
            i += 1
            continue
        # Arabic 11–19, spaced or fused.
        val = BASE.get(w)
        stop = i + 1
        if w in TEENS:
            val = TEENS[w]
        elif (
            val in range(1, 10)
            and w in SMALL_AR[val].split()
            and i + 1 < n
            and cr[i + 1] in TEEN_TAIL
        ):
            val += 10
            stop += 1
        elif w in LARGE:
            val = 100
        if val is None:
            i += 1
            continue
        # Larger compound Arabic unit + (wa) + tens, or Persian tens and units.
        # Require either a fused conjunction or literal conjunction for counted
        # units on the right, to avoid merging bare independent numbers.
        j = stop
        con = j < n and words[j] == "و"
        if con:
            j += 1
        fused = j < n and words[j].startswith("و") and words[j] != "و"
        next_word = cr[j] if j < n else ""
        # Larger numeric compounds can also use a hundred/magnitude directly.
        if (
            (val <= 9 and next_word in TENS_AR and (con or fused))
            or (
                val >= 100
                and (con or fused)
                and (next_word in LARGE or next_word in BASE or next_word in TEENS)
            )
            or (val <= 19 and next_word in HUNDREDS and not (con or fused))
        ):
            errors["larger_compound_components_suppressed"] += 1
            val = 100
            stop = j + 1
            # A third joined component of that large number is consumed too.
            while stop < n:
                k = stop + 1 if words[stop] == "و" else stop
                if (
                    k < n
                    and (k > stop or words[k].startswith("و"))
                    and cr[k] in (LARGE | BASE.keys() | TEENS.keys())
                ):
                    stop = k + 1
                else:
                    break
        # Negating Persian نه ... نه, imperative ده after an object marker,
        # and common fraction ثلث and ثمن headed by an article are ambiguous.
        if words[i] in ("نه", "ونه") and any(
            q in ("نه", "ونه") for q in words[i + 1 : min(n, i + 8)]
        ):
            errors["paired_persian_negation"] += 1
            i = stop
            continue
        if words[i] in ("ده", "وده") and i and words[i - 1] in ("را", "مرا", "او", "انرا"):
            errors["persian_give"] += 1
            i = stop
            continue
        events.append((i, stop, val, "word"))
        i = stop
    return events


def marks(words):
    found = defaultdict(set)
    for i, w in enumerate(words):
        if FIRST.fullmatch(w) and i + 1 < len(words) and SECOND.fullmatch(words[i + 1]):
            # Require an article with bare كل for the listed second member الكل.
            next_word = words[i + 1]
            if not next_word.endswith("كل") or "الكل" in next_word or next_word.endswith("للكل"):
                found[i].add("narrow")
        if BROAD.match(w) or (
            i + 1 < len(words)
            and (
                w in ("گرد", "وگرد", "فگرد")
                and words[i + 1].startswith("امد")
                or w in ("جمع", "وجمع", "فجمع")
                and words[i + 1].startswith("شد")
            )
        ):
            found[i].add("broad")
        if ADD.match(w):
            found[i].add("addition")
    return found


def bucket(gap):
    return "0" if gap == 0 else "1–5" if gap <= 5 else "6–15" if gap <= 15 else "16–40"


def digest(s):
    return sha256(s.encode("utf-8")).hexdigest()


def csvwrite(path, header, rows):
    with path.open("w", encoding="utf-8", newline="") as stream:
        writer = csv.writer(stream, lineterminator="\n")
        writer.writerow(header.split(","))
        writer.writerows(rows)


def sample_hits(rng, n, good, marked):
    # Conditional permutation = choosing the marked intervals uniformly.
    # Complement or transpose the 2x2 table for efficient hypergeometric draws.
    if good == 0 or marked == 0:
        return 0
    if good == n:
        return marked
    if marked == n:
        return good
    if marked > n // 2:
        return good - sample_hits(rng, n, good, n - marked)
    if good > n // 2:
        return marked - sample_hits(rng, n, n - good, marked)
    if good < marked:
        return sample_hits(rng, n, marked, good)
    return sum(x < good for x in rng.sample(range(n), marked))


def test():
    assert [
        x[2] for x in number_events("ثلاثة عشر و اربعة خمس وعشرون ۱۹ 18 نوزده".split(), Counter())
    ] == [13, 4, 100, 19, 18, 19]
    assert marks("حقيقة الجامعة و تجمعت كلية الكل گرد امدند صورت جمع".split()) == {
        0: {"narrow"},
        3: {"broad"},
        6: {"broad"},
        8: {"narrow"},
    }
    assert sample_hits(random.Random(1), 10, 10, 3) == 3
    assert sample_hits(random.Random(1), 10, 0, 3) == 0


def tests(pairs):
    """Results contain aggregate numbers only; no text is ever printed."""
    allrows = []
    for author in AUTHORS:
        for exclusion in ("neighbors", "families"):
            for rep in ("all", "representatives"):
                subset = [
                    r
                    for r in pairs
                    if r["author"] == author and r[exclusion] and (rep == "all" or r["rep"])
                ]
                for kind in ("narrow", "broad", "addition"):
                    for window in ("strict", "late"):
                        for control in ("author", "work"):
                            bins = defaultdict(lambda: [0, 0, 0, 0, set(), set()])
                            hits = [r for r in subset if kind in r[window]]
                            for r in subset:
                                # No registered control bucket for zero intervening words.
                                if r["gap"] == 0:
                                    continue
                                key = (
                                    r["first"],
                                    bucket(r["gap"]),
                                    r["pin"] if control == "work" else author,
                                )
                                g = bins[key]
                                good = int(r["second"] == r["first"] + 1)
                                sign = int(kind in r[window])
                                g[0] += 1
                                g[1] += good
                                g[2] += sign
                                g[3] += sign * good
                                if sign:
                                    g[4].add(r["pin"])
                                g[5].add(r["pin"])
                            groups = [g for g in bins.values() if g[2]]
                            informative = [g for g in groups if 0 < g[1] < g[0] and 0 < g[2] < g[0]]
                            observed = sum(g[3] for g in groups)
                            base = sum(g[1] * g[2] / g[0] for g in groups)
                            fixed = sum(g[3] for g in groups if g not in informative)
                            rng = random.Random(71910)
                            low = high = 0
                            for _ in range(19999):
                                score = fixed + sum(sample_hits(rng, *g[:3]) for g in informative)
                                low += score <= observed
                                high += score >= observed
                            hits_count = len(hits)
                            info_works = (
                                set().union(*(g[4] for g in informative)) if informative else set()
                            )
                            allrows.append(
                                [
                                    author,
                                    exclusion,
                                    rep,
                                    kind,
                                    window,
                                    control,
                                    len(subset),
                                    hits_count,
                                    len({r["pin"] for r in hits}),
                                    sum(r["gap"] == 0 for r in hits),
                                    observed,
                                    round(base, 6),
                                    len(info_works),
                                    len(informative),
                                    (low + 1) / 20000,
                                    (high + 1) / 20000,
                                ]
                            )
    return allrows


def run(raw, col, out, private):
    # Copy no originals to public output. The reading cards stay private.
    out.mkdir(exist_ok=True, parents=True)
    private.mkdir(exist_ok=True, parents=True)
    metadata = {
        r["pin"]: r for r in csv.DictReader((raw / "records.csv").open()) if r["panel"] in AUTHORS
    }
    families = {metadata[p]["family"] for p, _ in EXCLUDED}
    winners = {}
    for p, r in metadata.items():
        key = (r["panel"], r["family"])
        val = (-int(r["words"]), p)
        winners[key] = min(val, winners.get(key, val))
    representatives = {t[1] for t in winners.values()}
    vocab = [""]
    for line in (raw / "forms-index.tsv").open():
        n, _, t = line.rstrip("\n").split("\t")
        assert int(n) == len(vocab)
        vocab.append(t)
    prepared = {}
    for row in (raw / "records.tsv").open():
        if row[:2] not in AUTHORS:
            continue
        p, f, lang, split, n, *rest = row.split()
        values = list(map(int, rest))
        n = int(n)
        assert values[n] == len(values) - n - 1
        prepared[p] = (values[:n], values[n + 1 :])
    prior = defaultdict(set)
    for p, k in EXCLUDED:
        prior[p].update({k - 1, k, k + 1})
    pairs = []
    candidates = []
    cards = []
    masked = []
    count = Counter()
    seen = set()
    for pin, paras in archive_records(col, raw):
        if pin not in prepared:
            continue
        assert pin not in seen, pin
        seen.add(pin)
        bounds, ids = prepared.pop(pin)
        words, pmap, normal, coord, stops = restored(paras)
        assert stops == bounds and normal == [vocab[x] for x in ids], pin
        author = pin[:2]
        family = metadata[pin]["family"]
        error = Counter()
        events = number_events(words, error)
        marks_found = marks(words)
        for typ, val in error.items():
            count[author, "audit-" + typ] += val
        for a, b, v, k in events:
            if 2 <= v <= 19:
                count[author, k] += 1
        for left, right in zip(events, events[1:]):
            a, b, first, k1 = left
            c, d, second, k2 = right
            gap = c - b
            if not (0 <= gap <= 40 and 2 <= first <= 19 and 2 <= second <= 19):
                continue
            strict = set().union(*(marks_found.get(i, set()) for i in range(b, c)))
            later = set().union(
                *(marks_found.get(i, set()) for i in range(d, min(len(words), d + 6)))
            )
            allmarks = strict | later
            relevant = set(range(pmap[a], pmap[d - 1] + 1))
            near = not (bool(relevant & prior[pin]))
            # For the late window, also reject prior-paragraph hits; no prior
            # paragraph contributes candidate text.
            if allmarks and d < len(words):
                end = min(len(words) - 1, d + 5)
                if any(i in prior[pin] for i in range(pmap[a], pmap[end] + 1)):
                    near = False
            r = dict(
                pin=pin,
                author=author,
                first=first,
                second=second,
                gap=gap,
                strict=strict,
                late=allmarks,
                neighbors=near,
                families=family not in families,
                rep=pin in representatives,
            )
            pairs.append(r)
            if not allmarks or not near:
                continue
            code = "I" + digest(f"inclusive839c {pin} {a} {c}")[:12]
            begin = max(0, a - 45)
            end = min(len(words), d + 25)
            prefix = " ".join(words[begin:b])
            context = " ".join(
                words[begin:a]
                + ["‹"]
                + words[a:b]
                + ["›"]
                + words[b:c]
                + ["‹"]
                + words[c:d]
                + ["›"]
                + words[d:end]
            )
            candidates.append(
                (
                    code,
                    pin,
                    pmap[a],
                    coord[a][0],
                    coord[a][1],
                    pmap[c],
                    coord[c][0],
                    coord[c][1],
                    digest(context),
                )
            )
            cards.append(
                (
                    code,
                    pin,
                    family,
                    pmap[a],
                    coord[a][0],
                    pmap[c],
                    coord[c][0],
                    first,
                    second,
                    k1,
                    k2,
                    gap,
                    " ".join(sorted(strict)),
                    " ".join(sorted(allmarks)),
                    int(r["families"]),
                    int(r["rep"]),
                    int(any(ONE.fullmatch(q) for q in words[a:end])),
                    int(any(x[2] == 19 for x in events if a <= x[0] < end)),
                    context,
                )
            )
            if author == "BH" and first in (3, 7, 10):
                masked.append((code, pin, pmap[a], coord[a][0], prefix + " [MASKED FROM HERE]"))
    assert not prepared, len(prepared)
    assert len({r[0] for r in candidates}) == len(candidates)
    csvwrite(
        out / "inclusive-index.csv",
        "code,pin,paragraph1,word1,digit1,paragraph2,word2,digit2,sha256",
        sorted(candidates),
    )
    cardheader = "code,pin,family,paragraph1,word1,paragraph2,word2,first,second,kind1,kind2,gap,strict,late,family_clean,representative,one_near,nineteen_near,text"
    csvwrite(
        private / "cards-bb-ab.csv",
        cardheader,
        sorted(x for x in cards if not x[1].startswith("BH")),
    )
    csvwrite(
        private / "sealed-bh.csv", cardheader, sorted(x for x in cards if x[1].startswith("BH"))
    )
    csvwrite(private / "masked-bh.csv", "code,pin,paragraph1,word1,prefix", sorted(masked))
    csvwrite(
        out / "inclusive-statistics.csv",
        "author,exclusion,representative,construction,window,control,pairs,marked,works,zero_gap,observed,expected,informative_works,informative_strata,lower_p,upper_p",
        tests(pairs),
    )
    csvwrite(
        out / "inclusive-numerals.csv",
        "author,kind,total",
        ((a, b, c) for (a, b), c in sorted(count.items())),
    )
    print(
        "candidate rows",
        len(candidates),
        "masked cards",
        len(masked),
        "all pairs",
        len(pairs),
        flush=True,
    )


if __name__ == "__main__":
    test()
    run(*map(Path, sys.argv[1:]))
