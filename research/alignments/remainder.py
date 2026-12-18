"""Check an openly worked product. Make a masked index of further candidates."""

from collections import Counter, defaultdict
from hashlib import sha256
from itertools import groupby
from pathlib import Path
import re
import sys

from sentences import alpha, ab, save
from materials import cache
from two_scales import LETTER, num

EXAMPLE = "BB00014"
NAMES = "محمد علي فاطمة حسن حسين جعفر موسي".split()
INV = {ab[c]: c for c in alpha}
EPS = {"ه", "ة"}
LIMIT = 40
# Explicit words only. Retain ambiguous forms such as alf (one thousand)
# and 'ayn when qualified. Avoid counting every "ya", "ta" or "ha".
REMAIN = r"(?:[وف]{0,2}(?:لا|لم|ما|لن|ن)?(?:[يتان]بق[ي]?|تبقي|تبق|بقي|بقيت|باق[ي]?|الباق[ي]?|بقية|البقية|يبقيه|تبقيه|يتبقي|متبقي|بماند|ماند|ميماند|نماند|مانده|باقيماند|باقيميماند|باقيمانده|باقيبماند|باقيست))"
MINUS = r"(?:[وف]{0,2}(?:ال|[تني]|ل|بال|ب|ل[يتن])?(?:اسقط|اسقاط|سقط|احذف|حذف|طرح|اطرح|نقص|انقص|نقصان|انقاص|ناقص|كسر|استثن[ي]|استثناء|منها|مطرح|كمكن|كاست|كسرشد|بكاه|كاه|كسركن|بردار|حذفكن)(?:ت|تم|وا|نا|ه|ها|ن)?|[وف]?(?:الا|سوي|عدا|غير|جز|بجز|مگر))"
# منها is usually a preposition. Count it as subtraction only in Persian
# contexts marked by nearby multiplication, count or letters, as for exclusions.
EXCLUSIONS = re.compile(r"[وف]?(?:الا|سوي|عدا|غير|جز|بجز|مگر|منها)")
MARK = re.compile("(?:" + REMAIN + "|" + MINUS + ")")
TIMES = re.compile(
    r"[وف]?(?:ال|[نيبت]|بال|ب|ل|ل[تي])?(?:اضرب|ضرب|مضروب|يضرب|تضرب|ضربدر|برابر|امثال|امثاله|امثالها|اضعاف|مرات|كرت|مرتبه|بار)(?:ا|ت|تم|نا|ه|ها|وا|ة|ات|ين|ينها|شد|شود|كن)?"
)
COUNT = re.compile(
    r"[وف]?(?:ال|[لب]|بال|لل)?(?:عدد|اعداد|عدة|عده|مقدار|حساب|حاصل|جملة|جمع|ابجد|رقم|يساوي|تعادل|معادل|قيمة|قيمت|بها)(?:ا|ه|ها|هم|ك|ي|شان|ش|ين|اته)?"
)
NAME = re.compile(
    r"[وف]?(?:ال|[لب]|بال|لل)?(?:اسم|اسما|اسماء|نام|لقب|اسمي|تسمي|يسمي|اسمه|اسمها|الاسم)(?:ا|ه|ها|هم|ك|ي|شان|ش|ين)?"
)
CHAR = re.compile(
    r"[وف]?(?:ال|[لب]|بال|لل)?(?:حرف|حرفين|حروف|حرفان|حروفات|حرفها|حرفه)(?:ا|ي|ه|ها|هم|ش|شان)?"
)
RANK = re.compile(
    r"[وف]?(?:ال|[لب]|بال|لل)?(?:اول|اخر|اخير|اولين|اخرين|خاتم|نهايت|واپسين|نخستين|ختام)(?:ه|ي|ها|ش)?"
)
CARD = re.compile(
    r"[وف]?(?:ال|ب|بال)?(?:واحد|اثنان|اثنين|ثل[ا]?ث|اربع|خمس|ست|سبع|ثمان[ي]?|تسع|عشر|عشرين|ثلاثين|اربعين|خمسين|ستين|سبعين|ثمانين|تسعين|مائة|مائه|مئة|ماية|الف|يك|دو|سه|چهار|پنج|شش|هفت|هشت|نه|ده|يازده|دوازده|سيزده|چهارده|پانزده|شانزده|هفده|هجده|نوزده|بيست|صد|هزار)(?:ة|ه|ا|ون|ين)?"
)
TAGS = dict(times=TIMES, count=COUNT, name=NAME, char=CHAR, rank=RANK, number=CARD)


