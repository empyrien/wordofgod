"""Census of letter-count cues and nearby one-letter substitutions."""

from argparse import ArgumentParser
from collections import Counter, defaultdict
import csv
import gzip
from hashlib import sha256
from io import TextIOWrapper
from itertools import combinations
import json
from pathlib import Path
import re
import sys
from typing import NamedTuple

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "land-and-lord"))
from turns import normalized  # noqa: E402
from references import raw_rows  # noqa: E402
from passages import DIGITS  # noqa: E402

PANELS = ("BH", "BB", "AB", "SA", "SK", "QU")
QHASH = "d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4"
LENGTHS = tuple(range(3, 11))
EXCERPT = "باب الجحيم سبعة احرف علي ظل الجنان بحكم النيرين حر النيران"
KNOWN_CUE = ("BB00002", 2189, 8)
NOUNS = ("النيرين", "النيران")
CONJ = ("", "و", "ف")
PREP = ("", "ب", "ك", "ل")
DETACHED = frozenset(("و", "ف", "ب", "ك", "ل", "ال", "لل"))
NUMBER_FORMS = {
    3: "ثلاث ثلاثة ثلاثه ثلاثا ثلث ثلثة ثلثه ثلثا سه",
    4: "اربع اربعة اربعه اربعا چهار چار",
    5: "خمس خمسة خمسه خمسا پنج",
    6: "ست ستة سته ستا شش",
    7: "سبع سبعة سبعه سبعا هفت",
    8: "ثمان ثماني ثمانيا ثمانية ثمانيه ثمنية ثمنيه هشت",
    9: "تسع تسعة تسعه تسعا نه",
    10: "عشر عشرة عشره عشرا ده",
}
LETTER_FORMS = "حرف احرف حروف حرفا احرفا حروفا".split()
PREF_DIGIT = re.compile(r"(?<!\w)([وف][بلك]?|[بلك]|[وف]?ال|[وف]?لل)$")
CUE_FIELDS = (
    "cue_id panel pin paragraph start end orientation N scope number_form "
    "number_stem number_conjunction number_preposition number_article digit_original "
    "attached_digit_prefix letter_form letter_stem letter_conjunction letter_preposition "
    "letter_article internal_detached outside_detached duplicate_exact duplicate_side known "
    "reading_status reading_note reviewed_repeat_group context before_count after_count"
)
PERSIAN_TENS = frozenset("بيست سي چهل پنجاه شصت هفتاد هشتاد نود صد دويست".split())
ARABIC_TEEN_TAIL = frozenset("عشر عشرة عشره عشرا".split())
ARABIC_TENS = frozenset(
    "عشرون عشرين ثلاثون ثلاثين اربعون اربعين خمسون خمسين ستون ستين سبعون سبعين ثمانون ثمانين تسعون تسعين".split()
)
ARABIC_ONE_TWO = frozenset(
    "احد احدي واحد واحدة اثنا اثني اثنتا اثنتي اثنان اثنين".split()
)
HIT_FIELDS = "left right distance length changed_pos left_word right_word left_letter right_letter exchange intervening"


class Form(NamedTuple):
    stem: str
    conjunction: str
    preposition: str
    article: str
    number: int = 0


class Cue(NamedTuple):
    start: int
    end: int
    n: int
    number_at: int
    letter_at: int
    number: Form
    letter: Form
    digit: str
    attached_digit_prefix: str
    internal_detached: str
    outside_detached: str


def spellings(entries):
    out = {}
    for stem, n in entries:
        for conjunction in CONJ:
            for prep in PREP:
                out[conjunction + prep + stem] = Form(stem, conjunction, prep, "", n)
                article = "لل" if prep == "ل" else prep + "ال"
                out[conjunction + article + stem] = Form(
                    stem, conjunction, prep, "ال", n
                )
    return out


NUMBERS = spellings(
    (stem, n) for n, variants in NUMBER_FORMS.items() for stem in variants.split()
)
NUMBERS.update({str(n): Form(str(n), "", "", "", n) for n in LENGTHS})
LETTERS = spellings((stem, 0) for stem in LETTER_FORMS)
NOUN_FORMS = {
    token: Form("ال" + form.stem, form.conjunction, form.preposition, form.article)
    for token, form in spellings((noun[2:], 0) for noun in NOUNS).items()
    if form.article
}


