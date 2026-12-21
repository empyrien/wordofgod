"""Lexical and numeric candidate census for steps 2–4 in plan.md."""

from bisect import bisect_left, bisect_right
from collections import Counter, defaultdict
import csv
from dataclasses import dataclass
from functools import lru_cache
from itertools import product
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "seven-signs"))
from roster import c, location, normalized, raw_rows  # noqa: E402
from passages import DIGITS, value  # noqa: E402

PANELS = "SA SK BB BH AB".split()
TARGETS = (22, 66, 202, 606)
TESTED = {202: 22, 606: 66}
RADIUS = 48
ANCHORS = 24

# Prefixes in the normalized (unvocalized) stream. Allow inflections and
# pronoun endings only on appropriate lexical families, not substring hits.
PREFIX = r"[وف]?(?:[بلك]?ال|لل|[بلك]?)"
PRONOUN = r"(?:ه|ها|هم|هما|هن|نا|ك|كم|كما|ي|ا)?"
ROOTS = {
    "loss_exact": r"مفقود",
    "loss": r"مفقود[ةهت]?|فقد|فقدان|معدوم[ةهت]?|انعدام|فاقد[ةه]?|محذوف[ةهت]?|حذف|حذفنا|سقط|سقوط|اسقاط|اسقط|ساقط[ةهت]?|طرح|مطروح[ةهت]?|گمشده|مفقودشده|افتاده|حذفشده|افتادن|نبود|نبودن|نيستي|ناموجود|اندازي",
    "zero": r"صفر|اصفار|صفرين|صفران|صفرها|زيرو|صفرهاي|تصفير",
    "limits_exact": r"حدود",
    "limits": r"حد[ةه]?|حدود|حدين|حدان|حدي|حافت[يا]ن|طرف|اطراف|طرف[يا]ن|طرفي|نهاي[ةهت]|نهايتين|نهايتان|حدان[ي]?|طرفهاي|دوسر|دوانتها|كنار[ةه]?|دوكران|دوطرف|دوحد|كران[ةه]?|كرانههاي",
    "ends": r"اول[يى]?|اوائل|اواخر|اخر[يى]?|اخير|بداي[ةهت]|انتها[يء]?|نهاي[ةهت]|نخست[ي]?ن?|پايان[ي]?|اغاز[ي]?|فرجام|واپسين",
    "first": r"اول[يى]?|اوائل|بداي[ةهت]|نخست[ي]?ن?|اغاز[ي]?",
    "last": r"اواخر|اخر[يى]?|اخير|انتها[يء]?|نهاي[ةهت]|پايان[ي]?|فرجام|واپسين",
    "cue": r"عدد[يياهن]?|عد[ةهت]|اعداد|حساب[ي]?|ابجد|هجاء|هجاي|جمل|هندس[ةهت]?|هندسي[ةهت]?|ارقام|رقم|رقوم|احتساب|معدود|محسوب|محاسبه|شمار|شماره|حرفين|حرفان",
    "clear": r"محذوف[ةهت]?|حذف|حذفنا|اسقاط|اسقط|سقط|سقوط|ساقط[ةهت]?|مطروح[ةهت]?|طرح|تجريد|نقص|ينقص|نقصان|تنقيص|ناقص|كاستن|كاهش|كمكردن|حذفشده|انداختن|انداخت|برداشتن|برداشت|افتادن|افتاده",
    "date": r"سن[ةهت]|سنه|سنين|عام|اعوام|هجري[ةه]?|هجريه|تاريخ|مورخ|سال|سالف|مايو|يناير|فبراير|مارس|دسامبر|رمضان|محرم|شعبان|شوال|شهر|ميلادي",
    "witr": r"وتر",
    "rabb": r"رب",
    "barr": r"بر",
    "allah": r"الله",
    "ali": r"علي",
    "muhammad": r"محمد",
}
RULES = {k: re.compile(PREFIX + "(?:" + p + ")" + PRONOUN) for k, p in ROOTS.items()}
ZERO_PHRASE = {"خانه صفر", "منزل الصفر", "منزلة الصفر", "مرتبه صفر"}
DUAL_ENDS = {"دو سر", "دو طرف", "دو حد", "دو انتها", "دو كران", "كلا الطرفين"}
OPS = "loss_exact loss zero limits_exact limits ends clear".split()

