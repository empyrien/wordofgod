"""Retrieve possible explicit numbered lists of Arabic letter names in BB/BH."""

import argparse
from collections import Counter, deque
from functools import lru_cache
from pathlib import Path
import re
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "all-records"))
from inclusion import inv, readings, write  # noqa: E402

MARKS = re.compile(r"[\u0610-\u061a\u064b-\u065f\u0670\u06d6-\u06edـ\u200c\u200d]")
FOLD = str.maketrans("أإآٱکیىۀ", "ااااكييه")
TOKEN = re.compile(r"\d+|[^\W\d_]+", re.UNICODE)
ARABIC_UNITS = (
    "اول اولي",
    "ثان ثاني ثانية",
    "ثالث ثالثة",
    "رابع رابعة",
    "خامس خامسة",
    "سادس سادسة",
    "سابع سابعة",
    "ثامن ثامنة",
    "تاسع تاسعة",
    "عاشر عاشرة",
)
PERSIAN = (
    "يكم يكمين نخست نخستين اولين اولم",
    "دوم دومين دويم دويمين",
    "سوم سومين سيم سيمين سويم",
    "چهارم چهارمين چارم چارمين",
    "پنجم پنجمين",
    "ششم ششمين",
    "هفتم هفتمين",
    "هشتم هشتمين",
    "نهم نهمين",
    "دهم دهمين",
    "يازدهم يازدهمين",
    "دوازدهم دوازدهمين",
    "سيزدهم سيزدهمين",
    "چهاردهم چهاردهمين چاردهم چاردهمين",
    "پانزدهم پانزدهمين پانژدهم",
    "شانزدهم شانزدهمين شانژدهم",
    "هفدهم هفدهمين",
    "هجدهم هجدهمين هيجدهم هيجدهمين هژدهم هژدهمين",
    "نوزدهم نوزدهمين",
)
LETTER_NAMES = (
    "ا الف",
    "ب باء با",
    "ت تاء تا",
    "ث ثاء ثا",
    "ج جيم",
    "ح حاء حا",
    "خ خاء خا",
    "د دال",
    "ذ ذال",
    "ر راء را",
    "ز زاء زا زاي زين زي",
    "س سين",
    "ش شين",
    "ص صاد",
    "ض ضاد",
    "ط طاء طا",
    "ظ ظاء ظا",
    "ع عين",
    "غ غين",
    "ف فاء فا",
    "ق قاف",
    "ك كاف",
    "ل لام",
    "م ميم",
    "ن نون",
    "ه هاء ها",
    "و واو",
    "ي ياء يا",
    "ء همزة همزه",
)
LETTERS = {name: group[0] for group in LETTER_NAMES for name in group.split()[1:]}
GLYPHS = {row[0] for row in LETTER_NAMES}
AMBIGUOUS_BARE = frozenset("با تا ثا حا خا را زا زي طا ظا عين فا ها يا".split())
PREFIXED_AMBIGUOUS = AMBIGUOUS_BARE | {"الف"}
PLURALS = {
    "الفات": "ا",
    "باءات": "ب",
    "باات": "ب",
    "جيمات": "ج",
    "دالات": "د",
    "هاءات": "ه",
    "هاات": "ه",
    "واوات": "و",
    "زاءات": "ز",
    "زايات": "ز",
    "حاءات": "ح",
    "حاات": "ح",
    "طاءات": "ط",
    "طاات": "ط",
    "ياءات": "ي",
    "ياات": "ي",
}
ARABIC = {
    form: value
    for value, group in enumerate(ARABIC_UNITS, 1)
    for word in group.split()
    for form in (word, word + "ا", word.replace("ة", "ه"))
}
PERSIAN_ORDINALS = {
    prefix + word: value
    for value, group in enumerate(PERSIAN, 1)
    for word in group.split()
    for prefix in ("", "و")
}
TEENS_START = {
    **{word: n for word, n in ARABIC.items() if n < 10},
    "حاد": 1,
    "حادي": 1,
    "حادية": 1,
    "حاديه": 1,
}
TEENS_END = frozenset("عشر العشر عشرة العشرة عشره العشره".split())
TEENS_TAILS = {
    glue + end for glue in ("", "و", "قبل", "بعد", "منبعد") for end in TEENS_END
}
PREFIXES = ("", "و", "ف", "ب", "ل", "ك", "وب", "ول", "وك", "فب", "فل")
TENS = {
    form
    for stem in ("عشر", "ثلاث", "ثلث", "اربع", "خمس", "ست", "سبع", "ثمان", "تسع")
    for form in (stem + "ين", stem + "ون")
}
HIGHER_TAILS = {
    glue + end for glue in ("", "و") for end in TENS | {"ال" + n for n in TENS}
}
ARTICLE = re.compile(r"^(?:[وف]?(?:[بك]?(?:ال)|لل))(.+)$")
LETTER_CUES = frozenset(
    "حرف الحرف وحرف بالحرف حرفي حرفها حرفى حرفين الحروف هجاء تهجي".split()
)
WINDOW = 100
ORDERED_GAP = 250
NEAR = 6
MIN_DISTINCT = 3


