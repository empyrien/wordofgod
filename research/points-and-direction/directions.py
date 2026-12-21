"""Screens for direction and ordered lists. All positions refer to PI words.
A hit is a lead, never a claim of grammatical relation.
"""

from collections import Counter, defaultdict
from itertools import combinations
import re
import sys
from sources import works, table, save
from echo import NAMES, titles

# No lexeme is added in response to a desired order. A candidate may be
# ambiguous (هواء, ارض, الف, the single letters), hence manual readings.
GROUPS = {
    "places": (
        "احاد يكان يكات",
        "عشرات دهگان",
        "مات ميات مئات صدگان صدكان",
        "الوف الاف هزارگان هزاركان",
    ),
    "letters": ("الف ا", "يا ياء ي", "قاف ق", "غين غ"),
    "elements": ("نار نارا نيران اتش", "هوا هواء هوآء باد", "ماء مياة مياه اب", "تراب ترابا ارض خاك"),
    "devotions": ("تسبيح تسبيحا", "تحميد تحميدا", "تهليل تهليلا توحيد توحيدا", "تكبير تكبيرا"),
    "titles": tuple(n[2:] for n in NAMES),
}
# Most Arabic ما is a relative particle. A spelling without hamza is
# admitted as water only as الما, or when followed by a spaced ء.
# In Persian يا is also 'or' and in Arabic a vocative. Retain it to
# avoid excluding letter-name spellings. All single glyphs are literal.
ALIASES = {}
for name, rows in GROUPS.items():
    lookup = {}
    for rank, forms in enumerate(rows, 1):
        for form in forms.split():
            for join in ("", "و", "ف"):
                for prep in ("", "ب", "ل", "ك"):
                    for art in ("", "ال"):
                        if name == "titles" and not art:
                            continue
                        if len(form) == 1 and (prep or art or join == "ف"):
                            continue
                        if form.startswith("ا") and len(form) == 2 and not art and prep:
                            continue
                        pre = join + prep + ("ل" if art and prep == "ل" else art)
                        lookup[pre + form] = str(rank)
    ALIASES[name] = lookup
for word in ("الما", "والما", "فالما"):
    ALIASES["elements"][word] = "3"
# All four formulas are indexed separately from abstract descriptions.
PRAY = (("سبحان", "سبحانك"), ("الحمد",), ("لا",), ("الله",))
DOWN = re.compile("نزول|منزول|تنزل|هبوط|هابط|نزلت|نزلنا|نازل|فرود|سرازير")
UP = re.compile("صعود|صعد|صاعد|عروج|عرج|ارتقا|ترقي|يرتقي|بالارفت|برامد")
BACK = re.compile("رجوع|راجع|رجع|^[وفب]?(?:ال|[تين])?عود|بازگشت|ارجاع")
OUT = re.compile(
    "نفي|اثبات|النفي|ثبوت|عكس|معكوس|تقديم|تقدم|استقدم|مقدم|موخر|مؤخر|تاخر|تاخير|برداش|تبديل|سبقت|رفعت|تغير|رفع|قدمت|قدم"
)
DOT = re.compile(
    r"^[وف]?[بكل]?(?:ال|ل)?(?:نقط[ةه]|نقطتين|نقطتان|نقطتي|نقاط|نقط)(?:ي|ك|كم|نا|ها|هما|هم|هن|ا|اي|هايي)?$"
)
NEG = re.compile("^[وف]?[بكل]?(?:ال|ل)?(نفي|اثبات)(?:ا|ه|ها|هما|ي|يه|ية)?$")
DIRECT = {
    "arc": r"(?:و|ف)?(?:ب|في)?(?:ال)?قوس(?:ي|ين|ان)? ?(?:ال)?(?:صعود|نزول|منزول|عروج|هبوط)[^ ]*",
    "pillar": r"[^ ]*ركن (?:ال)?(?:مخزون|مستور|مكنون|خفي|پنهان)[^ ]*",
    "three": r"[^ ]*(?:ثلث|ثلاث|سه)(?:ه|ة)? (?:ال)?(?:نقط|نقاط)[^ ]*",
    "circle": r"[^ ]*ايق[غع][^ ]*",
    "back_circle": r"[^ ]*[غع]قيا[^ ]*",
    "reverse_half": r"(?:و|ف)?الا هو لا اله",
    "fullline": r"(?:و|ف)?لا اله الا هو",
}
DIRECT = {k: re.compile(r"(?<!\S)(?:" + v + r")(?!\S)") for k, v in DIRECT.items()}