AR100 = r"م(?:ائ|اي|ئ|ي|ا)ت(?:ان|ين|ا|ي)?"
AR600 = r"ست[هةت]? *م(?:ائ|اي|ئ|ي|ا)[هةت]?"
AR2 = r"(?:اثن|اثنت|ثن|ثنت)(?:ان|ين|ا|ي)"
AR6 = r"ست[هةت]?"
ARW = r" *و *"
AR_NUMS = {
    22: rf"{AR2}{ARW}عشر[يو]ن",
    66: rf"{AR6}{ARW}ست[يو]ن",
    202: rf"(?:{AR100}{ARW}{AR2}|{AR2}{ARW}{AR100})",
    606: rf"(?:{AR600}{ARW}{AR6}|{AR6}{ARW}{AR600})",
}
FA_NUMS = {
    22: rf"بيست{ARW}دو",
    66: rf"(?:شصت|شست){ARW}شش",
    202: rf"(?:دويست|دو *صد|دويصد){ARW}دو",
    606: rf"(?:شش *صد|ششصد|شصد){ARW}شش",
}
NUM_WORDS = re.compile(
    r"(?<!\S)"
    + PREFIX
    + "(?:"
    + "|".join(
        f"(?P<{language}{num}>{variant})"
        for language, variants in (("ar", AR_NUMS), ("fa", FA_NUMS))
        for num, variant in variants.items()
    )
    + r")(?!\S)"
)


@dataclass(frozen=True)
class Number:
    begin: int
    end: int
    n: int
    form: str
    literal: str
    compound: bool = False


def write(path, rows):
    """Use a stable UTF-8 CSV and an explicit newline convention."""
    with path.open("w", encoding="utf-8", newline="") as out:
        if rows:
            w = csv.DictWriter(out, fieldnames=list(rows[0]), lineterminator="\n")
            w.writeheader()
            w.writerows(rows)


def digit_script(s):
    sets = (
        ("western", "0123456789"),
        ("arabic", "٠١٢٣٤٥٦٧٨٩"),
        ("persian", "۰۱۲۳۴۵۶۷۸۹"),
    )
    used = [label for label, digits in sets if any(d in s for d in digits)]
    return "+".join(used) if used else "other"


def inputs(base, school):
    yield from numbered_texts(raw_rows(base, school))


def numbered_texts(texts):
    for pin, rows in texts:
        words, at, numeric = [], [], []
        for p, s in rows:
            tokens = normalized(s).split()
            found = iter(DIGITS.findall(s))
            for i, token in enumerate(tokens, 1):
                if token.isdecimal():
                    original = next(found)
                    assert int(original.replace(",", "").replace("٬", "")) == int(token)
                    numeric.append(
                        Number(
                            len(words) + i - 1,
                            len(words) + i - 1,
                            int(token),
                            "digit",
                            original,
                        )
                    )
            assert next(found, None) is None
            words.extend(tokens)
            at.extend((p, i) for i in range(1, len(tokens) + 1))
        yield pin, words, at, numeric


# A cardinals-only support test: detect parseable evidence of a larger
# number without suppressing the original match (context stays reviewable).
TENS = re.compile(
    r"(?:عشر|عشر[يو]ن|ثلا?ث[يو]ن|اربع[يو]ن|خمس[يو]ن|ست[يو]ن|سبع[يو]ن|ثمان[يو]ن|تسع[يو]ن|بيست|سي|چهل|پنجاه|شصت|شست|هفتاد|هشتاد|نود)"
)
LARGER = re.compile(
    r"(?:الف[اهين]*|الاف|الوف|هزار|[مآ]ا?[يئ]?[هةت][يواان]*|دويست|[چسهپنشفتچار]+صد|صد)"
)
AR_FA_UNITS = re.compile(
    r"(?:(?:واحد|احد|ثلاث|ثلث|اربع|خمس|ست|سبع|ثماني?|تسع)[هةت]?|دو|سه|چهار|پنج|شش|هفت|هشت|نه|يك)"
)


def joined_before(words, start):
    if start == 0:
        return ""
    if words[start] == "و" or words[start].startswith("و"):
        return words[start - 1]
    if words[start - 1] == "و" and start > 1:
        return words[start - 2]
    return ""


