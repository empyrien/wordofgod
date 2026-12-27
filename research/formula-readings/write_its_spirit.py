"""Frozen lexical samples for write-its-spirit-plan.md.

python3 -B write_its_spirit.py RAW OUT PRIVATE

Public outputs contain only labels, source coordinates, counts and hashes.
Manual semantic judgments belong to a separate private reading stage.
"""

import csv
import re
import unicodedata
from argparse import ArgumentParser
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from functools import lru_cache
from hashlib import sha256
from itertools import groupby
from pathlib import Path

PANELS = {"BB", "BH", "AB"}
SPIRIT = ("روح", "ارواح")
BODY = {
    "jisd": ("جسد", "اجساد"),
    "jism": ("جسم", "اجسام"),
    "badan": ("بدن", "ابدان"),
    "qalib": ("قالب", "قوالب"),
}
QUANTITY = {
    "number": ("عدد", "اعداد", "اعدده"),
    "account": ("حساب",),
    "abjad": ("ابجد",),
    "letters": ("حرف", "حروف", "احرف"),
    "figure": ("رقم", "ارقام"),
    "geometry": ("هندسه",),
    "shumar": ("شمار",),
    "istantaaq": ("استنطاق",),
}
NAME = {
    "name": ("اسم", "اسماء", "اسما"),
    "word": ("كلمه", "كلمات"),
    "letter": ("حرف", "حروف", "احرف"),
    "number": ("عدد", "اعداد"),
}
SENS_SPIRIT = {"جان"}
SENS_BODY = {"تن"}
# Separate lexical number witnesses, not retrospective letter sums.
NUM_WORDS = (
    "واحد واحده احد احدي اثنان اثنين اثنتان اثنتين اثنا اثني اثنتا اثنتي اثنين "
    "ثلثه ثلاثه ثلاث ثلث اربعه اربع خمسه خمس سته ست سبعه سبع ثمانيه ثمان ثماني "
    "تسعه تسع عشره عشر عشرون عشرين ثلثون ثلاثون ثلثين ثلاثين اربعون اربعين "
    "خمسون خمسين ستون ستين سبعون سبعين ثمانون ثمانين تسعون تسعين "
    "مائه مايه مئه مائتان مائتين مئتان مئتين مائتا مائتي مئتا مئتي "
    "ثلثمائه ثلاثمائه اربعمائه خمسمائه ستمائه سبعمائه ثمانمائه تسعمائه الف "
    "يك دو سه چهار پنج شش هفت هشت نه ده بيست سي چهل پنجاه شصت هفتاد هشتاد نود "
    "صد دويست سيصد چهارصد پانصد ششصد هفتصد هشتصد نهصد هزار"
).split()
ARABIC_SUFFIX = (
    "",
    "ه",
    "ها",
    "هما",
    "هم",
    "هن",
    "ك",
    "كما",
    "كم",
    "كن",
    "ي",
    "نا",
    "ان",
    "ين",
    "ون",
    "ات",
    "يه",
    "يت",
    "يهما",
)
PERSIAN_SUFFIX = (
    "",
    "م",
    "ت",
    "ش",
    "مان",
    "تان",
    "شان",
    "ها",
    "هاي",
    "هايش",
    "هايم",
    "هايت",
    "هايى",
    "ي",
    "ان",
)
PREFIX = (
    "",
    "و",
    "ف",
    "ب",
    "ل",
    "ك",
    "ال",
    "وال",
    "فال",
    "بال",
    "كال",
    "لل",
    "وب",
    "فب",
    "ول",
    "فل",
    "وبال",
    "فبال",
    "ولل",
    "فلل",
)
JOIN = {"و", "ف"}
TRANSLATE = str.maketrans(
    {
        "آ": "ا",
        "أ": "ا",
        "إ": "ا",
        "ٱ": "ا",
        "ى": "ي",
        "ی": "ي",
        "ے": "ي",
        "ک": "ك",
        "ة": "ه",
        "ۃ": "ه",
        "ھ": "ه",
        "ہ": "ه",
        "ؤ": "و",
        "ئ": "ي",
        "ـ": "",
        "\u200c": "",
        "\u200d": "",
        "\ufeff": "",
        **{chr(0x660 + i): str(i) for i in range(10)},
        **{chr(0x6F0 + i): str(i) for i in range(10)},
    }
)


