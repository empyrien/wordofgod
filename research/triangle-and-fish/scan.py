"""Count the preregistered two-word figure, related vocabulary and name candidates."""

import argparse
import csv
from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
from dataclasses import dataclass, field
from functools import lru_cache
from hashlib import sha256
from itertools import product
import json
from pathlib import Path
import re
import sys
import unicodedata as ud

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "third-word"))
from passages import DIGITS, raw_rows  # noqa: E402

PANELS = ("BH", "BB", "AB", "SA", "SK", "QU")
WIDTH = 192
RADIUS = 48
NAME_GAP = 6
# The two occurrences read as proper names during the BH context review.
REVIEWED_ALI = {("BH00032", (20, 3)), ("BH00032", (22, 69))}
PAIRS = ("FH", "FS", "HS")
MODES = ("literal", "broad")
SENSITIVITIES = ("192", "48")
NAME_RULES = (
    "ali",
    "muhammad",
    "wali",
    "habib",
    "either_name",
    "either_ya_name",
    "either_title",
    "both_names",
    "both_ya_names",
    "no_name",
    "no_title",
    "no_name_or_title",
    "no_ya_name_or_title",
    "conventional",
    "reviewed_name",
    "no_reviewed_name_or_title",
)
FOLD = str.maketrans("آأإٱیکىۀ", "اااايكيه")
SKIP = "ـ\u200c\u200d"
ARABIC = "".join(
    char
    for start, stop in ((0x0600, 0x0900), (0xFB50, 0xFE00), (0xFE70, 0xFF00))
    for code in range(start, stop)
    if (char := chr(code)).isalpha()
    and "ARABIC" in ud.name(char, "")
    and char not in SKIP
)
MARKS = "".join(chr(i) for i in range(0x110000) if ud.category(chr(i)).startswith("M"))
WORD_RE = re.compile(
    rf"{DIGITS.pattern}|[{re.escape(ARABIC)}][{re.escape(ARABIC + MARKS + SKIP)}]*"
)
MAQSURA = re.compile(r"ى[^\w]*$")
SHADDA = "ّ"
POSSESSIVES = ("ه", "ها", "هما", "هم", "هن", "ك", "كما", "كم", "كن", "نا", "ي")
CLITICS = ("", "و", "ف")
PREPOSITIONS = ("", "ب", "ك", "ل")
PLAIN = tuple(c + p for c in CLITICS for p in PREPOSITIONS)
ARTICLE = tuple(
    c + ("لل" if p == "ل" else p + "ال") for c in CLITICS for p in PREPOSITIONS
)
PROPER_CUES = frozenset(
    "يا فيا ويا سيد السيد ميرزا حضرة حضرت جناب شيخ الشيخ ملا مولانا مولاي مولانا امام الإمام افندي خان بن ابن رسول النبي".split()
)
QUOTE_CUES = frozenset(
    "قال فقال وقال قوله بقوله لقوله روي ورد يقول تلى وتلى ذكر اقول واقول قران القرآن الاية الايات".split()
)
LABELS = {
    "F": "fire",
    "H": "fish",
    "S": "sea",
    "A": "ali",
    "M": "muhammad",
    "W": "wali",
    "B": "habib",
    "G": "figure",
}


@dataclass(frozen=True, order=True)
class Hit:
    start: int
    end: int
    kind: str
    lemma: str
    flag: str = ""


def forms(stems, *, suffixes=(), article=True):
    words = {
        prefix + stem + end: stem
        for prefix, stem, end in product(PLAIN, stems, ("", *suffixes))
    }
    if article:
        words.update({prefix + stem: stem for prefix, stem in product(ARTICLE, stems)})
    return words


def lexical():
    result = {}
    for kind, stems in {
        "F": ("نار", "نيران"),
        "H": ("حوت", "حيتان", "ماهي"),
        "S": ("بحر", "بحار", "يم", "دريا"),
        "W": ("ولي",),
        "B": ("حبيب",),
    }.items():
        for term, lemma in forms(stems, suffixes=(*POSSESSIVES, "ا")).items():
            result.setdefault(term, []).append((kind, lemma))
    for kind, stem in (("A", "علي"), ("M", "محمد")):
        for term in forms((stem,), suffixes=("ا",), article=False):
            result.setdefault(term, []).append((kind, stem))
    for kind, lemma in (("H", "ماهي"), ("S", "دريا")):
        for term in forms(
            (lemma,), suffixes=("ها", "هاي", "هايش", "شان", "مان", "تان")
        ).keys():
            item = (kind, lemma)
            if item not in result.setdefault(term, []):
                result[term].append(item)
    return result


