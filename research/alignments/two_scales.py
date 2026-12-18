"""A known name under two counts and the endpoints of another word.
The search is a surface-word screen, not a translation or a parser.
"""

from collections import Counter, defaultdict
from itertools import permutations, product
from pathlib import Path
import re
import sys

from sentences import ab, alpha, normalize, save
from materials import cache
from number_words import raw_digits, all_original, H
from predict import GLYPHS, LETTER_NAMES

SKIP = {"BB00047", "BB00288"}
TITLE = "عظيم"
NAME = "شيخ علي"
SHORT = "شخعلي"
PATS = {
    "اعظم",
    "عظيم",
    "حبيب",
    "شيخ",
    "علي",
    "حسين",
    "عال",
    "هو",
    "الحبيب",
    "العظيم",
    "العلي",
    "ظهور",
    "بابظاهر",
    "رضا",
    "واحد",
    "الواحد",
}


def num(w):
    return sum(ab[x] for x in w if x != " ")


def reductions(w):
    t = w.replace(" ", "")
    first = "".join(dict.fromkeys(t))
    last = "".join(dict.fromkeys(t[::-1]))[::-1]
    return dict(
        ordinary=num(t),
        first=first,
        last=last,
        distinct=num(first),
        digit_sum=sum(map(int, str(num(t)))),
        no_zero=int(str(num(t)).replace("0", "")),
        times_ten=num(t) * 10,
        plus=[num(t) + j for j in [1, 19, 50]],
    )


def inserts():
    names = {}
    for i, ch in product(range(6), alpha):
        s = SHORT[:i] + ch + SHORT[i:]
        if num(s) == 1020 and num("".join(set(s))) == 1010:
            rec = names.setdefault(s, dict(insert_before=[], **reductions(s)))
            rec["insert_before"].append(i + 1)
    return names


def filters(v):
    z = sorted(v)
    masks = dict(any=z, four=[t for t in z if len(t) == 4])
    data = {}
    for name, items in masks.items():
        for a, b in product([0, 1], repeat=2):
            L = ("start" if a else "") + ("end" if b else "")
            select = [
                t
                for t in items
                if (not a or t.startswith("ع")) and (not b or t.endswith("م"))
            ]
            data[name + "_" + (L or "unrestricted")] = dict(n=len(select), words=select)
    return data


def specificity(v):
    d = {}
    for tag, op in [
        ("total", lambda s: num(s)),
        ("edges", lambda s: (s[0], s[-1])),
        ("all", lambda s: (s[0], num(s), s[-1])),
    ]:
        size = Counter(op(s) for s in v if len(s) == 4)
        hist = Counter(size.values())
        sz = size[op(TITLE)]
        d[tag] = dict(
            bins=len(size),
            types=sum(size.values()),
            alone=hist[1],
            size_for_target=sz,
            types_smaller=sum(k * h for k, h in hist.items() if k < sz),
            types_equal=hist[sz] * sz,
            histogram=sorted(hist.items()),
        )
    return d


def vocabulary(paths):
    wanted = inserts()
    joiners = {s[:i] + " " + s[i:]: s for s in wanted for i in range(1, 6)}
    count = defaultdict(Counter)
    sites = defaultdict(lambda: defaultdict(list))
    for j, p in enumerate(paths):
        for k, n, t in cache(p, j == 1):
            if k in SKIP:
                continue
            lab = k[:2]
            words = t.split()
            count[lab].update(words)
            if "ش" not in t:
                continue
            for i, w in enumerate(words):
                if not w.startswith(("ش", "ي")):
                    continue
                if w in wanted:
                    sites[lab][w].append([k, n, i + 1])
                if i + 1 < len(words) and len(w) + len(words[i + 1]) == 6:
                    b = w + " " + words[i + 1]
                    if b in joiners:
                        sites[lab][b].append([k, n, i + 1])
    data = {}
    for group, words in sorted(count.items()):
        by = {}
        for name, v in [
            ("literal", set(words)),
            (
                "article_optional",
                set(words)
                | {w[2:] for w in words if w.startswith("ال") and len(w) > 2},
            ),
        ]:
            lets = set(alpha)
            kept = {w for w in v if set(w) <= lets}
            by[name] = {
                str(number): filters([w for w in kept if num(w) == number])
                for number in (1010, 1020)
            }
            by[name]["distinct"] = specificity(kept)
            by[name]["outside_primary"] = {
                str(number): filters(
                    [w for w in v - kept if set(w) <= ab.keys() and num(w) == number]
                )
                for number in (1010, 1020)
            }
            by[name]["types"] = len(kept)
        data[group] = dict(
            tokens=sum(words.values()),
            words=len(words),
            readings=by,
            sites=sites[group],
            known={w: words[w] for w in sorted(PATS)},
        )
    return dict(candidates=wanted, groups=data)


