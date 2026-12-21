"""Check named stages, ordinal objects, and the blind mīm in the pinned editions."""

import json
import re
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass
from unicodedata import normalize

from scan import (
    HERE,
    PANELS,
    WIDTH,
    WORD_RE,
    arguments,
    csv_file,
    documents,
    folded,
    forms,
    loc,
)

STUDY_PANELS = {"BB", "SA", "SK"}
STAGE_WINDOW = 96
STAGE_GAP = 24
TIGHT_GAP = 6
ORDERS = ("1234567", "7654321", "1234576", "4321765")
LABEL_DISTANCE = 8
CLAUSE_BREAK = re.compile(r"(?<!\d)[,،](?!\d)|[؛;.:؟?!…]")
STAGE_WORDS = (
    ("مشية", "مشيئة", "مشيه", "مشيت", "مشيئت"),
    ("ارادة", "اراده", "ارادت"),
    ("قدر",),
    ("قضاء", "قضآء", "قضا"),
    ("اذن",),
    ("اجل",),
    ("كتاب",),
)
ORDINAL_WORDS = (
    ("اول", "اولي", "نخست", "نخستين"),
    ("ثاني", "ثانية", "ثانيه", "دوم", "دومين"),
    ("ثالث", "ثالثة", "ثالثه", "سوم", "سومين"),
    ("رابع", "رابعة", "رابعه", "چهارم", "چهارمين"),
    ("خامس", "خامسة", "خامسه", "پنجم", "پنجمين"),
    ("سادس", "سادسة", "سادسه", "ششم", "ششمين"),
    ("سابع", "سابعة", "سابعه", "هفتم", "هفتمين"),
    ("ثامن", "ثامنة", "ثامنه", "هشتم", "هشتمين"),
)
CARDINAL_WORDS = {
    2: ("اثنان", "اثنين", "اثنتان", "اثنتين", "اثن", "اثنت", "دو"),
    6: ("ست", "ستة", "سته", "شش"),
}
OBJECT_WORDS = {
    "dome": ("قبة", "قبه", "قبت", "قباب", "گنبد"),
    "heaven": ("سماء", "سما", "سموات", "سماوات", "اسمان"),
    "gate": ("باب", "ابواب", "دروازه"),
    "paradise": ("جنة", "جنه", "جنت", "جنات", "بهشت"),
    "face": ("وجه", "وجوه", "وجهة", "وجهه", "روي", "چهره"),
    "letter": ("حرف", "احرف", "حروف"),
    "stage": (
        "مرتبة",
        "مرتبه",
        "مراتب",
        "مرحلة",
        "مرحله",
        "درجة",
        "درجه",
        "درجات",
        "مقام",
        "مقامات",
    ),
    "title": ("لقب", "القاب", "عنوان", "عناوين"),
    "directions": (
        "جهة",
        "جهه",
        "جهات",
        "جانب",
        "جوانب",
        "ناحية",
        "ناحيه",
        "نواحي",
        "سمت",
        "اطراف",
    ),
    "limits": ("حد", "حدود", "نهاية", "نهايه", "نهايات"),
}
FEMININE = {"قبة", "قبه", "قبت", "سماء", "سما", "جنة", "جنه", "جنت", "وجهة", "وجهه"}
PERSIAN_ORDINALS = {
    word
    for row in ORDINAL_WORDS
    for word in row
    if word.startswith(("نخست", "دوم", "سو", "چهار", "پنج", "شش", "هفت", "هشت"))
}
MIM = forms(("ميم",))
BLIND = forms(("مطموس", "مطموسة", "مطموسه"), suffixes=("ا",))
ERASURE = forms(("طمس",))
TRIANGLE = forms(("مثلث", "تثليث"), suffixes=("ا", "ه", "ها", "ي", "هما"))
SQUARE = forms(("مربع", "تربيع"), suffixes=("ا", "ه", "ها", "ي", "هما"))
FIGURE = {"T": TRIANGLE, "Q": SQUARE}
SEVEN = forms(("سبع", "سبعة", "سبعه", "هفت"))
RELATORS = {"هو", "هي", "وهو", "وهي", "فهو", "فهي", "يعني", "اعني", "اي", "منها"}
DIRECTION_RANKS = {"ordinal", "cardinal", "number"}
TRANSFER_OBJECTS = {"dome", "heaven", "gate", "paradise", "face", "letter"}
POSITION_RANKS = {2, 6, 7, 8}
PERSIAN_GEOMETRY = {
    "T": (forms(("سهگوش",)), {"سه", "وسه"}, forms(("گوش", "گوشه"))),
    "Q": (forms(("چهارگوش",)), {"چهار", "وچهار"}, forms(("گوش", "گوشه"))),
}