def seven():
    rows = []
    for word in NAMES:
        total = num(word)
        matches = []
        for k in range(1, 20):
            d = total - k * 10
            if d not in INV:
                continue
            matches.append(
                dict(
                    factor=k,
                    letter=INV[d],
                    last=d == ab[word[-1]],
                    first=d == ab[word[0]],
                )
            )
        rows.append(
            dict(
                word=word,
                total=total,
                prefix=num(word[:-1]),
                suffix=num(word[1:]),
                matches=matches,
            )
        )
    assert [r["total"] for r in rows] == [92, 110, 135, 118, 128, 353, 116]
    return rows


def lex(v):
    types = Counter()
    samples = defaultdict(dict)
    for w, freq in sorted(v.items()):
        if not set(w) <= ab.keys():
            types["other"] += 1
            continue
        types["valid"] += 1
        val = num(w)
        for lab, flag in [
            ("sum", val == 135),
            ("first", val == 130 + ab[w[0]]),
            ("last", val == 130 + ab[w[-1]]),
            ("h_last", val == 135 and w[-1] in EPS),
            ("h_first", val == 135 and w[0] in EPS),
            ("last_actual_t", val + 395 * w.count("ة") == 530 and w[-1] in {"ت", "ة"}),
        ]:
            if flag:
                samples[lab][w] = freq
    return dict(types=types, candidates=samples)


def mark_letters(words):
    hits = []
    for j, wd in enumerate(words):
        w = wd
        if w not in LETTER and w.startswith(("و", "ف", "ب", "ل")) and len(w) > 2:
            w = w[1:]
        bare = w.removeprefix("ال")
        if bare not in LETTER and bare != "و":
            continue
        flag = any(
            CHAR.fullmatch(z) or RANK.fullmatch(z) for z in words[max(0, j - 3) : j]
        )
        if (
            flag
            or (len(bare) >= 3 and bare != "عين" and not (bare == "الف" and w == bare))
            or (bare == "عين" and w != bare)
        ):
            hits.append(j)
    return hits


def digest(tokens):
    return sha256(" ".join(tokens).encode()).hexdigest()