def inflect_ordinals(forms):
    prefixes = set(PREFIXES)
    prefixes.update(
        conjunction + article
        for conjunction in ("", "و", "ف")
        for article in ("ال", "بال", "كال", "لل")
    )
    return {prefix + form: n for prefix in prefixes for form, n in forms.items()}


ARABIC_FORMS = inflect_ordinals(ARABIC)
TEENS_HEADS = inflect_ordinals(TEENS_START)
NAMED_FORMS = {**LETTERS, **PLURALS}
FUSED_HIGHER = {head + tail for head in TEENS_HEADS for tail in HIGHER_TAILS}
FUSED_TEENS = {
    head + tail: value + 10
    for head, value in TEENS_HEADS.items()
    for tail in TEENS_TAILS
}


@lru_cache(maxsize=32768)
def clean(raw):
    return MARKS.sub("", unicodedata.normalize("NFKC", raw).translate(FOLD)).lower()


def ordinal(tokens, i):
    word = tokens[i]
    if word in PERSIAN_ORDINALS:
        return PERSIAN_ORDINALS[word], i + 1, "persian"
    if word.isdecimal():
        value = int(word)
        if 0 < value <= 19:
            if i + 1 < len(tokens) and tokens[i + 1] in {"م", "مين"}:
                return value, i + 2, "persian-digit"
            return value, i + 1, "digit"
        return None
    if word in FUSED_HIGHER:
        return 0, i + 1, "higher"
    if value := FUSED_TEENS.get(word):
        return value, i + 1, "arabic"
    if base := TEENS_HEADS.get(word):
        for size in range(min(3, len(tokens) - i - 1), 0, -1):
            tail = "".join(tokens[i + 1 : i + 1 + size])
            if tail in TEENS_TAILS:
                return base + 10, i + 1 + size, "arabic"
            if tail in HIGHER_TAILS:
                return 0, i + 1 + size, "higher"
    if base := ARABIC_FORMS.get(word):
        return base, i + 1, "arabic"
    return None


def named_letter(tokens, i):
    return letter_at(tokens[i], i > 0 and tokens[i - 1] in LETTER_CUES)


@lru_cache(maxsize=32768)
def letter_at(word, after_cue):
    if match := ARTICLE.fullmatch(word):
        return NAMED_FORMS.get(match[1])
    if after_cue:
        return NAMED_FORMS.get(word, word if word in GLYPHS else None)
    for prefix in ("", "و", "ف", "ب", "ل", "وب", "ول"):
        if word.startswith(prefix):
            name = word[len(prefix) :]
            if name in NAMED_FORMS and name not in (
                PREFIXED_AMBIGUOUS if prefix else AMBIGUOUS_BARE
            ):
                return NAMED_FORMS[name]
    return None


def collect(tokens):
    ordinals, names = [], []
    i = 0
    while i < len(tokens):
        if found := ordinal(tokens, i):
            value, end, style = found
            if value:
                ordinals.append((i, end, value, style))
            i = end
        else:
            if found := named_letter(tokens, i):
                names.append((i, found))
            i += 1
    return ordinals, names


def dense_windows(ordinals, names):
    events = sorted(
        [(start, value, 0) for start, _, value, _ in ordinals]
        + [(start, name, 1) for start, name in names]
    )
    counters, recent = (Counter(), Counter()), deque()
    for start, value, kind in events:
        recent.append((start, value, kind))
        counters[kind][value] += 1
        while recent[0][0] < start - WINDOW:
            _, old, old_kind = recent.popleft()
            counters[old_kind][old] -= 1
            if not counters[old_kind][old]:
                del counters[old_kind][old]
        if all(len(counter) >= MIN_DISTINCT for counter in counters):
            yield recent[0][0], start + 1, "density"