def source_rows(base, school, qfile):
    yield from raw_rows(base, school)
    blob = qfile.read_bytes()
    assert sha256(blob).hexdigest() == QHASH
    for s in json.loads(blob):
        yield (
            f"QU{s['id']:03}",
            [
                (v["id"], v["text"].replace("ۥ", "").replace("ۦ", ""))
                for v in s["verses"]
            ],
        )


def digit_info(raw, words):
    positions = [i for i, w in enumerate(words) if w.isdecimal()]
    found = list(DIGITS.finditer(raw))
    assert len(positions) == len(found)
    out = {}
    for i, match in zip(positions, found, strict=True):
        m = PREF_DIGIT.search(raw[max(0, match.start() - 6) : match.start()])
        prefix = m[0] if m and i and words[i - 1] == m[0] else ""
        out[i] = match[0], prefix
    return out


def cue_forms(words, raw):
    numbers = [(i, NUMBERS[w]) for i, w in enumerate(words) if w in NUMBERS]
    if not numbers:
        return
    digits = (
        digit_info(raw, words) if any(words[i].isdecimal() for i, _ in numbers) else {}
    )
    for i, n in numbers:
        digit, attached = digits.get(i, ("", ""))
        number_start = i - bool(attached)
        for j in (number_start - 2, number_start - 1, i + 1, i + 2):
            if not 0 <= j < len(words) or words[j] not in LETTERS:
                continue
            first, last = min(number_start, j), max(i, j)
            between = (
                words[j + 1 : number_start] if j < number_start else words[i + 1 : j]
            )
            if between and between[0] not in DETACHED:
                continue
            outside = words[first - 1] if first and words[first - 1] in DETACHED else ""
            yield Cue(
                first,
                last,
                n.number,
                i,
                j,
                n,
                LETTERS[words[j]],
                digit,
                attached,
                " ".join(between),
                outside,
            )


def cue_scope(cue):
    if cue.internal_detached:
        return "detached_between"
    if cue.attached_digit_prefix:
        return "attached_to_digit"
    if cue.number.preposition or cue.letter.preposition:
        return "bound_preposition"
    if cue.number.conjunction or cue.letter.conjunction:
        return "bound_conjunction"
    if cue.number.article or cue.letter.article:
        return "article_only"
    return "literal_bare"


def one_change(a, b):
    if len(a) != len(b):
        return None
    changed = -1
    for i, (left, right) in enumerate(zip(a, b, strict=True)):
        if left != right:
            if changed >= 0:
                return None
            changed = i
    return changed if changed >= 0 else None


def letters(word):
    return word.isalpha()


class Hit(NamedTuple):
    left: int
    right: int
    change: int


def possible_hits(words, start, stop):
    groups = defaultdict(list)
    for i in range(start, stop):
        if len(words[i]) in LENGTHS and letters(words[i]):
            groups[len(words[i])].append(i)
    pair_counts = Counter()
    gap_counts = Counter()
    hits = []
    for n, indices in groups.items():
        for a, b in combinations(indices, 2):
            pair_counts[n] += 1
            gap_counts[n] += b - a == 2
            if (c := one_change(words[a], words[b])) is not None:
                hits.append(Hit(a, b, c))
    return pair_counts, gap_counts, hits


def hit_fields(words, hit):
    a, b, c = hit
    x, y = words[a][c], words[b][c]
    return {
        "left": a + 1,
        "right": b + 1,
        "distance": b - a,
        "length": len(words[a]),
        "changed_pos": c + 1,
        "left_word": words[a],
        "right_word": words[b],
        "left_letter": x,
        "right_letter": y,
        "exchange": "ya_to_alif"
        if (x, y) == ("ي", "ا")
        else "alif_to_ya"
        if (x, y) == ("ا", "ي")
        else "other",
        "intervening": " ".join(words[a + 1 : b]),
    }