# Context checks identify a second stage or an explicitly numbered counterpart.
# The raw scan still retains every nearby form, including unrelated numerals.
SECOND_LINKS = {
    "BB00657": {("8.14", "8.13"), ("21.38", "21.37")},
    "BB00677": {("43.29", "43.26"), ("49.18", "49.16"), ("78.3", "78.6")},
    "BB00007": {("736.44", "736.48")},
    "BB00010": {("44.124", "44.121")},
    "BB00008": {("27.12", "27.9"), ("180.14", "180.12"), ("255.38", "255.37")},
    "BB00114": {("13.14", "13.18")},
    "SA013": {("129.710", "129.708")},
    "SA014": {("23.65", "23.64"), ("23.65", "23.72")},
    "SA017": {
        ("192.3", "192.2"),
        ("192.3", "192.10"),
        ("192.67", "192.68"),
        ("192.102", "192.104"),
        ("204.24", "204.22"),
    },
    "SK004": {("99.175", "99.173"), ("349.116", "349.114"), ("349.421", "349.418")},
    "SK058": {("42.95", "42.94")},
    "SK102": {("374.3", "374.1")},
    "SK125": {("203.224", "203.223")},
}


def spellings(entries):
    return {
        form: (group, lemma)
        for group, words in entries
        for form, lemma in forms(words, suffixes=("ا",)).items()
    }


STAGES = spellings(enumerate(STAGE_WORDS, 1))
ORDINALS = spellings(enumerate(ORDINAL_WORDS, 1))
CARDINALS = spellings(CARDINAL_WORDS.items())
EXECUTION = forms(("امضاء", "امضا"), suffixes=("ا",))
COMPOUND_TAILS = forms(
    (
        "عشر",
        "عشرة",
        "عشره",
        "عشرون",
        "عشرين",
        "ثلاثون",
        "ثلاثين",
        "اربعون",
        "اربعين",
        "خمسون",
        "خمسين",
        "ستون",
        "ستين",
        "سبعون",
        "سبعين",
        "ثمانون",
        "ثمانين",
        "تسعون",
        "تسعين",
    )
)
OBJECTS = spellings(OBJECT_WORDS.items())
DEFINITE = set(forms(("شي",))) - set(forms(("شي",), article=False))


@dataclass(frozen=True, order=True)
class Term:
    start: int
    end: int
    spelling: str
    category: str
    lemma: str


@dataclass(frozen=True, order=True)
class ObjectRank:
    noun: Term
    numeral: Term
    rank: int
    reading: str

    @property
    def start(self):
        return min(self.noun.start, self.numeral.start)

    @property
    def end(self):
        return max(self.noun.end, self.numeral.end)


class Positions:
    def __init__(self, terms):
        self.terms = sorted(terms)
        self.starts = [t.start for t in self.terms]

    def between(self, a, b):
        return self.terms[bisect_left(self.starts, a) : bisect_right(self.starts, b)]

    def nearest(self, left, right):
        a = bisect_left(self.starts, left)
        b = bisect_right(self.starts, right)
        indices = sorted({i for i in (a - 1, a, b) if 0 <= i < len(self.terms)})
        return [self.terms[i] for i in indices]


def tokenize(rows, quran=False):
    written, words, coordinates, clause = [], [], [], []
    sentence = 0
    for paragraph, text in rows:
        text = normalize("NFKC", text)
        if quran:
            text = text.replace("ۥ", "").replace("ۦ", "")
        previous = 0
        sentence += 1
        for n, match in enumerate(WORD_RE.finditer(text), 1):
            sentence += bool(CLAUSE_BREAK.search(text[previous : match.start()]))
            term = match.group()
            written.append(term)
            words.append(folded(term))
            coordinates.append((paragraph, n))
            clause.append(sentence)
            previous = match.end()
    return written, words, coordinates, clause