@lru_cache(maxsize=300000)
def fold(token):
    return "".join(
        c for c in token.translate(TRANSLATE) if not unicodedata.category(c).startswith("M")
    )


def variants(stems, suffixes=ARABIC_SUFFIX):
    return {p + s + x for p in PREFIX for s in stems for x in suffixes}


BODY_MAP = {
    x: label
    for label, stems in BODY.items()
    for x in variants(stems, ARABIC_SUFFIX + PERSIAN_SUFFIX)
}
Q_MAP = {
    x: label
    for label, stems in QUANTITY.items()
    for x in variants(stems, ARABIC_SUFFIX + PERSIAN_SUFFIX)
}
NAME_MAP = {x: label for label, stems in NAME.items() for x in variants(stems, ("",))}
RUH_FORMS = variants(("روح",), ("",))
SP_SENS = variants(SENS_SPIRIT, PERSIAN_SUFFIX)
BD_SENS = variants(SENS_BODY, PERSIAN_SUFFIX)
NUMBER_MAP = variants(tuple(fold(x) for x in NUM_WORDS), ("",))
# Standard single-letter value labels are possible witnesses, not inferred words.
ORDINARY_DIGITS = set(
    "1 2 3 4 5 6 7 8 9 10 20 30 40 50 60 70 80 90 100 200 300 400 500 600 700 800 900 1000".split()
)
LETTER_NAMES = variants(
    "الف باء با جيم دال هاء ها واو زاي زا سين شين صاد ضاد طاء طا ظاء ظا عين غين فاء فا قاف كاف لام ميم نون ياء يا حاء حا خاء خا ثاء ثا ذال تاء تا راء را".split(),
    ("",),
)
LETTER_FORMS = set("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ")
MEASURES = {
    x: label
    for label, stem in (("large", "كبير"), ("middle", "اوسط"), ("small", "صغير"))
    for x in variants((stem,), ("",))
}

# Arabic writing forms include conjugated jussive/subjunctive as well as imperative.
WRITE = re.compile(
    r"^(?:(?:[وفل]?لا)|[وفل]?)(?:اكتب|اكتبا|اكتبوا|اكتبن|تكتب|تكتبا|تكتبوا|تكتبون|تكتبن|يكتب|يكتبا|يكتبوا|يكتبون|يكتبن|نكتب|كتبت|كتبوا|كتبنا)(?:ه|ها|هما|هم|هن|ك|كم|ي|نا)?$"
)
PWRITE = re.compile(r"^(?:[وف]?)(?:بنويس|نويس|بنگار|نگار)(?:م|ي|د|ند|يم|يد|ان|اند)?$")


@lru_cache(maxsize=300000)
def classify(token):
    s = fold(token)
    spirit = any(x in s for x in SPIRIT)
    sens_spirit = s in SP_SENS
    body = BODY_MAP.get(s, "")
    sens_body = s in BD_SENS
    q = Q_MAP.get(s, "")
    writing = "ar-write" if WRITE.fullmatch(s) else "fa-write" if PWRITE.fullmatch(s) else ""
    numeric = (
        "ordinary-digit"
        if s in ORDINARY_DIGITS
        else "other-digit"
        if re.fullmatch(r"[0-9]+", s)
        else "number-word"
        if s in NUMBER_MAP
        else ""
    )
    return s, spirit, sens_spirit, body, sens_body, q, writing, numeric


# All compounds of the fixed relation phrase; keep unjoined versions separately.
JOINED = defaultdict(set)
for name, words in NAME.items():
    for noun in words:
        for prefix in PREFIX:
            for article in ("", "ال"):
                JOINED[prefix + "روح" + article + noun].add(("spirit-first", name))
                JOINED[prefix + noun + article + "روح"].add(("name-first", name))


def relation_hits(words):
    for i, token in enumerate(words):
        s = token[0]
        for order, label in sorted(JOINED.get(s, ())):
            yield i, i, order, label, "joined"
        j = i + 1
        if j < len(words) and words[j][0] in JOIN:
            j += 1
        if j >= len(words):
            continue
        t = words[j][0]
        if s in RUH_FORMS and t in NAME_MAP:
            yield i, j, "spirit-first", NAME_MAP[t], "separate"
        if s in NAME_MAP and t in RUH_FORMS:
            yield i, j, "name-first", NAME_MAP[s], "separate"