def tests(row):
    gap = row["distance"] == 2
    swap = row["exchange"] != "other"
    sixth = row["changed_pos"] == 6
    return {
        "forward_sixth_gap2": gap and sixth and row["exchange"] == "ya_to_alif",
        "either_sixth_gap2": gap and sixth and swap,
        "either_any_position_gap2": gap and swap,
        "any_substitution_gap2": gap,
        "any_substitution_any_distance": True,
    }


def all_gap_two(words):
    possible = 0
    hits = []
    for i in range(len(words) - 2):
        if (
            len(words[i]) != 7
            or len(words[i + 2]) != 7
            or not (letters(words[i]) and letters(words[i + 2]))
        ):
            continue
        possible += 1
        if (change := one_change(words[i], words[i + 2])) is not None:
            hits.append(Hit(i, i + 2, change))
    return possible, hits


def noun_locations(pin, p, words, offset):
    for i, token in enumerate(words):
        if (form := NOUN_FORMS.get(token)) is not None:
            yield {
                "pin": pin,
                "paragraph": p,
                "token": i + 1,
                "joined_token": offset + i + 1,
                "word": token,
                "noun": form.stem,
                "preposition": form.preposition,
                "conjunction": form.conjunction,
                "context": " ".join(words[max(0, i - 4) : i + 5]),
            }


def all_nouns(hits):
    for j, left in enumerate(hits):
        for i in range(j + 1, len(hits)):
            right = hits[i]
            width = right["joined_token"] - left["joined_token"] + 1
            if width > 48:
                break
            if left["noun"] == right["noun"]:
                continue
            yield {
                "pin": left["pin"],
                "left_paragraph": left["paragraph"],
                "right_paragraph": right["paragraph"],
                "left": left["token"],
                "right": right["token"],
                "width": width,
                "first_noun": left["noun"],
                "second_noun": right["noun"],
                "first_form": left["word"],
                "second_form": right["word"],
                "first_preposition": left["preposition"],
                "second_preposition": right["preposition"],
                "first_conjunction": left["conjunction"],
                "second_conjunction": right["conjunction"],
                "scope": "bound_preposition"
                if left["preposition"] or right["preposition"]
                else "bound_conjunction"
                if left["conjunction"] or right["conjunction"]
                else "bare",
                "left_context": left["context"],
                "right_context": right["context"],
            }


def compound_number(words, cue):
    i = cue.number_at
    prev = words[i - 1] if i > 0 else ""
    nxt = words[i + 1] if i + 1 < len(words) else ""
    prev_form = NUMBERS.get(prev)
    if cue.number.stem in ARABIC_TEEN_TAIL and (
        prev in ARABIC_ONE_TWO or (prev_form and prev_form.number in range(3, 10))
    ):
        return True
    if cue.n in range(3, 10) and nxt in ARABIC_TEEN_TAIL:
        return True
    if i >= 2 and prev == "و" and words[i - 2] in PERSIAN_TENS | ARABIC_TENS:
        return True
    if nxt.startswith("و") and nxt[1:] in ARABIC_TENS:
        return True
    return nxt == "و" and i + 2 < len(words) and words[i + 2] in ARABIC_TENS


def contextual_reading(words, cue):
    if compound_number(words, cue):
        return "excluded", "Number forms part of a compound numeral."
    if (
        cue.n == 7
        and cue.letter.stem == "حروف"
        and cue.letter_at < cue.number_at
        and any(w.endswith("ذات") for w in words[max(0, cue.start - 2) : cue.start])
    ):
        return "seven_letter_title", "The seven letters are used in an epithet."
    return "surface", ""