def has_article(word, lemma):
    return word.endswith(lemma) and word.removesuffix(lemma) + "شي" in DEFINITE


def role(noun, number, category, lemma):
    if category == "number":
        return "numbered_heading_candidate"
    if category == "cardinal":
        return "cardinal_count"
    if lemma in PERSIAN_ORDINALS:
        return "persian_ordinal"
    if number.start < noun.start:
        return "ordinal_before_noun"
    if has_article(number.lemma, lemma) and not has_article(
        folded(noun.spelling), noun.lemma
    ):
        return "construct_of_the_ordinal"
    if noun.lemma in FEMININE and not lemma.endswith(("ة", "ه")):
        return "masculine_ordinal_after_feminine_noun"
    return "noun_with_ordinal"


def term(written, i, category, lemma, end=None):
    end = i if end is None else end
    return Term(i, end, " ".join(written[i : end + 1]), category, lemma)


def ranks(written, words, clause):
    numerals, nouns = {}, {}
    for i, word in enumerate(words):
        if word in ORDINALS or word in CARDINALS:
            following = words[i + 1 : i + 3]
            compound_at = i + (2 if following[:1] == ["و"] else 1)
            compound = (
                compound_at < len(words)
                and clause[i] == clause[compound_at]
                and words[compound_at] in COMPOUND_TAILS
            )
            if not compound:
                mode, lexicon = (
                    ("ordinal", ORDINALS)
                    if word in ORDINALS
                    else ("cardinal", CARDINALS)
                )
                rank, lemma = lexicon[word]
                numerals[i] = (rank, term(written, i, mode, word), lemma)
        elif word.isdecimal() and 1 <= int(word) <= 8:
            numerals[i] = (int(word), term(written, i, "number", word), word)
        if word in OBJECTS:
            category, lemma = OBJECTS[word]
            nouns[i] = term(written, i, category, lemma)

    objects = []
    for i, noun in nouns.items():
        for j in (i - 1, i + 1):
            if j not in numerals or clause[i] != clause[j]:
                continue
            rank, number, lemma = numerals[j]
            category = number.category
            direction = noun.category in {"directions", "limits"}
            if not (
                direction
                and rank == 6
                and category in DIRECTION_RANKS
                or noun.category not in {"directions", "limits"}
                and rank in POSITION_RANKS
                and category in {"ordinal", "number"}
            ):
                continue
            if (
                j < i
                and category == "ordinal"
                and lemma not in PERSIAN_ORDINALS
                and has_article(words[j], lemma)
            ):
                # A definite Arabic ordinal may close the previous phrase or introduce a new numbered item.
                continue
            if (
                j < i
                and words[i].startswith(("وال", "فال"))
                and lemma.endswith(("ة", "ه"))
                and noun.lemma not in FEMININE
            ):
                continue
            objects.append(
                ObjectRank(noun, number, rank, role(noun, number, category, lemma))
            )
    return numerals, sorted(objects, key=lambda x: (x.start, x.end, x.noun.category))


def figures(written, words, clause):
    groups = defaultdict(list)
    for i, word in enumerate(words):
        next_word = (
            words[i + 1] if i + 1 < len(words) and clause[i] == clause[i + 1] else ""
        )
        if word in MIM and next_word in BLIND:
            groups["M"].append(term(written, i, "M", "blind_mim", i + 1))
        elif word in ERASURE and next_word in MIM:
            groups["E"].append(term(written, i, "E", "erasure_of_mim", i + 1))
        for key, lexicon in FIGURE.items():
            joined, first, second = PERSIAN_GEOMETRY[key]
            if word in lexicon:
                groups[key].append(term(written, i, key, lexicon[word]))
            elif word in joined:
                groups[key].append(term(written, i, key, joined[word]))
            elif word in first and next_word in second:
                groups[key].append(term(written, i, key, word + " " + next_word, i + 1))
    return groups


def coord(at, hit):
    a, b = loc(at, hit.start), loc(at, hit.end)
    return a if a == b else f"{a}–{b}"


def width(terms):
    return max(t.end for t in terms) - min(t.start for t in terms) + 1