def cue(word):
    return "".join(k for k, r in (("D", DOWN), ("A", UP), ("R", BACK)) if r.search(word))


def nearest(a, b, markers, radius):
    return (
        [i for i in markers if a - radius <= i < a],
        [i for i in markers if a < i < b],
        [i for i in markers if b < i <= b + radius],
    )


def motion(x, a, b, markers, radius=40):
    sides = nearest(a, b, markers, radius)
    keys = []
    if sides[0]:
        keys.append(sides[0][-1])
    if sides[2]:
        keys.append(sides[2][0])
    best = ""
    if keys:
        distance = min(min(abs(a - j), abs(j - b)) for j in keys)
        best = "/".join(markers[j] for j in keys if min(abs(a - j), abs(j - b)) == distance)
    return [best] + [
        " ".join(markers[j] + "=" + x.loc(j) + ":" + x.w[j] for j in side) for side in sides
    ]


def runs(stream):
    out = []
    for i, label in stream:
        if out and label == out[-1][2]:
            out[-1][1] = i
        else:
            out.append([i, i, label])
    return out


def frames(stream, count, width, contract=True):
    r = runs(stream) if contract else [(i, i, k) for i, k in stream]
    for start in range(len(r) - count + 1):
        s = r[start : start + count]
        at = [s[0][1]] + [item[0] for item in s[1:]]
        if at[-1] - at[0] < width:
            yield "".join(t[2] for t in s), at


def formulas(w):
    for i, word in enumerate(w):
        h = word[1:] if word[:1] in "وف" else word
        if h in PRAY[0]:
            yield i, "1"
        if h == "الحمد" and w[i + 1 : i + 2] == ["لله"]:
            yield i, "2"
        if (
            h == "لا"
            and w[i + 1 : i + 3] == ["اله", "الا"]
            and w[i + 3 : i + 4] in (["الله"], ["هو"], ["انت"])
        ):
            yield i, "3"
        if h == "الله" and w[i + 1 : i + 2] == ["اكبر"]:
            yield i, "4"


def distance(at):
    return max(j - i - 1 for i, j in zip(at, at[1:]))


def scans(x, groups, markers, rows):
    for name, letters in groups.items():
        length = 3 if name == "three" else 4
        for order, at in frames(letters, length, 40 if name == "titles" else 80):
            if len(set(order)) != length:
                continue
            if name == "titles" and distance(at) > 12:
                continue
            rows["lists"].append(
                [
                    x.key,
                    name,
                    order,
                    x.refs(at),
                    at[-1] - at[0] + 1,
                    distance(at),
                    " ".join(x.w[i] for i in at),
                    *motion(x, at[0], at[-1], markers),
                ]
            )
        if name == "titles":
            for pair in combinations("1234", 2):
                stream = [(i, k) for i, k in letters if k in pair]
                for order, at in frames(stream, 4, 40, False):
                    if order.count(pair[0]) == 2:
                        rows["pairs"].append(
                            [
                                x.key,
                                "".join(pair),
                                order,
                                x.refs(at),
                                *motion(x, at[0], at[-1], markers),
                            ]
                        )
        elif length == 4:
            compact = []
            for order, at in frames(letters, 4, 80):
                if order in ("1234", "4321"):
                    compact.append((order, at))
            for first, second in combinations(compact, 2):
                a, b = first[1], second[1]
                if a[-1] < b[0]:
                    rows["two"].append([x.key, name, first[0], second[0], x.refs(a), x.refs(b)])
            # The fourth member may serve as pivot or be held outside
            # as in BB00046. Keep both halves including equal middle terms.
            for order, at in frames(letters, 7, 160, False):
                if order in {"4321123", "1234432", "1234321", "4321234", "3211234", "2344321"}:
                    rows["turns"].append(
                        [x.key, name, order, x.refs(at), *motion(x, at[0], at[-1], markers)]
                    )