LEX = lexical()
FIGURE = forms(("شكل",))
BROAD = forms(("مثلث", "تثليث"), suffixes=POSSESSIVES)
PERSIAN_LAST = forms(("گوش",), suffixes=(*POSSESSIVES, "هاي"))
EXACT_LAST = {"تثليث", "التثليث"}


@lru_cache(maxsize=150000)
def folded(token):
    if token[0].isdecimal():
        return str(int(token.replace(",", "").replace("٬", "")))
    return "".join(
        c
        for c in token.translate(FOLD)
        if c not in SKIP and not ud.category(c).startswith("M")
    )


def tokenize(rows):
    written, words, at = [], [], []
    for paragraph, value in rows:
        verse = ud.normalize("NFKC", value)
        for n, token in enumerate(WORD_RE.findall(verse), 1):
            written.append(token)
            words.append(folded(token))
            at.append((paragraph, n))
    return written, words, at


def documents(collection, school, quran):
    yield from raw_rows(collection, school)
    blob = quran.read_bytes()
    assert (
        sha256(blob).hexdigest()
        == "d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4"
    )
    for surah in json.loads(blob):
        yield (
            f"QU{surah['id']:03}",
            (
                (v["id"], v["text"].replace("ۥ", "").replace("ۦ", ""))
                for v in surah["verses"]
            ),
        )


def flagged(index, kind, lemma, written, words):
    word = written[index]
    clues = []
    if kind in ("A", "W") and MAQSURA.search(word) and SHADDA not in word:
        clues.append("maqsurah")
    elif kind in ("A", "W") and SHADDA in word:
        clues.append("shadda")
    elif kind == "A":
        clues.append("ya_ambiguous")
    if kind == "F" and lemma == "نيران":
        clues.append("niran_reading")
    if kind == "S" and lemma in ("بحر", "يم"):
        clues.append("sea_homograph")
        if words[index] in {"يمكن", "ويمكن", "فيمكن", "فيما", "وفيما", "ففيما"}:
            clues.append("possible_nonsea")
    if kind == "H" and lemma == "ماهي":
        clues.append("persian_or_arabic")
    if set(words[max(0, index - 2) : index + 3]) & PROPER_CUES:
        clues.append("person_cue")
    if set(words[max(0, index - 6) : index + 7]) & QUOTE_CUES:
        clues.append("quote_cue")
    return "+".join(clues)


def hits(written, words):
    groups = defaultdict(list)
    for i, word in enumerate(words):
        for kind, lemma in LEX.get(word, ()):
            groups[kind].append(
                Hit(i, i, kind, lemma, flagged(i, kind, lemma, written, words))
            )
        next_word = words[i + 1] if i + 1 < len(words) else ""
        if word in FIGURE and next_word in EXACT_LAST:
            groups["literal"].append(Hit(i, i + 1, "G", "شكل التثليث"))
            groups["broad"].append(Hit(i, i + 1, "G", "شكل التثليث"))
        elif word in BROAD and not (
            i and words[i - 1] in FIGURE and word in EXACT_LAST
        ):
            groups["broad"].append(Hit(i, i, "G", BROAD[word]))
        elif word in ("سه", "وسه") and next_word in PERSIAN_LAST:
            groups["broad"].append(Hit(i, i + 1, "G", "سه گوش"))
        elif word in ("سهگوش", "وسهگوش"):
            groups["broad"].append(Hit(i, i, "G", "سه گوش"))
    return groups


def loc(at, i):
    return ".".join(map(str, at[i]))


def span(witness):
    return min(hit.start for hit in witness), max(hit.end for hit in witness)


def order(witness):
    return "".join(hit.kind for hit in sorted(witness))


class Index:
    def __init__(self, group):
        self.group = group
        self.starts = [hit.start for hit in group]

    def between(self, left, right):
        return self.group[
            bisect_left(self.starts, left) : bisect_right(self.starts, right)
        ]


def witnesses(anchor, others):
    for main in anchor:
        lower = main.end - WIDTH + 1
        upper = main.start + WIDTH - 1
        for tail in product(*(other.between(lower, upper) for other in others)):
            example = (main, *tail)
            a, b = span(example)
            if b - a < WIDTH:
                yield example


def near_shape(witness):
    shape = witness[0]
    a, b = span(witness)
    return a >= shape.start - RADIUS and b <= shape.end + RADIUS