def make_cue_row(pin, p, words, cue):
    a, b, n = cue[:3]
    original = (pin, p, a) == KNOWN_CUE
    same_sentence = " " + EXCERPT + " " in " " + " ".join(words) + " "
    status, note = contextual_reading(words, cue)
    return {
        "cue_id": f"{pin}:{p}:{a + 1}-{b + 1}:{n}",
        "panel": pin[:2],
        "pin": pin,
        "paragraph": p,
        "start": a + 1,
        "end": b + 1,
        "orientation": "number_then_letters"
        if cue.number_at < cue.letter_at
        else "letters_then_number",
        "N": n,
        "scope": cue_scope(cue),
        "number_form": words[cue.number_at],
        "number_stem": cue.number.stem,
        "number_conjunction": cue.number.conjunction,
        "number_preposition": cue.number.preposition,
        "number_article": cue.number.article,
        "digit_original": cue.digit,
        "attached_digit_prefix": cue.attached_digit_prefix,
        "letter_form": words[cue.letter_at],
        "letter_stem": cue.letter.stem,
        "letter_conjunction": cue.letter.conjunction,
        "letter_preposition": cue.letter.preposition,
        "letter_article": cue.letter.article,
        "internal_detached": cue.internal_detached,
        "outside_detached": cue.outside_detached,
        "duplicate_exact": "",
        "duplicate_side": "",
        "known": "original" if original else "same_sentence" if same_sentence else "",
        "reading_status": status,
        "reading_note": note,
        "reviewed_repeat_group": "",
        "context": " ".join(words[max(0, a - 16) : b + 17]),
        "before_count": min(a, 16),
        "after_count": min(len(words) - b - 1, 16),
    }


def context_keys(words, cue):
    a, b, n = cue[:3]
    full = tuple(words[max(0, a - 16) : b + 17])
    right = tuple(words[b + 1 : b + 13])
    left = tuple(words[max(0, a - 12) : a])
    orient = cue.number_at < cue.letter_at
    anchor = (n, orient, cue.number.stem, cue.letter.stem)
    sides = [
        (kind, anchor, span)
        for kind, span in (("before", left), ("after", right))
        if len(span) >= 8
    ]
    return full, sides


def add_duplicates(records):
    exact = defaultdict(list)
    side = defaultdict(list)
    for row, full, keys in records:
        exact[full].append(row)
        for key in keys:
            side[key].append(row)
    for rows in exact.values():
        if len(rows) > 1:
            label = min(r["cue_id"] for r in rows)
            for row in rows:
                row["duplicate_exact"] = label
    for key, rows in side.items():
        if len(rows) > 1:
            label = f"{key[0]}:{min(r['cue_id'] for r in rows)}"
            for row in rows:
                row["duplicate_side"] = " ".join(
                    sorted({label, *row["duplicate_side"].split()})
                )


def apply_readings(records, path):
    if path is None:
        return
    indexed = {row["cue_id"]: row for row, _, _ in records}
    assert len(indexed) == len(records)
    with path.open(encoding="utf-8", newline="") as f:
        checked = set()
        for item in csv.DictReader(f):
            key = item.pop("cue_id")
            assert key in indexed and key not in checked
            checked.add(key)
            assert item["reading_status"] in (
                "letter_count",
                "seven_letter_title",
                "excluded",
                "ambiguous",
                "overlap",
            )
            indexed[key].update(item)
    assert all(
        row["reading_status"] != "surface" for row in indexed.values() if row["N"] == 7
    )


def bh_window_row(row, cue, words, records, j):
    here = [
        (row["paragraph"], i + 1, words[i])
        for i in range(cue.end + 1, min(len(words), cue.end + 17))
    ]
    joined = list(here)
    for k in range(j + 1, len(records)):
        if len(joined) == 16:
            break
        p, _, following = records[k]
        joined.extend(
            (p, i + 1, w) for i, w in enumerate(following[: 16 - len(joined)])
        )
    for label, context in (("same_paragraph", here), ("joined_paragraphs", joined)):
        window = [w for _, _, w in context]
        opportunities, nearby, hits = possible_hits(window, 0, len(window))
        yield {
            "cue_id": row["cue_id"],
            "window": label,
            "tokens": len(window),
            "crosses_paragraph": int(any(p != row["paragraph"] for p, _, _ in context)),
            "eligible_seven_letter_words": " ".join(
                f"{p}.{i}:{w}" for p, i, w in context if len(w) == 7 and letters(w)
            ),
            "eligible_any_distance": opportunities[7],
            "eligible_gap2": nearby[7],
            "matches": " | ".join(
                f"{context[h.left][0]}.{context[h.left][1]}:{window[h.left]} "
                f"{context[h.right][0]}.{context[h.right][1]}:{window[h.right]}"
                for h in hits
                if len(window[h.left]) == 7
            ),
            "next_words": " ".join(window),
        }