def near(index, pos, distance):
    return index[bisect_left(index, pos - distance) : bisect_right(index, pos + distance)]


def loc(seq):
    return ";".join(str(i + 1) for i in sorted(set(seq)))


def digest(words):
    return sha256(" ".join(words).encode("utf8")).hexdigest()


def table(path, fields):
    f = path.open("w", encoding="utf8", newline="")
    w = csv.writer(f, lineterminator="\n")
    w.writerow(fields.split())
    return f, w


def load(raw):
    with (raw / "records.csv").open(encoding="utf8", newline="") as f:
        meta = {r["pin"]: r for r in csv.DictReader(f) if r["panel"] in PANELS}
    with (raw / "forms.tsv").open(encoding="utf8") as f:
        rows = (l.rstrip("\n").split("\t") for l in f if l[:2] in PANELS)
        seen = set()
        for pin, group in groupby(rows, key=lambda r: r[0]):
            assert pin not in seen
            seen.add(pin)
            original = []
            paragraph = []
            for _, p, *v in group:
                original.extend(v)
                paragraph.extend([int(p)] * len(v))
            assert len(original) == int(meta[pin]["words"]), (
                pin,
                len(original),
                meta[pin]["words"],
            )
            yield meta[pin], original, paragraph
        assert not {pin for pin, m in meta.items() if int(m["words"]) and pin not in seen}