def joined_after(words, end):
    if end + 1 >= len(words):
        return ""
    following = words[end + 1]
    if following == "و" and end + 2 < len(words):
        return words[end + 2]
    return following[1:] if following.startswith("و") else ""


def compound(words, start, end, n):
    before = joined_before(words, start)
    after = joined_after(words, end)
    return (
        bool(LARGER.fullmatch(before) or LARGER.fullmatch(after))
        or (n >= 100 and bool(TENS.fullmatch(after) or TENS.fullmatch(before)))
        or (n in (22, 66) and bool(AR_FA_UNITS.fullmatch(before)))
    )


def number_words(words):
    text = " ".join(words)
    offsets = [0]
    for t in words:
        offsets.append(offsets[-1] + len(t) + 1)
    for match in NUM_WORDS.finditer(text):
        kind = match.lastgroup
        a = bisect_right(offsets, match.start()) - 1
        b = bisect_right(offsets, match.end() - 1) - 1
        n = int(kind[2:])
        yield Number(a, b, n, kind[:2], match[0], compound(words, a, b, n))


@lru_cache(maxsize=120000)
def tags(token):
    return tuple(k for k, rule in RULES.items() if rule.fullmatch(token))


def index_words(words):
    tagged = defaultdict(list)
    for i, t in enumerate(words):
        for k in tags(t):
            tagged[k].append(i)
        phrase = " ".join(words[i : i + 2])
        if phrase in DUAL_ENDS or t in (
            "طرفان",
            "طرفين",
            "الطرفين",
            "الطرفان",
            "طرفيه",
            "طرفيها",
        ):
            tagged["two_ends"].append(i)
        if phrase in ZERO_PHRASE:
            tagged["zero_phrase"].append(i)
        if phrase in {
            "حساب الحروف",
            "عدد الحروف",
            "عدة الحروف",
            "عد الحروف",
            "شمار حروف",
        }:
            tagged["cue"].append(i)
    return tagged


def within(items, a, b, d):
    return items[bisect_left(items, a - d) : bisect_right(items, b + d)]


def terms(words, tagged, kinds, a, b, d):
    return " ".join(
        dict.fromkeys(
            words[i]
            for i in sorted({i for k in kinds for i in within(tagged[k], a, b, d)})
        )
    )


def span(words, a, b, padding=8):
    return " ".join(words[max(0, a - padding) : b + padding + 1])


def coord(at, i):
    return ".".join(map(str, at[i]))


def old(pin):
    # Exclude the known work from the discovery test, even where outside the
    # exposed paragraphs. Still count and archive the excluded rows.
    return pin == "BB00032"


def operations(words, tagged, a, b):
    return terms(words, tagged, OPS + ["two_ends", "zero_phrase"], a, b, RADIUS)


def singular_witr(pin, words, at, tagged, companion):
    indices = {x: i for i, x in enumerate(at)}
    for row in companion:
        i = indices[(int(row["p"]), int(row["start"]))]
        assert words[i] == row["spelling"]
        yield {
            **location(pin, at, i, i),
            "witr": words[i],
            "operations": operations(words, tagged, i, i),
            "count": terms(words, tagged, ["cue"], i, i, ANCHORS),
            "context": span(words, i, i, RADIUS),
        }


def anchor_pairs(pin, words, at, tagged, digits):
    limits = sorted(set(tagged["limits"] + tagged["ends"] + tagged["two_ends"]))
    missing = sorted(set(tagged["loss"] + tagged["zero"] + tagged["zero_phrase"]))
    for i in missing:
        for j in within(limits, i, i, ANCHORS):
            if i == j:
                continue
            a, b = sorted((i, j))
            exact = "loss_exact" in tags(words[i]) and "limits_exact" in tags(words[j])
            near = set(within(digits, i, i, ANCHORS) + within(digits, j, j, ANCHORS))
            # The cue must be near an actual anchor, not a third outside point.
            near.update(within(tagged["cue"], i, i, ANCHORS))
            near.update(within(tagged["cue"], j, j, ANCHORS))
            if exact or near:
                yield {
                    **location(pin, at, a, b),
                    "missing": words[i],
                    "boundary": words[j],
                    "precise": int(exact),
                    "cues": " ".join(dict.fromkeys(words[q] for q in sorted(near))),
                    "context": span(words, min([a, *near]), max([b, *near]), 6),
                }