def sample_controls(rows):
    grouped = defaultdict(list)
    for row in rows:
        if row["exchange"] == "other":
            tier = "other"
        elif row["changed_pos"] != 6:
            tier = "exchange_elsewhere"
        else:
            tier = row["exchange"]
        key = (row["pin"][:2], tier)
        anchor = f"{row['pin']}:{row['paragraph']}:{row['left']}:{row['right']}"
        grouped[key].append((sha256(anchor.encode()).hexdigest(), row))
    return [
        {"panel": panel, "tier": tier, **row}
        for (panel, tier), candidates in sorted(grouped.items())
        for _, row in sorted(candidates, key=lambda item: item[0])[:3]
    ]


def sentence_rows(text=EXCERPT):
    words = normalized(text).split()
    rows = []
    for n in range(1, max(max(map(len, words)), max(LENGTHS)) + 1):
        accepted = [i for i, w in enumerate(words) if len(w) == n]
        matches = [
            hit_fields(words, Hit(a, b, c))
            for a, b in combinations(accepted, 2)
            if (c := one_change(words[a], words[b])) is not None
        ]
        forward = [
            r
            for r in matches
            if r["changed_pos"] == n - 1 and r["exchange"] == "ya_to_alif"
        ]
        rows.append(
            {
                "N": n,
                "words": " ".join(words[i] for i in accepted),
                "eligible_any_distance": len(accepted) * (len(accepted) - 1) // 2,
                "eligible_gap2": sum(b - a == 2 for a, b in combinations(accepted, 2)),
                "any_change_any_distance": len(matches),
                "any_change_gap2": sum(r["distance"] == 2 for r in matches),
                "forward_penultimate_any_distance": len(forward),
                "forward_penultimate_gap2": sum(r["distance"] == 2 for r in forward),
                "matching_pairs": " | ".join(
                    f"{r['left']}:{r['left_word']} {r['right']}:{r['right_word']} pos{r['changed_pos']} {r['left_letter']}→{r['right_letter']}"
                    for r in matches
                ),
            }
        )
    return rows