def run(raw, out, private):
    out.mkdir(parents=True, exist_ok=True)
    private.mkdir(parents=True, exist_ok=True)
    specs = {
        "occurrences": "panel work family paragraph position kind detail",
        "pairs": "panel work family spirit_paragraph spirit body quantity_positions mode",
        "direct": "panel work family paragraph spirit quantity distance label",
        "relations": "panel work family paragraph first last order governing_noun spelling",
        "writing": "panel work family paragraph spirit writing distance form number_positions isolated_letter_positions letter_name_positions measure_positions",
        "numeric-witnesses": "panel work family paragraph spirit token_position witness_type",
        "anchors": "panel work family paragraph spirit tags card",
        "cards": "card panel work family paragraph first last anchors tags sha256",
    }
    opened = {key: table(out / ("spirit-" + key + ".csv"), fields) for key, fields in specs.items()}
    writers = {key: w for key, (_, w) in opened.items()}
    counts = defaultdict(Counter)
    coverage = defaultdict(set)
    census = Counter()
    all_hashes = set()
    private_file, private_writer = table(private / "spirit-reader.csv", "card text")
    try:
        for meta, original, p in load(raw):
            pin = meta["pin"]
            family = meta["family"]
            panel = meta["panel"]
            census[panel, "works"] += 1
            census[panel, "nonempty"] += bool(original)
            census[panel, "words"] += len(original)
            w = list(map(classify, original))
            si = []
            sj = []
            bi = []
            bj = []
            qi = []
            wi = []
            ni = []
            if pin == "BB00005":
                training_example(w, p, out)
            for i, (s, sp, sp_sens, body, bod_sens, q, writing, numeric) in enumerate(w):
                for present, kind, detail, index in (
                    (sp, "spirit", "ruh-root", si),
                    (sp_sens, "spirit-sensitivity", "jan", sj),
                    (bool(body), "body", body, bi),
                    (bod_sens, "body-sensitivity", "tan", bj),
                    (bool(q), "quantity", q, qi),
                    (bool(writing), "writing", writing, wi),
                    (bool(numeric), "numeric", numeric, ni),
                ):
                    if present:
                        index.append(i)
                        counts[panel][kind] += 1
                        coverage[panel, kind].add((pin, family))
                        if kind in ("spirit", "spirit-sensitivity", "body", "body-sensitivity"):
                            writers["occurrences"].writerow(
                                [panel, pin, family, p[i], i + 1, kind, detail]
                            )
            tags = defaultdict(set)
            isolated = [i for i, x in enumerate(w) if x[0] in LETTER_FORMS]
            named = [i for i, x in enumerate(w) if x[0] in LETTER_NAMES]
            measures = [i for i, x in enumerate(w) if x[0] in MEASURES]
            numeric_checked = set()
            # Both main and Persian sensitivity sample, one row per spirit/body pair.
            for s, bodies in ((i, bi) for i in si):
                for b in near(bodies, s, 25):
                    quantities = sorted(set(near(qi, s, 25) + near(qi, b, 25)))
                    if not quantities:
                        continue
                    tags[s].add("primary")
                    writers["pairs"].writerow(
                        [panel, pin, family, p[s], s + 1, b + 1, loc(quantities), "primary"]
                    )
                    counts[panel]["primary-pairs"] += 1
            all_body = sorted(set(bi + bj))
            main_body = set(bi)
            main_spirit = set(si)
            for s in sorted(set(si + sj)):
                for b in near(all_body, s, 25):
                    if s in main_spirit and b in main_body:
                        continue
                    quantities = sorted(set(near(qi, s, 25) + near(qi, b, 25)))
                    if not quantities:
                        continue
                    tags[s].add("persian-sensitivity")
                    writers["pairs"].writerow(
                        [
                            panel,
                            pin,
                            family,
                            p[s],
                            s + 1,
                            b + 1,
                            loc(quantities),
                            "persian-sensitivity",
                        ]
                    )
                    counts[panel]["sensitivity-pairs"] += 1
                for q in near(qi, s, 5):
                    if s == q:
                        continue
                    label = (
                        "attribution-proximity" if s in main_spirit else "attribution-sensitivity"
                    )
                    tags[s].add(label)
                    counts[panel][label + "-pairs"] += 1
                    writers["direct"].writerow(
                        [panel, pin, family, p[s], s + 1, q + 1, abs(s - q), w[q][5]]
                    )
                for wr in near(wi, s, 10):
                    if s == wr:
                        continue
                    label = "writing-proximity" if s in main_spirit else "writing-sensitivity"
                    tags[s].add(label)
                    counts[panel][label + "-pairs"] += 1
                    nums = near(ni, s, 25)
                    letters = near(isolated, s, 25)
                    names = near(named, s, 25)
                    mm = near(measures, s, 25)
                    writers["writing"].writerow(
                        [
                            panel,
                            pin,
                            family,
                            p[s],
                            s + 1,
                            wr + 1,
                            abs(s - wr),
                            w[wr][6],
                            loc(nums),
                            loc(letters),
                            loc(names),
                            loc(mm),
                        ]
                    )
                    if s not in numeric_checked:
                        numeric_checked.add(s)
                        for c, kind in (
                            (nums, lambda i: w[i][7]),
                            (letters, lambda i: "isolated-letter"),
                            (names, lambda i: "letter-name"),
                            (mm, lambda i: MEASURES[w[i][0]]),
                        ):
                            for i in c:
                                writers["numeric-witnesses"].writerow(
                                    [panel, pin, family, p[s], s + 1, i + 1, kind(i)]
                                )
            for a, z, order, label, spelling in relation_hits(w):
                s = a if order == "spirit-first" else z
                tags[s].add("relation")
                counts[panel]["relation-" + order + "-" + label] += 1
                writers["relations"].writerow(
                    [panel, pin, family, p[s], a + 1, z + 1, order, label, spelling]
                )
            # Group same-paragraph overlapping reading intervals while preserving each anchor.
            groups = []
            for s, labels in sorted(tags.items()):
                if not labels:
                    continue
                for label in labels:
                    counts[panel][label + "-anchors"] += 1
                    coverage[panel, label].add((pin, family))
                radius = 50 if labels & {"primary", "persian-sensitivity"} else 26
                a = max(0, s - radius)
                z = min(len(w), s + radius + 1)
                if groups and groups[-1][0] == p[s] and a <= groups[-1][2]:
                    groups[-1][2] = max(groups[-1][2], z)
                    groups[-1][3].append(s)
                else:
                    groups.append([p[s], a, z, [s]])
            for para, a, z, anchors in groups:
                lab = sorted(set().union(*(tags[s] for s in anchors)))
                h = digest([x[0] for x in w[a:z]])
                ident = (
                    "S"
                    + sha256(f"spirit26 {pin} {para} {anchors[0] + 1}".encode()).hexdigest()[:13]
                )
                counts[panel]["cards"] += 1
                all_hashes.add(h)
                coverage[panel, "cards"].add((pin, family))
                writers["cards"].writerow(
                    [ident, panel, pin, family, para, a + 1, z, loc(anchors), " ".join(lab), h]
                )
                for s in anchors:
                    writers["anchors"].writerow(
                        [panel, pin, family, p[s], s + 1, " ".join(sorted(tags[s])), ident]
                    )
                marks = set(anchors)
                private_writer.writerow(
                    [
                        ident,
                        " ".join(
                            ("‹" + original[i] + "›" if i in marks else original[i])
                            for i in range(a, z)
                        ),
                    ]
                )
    finally:
        private_file.close()
        for f, _ in opened.values():
            f.close()
    with (raw / "records.csv").open(encoding="utf8", newline="") as fh:
        metadata_counts = Counter(r["panel"] for r in csv.DictReader(fh) if r["panel"] in PANELS)
    f, w = table(out / "spirit-counts.csv", "panel measure instances works families")
    with f:
        for panel in sorted(PANELS):
            for label in sorted(
                set().union(
                    *(c.keys() for c in counts.values()),
                    {f"relation-{o}-{n}" for o in ("spirit-first", "name-first") for n in NAME},
                )
            ):
                unit = label.removesuffix("-anchors")
                if label.endswith("-anchors") or label in (
                    "cards",
                    "spirit",
                    "body",
                    "spirit-sensitivity",
                    "body-sensitivity",
                    "quantity",
                    "writing",
                    "numeric",
                ):
                    works = coverage[panel, unit]
                    w.writerow(
                        [
                            panel,
                            label,
                            counts[panel][label],
                            len({p for p, f in works}),
                            len({f for p, f in works}),
                        ]
                    )
                else:
                    w.writerow([panel, label, counts[panel][label], "", ""])
            w.writerow([panel, "census-metadata-records", metadata_counts[panel], "", ""])
            w.writerow([panel, "census-represented-records", census[panel, "works"], "", ""])
            w.writerow([panel, "census-nonempty-records", census[panel, "nonempty"], "", ""])
            w.writerow([panel, "census-words", census[panel, "words"], "", ""])
    review_index(out, private)
    print(
        "cards", sum(c["cards"] for c in counts.values()), "unique content hashes", len(all_hashes)
    )
    for panel in sorted(PANELS):
        print(panel, dict(counts[panel]), census[panel, "works"], census[panel, "words"])