def four():
    # Exhaust the 28^4 spellings before comparing with actual types.
    counts = defaultdict(Counter)
    for q in product(alpha, repeat=4):
        w = "".join(q)
        t = num(w)
        if t in (1010, 1020):
            counts[t][w] += 1
    return {k: filters(v) for k, v in sorted(counts.items())}


FIRST = r"(?:اول|نخست|اغاز|مبد[ءائ]|بداي[هةت]|ابتدا)(?:ين|ي)?"
LAST = r"(?:اخر|اخير|واپسين|پايان|انت[هح]ا|ختام|خاتم[هة]|منتهي|نهاي[هةت])(?:ين|ي)?"
SUBJ = r"(?:اسم|اسما|نام|كلم[هة]|حرف|لقب|لفظ|عنوان|رسم|حروف)"
NUMBER = r"(?:عدد|حساب|هندس|ابجد|رقم|مساوي|معادل|قيم[هةت]|تكرار|تكرر|كرر)"
LETTERS = dict(zip(GLYPHS, (x for x in LETTER_NAMES if x != "زاي")))
LETTER = {n: k for k, n in LETTERS.items()}
LETTER["زاي"] = "ز"
for c, w in LETTERS.items():
    if w.endswith("ء"):
        LETTER[w[:-1]] = c
# Include single isolated characters except و. Keep possible conjunctions separate.
LETTER.update({ch: ch for ch in alpha if ch != "و"})
POS = re.compile(
    r"^(?:[وفبلك]{0,2})(?:ال)?("
    + FIRST
    + "|"
    + LAST
    + ")(?:ه|ها|ك|ش|تو|هما|هم|تان|ين|ينش)?$"
)
BEG = re.compile(FIRST)
WHAT = re.compile(SUBJ)
NUM = re.compile(NUMBER)


def labels(words):
    out = []
    for j, w in enumerate(words):
        m = POS.fullmatch(w)
        if not m:
            continue
        row = []
        for i in range(max(0, j - 5), min(j + 7, len(words))):
            if i == j:
                continue
            wd = words[i]
            stripped = wd.removeprefix("و") if len(wd) > 1 and wd not in LETTER else wd
            let = LETTER.get(stripped) or LETTER.get(stripped.removeprefix("ال"))
            if let:
                row.append((i + 1, let))
        if row:
            out.append([j + 1, "start" if BEG.fullmatch(m[1]) else "end", w, row])
    return out


THOU = r"(?:(?:ال)?الف[ا]?|(?:يك)?هزار)"
HUND = r"(?:" + H + "|(?:يك)?صد)"
TEN = r"(?:ال)?(?:عشر[هة]?|ده)"
TWENTY = r"(?:عشر[يو]ن|بيست)"
ELEVEN = r"(?:(?:احد|احدي|حدي|حادي|حاد[ي])عشر[هة]?|يازده)"
TWOTWO = r"(?:(?:اثن[اي]ن|اثنا|اثني|اثنت[اي]ن|اثنتا|اثنتي)وعشر[يو]ن|بيستودو)"


def terms(*p):
    return (
        "(?:" + "|".join("و?".join(seq) for seq in sorted(set(permutations(p)))) + ")"
    )


CHECK = {
    1010: terms(THOU, TEN),
    1020: terms(THOU, TWENTY),
    1111: terms(THOU, HUND, ELEVEN),
    11: ELEVEN,
    110: terms(HUND, TEN),
    22: TWOTWO,
}
# Use flexible spacing, match a whole token run rather than substrings of a number.
REG = {n: re.compile("^(?:[وبفل]{0,2})" + s + "$") for n, s in CHECK.items()}


def nums(txt, raw):
    out = {str(z): ["digits"] for z in sorted(raw_digits(raw) & set(CHECK))}
    if not re.search(r"عشر|يازده|هزار|بيست|صد", txt):
        return out
    words = txt.split()
    for i, w in enumerate(words):
        if not re.search(r"لف|هزار|صد|ما|م[ئيوةه]|عشر|حد|اثن|بيست|يازد|يك|ده", w):
            continue
        q = ""
        for j in range(i, min(len(words), i + 10)):
            q += words[j]
            if len(q) > 33:
                break
            if not re.search(r"عشر|يازده|هزار|بيست|صد", q):
                continue
            for n, pat in REG.items():
                if pat.fullmatch(q):
                    out.setdefault(str(n), []).append(" ".join(words[i : j + 1]))
    return out