def anchors(x, rows, markers):
    w = x.w
    text = " ".join(w)
    # Sparse phrase search with exact token coordinates.
    for tag, expr in DIRECT.items():
        if tag == "fullline":
            continue
        i = prev = 0
        for m in expr.finditer(text):
            i += text.count(" ", prev, m.start())
            prev = m.start()
            rows["anchors"].append([x.key, tag, x.loc(i), m.group()])
    nea = [
        (i, g[1])
        for i, word in enumerate(w)
        if ("نفي" in word or "اثبات" in word) and (g := NEG.fullmatch(word))
    ]
    for t, (a, label) in enumerate(nea):
        for b, other in nea[t + 1 :]:
            if b - a > 60:
                break
            if label != other:
                local = range(max(0, a - 40), min(len(w), b + 41))
                clues = [
                    f"{x.loc(i)}:{w[i]}" for i in local if OUT.search(w[i]) and not NEG.fullmatch(w[i])
                ]
                rows["negation"].append([x.key, x.loc(a), x.loc(b), label, other, " ".join(clues)])
    for order, at in titles(w):
        a, b = at[0], at[-1]
        local = range(max(0, a - 80), min(len(w), b + 81))
        columns = []
        for expr in (DOT, re.compile("هندس|رقوم|رقم"), NEG):
            columns.append(" ".join(f"{x.loc(i)}:{w[i]}" for i in local if expr.search(w[i])))
        rows["angles"].append([x.key, order, x.refs(at), *motion(x, a, b, markers, 80), *columns])


SIGNS = "nearest before internal after"


def main(collection):
    rows = defaultdict(list)
    count = defaultdict(Counter)
    for x in works(collection):
        w = x.w
        count[x.author]["records"] += 1
        groups = {}
        for name, vocab in ALIASES.items():
            groups[name] = [(i, vocab[t]) for i, t in enumerate(w) if t in vocab]
        for i, t in enumerate(w[:-1]):
            if t in ("ما", "وما") and w[i + 1] == "ء":
                groups["elements"].append((i, "3"))
        groups["elements"].sort()
        groups["three"] = [(i, k) for i, k in groups["elements"] if k != "4"]
        groups["formulas"] = list(formulas(w))
        markers = {i: k for i, t in enumerate(w) if (k := cue(t))}
        ar = [(i, k) for i, k in markers.items() if k in ("A", "D")]
        for (a, k), (b, h) in zip(ar, ar[1:]):
            if k == h or b - a >= 80:
                continue
            near = [
                i
                for i in range(max(0, a - 40), min(b + 41, len(w)))
                if DOT.fullmatch(w[i]) or "هندس" in w[i]
            ]
            rows["motions"].append((x.key, k + h, x.loc(a), x.loc(b), w[a], w[b], x.refs(near)))
        signs = re.compile("^(?:و|ف|ب)?(?:ال)?(الف|لام)$")
        s = [
            (i, m[1])
            for i, word in enumerate(w)
            if word.endswith(("لام", "الف")) and (m := signs.fullmatch(word))
        ]
        for (a, k), (b, h) in zip(s, s[1:]):
            if h != k and b - a <= 40:
                nearby = [t for t in w[max(0, a - 25) : b + 26] if OUT.search(t)]
                if nearby:
                    rows["letters"].append((x.key, x.loc(a), x.loc(b), k, h, " ".join(nearby)))
        anchors(x, rows, markers)
        scans(x, groups, markers, rows)
        count[x.author]["standard"] += len(DIRECT["fullline"].findall(" ".join(w)))
    fields = dict(
        lists="id family order positions width max_gap forms " + SIGNS,
        pairs="id pair order positions " + SIGNS,
        two="id family first second start finish",
        turns="id family order positions " + SIGNS,
        anchors="id kind position terms",
        negation="id first second one two flags",
        angles="id order positions " + SIGNS + " points figures negation",
        motions="id order first second cue1 cue2 points_geometry",
        letters="id first second one two flags",
    )
    for name, head in fields.items():
        table(name + ".csv", head, rows[name])
        for r in rows[name]:
            count[r[0][:2]][name] += 1
    matrix = defaultdict(Counter)
    for pin, group, order, _, width, gap, *_ in rows["lists"]:
        for wh in ["all", "short"] if gap <= 4 else ["all"]:
            matrix[pin[:2] + "/" + group + "/" + wh][order] += 1
    save("directions.json", dict(counts=count, matrices=matrix))
    print(count)


if __name__ == "__main__":
    main(sys.argv[1])