def show(written, a, b, radius=3):
    return " ".join(written[max(a - radius, 0) : b + radius + 1])


def score(terms):
    return width(terms), tuple(sorted((t.start, t.end) for t in terms))


def closest_geometry(mim, indexed, rank=None):
    fixed = (mim, rank) if rank else (mim,)
    left = min(t.start for t in fixed)
    right = max(t.end for t in fixed)
    triangles = indexed["T"].nearest(left, right)
    squares = indexed["Q"].nearest(left, right)
    if not triangles or not squares:
        return ()
    # For a fixed triangle, only its nearest square on each side or one inside can improve the span.
    best = None
    for triangle in triangles:
        a = min(left, triangle.start)
        b = max(right, triangle.end)
        for square in Positions(squares).nearest(a, b):
            row = (*fixed, triangle, square)
            key = score(row)
            if best is None or key < best[0]:
                best = key, row
    return best[1]


def ordinal_rows(pin, written, at, objects, totals, out):
    for obj in objects:
        noun, number = obj.noun, obj.numeral
        totals[f"{noun.category}_{obj.rank}_{number.category}"] += 1
        if noun.category in {"directions", "limits"}:
            continue
        if noun.category not in {*TRANSFER_OBJECTS, "stage", "title"}:
            continue
        out.append(
            dict(
                pin=pin,
                kind=noun.category,
                rank=obj.rank,
                numeral_class=number.category,
                reading=obj.reading,
                start=coord(at, obj),
                noun=noun.spelling,
                number=number.spelling,
                local=show(written, obj.start, obj.end),
            )
        )


def eligible_rank_objects(objects):
    return [
        obj
        for obj in objects
        if obj.rank == 6
        and obj.numeral.category == "ordinal"
        and obj.noun.category in TRANSFER_OBJECTS
    ]


def transfer_rows(pin, at, objects, figures_found, totals, out):
    if not (figures_found["M"] or figures_found["E"]):
        return
    indexed = {key: Positions(figures_found[key]) for key in "TQ"}
    eligible = eligible_rank_objects(objects)
    for symbol in figures_found["M"] + figures_found["E"]:
        totals["blind_mim" if symbol.category == "M" else "erasure_mim"] += 1
        nearest = closest_geometry(symbol, indexed)
        if symbol.category == "M" and nearest and width(nearest) <= WIDTH:
            totals["blind_mim_geometry"] += 1
        ranking = [closest_geometry(symbol, indexed, obj) for obj in eligible]
        ranking = [row for row in ranking if row]
        exact = [row for row in ranking if width(row) <= WIDTH]
        if symbol.category == "M" and exact:
            totals["blind_mim_transfer"] += 1
            for kind in {row[1].noun.category for row in exact}:
                totals[f"intersection_{kind}"] += 1
        if exact:
            for kind in sorted({row[1].noun.category for row in exact}):
                best = min(
                    (row for row in exact if row[1].noun.category == kind), key=score
                )
                out.append(
                    mim_row(pin, at, symbol, best[1], best, nearest, "within_192")
                )
        outside = [row for row in ranking if width(row) > WIDTH]
        if outside:
            best = min(outside, key=score)
            out.append(mim_row(pin, at, symbol, best[1], best, nearest, "outside_192"))
        if not ranking:
            obj = min(eligible, key=lambda x: width((symbol, x))) if eligible else None
            label = "lacks_geometry" if obj else "lacks_ordinal_in_record"
            out.append(mim_row(pin, at, symbol, obj, (), nearest, label))


def ordinal_geometry_rows(pin, at, objects, figures_found, totals, out):
    if not (figures_found["T"] and figures_found["Q"]):
        return
    indexed = {key: Positions(figures_found[key]) for key in "TQ"}
    distant = {}
    for obj in eligible_rank_objects(objects):
        example = closest_geometry(obj, indexed)
        if not example:
            continue
        distance = width(example)
        if distance <= WIDTH:
            totals[f"ordinal_geometry_{obj.noun.category}"] += 1
            out.append(row_for_ordinal_geometry(pin, at, obj, example, "within_192"))
        else:
            kind = obj.noun.category
            if kind not in distant or score(example) < score(distant[kind][1]):
                distant[kind] = (obj, example)
    for kind in sorted(distant):
        obj, example = distant[kind]
        out.append(
            row_for_ordinal_geometry(pin, at, obj, example, "nearest_outside_192")
        )