def coordinates(at, written, hit):
    end = f"–{loc(at, hit.end)}" if hit.end != hit.start else ""
    spelling = " ".join(written[hit.start : hit.end + 1])
    flag = f"~{hit.flag}" if hit.flag else ""
    return f"{loc(at, hit.start)}{end}={spelling}{flag}"


def source_row(pin, at, written, hit):
    return dict(
        pin=pin,
        coordinate=loc(at, hit.start),
        end=loc(at, hit.end),
        lemma=hit.lemma,
        spelling=" ".join(written[hit.start : hit.end + 1]),
        cue=hit.flag,
        local=" ".join(written[max(0, hit.start - 3) : hit.end + 4]),
    )


@dataclass
class Cluster:
    left: int
    right: int
    counts: Counter = field(default_factory=Counter)
    hits: set = field(default_factory=set)
    closest: tuple = ()

    def add(self, example):
        self.counts[order(example)] += 1
        self.hits.update(example)
        self.keep_closest(example)

    def keep_closest(self, example):
        a, b = span(example)
        point = (b - a + 1, a, b, tuple(sorted(example)))
        if not self.closest or point < self.closest:
            self.closest = point

    def join(self, other):
        self.right = max(self.right, other.right)
        self.counts.update(other.counts)
        self.hits.update(other.hits)
        self.closest = min(self.closest, other.closest)


class Windows:
    def __init__(self):
        self.by_start = {}

    def add(self, witness):
        a, b = span(witness)
        if a not in self.by_start:
            self.by_start[a] = Cluster(a, b)
        cluster = self.by_start[a]
        cluster.right = max(cluster.right, b)
        cluster.add(witness)

    def clusters(self):
        previous = None
        for _, current in sorted(self.by_start.items()):
            if previous is not None and current.left <= previous.right:
                previous.join(current)
            else:
                if previous is not None:
                    yield previous
                previous = current
        if previous is not None:
            yield previous


def row_for_cluster(rule, pin, cluster, at, written):
    shortest_width, shortest_left, shortest_right, shortest = cluster.closest
    row = dict(
        rule=rule,
        pin=pin,
        start=loc(at, cluster.left),
        end=loc(at, cluster.right),
        width=cluster.right - cluster.left + 1,
        tuples=sum(cluster.counts.values()),
        shortest_start=loc(at, shortest_left),
        shortest_end=loc(at, shortest_right),
        shortest_width=shortest_width,
        shortest_terms=" | ".join(
            f"{h.kind}:{coordinates(at, written, h)}" for h in shortest
        ),
        orders=" ".join(
            f"{key}:{cluster.counts[key]}" for key in sorted(cluster.counts)
        ),
    )
    for kind, label in LABELS.items():
        row[label] = " | ".join(
            coordinates(at, written, h) for h in sorted(cluster.hits) if h.kind == kind
        )
    return row


def summarize_windows(rules, pin, at, written, totals, output):
    for rule, windows in sorted(rules.items()):
        if not windows.by_start:
            continue
        metrics = totals[rule]
        metrics["records"] += 1
        for cluster in windows.clusters():
            metrics["clusters"] += 1
            metrics["tuples"] += sum(cluster.counts.values())
            for code, n in cluster.counts.items():
                metrics[f"order_{code}"] += n
            output.append(row_for_cluster(rule, pin, cluster, at, written))