def csv_plain(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        writer = csv.DictWriter(f, fields.split(), lineterminator="\n")
        writer.writeheader()
        writer.writerows(rows)


def csv_compressed(path, fields, rows):
    with (
        path.open("wb") as stream,
        gzip.GzipFile(filename="", fileobj=stream, mtime=0, mode="wb") as compressed,
    ):
        with TextIOWrapper(compressed, encoding="utf-8", newline="") as f:
            writer = csv.DictWriter(f, fields.split(), lineterminator="\n")
            writer.writeheader()
            writer.writerows(rows)


def measure_strata(record, cue_counts, by_scope, matrix, cue_rules):
    row, windows = record
    panel, n, scope = row["panel"], row["N"], row["scope"]
    cue_counts[panel, n] += 1
    by_scope[panel, n, scope] += 1
    cue_testable = scope != "detached_between"
    all_new = cue_testable and not row["known"]
    literal = scope in ("literal_bare", "article_only")
    strata = ["all_spellings"]
    if cue_testable:
        strata.append("two_written_words")
    if literal:
        strata.append("bare_or_article")
    if cue_testable and row["reading_status"] not in (
        "excluded",
        "ambiguous",
        "overlap",
    ):
        strata.append("context_screened_two_written_words")
        if not row["known"]:
            strata.append("new_context_screened_two_written_words")
            if row["reading_status"] != "seven_letter_title":
                strata.append("new_context_screened_without_title")
            if not any(
                row[key]
                for key in (
                    "duplicate_exact",
                    "duplicate_side",
                    "reviewed_repeat_group",
                )
            ):
                strata.append("new_context_screened_no_repeat_flag")
            if row["before_count"] == row["after_count"] == 16:
                strata.append("new_context_screened_both_full16")
    if all_new:
        strata.append("new_two_written_words")
        if literal:
            strata.append("new_bare_or_article")
        if not any(
            row[name]
            for name in ("duplicate_exact", "duplicate_side", "reviewed_repeat_group")
        ):
            strata.append("new_two_written_words_no_repeat_flag")
    for side, (total, gap_count, hits) in windows.items():
        hits_by_len = Counter(hit["length"] for hit in hits)
        hits_gap = Counter(hit["length"] for hit in hits if hit["distance"] == 2)
        for stratum in strata:
            for length in LENGTHS:
                counts = matrix[panel, stratum, n, side, length]
                counts.update(
                    cues=1,
                    cues_with_available_pair=int(total[length] > 0),
                    cues_with_available_gap2=int(gap_count[length] > 0),
                    available_pairs=total[length],
                    available_gap2=gap_count[length],
                    hits=hits_by_len[length],
                    gap2_hits=hits_gap[length],
                    cues_with_hit=int(hits_by_len[length] > 0),
                    cues_with_gap2_hit=int(hits_gap[length] > 0),
                )
            if n == 7 and side == "after":
                seen = Counter()
                for hit in hits:
                    if hit["length"] == 7:
                        seen.update(
                            {name: int(value) for name, value in tests(hit).items()}
                        )
                rule_names = tests(
                    {"distance": 2, "changed_pos": 6, "exchange": "ya_to_alif"}
                )
                for rule in rule_names:
                    cue_rules[panel, stratum, rule].update(
                        cue_count=1,
                        cue_with_hit=int(seen[rule] > 0),
                        hit_pairs=seen[rule],
                    )


def scan(base, school, qfile, out, reading_file=None):
    full_paragraphs = []
    cue_records = []
    cue_measures = []
    control_hits = []
    noun_hits = []
    noun_occurrences = []
    bh_crossing = []
    totals = defaultdict(Counter)
    for pin, rows in source_rows(base, school, qfile):
        panel = pin[:2]
        totals[panel]["records"] += 1
        normalized_rows = [(p, raw, normalized(raw).split()) for p, raw in rows]
        from_record = []
        offset = 0
        for j, (p, raw, words) in enumerate(normalized_rows):
            if not words:
                continue
            if (pin, p) == KNOWN_CUE[:2]:
                full_paragraphs.append(raw)
            totals[panel].update(paragraphs=1, words=len(words))
            available, para_hits = all_gap_two(words)
            totals[panel]["seven_letter_gap2_opportunities"] += available
            for hit in para_hits:
                row = hit_fields(words, hit)
                totals[panel].update(
                    {
                        k: int(v)
                        for k, v in tests(row).items()
                        if k != "any_substitution_any_distance"
                    }
                )
                control_hits.append(
                    {
                        "pin": pin,
                        "paragraph": p,
                        **row,
                        "context": " ".join(
                            words[max(0, hit.left - 4) : hit.right + 5]
                        ),
                    }
                )
            from_record.extend(noun_locations(pin, p, words, offset))
            offset += len(words)
            for cue in cue_forms(words, raw):
                row = make_cue_row(pin, p, words, cue)
                full, sides = context_keys(words, cue)
                cue_records.append((row, full, sides))
                measured = {}
                for side, start, stop in (
                    ("before", max(0, cue.start - 16), cue.start),
                    ("after", cue.end + 1, min(len(words), cue.end + 17)),
                ):
                    possible, gap_count, hits = possible_hits(words, start, stop)
                    measured[side] = (
                        possible,
                        gap_count,
                        [hit_fields(words, hit) for hit in hits],
                    )
                cue_measures.append((row, measured))
                if panel == "BH" and cue.n == 7:
                    bh_crossing.extend(
                        bh_window_row(row, cue, words, normalized_rows, j)
                    )
        noun_occurrences.extend(from_record)
        noun_hits.extend(all_nouns(from_record))
    add_duplicates(cue_records)
    apply_readings(cue_records, reading_file)
    cue_counts, by_scope = Counter(), Counter()
    matrix, cue_rules = defaultdict(Counter), defaultdict(Counter)
    for record in cue_measures:
        measure_strata(record, cue_counts, by_scope, matrix, cue_rules)
    out.mkdir(parents=True, exist_ok=True)
    csv_compressed(out / "cues.csv.gz", CUE_FIELDS, (row for row, _, _ in cue_records))
    csv_compressed(
        out / "cue-hits.csv.gz",
        "cue_id side " + HIT_FIELDS,
        (
            {"cue_id": row["cue_id"], "side": side, **hit}
            for row, windows in cue_measures
            for side, (_, _, hits) in windows.items()
            for hit in hits
        ),
    )
    control_fields = "pin paragraph " + HIT_FIELDS + " context"
    csv_compressed(out / "paragraph-hits.csv.gz", control_fields, control_hits)
    csv_plain(
        out / "control-sample.csv",
        "panel tier " + control_fields,
        sample_controls(control_hits),
    )
    csv_plain(
        out / "noun-proximity.csv",
        "pin left_paragraph right_paragraph left right width first_noun second_noun first_form second_form first_preposition second_preposition first_conjunction second_conjunction scope left_context right_context",
        noun_hits,
    )
    csv_plain(
        out / "noun-occurrences.csv",
        "pin paragraph token joined_token word noun preposition conjunction context",
        noun_occurrences,
    )
    csv_plain(
        out / "bh-seven-windows.csv",
        "cue_id window tokens crosses_paragraph eligible_seven_letter_words eligible_any_distance eligible_gap2 matches next_words",
        bh_crossing,
    )
    (full,) = full_paragraphs
    sentence = sentence_rows()
    csv_plain(out / "full-paragraph.csv", " ".join(sentence[0]), sentence_rows(full))
    csv_plain(out / "sentence-controls.csv", " ".join(sentence[0]), sentence)
    matrix_fields = (
        "cues cues_with_available_pair cues_with_available_gap2 available_pairs available_gap2 "
        "hits gap2_hits cues_with_hit cues_with_gap2_hit"
    )
    csv_compressed(
        out / "length-matrix.csv.gz",
        "panel stratum cue_length side compared_length " + matrix_fields,
        (
            {
                "panel": panel,
                "stratum": stratum,
                "cue_length": n,
                "side": side,
                "compared_length": length,
                **{key: d[key] for key in matrix_fields.split()},
            }
            for (panel, stratum, n, side, length), d in sorted(matrix.items())
        ),
    )
    report = {
        "coverage_and_paragraph_controls": {p: dict(totals[p]) for p in PANELS},
        "cue_counts_all_spellings": {
            p: {n: cue_counts[p, n] for n in LENGTHS} for p in PANELS
        },
        "cue_scopes": [
            {"panel": p, "N": n, "scope": scope, "cues": count}
            for (p, n, scope), count in sorted(by_scope.items())
        ],
        "after_seven_sensitivities": [
            {"panel": p, "stratum": stratum, "rule": rule, **dict(counts)}
            for (p, stratum, rule), counts in sorted(cue_rules.items())
        ],
        "seven_cue_readings": {
            panel: dict(
                Counter(
                    row["reading_status"]
                    for row, _, _ in cue_records
                    if row["panel"] == panel and row["N"] == 7
                )
            )
            for panel in PANELS
        },
        "repeated_cues": {
            p: {
                key: sum(
                    bool(row[key]) for row, _, _ in cue_records if row["panel"] == p
                )
                for key in (
                    "duplicate_exact",
                    "duplicate_side",
                    "reviewed_repeat_group",
                )
            }
            for p in PANELS
        },
        "noun_occurrences": {
            panel: dict(
                Counter(
                    row["noun"] for row in noun_occurrences if row["pin"][:2] == panel
                )
            )
            for panel in PANELS
        },
        "noun_pairs": {
            p: dict(Counter(row["scope"] for row in noun_hits if row["pin"][:2] == p))
            for p in PANELS
        },
    }
    (out / "summary.json").write_text(
        json.dumps(report, ensure_ascii=False, indent=2) + "\n", encoding="utf-8"
    )
    return report


def arguments():
    parser = ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("school_docx", type=Path)
    parser.add_argument("quran_json", type=Path)
    return parser.parse_args()


if __name__ == "__main__":
    args = arguments()
    scan(
        args.collection,
        args.school_docx,
        args.quran_json,
        HERE,
        HERE / "cue-readings.csv",
    )