def row_for_ordinal_geometry(pin, at, obj, terms, status):
    triangle, square = terms[-2:]
    return dict(
        pin=pin,
        status=status,
        kind=obj.noun.category,
        rank_at=coord(at, obj),
        noun=obj.noun.spelling,
        ordinal=obj.numeral.spelling,
        reading=obj.reading,
        triangle=coord(at, triangle),
        triangle_text=triangle.spelling,
        square=coord(at, square),
        square_text=square.spelling,
        width=width(terms),
    )


def mim_row(pin, at, symbol, obj, full, geometry, status):
    triangle, square = (
        full[-2:] if full else geometry[-2:] if geometry else (None, None)
    )
    return dict(
        pin=pin,
        status=status,
        symbol_class=symbol.category,
        symbol=coord(at, symbol),
        symbol_text=symbol.spelling,
        rank_kind=obj.noun.category if obj else "",
        rank_at=coord(at, obj) if obj else "",
        rank_text=f"{obj.noun.spelling} | {obj.numeral.spelling}" if obj else "",
        rank_reading=obj.reading if obj else "",
        triangle=coord(at, triangle) if triangle else "",
        triangle_text=triangle.spelling if triangle else "",
        square=coord(at, square) if square else "",
        square_text=square.spelling if square else "",
        rank_mim_width=width((obj, symbol)) if obj else "",
        nearest_geometry_width=width(geometry) if geometry else "",
        all_width=width(full) if full else "",
    )


def label_rows(pin, written, words, at, clause, numerals, stages, out):
    index = {
        number: Positions(
            [entry[1] for entry in numerals.values() if entry[0] == number]
        )
        for number in (2, 6, 7, 8)
    }
    for stage in stages:
        if stage.category != "2":
            continue
        for rank, positions in index.items():
            for label in positions.between(
                stage.start - LABEL_DISTANCE, stage.start + LABEL_DISTANCE
            ):
                a, b = sorted((stage.start, label.start))
                if clause[a] != clause[b]:
                    continue
                between = words[a + 1 : b]
                if not between or len(between) <= 2 and set(between) <= RELATORS:
                    marker = "adjacent_or_copular"
                else:
                    marker = "local_candidate"
                stage_at, number_at = coord(at, stage), coord(at, label)
                review = (
                    "second_correspondence"
                    if (stage_at, number_at) in SECOND_LINKS.get(pin, ())
                    else ""
                )
                out.append(
                    dict(
                        pin=pin,
                        kind=label.category,
                        rank=rank,
                        link=marker,
                        stage=stage_at,
                        stage_text=stage.spelling,
                        number=number_at,
                        number_text=label.spelling,
                        gap=b - a,
                        context_review=review,
                        local=show(written, a, b, 4),
                    )
                )


def direction_rows(pin, written, at, clause, objects, out):
    targets = [
        obj
        for obj in objects
        if obj.rank == 6 and obj.noun.category in {"directions", "limits"}
    ]
    faces = [obj for obj in objects if obj.rank == 6 and obj.noun.category == "face"]
    for target in targets:
        nearest = min(faces, key=lambda face: width((target, face))) if faces else None
        out.append(
            dict(
                pin=pin,
                kind=target.noun.category,
                numeral_class=target.numeral.category,
                direction_at=coord(at, target),
                local=show(written, target.start, target.end),
                nearest_face_at=coord(at, nearest) if nearest else "",
                nearest_face_reading=nearest.reading if nearest else "",
                same_clause=int(clause[target.start] == clause[nearest.start])
                if nearest
                else "",
                combined_width=width((target, nearest)) if nearest else "",
            )
        )


def stage_sequences(all_stages):
    ordered = sorted(all_stages)
    for index in range(len(ordered) - 6):
        candidate = ordered[index : index + 7]
        ladder = "".join(stage.category for stage in candidate).replace("P", "5")
        if ladder not in ORDERS or width(candidate) > STAGE_WINDOW:
            continue
        gaps = [b.start - a.start for a, b in zip(candidate, candidate[1:])]
        largest = max(gaps)
        if largest <= STAGE_GAP:
            yield ladder, candidate, largest