def windows(k, paragraphs):
    # paragraph boundaries follow the source cache. Do not join across gaps.
    for ix, (n, line) in enumerate(paragraphs):
        marks = [i for i, w in enumerate(line) if MARK.fullmatch(w)]
        if not marks:
            continue
        before = (
            paragraphs[ix - 1][1][-LIMIT - 8 :]
            if ix and paragraphs[ix - 1][0] == n - 1
            else []
        )
        after = (
            paragraphs[ix + 1][1][:LIMIT]
            if ix + 1 < len(paragraphs) and paragraphs[ix + 1][0] == n + 1
            else []
        )
        words = before + line + after
        for i in marks:
            a = len(before) + i
            start = max(0, a - LIMIT)
            cut = words[start : a + LIMIT + 1]
            left = words[start:a]
            right = words[a + 1 : a + LIMIT + 1]
            short = words[a + 1 : a + 9]
            sym = mark_letters(cut)
            sets = {
                kind: [j for j, w in enumerate(cut) if rx.fullmatch(w)]
                for kind, rx in TAGS.items()
            }
            tags = {label for label, p in sets.items() if p}
            # Broad remainder word and named letter, or a second route in
            # which explicit multiplication or letter + name suffices.
            second = (
                "times" in tags
                or {"char", "name"} <= tags
                or {"count", "number"} <= tags
            )
            near = [p for p in sym if len(left) < p <= len(left) + 8]
            arith = (
                "times" in tags
                or {"count", "number"} <= tags
                or {"name", "number"} <= tags
            )
            excl = bool(EXCLUSIONS.fullmatch(line[i]))
            target = bool(sym or second)
            near_label = any(CHAR.fullmatch(w) for w in short)
            focus = bool(
                target
                and (
                    (
                        "times" in tags
                        and (sym or ("char" in tags) or {"number", "name"} <= tags)
                    )
                    or (arith and (near or ("char" in tags and "name" in tags)))
                    or (near and ("char" in tags or "rank" in tags))
                    or (near_label and "name" in tags)
                )
            )
            where = [n, i + 1]
            low = (
                [n - 1, len(paragraphs[ix - 1][1]) + i - LIMIT + 1]
                if i < LIMIT and before and i + len(before) >= LIMIT
                else (
                    [n - 1, 1] if i < LIMIT and before else [n, max(1, i - LIMIT + 1)]
                )
            )
            end = (
                [n + 1, min(i + LIMIT + 1 - len(line), len(after))]
                if i + LIMIT >= len(line) and after
                else [n, min(i + LIMIT + 1, len(line))]
            )
            record = dict(
                work=k,
                at=where,
                start=low,
                end=end,
                exclusion=excl,
                named=bool(sym),
                near=bool(near),
                second=second,
                arithmetic=arith,
                focus=focus,
                classes=sorted(tags),
                withheld=digest(right),
            )
            # Prior context is masked AGAIN after any earlier subtraction/exclusion
            # in the window. A second anchor cannot reveal the previous answer.
            prior = [j for j, w in enumerate(left) if MARK.fullmatch(w)]
            if any(MARK.fullmatch(w) for w in words[max(0, start - 8) : start]):
                prior.insert(0, 0)
            prefix = left if not prior else left[: prior[0]]
            yield record, " ".join(prefix), line[i], target


def run(original, related, masked=None):
    counters = defaultdict(Counter)
    found = []
    private = []
    c = defaultdict(Counter)
    known = []
    for j, path in enumerate([original, related]):
        for k, group in groupby(cache(path, j == 1), lambda x: x[0]):
            paras = [(n, t.split()) for _, n, t in group]
            lab = k[:2]
            if k != EXAMPLE:
                for n, line in paras:
                    c[lab].update(line)
            for row, prefix, marker, target in windows(k, paras):
                if k == EXAMPLE:
                    if row["at"][0] == 110:
                        known.append(row)
                    continue
                counts = counters[lab]
                counts["markers"] += 1
                if row["exclusion"]:
                    counts["exclusion"] += 1
                if not target:
                    continue
                counts["either"] += 1
                for m in ["named", "second", "near", "focus"]:
                    counts[m] += int(row[m])
                if row["focus"]:
                    found.append(row)
                    if masked:
                        private.append(
                            "\t".join(
                                [
                                    k,
                                    *map(str, row["at"]),
                                    marker,
                                    ",".join(row["classes"]),
                                    prefix,
                                    "[…]",
                                ]
                            )
                        )
    assert any(
        row["near"] and row["focus"] and "times" in row["classes"] for row in known
    )
    if masked:
        Path(masked).write_text("\n".join(private) + "\n")
    return dict(
        seven=seven(),
        controls=known,
        lexicons={lab: lex(v) for lab, v in c.items()},
        screen=counters,
        focus=found,
    )


if __name__ == "__main__":
    save(Path(sys.argv[3]) / "remainder.json.gz", run(*sys.argv[1:3], *sys.argv[4:]))