def name_hits(words, tagged, n, for_long):
    if for_long and n.n == 606:
        return terms(words, tagged, ["witr"], n.begin, n.end, 12)
    if for_long and n.n == 202:
        a = max(0, n.begin - 12)
        b = min(len(words) - 1, n.end + 12)
        combined = any(
            words[i] in ("علي", "وعلي")
            and (
                words[i + 1] in ("محمد", "ومحمد")
                or words[i + 1 : i + 3] == ["و", "محمد"]
            )
            for i in range(a, min(b, len(words) - 1))
        )
        return " ".join(
            filter(
                None,
                [
                    terms(words, tagged, ["rabb", "barr"], a, b, 0),
                    "علي محمد" if combined else "",
                ],
            )
        )
    if not for_long and n.n == 66:
        return terms(words, tagged, ["allah"], n.begin, n.end, 8)
    if not for_long and n.n == 22:
        a, b = max(0, n.begin - 8), n.end + 9
        return " ".join(
            dict.fromkeys(w for w in words[a:b] if len(w) > 1 and value(w) == 22)
        )
    return ""


def numeric_row(pin, words, at, tagged, n):
    ops = operations(words, tagged, n.begin, n.end)
    return {
        **location(pin, at, n.begin, n.end),
        "n": n.n,
        "form": n.form,
        "literal": n.literal,
        "digit_script": digit_script(n.literal) if n.form == "digit" else "",
        "old": int(old(pin)),
        "operations": ops,
        "compound": int(n.compound),
        "removal": terms(
            words, tagged, ["zero", "zero_phrase", "clear"], n.begin, n.end, RADIUS
        ),
        "date_cue": terms(words, tagged, ["date"], n.begin, n.end, 4),
        "label": name_hits(words, tagged, n, n.n in TESTED),
        "context": span(words, n.begin, n.end, RADIUS if ops else 8),
    }


def gap(x, y):
    return max(0, x.begin - y.end, y.begin - x.end)


def pair_row(pin, words, at, tagged, long, short):
    a, b = min(long.begin, short.begin), max(long.end, short.end)
    return {
        **location(pin, at, a, b),
        "long_at": coord(at, long.begin),
        "short_at": coord(at, short.begin),
        "long": long.n,
        "short": short.n,
        "long_form": long.literal,
        "short_form": short.literal,
        "distance": gap(long, short),
        "old": int(old(pin)),
        "operations": operations(words, tagged, a, b),
        "removal": terms(words, tagged, ["zero", "zero_phrase", "clear"], a, b, RADIUS),
        "two_ends": terms(words, tagged, ["two_ends"], a, b, RADIUS),
        "both_first_and_last": int(
            bool(
                within(tagged["first"], a, b, RADIUS)
                and within(tagged["last"], a, b, RADIUS)
            )
        ),
        "date_cue": " ".join(
            filter(
                None,
                [
                    terms(words, tagged, ["date"], long.begin, long.end, 4),
                    terms(words, tagged, ["date"], short.begin, short.end, 4),
                ],
            )
        ),
        "long_label": name_hits(words, tagged, long, True),
        "short_label": name_hits(words, tagged, short, False),
        "context": span(words, a, b, RADIUS),
    }


def middle_pairs(nums, *, written_only):
    followers = defaultdict(list)
    for n in nums:
        if (
            10 <= n.n < 100
            and not n.compound
            and (not written_only or (len(n.literal) == 2 and n.literal.isdecimal()))
        ):
            followers[n.n].append(n)
    positions = {k: [n.begin for n in v] for k, v in followers.items()}
    for n in nums:
        if written_only:
            if (
                len(n.literal) != 3
                or not n.literal.isdecimal()
                or not 101 <= n.n <= 999
                or n.n % 10 == 0
            ):
                continue
            k = n.n // 100 * 10 + n.n % 10
        else:
            if n.compound or n.n not in TESTED:
                continue
            k = TESTED[n.n]
        # The word-number spans are at most four tokens.
        lo = bisect_left(positions.get(k, ()), n.begin - RADIUS - 4)
        hi = bisect_right(positions.get(k, ()), n.end + RADIUS)
        yield n, tuple(v for v in followers[k][lo:hi] if gap(n, v) <= RADIUS)