def row_for_sequence(pin, at, ladder, sequence, largest, numerals, words):
    lo, hi = sequence[0].start, sequence[-1].end
    nums = [(i, n) for i, n in numerals.items() if lo - 4 <= i <= hi + 4]
    associations = []
    for stage in sequence:
        prev = stage.start - 1
        while prev >= max(0, stage.start - 3) and words[prev] in {
            "مقام",
            "من",
            "هي",
            "هو",
            "اعني",
            "اي",
        }:
            prev -= 1
        entry = numerals.get(prev)
        if entry and entry[1].category == "ordinal":
            associations.append(f"{entry[0]}={stage.category}")
        else:
            associations.append("")
    mapping = " ".join(associations) if all(associations) else ""
    return dict(
        pin=pin,
        order=ladder,
        stage_five="execution"
        if any(s.category == "P" for s in sequence)
        else "permission",
        inline_ordinal_mapping=mapping,
        start=loc(at, lo),
        end=loc(at, hi),
        width=width(sequence),
        max_step=largest,
        tight=int(largest <= TIGHT_GAP),
        terms=" | ".join(f"{coord(at, s)}={s.spelling}" for s in sequence),
        number_cues=" | ".join(f"{loc(at, i)}={t.spelling}" for i, (_, t, _) in nums),
        seven_cue=" | ".join(
            f"{loc(at, i)}={words[i]}"
            for i in range(max(lo - 8, 0), min(hi + 9, len(words)))
            if words[i] in SEVEN or words[i] == "7"
        ),
    )


def variant_rows(pin, written, words, at):
    i = at.index((38, 6))
    assert words[i - 1 : i + 3] == ["في", "وجه", "السادس", "فاقطع"]
    out = []
    paragraph = [j for j, (p, _) in enumerate(at) if p == 38]
    original = written[paragraph[0] : paragraph[-1] + 1]
    local_i = i - paragraph[0]
    for source, forms_here in (
        ("PI", original),
        (
            "manual_collation",
            original[: local_i + 1] + ["جنة"] + original[local_i + 1 :],
        ),
    ):
        row = tokenize([(38, " ".join(forms_here))])
        local_w, local_n, local_at, local_clause = row
        _, objects = ranks(local_w, local_n, local_clause)
        figure_hits = figures(local_w, local_n, local_clause)
        assert not figure_hits["M"]
        relevant = next(
            obj for obj in objects if obj.numeral.start in (local_i + 1, local_i + 2)
        )
        geometry = closest_geometry(
            relevant, {k: Positions(figure_hits[k]) for k in "TQ"}
        )
        manual = source == "manual_collation"
        out.append(
            dict(
                pin=pin,
                source=source,
                coordinate="38.6–38.7 insertion" if manual else "38.6–38.7",
                local=" ".join(
                    forms_here[local_i - 1 : local_i + (4 if manual else 3)]
                ),
                face="وجه جنة" if manual else "وجه السادس",
                paradise="جنة السادس" if manual else "",
                ordinal_kind=relevant.noun.category,
                ordinal_reading=relevant.reading,
                geometry_width=width(geometry) if geometry else "",
                blind_mim_count=len(figure_hits["M"]),
                revision="three manuscript witnesses reported"
                if manual
                else "pinned inventory",
            )
        )
    return out