def training_example(w, p, out):
    indices = [i for i, para in enumerate(p) if para == 1150]

    def one(form):
        hits = [i for i in indices if w[i][0] == form]
        assert len(hits) == 1, (form, hits)
        return hits[0]

    letter, number, body, spirit = map(one, ("الباء", "الاثنين", "جسد", "روحه"))
    assert (number - letter, spirit - letter, spirit - number, body - letter, body - number) == (
        2,
        37,
        35,
        33,
        31,
    )
    # Bāʾ ↔ two is the supplied historical worked example, not a discovered prediction.
    f, writer = table(
        out / "spirit-training.csv",
        "work paragraph letter_position number_position body_position spirit_position form measure status",
    )
    with f:
        writer.writerow(
            [
                "BB00005",
                1150,
                letter + 1,
                number + 1,
                body + 1,
                spirit + 1,
                "written-letter-name",
                "ordinary-example-unspecified",
                "seen-outside-25",
            ]
        )


def review_index(out, private):
    """Reproduce the labels from independent reader files when present.

    Preserve every reader's judgment; never merge disagreements into new facts.
    """
    with (out / "spirit-cards.csv").open(encoding="utf8", newline="") as f:
        cards = {r["card"]: r for r in csv.DictReader(f)}
    reviews = {}
    frozen_path = Path(__file__).resolve().parent / "data" / "spirit-frozen-labels.csv"
    frozen = {}
    if frozen_path.exists():
        with frozen_path.open(encoding="utf8", newline="") as f:
            frozen_rows = list(csv.DictReader(f))
        frozen = {x["card"]: x for x in frozen_rows}
        assert len(frozen_rows) == len(frozen) and set(frozen) == set(cards)
        assert all(x["sha256"] == cards[k]["sha256"] for k, x in frozen.items())
    fields = ("decision", "claim", "direction", "quotation")
    for name in ("reader1", "reader2"):
        path = private / (name + ".csv")
        if not path.exists():
            continue
        with path.open(encoding="utf8", newline="") as f:
            data = list(csv.DictReader(f))
        result = {x["card"]: x for x in data}
        assert len(data) == len(result) and set(result) == set(cards), (name, len(data), len(cards))
        reviews[name] = result
    if frozen:
        for n in (1, 2):
            mapped = {
                k: {"card": k, **{field: x[field + str(n)] for field in fields}}
                for k, x in frozen.items()
            }
            if f"reader{n}" in reviews:
                assert all(
                    tuple(x[f] for f in fields)
                    == tuple(reviews[f"reader{n}"][k][f] for f in fields)
                    for k, x in mapped.items()
                )
            else:
                reviews[f"reader{n}"] = mapped
    if not reviews:
        return
    f, w = table(
        out / "spirit-semantic.csv",
        "card panel work family paragraph decision1 claim1 direction1 quotation1 decision2 claim2 direction2 quotation2 agreement decision_agreement finding basis",
    )
    with f:
        for ident, card in sorted(cards.items()):
            a = tuple(reviews.get("reader1", {}).get(ident, {}).get(k, "") for k in fields)
            b = tuple(reviews.get("reader2", {}).get(ident, {}).get(k, "") for k in fields)
            status = "agree" if a == b else "pending" if not all((a[0], b[0])) else "disagree"
            w.writerow(
                [
                    ident,
                    card["panel"],
                    card["work"],
                    card["family"],
                    card["paragraph"],
                    *a,
                    *b,
                    status,
                    "agree"
                    if a[0] and a[0] == b[0]
                    else "pending"
                    if not all((a[0], b[0]))
                    else "disagree",
                    frozen.get(ident, {}).get("finding", ""),
                    frozen.get(ident, {}).get("basis", ""),
                ]
            )
    with (out / "spirit-anchors.csv").open(encoding="utf8", newline="") as f:
        anchors = {(x["work"], x["spirit"]): x["card"] for x in csv.DictReader(f)}
    with (out / "spirit-writing.csv").open(encoding="utf8", newline="") as f:
        numerical = {}
        for x in csv.DictReader(f):
            if x["number_positions"] and (
                x["isolated_letter_positions"] or x["letter_name_positions"]
            ):
                numerical.setdefault((x["work"], x["spirit"]), x)
    f, w = table(
        out / "spirit-numeric-review.csv",
        "card panel work family paragraph spirit number_positions isolated_letter_positions letter_name_positions reader1 reader2",
    )
    with f:
        for (work, spirit), x in sorted(numerical.items()):
            ident = anchors[work, spirit]
            a = reviews.get("reader1", {}).get(ident, {}).get("decision", "")
            b = reviews.get("reader2", {}).get(ident, {}).get("decision", "")
            w.writerow(
                [
                    ident,
                    x["panel"],
                    work,
                    x["family"],
                    x["paragraph"],
                    spirit,
                    x["number_positions"],
                    x["isolated_letter_positions"],
                    x["letter_name_positions"],
                    a,
                    b,
                ]
            )