def scan(folder):
    cases = defaultdict(list)
    total = Counter()
    mcount = Counter()
    proof = {}
    prev = None
    for k, i, raw in all_original(folder):
        total[k[:2]] += 1
        s = normalize(raw)
        if (k == "BB00047" and 52 <= i <= 57) or (k == "BB00288" and i in (6, 8, 13)):
            proof[f"{k}:{i}"] = {
                "digits": sorted(raw_digits(raw)),
                "sequence": " ".join(re.findall(r"(?<!\S)[شخعلي](?!\S)", s)),
                "words": nums(s, raw),
            }
        pos = labels(s.split()) if re.search(FIRST + "|" + LAST, s) else []
        if not prev or prev[0] != k:
            prev = (k, i - 1, "", [], {})
        if not re.search(r"\d|لف|يازده|هزار|بيست|عشر|صد", raw + s):
            fig = {}
        else:
            fig = nums(s, raw)
        for v in fig:
            mcount[k[:2], v] += 1
        tag = f"{k}:{i}"
        entry = [tag, fig]
        if set(fig) & {"1010", "1020", "1111"}:
            cases["thousands"].append(entry)
        if (
            (NUM.search(s) or fig)
            and re.search("شيخ ?علي|ش خ ع ل ي|عظيم", s)
            and re.search(
                r"كرر|تكرار|مرت[ي]ن|دو بار|دوبار|(?:^| )شيخ ?علي(?: |$)|ش خ ع ل ي", s
            )
        ):
            cases["names"].append(entry)
        if (
            re.search("عشر[ةه]|د[ه] ", s)
            and re.search("كر[ره]|تكرار|دوبار|دو بار|مرتين|يثني", s)
            and (NUM.search(s) or fig)
        ):
            cases["ten"].append(entry)
        for a, previous, other, nums_prev in [
            (i, "", [], {}),
            (i - 1, prev[2], prev[3], prev[4]),
        ]:
            if a < i and not previous:
                continue
            t = (previous + " " + s).strip()
            if "حبيب" in t and (
                (
                    (
                        "11" in nums_prev
                        or "11" in fig
                        or "22" in fig
                        or "22" in nums_prev
                    )
                    and (NUM.search(t) or re.search("هو|الف", t))
                )
                or (
                    re.search(
                        r"اقتر|جمع|جرد|اثنين الف|مرت[ي]ن|مثني|دو بار|دوبار|مره اخري", t
                    )
                    and re.search(r"(?:^| )و?هو(?: |$)", t)
                )
                or re.search(r"(?:^| )و?هو (?:و ?)?هو(?: |$)", t)
            ):
                if (
                    a == i
                    or ("حبيب" in previous and "حبيب" not in s)
                    or ("حبيب" in s and "حبيب" not in previous)
                ):
                    cases["beloved"].append([k, a, i, nums_prev, fig])
            if not pos or (a < i and not other):
                continue
            if {z[1] for z in other + pos} != {"start", "end"} or not WHAT.search(t):
                continue
            if a < i and (
                len({z[1] for z in pos}) == 2 or len({z[1] for z in other}) == 2
            ):
                continue
            cases["endpoints"].append(
                [k, a, i, other, pos, nums_prev, fig, bool(NUM.search(t))]
            )
        prev = k, i, s, pos, fig
    assert proof["BB00047:54"]["sequence"] == SHORT.replace("", " ").strip()
    assert 128 in proof["BB00047:52"]["digits"]
    assert "1010" in proof["BB00047:54"]["words"]
    assert any(x[0] == "BB00288" and x[1] == 13 for x in cases["endpoints"])
    assert any(x[0] == "BB00288" and x[1] == 8 for x in cases["beloved"])
    return dict(
        paragraphs=total, numbers=sorted(mcount.items()), known=proof, sites=cases
    )


def run(original, related, folder):
    for z, example in [
        (1111, "الف و مائه و احدي عشره"),
        (1111, "هزار و صد و يازده"),
        (1010, "هزار و ده"),
        (1020, "الف وعشرون"),
        (1020, "هزار و بيست"),
        (110, "صد و ده"),
        (11, "احد عشر"),
        (22, "بيست و دو"),
    ]:
        assert str(z) in nums(example, example), (z, example, nums(example, example))
    return dict(
        totals={s: reductions(s) for s in sorted(PATS | {NAME, SHORT})},
        all_four=four(),
        outside=vocabulary([original, related]),
        sources=scan(Path(folder)),
    )


if __name__ == "__main__":
    save(Path(sys.argv[4]) / "two-scales.json.gz", run(*sys.argv[1:4]))