def runs(ordinals, names):
    # Preserve both orientations and look for ascending entries whose immediate
    # neighborhoods contain a name. The density pass does not assume this order.
    for reverse in (False, True):
        active = {}
        start_name = 0
        for start, end, value, _ in ordinals:
            low, high = (start - NEAR, start) if reverse else (end, end + NEAR)
            while start_name < len(names) and names[start_name][0] < low:
                start_name += 1
            if start_name == len(names) or names[start_name][0] >= high:
                continue
            pos, label = names[start_name]
            origin, last, prior = active.get(value - 1, (start, start, set()))
            if start - last > ORDERED_GAP:
                origin, prior = start, set()
            if reverse and not prior:
                origin = pos
            letters = prior | {label}
            active[value] = origin, start, letters
            if len(letters) >= MIN_DISTINCT:
                yield origin, max(end, pos + 1), "ascending"


def locate(paragraphs):
    raw_words, raw_indexes, tokens, points = [], [], [], []
    for number, raw in paragraphs:
        start = len(tokens)
        for part in raw.split():
            for match in TOKEN.finditer(clean(part)):
                raw_indexes.append(len(raw_words))
                tokens.append(match[0])
            raw_words.append(part)
        points.append((start, len(tokens), number))
    return raw_words, raw_indexes, tokens, points


def candidates(pin, group, located, ordinals, names):
    _, _, tokens, points = located
    spans = []
    for low, high, method in sorted(
        [*dense_windows(ordinals, names), *runs(ordinals, names)]
    ):
        if spans and low <= spans[-1][1]:
            prior_low, prior_high, methods = spans[-1]
            spans[-1] = prior_low, max(prior_high, high), methods | {method}
        else:
            spans.append((low, high, {method}))

    for low, high, methods in spans:
        involved = [number for a, b, number in points if a < high and low < b]
        selected = [(s, e, n, k) for s, e, n, k in ordinals if low <= s < high]
        letters = [name for start, name in names if low <= start < high]
        yield {
            "pin": pin,
            "family": group,
            "first_paragraph": involved[0],
            "last_paragraph": involved[-1],
            "start_token": low + 1,
            "end_token": high,
            "screens": "+".join(sorted(methods)),
            "ordinals": " ".join(str(n) for _, _, n, _ in selected),
            "forms": " | ".join(" ".join(tokens[s:e]) for s, e, _, _ in selected),
            "letters": " ".join(letters),
            "original_link": inv.link(pin, involved[0]),
        }


def commentary_headings(paragraphs):
    """Transcribe the numbered openings of the first nineteen entries in BB00010."""
    for number, text in paragraphs:
        if not 57 <= number <= 78:
            continue
        words, indexes, tokens, _ = locate([(number, text)])
        ordinals, names = collect(tokens[:8])
        if not ordinals:
            continue
        start, end, ordinal_number, _ = ordinals[0]
        letter_at, letter = next((pos, glyph) for pos, glyph in names if pos >= end)
        yield {
            "ordinal": ordinal_number,
            "paragraph": number,
            "ordinal_as_written": " ".join(
                words[indexes[start] : indexes[end - 1] + 1]
            ),
            "letter_name_as_written": words[indexes[letter_at]],
            "letter": letter,
            "original_link": inv.link("BB00010", number),
        }


def scan(base, output):
    hits, counts = [], {"BB": Counter(), "BH": Counter()}
    headings = []
    for pin, group, paragraphs in readings(base):
        if pin == "BB00010":
            headings = list(commentary_headings(paragraphs))
        located = locate(paragraphs)
        tokens = located[2]
        ordinals, names = collect(tokens)
        found = list(candidates(pin, group, located, ordinals, names))
        hits.extend(found)
        counts[pin[:2]].update(
            records=1,
            paragraphs=len(paragraphs),
            tokens=len(tokens),
            ordinal_matches=len(ordinals),
            letter_matches=len(names),
            candidate_spans=len(found),
            candidate_records=bool(found),
        )
    write(
        output / "list-candidates.csv",
        sorted(hits, key=lambda r: (r["pin"], r["start_token"])),
    )
    write(
        output / "list-counts.csv",
        [{"panel": panel, **row} for panel, row in counts.items()],
    )

    write(output / "list-commentary-headings.csv", headings)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection", type=Path)
    parser.add_argument("--output", type=Path, default=HERE)
    args = parser.parse_args()
    scan(args.collection, args.output)


if __name__ == "__main__":
    main()