def run(base, school, out):
    tables = defaultdict(list)
    panels = defaultdict(Counter)
    ext = defaultdict(Counter)
    companion = defaultdict(list)
    for row in c.read(HERE.parent / "three-neighbors" / "witr.csv"):
        companion[row["pin"]].append(row)
    for pin, words, at, digits in inputs(base, school):
        panel = pin[:2]
        t = panels[panel]
        t.update(works=1, tokens=len(words))
        tagged = index_words(words)
        wt = list(singular_witr(pin, words, at, tagged, companion.get(pin, ())))
        tables["witr"].extend(wt)
        t.update(witr=len(wt), witr_operations=sum(bool(r["operations"]) for r in wt))
        spelled = list(number_words(words))
        numeric_cues = sorted(d.begin for d in digits + spelled if not d.compound)
        anchors = list(anchor_pairs(pin, words, at, tagged, numeric_cues))
        tables["anchors"].extend(anchors)
        t.update(anchor_pairs=len(anchors), precise=sum(r["precise"] for r in anchors))
        round_short = [
            n for n in digits if 11 <= n.n <= 99 and n.n % 10 and len(n.literal) == 2
        ]
        t["extension_short_tokens"] += len(round_short)
        targets = sorted(
            [n for n in digits if n.n in TARGETS] + spelled,
            key=lambda n: (n.begin, n.end),
        )
        for n in targets:
            r = numeric_row(pin, words, at, tagged, n)
            tables["targets"].append(r)
            suffix = f"{n.n}_{n.form}"
            t["target_" + suffix] += 1
            t["target_with_ops_" + suffix] += bool(r["operations"]) and not n.compound
            t["target_compound_" + suffix] += n.compound
        for long, nearby in middle_pairs(targets, written_only=False):
            for short in nearby:
                r = pair_row(pin, words, at, tagged, long, short)
                tables["predictions"].append(r)
                t["prediction_exact_neighborhoods"] += 1
                t["prediction_without_known_work"] += not r["old"]
        for long, nearby in middle_pairs(digits, written_only=True):
            mid = long.n // 10 % 10
            s = ext[panel, mid]
            s["long_tokens"] += 1
            s["long_distinct_" + str(long.n)] = 1
            s["long_known"] += pin == "BB00032"
            s["long_with_pair"] += bool(nearby)
            for short in nearby:
                r = pair_row(pin, words, at, tagged, long, short)
                tables["extensions"].append({"middle": mid, **r})
                s["pairs"] += 1
                s["different_pair_" + str(long.n)] = 1
                s["pairs_known"] += r["old"]
                s["has_operations"] += bool(r["operations"])
                s["has_removal"] += bool(r["removal"])
                s["has_two_ends"] += bool(r["two_ends"])
                s["has_date_cue"] += bool(r["date_cue"])
    assert set(panels) == set(PANELS), panels.keys()
    fields = sorted(set().union(*panels.values()))
    tables["panels"] = [
        {"panel": panel, **{field: panels[panel][field] for field in fields}}
        for panel in PANELS
    ]
    tables["extension_counts"] = [
        {
            "panel": panel,
            "middle": mid,
            "possible_pairs": 81,
            "distinct_long_types": sum(k.startswith("long_distinct_") for k in s),
            "distinct_paired_types": sum(k.startswith("different_pair_") for k in s),
            **{
                field: s[field]
                for field in (
                    "long_tokens long_known long_with_pair pairs pairs_known "
                    "has_operations has_removal has_two_ends has_date_cue"
                ).split()
            },
        }
        for panel, mid in product(PANELS, range(10))
        for s in [ext[panel, mid]]
    ]
    out.mkdir(parents=True, exist_ok=True)
    for name in (
        "witr anchors targets predictions extensions panels extension_counts"
    ).split():
        write(out / f"zero_{name}.csv", tables[name])
    print({k: len(v) for k, v in tables.items()})


if __name__ == "__main__":
    if len(sys.argv) != 4:
        raise SystemExit("Usage: zero_scan.py PI_COLLECTION SCHOOL_DOCX OUTPUT_DIR")
    run(*map(Path, sys.argv[1:]))