def compute(collection, school, quran, out):
    ordinal_hits, transfer, labels, directions, sequences, variants = (
        [],
        [],
        [],
        [],
        [],
        [],
    )
    ordinal_geometry = []
    summary = {panel: Counter() for panel in PANELS}
    record_sets = defaultdict(lambda: defaultdict(set))
    for pin, raw in documents(collection, school, quran):
        panel = pin[:2]
        written, words, at, clause = tokenize(raw, quran=panel == "QU")
        totals = summary[panel]
        totals["records"] += 1
        totals["tokens"] += len(words)
        numerals, objects = ranks(written, words, clause)
        figure_hits = figures(written, words, clause)
        ordinal_rows(pin, written, at, objects, totals, ordinal_hits)
        before = {
            k: totals[k]
            for k in ("blind_mim", "blind_mim_geometry", "blind_mim_transfer")
        }
        transfer_rows(pin, at, objects, figure_hits, totals, transfer)
        ordinal_geometry_rows(pin, at, objects, figure_hits, totals, ordinal_geometry)
        for k, v in before.items():
            if totals[k] > v:
                record_sets[panel][k].add(pin)
        if pin == "BB00019":
            variants = variant_rows(pin, written, words, at)
        if panel not in STUDY_PANELS:
            continue
        stages = [
            term(written, i, str(STAGES[word][0]), STAGES[word][1])
            for i, word in enumerate(words)
            if word in STAGES
        ]
        link_start = len(labels)
        label_rows(pin, written, words, at, clause, numerals, stages, labels)
        for row in labels[link_start:]:
            key = f"will_{row['rank']}_{row['kind']}"
            totals[key] += 1
            record_sets[panel][key].add(pin)
            if row["context_review"]:
                totals[row["context_review"]] += 1
                record_sets[panel][row["context_review"]].add(pin)
        direction_start = len(directions)
        direction_rows(pin, written, at, clause, objects, directions)
        for row in directions[direction_start:]:
            key = f"{row['kind']}_six_{row['numeral_class']}"
            totals[key] += 1
            if row["same_clause"]:
                totals[f"{key}_same_clause_face"] += 1
            record_sets[panel][key].add(pin)
        stages_with_execution = stages + [
            term(written, i, "P", EXECUTION[word])
            for i, word in enumerate(words)
            if word in EXECUTION
        ]
        stage_runs = list(stage_sequences(stages))
        stage_runs.extend(
            (ladder, sequence, largest)
            for ladder, sequence, largest in stage_sequences(stages_with_execution)
            if any(term.category == "P" for term in sequence)
        )
        for ladder, sequence, largest in stage_runs:
            sense = (
                "_execution" if any(term.category == "P" for term in sequence) else ""
            )
            key = f"stages_{ladder}{sense}"
            totals[key] += 1
            if largest <= TIGHT_GAP:
                totals[f"tight_{key}"] += 1
            record_sets[panel][key].add(pin)
            row = row_for_sequence(pin, at, ladder, sequence, largest, numerals, words)
            if row["inline_ordinal_mapping"]:
                totals[f"inline_labels_{key}"] += 1
            sequences.append(row)
    for name, rows in (
        ("ordinal-objects.csv", ordinal_hits),
        ("blind-mim.csv", transfer),
        ("ordinal-geometry.csv", ordinal_geometry),
        ("will-ordinals.csv", labels),
        ("six-directions.csv", directions),
        ("stage-orders.csv", sequences),
        ("face-variant.csv", variants),
    ):
        csv_file(out, name, rows)
    for panel, counts in summary.items():
        for key in (
            "blind_mim",
            "erasure_mim",
            "blind_mim_geometry",
            "blind_mim_transfer",
        ):
            counts.setdefault(key, 0)
        for kind in sorted(TRANSFER_OBJECTS):
            for key in (
                f"{kind}_6_ordinal",
                f"ordinal_geometry_{kind}",
                f"intersection_{kind}",
            ):
                counts.setdefault(key, 0)
        if panel in STUDY_PANELS:
            counts.setdefault("second_correspondence", 0)
            for rank in sorted(POSITION_RANKS):
                for category in ("ordinal", "cardinal", "number"):
                    counts.setdefault(f"will_{rank}_{category}", 0)
            for key in ("directions", "limits"):
                for category in sorted(DIRECTION_RANKS):
                    counts.setdefault(f"{key}_six_{category}", 0)
                    counts.setdefault(f"{key}_six_{category}_same_clause_face", 0)
            for order in ORDERS:
                for mode in ("", "_execution"):
                    for prefix in ("", "tight_", "inline_labels_"):
                        counts.setdefault(f"{prefix}stages_{order}{mode}", 0)
    report = {
        panel: dict(
            counts=summary[panel],
            distinct_records={
                key: len(pins) for key, pins in record_sets[panel].items()
            },
        )
        for panel in PANELS
    }
    (out / "rank-summary.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
        encoding="utf-8",
    )
    return report


if __name__ == "__main__":
    args = arguments()
    compute(args.collection, args.school_docx, args.quran_json, HERE)