def self_test():
    w = list(
        map(
            classify,
            "وَأرواحهم الجسدین وبدنها جسمان قوالبُه جانم تنهایش عددُه والحروف كتاب فلا تكتبن روحه بنويس نگار ۲".split(),
        )
    )
    assert [x[1] for x in w][:1] == [True]
    assert [x[3] for x in w][1:5] == ["jisd", "badan", "jism", "qalib"]
    assert w[5][2] and w[6][4] and w[7][5] == "number"
    assert w[8][5] == "letters" and w[11][6] == "ar-write"
    assert w[13][6] == "fa-write" and w[14][6] == "fa-write" and w[15][7] == "ordinary-digit"
    test = list(map(classify, "روحُ الكلمة روحالاسم العدد والروح روح الحرف".split()))
    actual = list(relation_hits(test))
    assert (0, 1, "spirit-first", "word", "separate") in actual
    assert (2, 2, "spirit-first", "name", "joined") in actual
    assert (3, 4, "name-first", "number", "separate") in actual
    assert (5, 6, "spirit-first", "letter", "separate") in actual
    assert near([1, 25, 26, 27, 50], 26, 25) == [1, 25, 26, 27, 50]
    assert classify("فلاتكتبن")[6] == "ar-write"


if __name__ == "__main__":
    ap = ArgumentParser(description=__doc__)
    for field in ("raw", "out", "private"):
        ap.add_argument(field, type=Path)
    a = ap.parse_args()
    self_test()
    run(a.raw, a.out, a.private)