def geometry(pin, groups, at, written, totals, output, record_rows, anchors):
    indexed = {key: Index(groups[key]) for key in "FHS"}
    for mode in MODES:
        if not groups[mode]:
            continue
        metrics = totals[mode]
        metrics["anchor_records"] += 1
        metrics["anchors"] += len(groups[mode])
        rules = defaultdict(Windows)
        record_categories = "".join(t for t in "FHS" if groups[t])
        for shape in groups[mode]:
            anchor_row = source_row(pin, at, written, shape)
            anchor_row["mode"] = mode
            anchor_row["record_categories"] = record_categories
            for suffix, within in (("192", None), ("48", near_shape)):
                full = list(witnesses([shape], [indexed[t] for t in "FHS"]))
                if within:
                    full = [w for w in full if within(w)]
                if full:
                    anchor_row[f"joint_{suffix}"] = 1
                    for w in full:
                        rules[f"{mode}_{suffix}_FHS"].add(w)
                else:
                    anchor_row[f"joint_{suffix}"] = 0
                near_pairs = []
                for pair in PAIRS:
                    paired = witnesses([shape], [indexed[t] for t in pair])
                    qualifying = [w for w in paired if not within or within(w)]
                    if qualifying:
                        near_pairs.append(pair)
                    missing = (set("FHS") - set(pair)).pop()
                    for w in qualifying:
                        rules[f"{mode}_{suffix}_{pair}"].add(w)
                        if not full:
                            rules[f"{mode}_{suffix}_miss_{pair}"].add(w)
                        candidate_forms = extending(w, indexed[missing])
                        if not any(
                            not within or within(form) for form in candidate_forms
                        ):
                            rules[f"{mode}_{suffix}_partial_{pair}"].add(w)
                    if qualifying and not full:
                        metrics[f"anchors_{suffix}_miss_{pair}"] += 1
                anchor_row[f"pairs_{suffix}"] = " ".join(near_pairs)
                metrics[f"anchors_{suffix}_joint"] += bool(full)
            anchors.append(anchor_row)
        summarize_windows(rules, pin, at, written, totals, output)
        if len(record_categories) >= 2:
            record_row = dict(pin=pin, mode=mode, categories=record_categories)
            for kind in "GFHS":
                occurrences = groups[mode if kind == "G" else kind]
                record_row[LABELS[kind] + "_count"] = len(occurrences)
                record_row[LABELS[kind] + "_first"] = (
                    coordinates(at, written, occurrences[0]) if occurrences else ""
                )
            record_rows.append(record_row)
            for pair in PAIRS:
                if set(pair) <= set(record_categories):
                    metrics[f"records_any_{pair}"] += 1
                    if len(record_categories) == 2:
                        metrics[f"records_any_miss_{pair}"] += 1
            metrics["records_any_joint"] += record_categories == "FHS"


def name_pairs(ali, muhammad):
    index = Index(muhammad)
    for a in ali:
        for m in index.between(a.start - NAME_GAP, a.start + NAME_GAP):
            if m.start != a.start:
                yield a, m


def extending(motif, index):
    left, right = span(motif)
    for candidate in index.between(right - WIDTH + 1, left + WIDTH - 1):
        yield (*motif, candidate)


def name_tests(pin, groups, at, written, totals, output, keep_names):
    rules = defaultdict(Windows)
    indexed = {key: Index(groups[key]) for key in "FSAMWB"}
    for motif in witnesses(groups["H"], [indexed["F"], indexed["S"]]):
        rules["conventional_192"].add(motif)
        if not keep_names:
            continue
        extras = {key: list(extending(motif, indexed[key])) for key in "AMWB"}
        ali_with_ya = [row[-1] for row in extras["A"] if "maqsurah" not in row[-1].flag]
        muhammad = [row[-1] for row in extras["M"]]
        reviewed = [
            row for row in extras["A"] if (pin, at[row[-1].start]) in REVIEWED_ALI
        ]
        for row in reviewed:
            rules["reviewed_name_192"].add(row)
        if not reviewed:
            rules["no_reviewed_name_or_title_192"].add(motif)
        if not any(extras.values()):
            rules["no_name_or_title_192"].add(motif)
        if not (ali_with_ya or muhammad or extras["W"] or extras["B"]):
            rules["no_ya_name_or_title_192"].add(motif)
        if not (extras["A"] or extras["M"]):
            rules["no_name_192"].add(motif)
        if not (extras["W"] or extras["B"]):
            rules["no_title_192"].add(motif)
        for key, rows in extras.items():
            for row in rows:
                named = key in "AM"
                rules["either_name_192" if named else "either_title_192"].add(row)
                rules[f"{LABELS[key]}_192"].add(row)
                if named and "maqsurah" not in row[-1].flag:
                    rules["either_ya_name_192"].add(row)
        for a, m in name_pairs([row[-1] for row in extras["A"]], muhammad):
            example = (*motif, a, m)
            left, right = span(example)
            if right - left < WIDTH:
                rules["both_names_192"].add(example)
                if "maqsurah" not in a.flag:
                    rules["both_ya_names_192"].add(example)
    summarize_windows(rules, pin, at, written, totals, output)


def disputed_fish(pin, words, at, original):
    """Compare the printed reading with the reported alternate spelling at one offset."""
    index = at.index((2, 56))
    assert words[index] == "حيتان"
    rows = []
    sea = Index(original["S"])
    fire = Index(original["F"])
    closest_sea = min(original["S"], key=lambda h: abs(h.start - index))
    nearby_fire = fire.between(index - WIDTH + 1, index + WIDTH - 1)
    for reading in ("حيتان", "حيطان"):
        fish = [Hit(index, index, "H", reading)] if reading == "حيتان" else []
        matches = list(witnesses(fish, [fire, sea]))
        rows.append(
            dict(
                pin=pin,
                coordinate=loc(at, index),
                reading=reading,
                status="inventory" if fish else "reported_alternate",
                nearest_sea=loc(at, closest_sea.start),
                nearest_sea_word=words[closest_sea.start],
                nearest_sea_width=abs(closest_sea.start - index) + 1,
                local_fire=" ".join(loc(at, h.start) for h in nearby_fire),
                fish_sea_fire_tuples=len(matches),
                name_or_title_tuples=0 if not matches else "see bh-names.csv",
            )
        )
    return rows


def completed_counts(counter):
    for metric in ("clusters", "records", "tuples"):
        counter.setdefault(metric, 0)


def zero_counts(geometry_counts, convention_counts, name_counts):
    for panel in PANELS:
        completed_counts(convention_counts[panel]["conventional_192"])
        totals = geometry_counts[panel]
        for mode in MODES:
            metrics = totals[mode]
            for metric in ("anchors", "anchor_records", "records_any_joint"):
                metrics.setdefault(metric, 0)
            for pair in PAIRS:
                metrics.setdefault(f"records_any_{pair}", 0)
                metrics.setdefault(f"records_any_miss_{pair}", 0)
            for width in SENSITIVITIES:
                metrics.setdefault(f"anchors_{width}_joint", 0)
                for pair in PAIRS:
                    metrics.setdefault(f"anchors_{width}_miss_{pair}", 0)
                for suffix in (
                    "FHS",
                    *PAIRS,
                    *(f"miss_{p}" for p in PAIRS),
                    *(f"partial_{p}" for p in PAIRS),
                ):
                    completed_counts(totals[f"{mode}_{width}_{suffix}"])
    for rule in NAME_RULES:
        completed_counts(name_counts[f"{rule}_192"])


def csv_file(out, name, rows):
    with (out / name).open("w", encoding="utf-8", newline="") as file:
        writer = csv.DictWriter(file, fieldnames=list(rows[0]), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def arguments():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("school_docx", type=Path)
    parser.add_argument("quran_json", type=Path)
    return parser.parse_args()


def scan(collection, school, quran, out):
    anchor_rows, geometry_rows, record_rows, convention_rows, name_rows = (
        [],
        [],
        [],
        [],
        [],
    )
    coverage = {panel: Counter() for panel in PANELS}
    geometry_counts = {panel: defaultdict(Counter) for panel in PANELS}
    convention_counts = {panel: defaultdict(Counter) for panel in PANELS}
    name_counts = defaultdict(Counter)
    variant_rows = []
    for pin, raw in documents(collection, school, quran):
        panel = pin[:2]
        written, words, at = tokenize(raw)
        coverage[panel]["records"] += 1
        coverage[panel]["tokens"] += len(at)
        groups = hits(written, words)
        if pin == "BH00135":
            variant_rows = disputed_fish(pin, words, at, groups)
        geometry(
            pin,
            groups,
            at,
            written,
            geometry_counts[panel],
            geometry_rows,
            record_rows,
            anchor_rows,
        )
        if all(groups[t] for t in "FHS"):
            name_tests(
                pin,
                groups,
                at,
                written,
                convention_counts[panel],
                convention_rows,
                False,
            )
            if panel == "BH":
                name_tests(pin, groups, at, written, name_counts, name_rows, True)
    for filename, rows in (
        ("anchors.csv", anchor_rows),
        ("geometry.csv", geometry_rows),
        ("geometry-records.csv", record_rows),
        ("fish-sea-fire.csv", convention_rows),
        ("bh-names.csv", name_rows),
        ("bh00135-variants.csv", variant_rows),
    ):
        csv_file(out, filename, rows)
    zero_counts(geometry_counts, convention_counts, name_counts)
    summary = dict(
        coverage=coverage, geometry=geometry_counts, conventional=convention_counts
    )
    for filename, report in (
        ("summary.json", summary),
        ("bh-names-summary.json", name_counts),
    ):
        (out / filename).write_text(
            json.dumps(report, ensure_ascii=False, indent=2, sort_keys=True) + "\n",
            encoding="utf-8",
        )
    return summary, name_counts


if __name__ == "__main__":
    args = arguments()
    scan(args.collection, args.school_docx, args.quran_json, HERE)
