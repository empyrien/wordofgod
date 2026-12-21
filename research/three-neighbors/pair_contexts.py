"""Pass 2. Check the calls, two-name language, witr and alternative roots."""

from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path
import re
import sys

from predict_pairs import HERE, c, THREE, G3
from roster import corpus, location  # noqa: E402
from passages import value  # noqa: E402

# Work in the same token stream as the masked run. The patterns are deliberately
# inclusive. ʿAlā and ʿAlī are homographs in it. A separate reading is necessary.
PRE = r"(?:و|ف|ب|ل|ك|ال|بال|وال|فال|كال|لل|وب|فب|ول|فل|وبال|فبال|ولل|فلل)?"
WITR = re.compile(PRE + r"وتر")
REV = re.compile(r"[وف]?(?:ال)?(رب|بر)")
JUST = re.compile(PRE + r"(رب|بر)")
STEM = re.compile(PRE + r"(.{3})")
NAME = re.compile(r"[وف]?[بل]?(محمد|علي|نبيل)ا?")
ART = re.compile(
    r"(?:^| )(?:[وفبلك]|لل|[وف]?بال|[وف]?ال)?(?:حروف|احرف|حرف|عدد|عداد|عد[تةه]|هندس[ةهي]|ارقام|رقوم|رقم|حساب|ابجد|مجموع|جمع|محاسبه|مقدار|اسماء|اضلاع|زوايا|حاصل|استنطاق)(?:ه|ها|ي|هما)?(?: |$)"
)
THREEWAY = re.compile(
    r"ثلا?ث|مثلث|تثلي[تث]|سهگوش|سهگانه|(?:^| )(?:[وفب])?(?:3|سه)(?: |$)"
)
MATH = re.compile(
    r"عدد|ارقام|رقوم|عد[ةهت]|رقم|احرف|حروف|حرف|حساب|ابجد|مجموع|استنطاق|مقدار|حاصل جمع"
)
TWICE = re.compile(r"مرتين|مرتان|كرتين|كرتان|دو بار|دوبار|دو مرتبه|دومرتبه|دو دفعه")
DUAL = re.compile(
    r"(?:^| )(?:[وفبل])?(?:ال)?(?:اسمين|اسمان)(?:هما)?(?: |$)|دو ?(?:اسم|نام)(?: |$)"
)
ASK = re.compile(r"سائل|سوال|سؤال|سايل|سئل|مسئله|الحاكي|محاكي|حكايت")
HID = re.compile(r"غيب|غايب|غائب|غيا?بت")
VIS = re.compile(r"الشهاد|شهاد[ةهت]|شهود|مشهود")
PRAY = re.compile(r"شفع|نماز|صل[او][ةهت]|ركع|قنوت|يصلي")
STRING = re.compile(r"قوس|كمان|اوتار|نغم|عود |زخم|داير|دائر|وترين|مثلث")
MINUS = re.compile(r"نقص|حذف|طرح|اسقط|تنزل|منها|نح[ي]|كسر|يرفع|نزعت")
PARENT = re.compile(r"[وف]?(?:بن|ابن|بنت)")
C76 = re.compile(r"202|606|ما[يئ]تين و ا?ثن|م[يئ]تين و ا?ثن|دويست و دو|ششصد و شش")
REFRAIN = re.compile(
    r"(?:و?ف?ب?اي|باي) (?:شيء? من )?(?:الاء|الا|الآء) ربكما (?:تكذبان|تكذبان[يا])"
)
ORDER = {"علي": "A", "محمد": "M", "نبيل": "N"}
PERMIT = {
    "و",
    "ف",
    "ام",
    "او",
    "وهو",
    "وهي",
    "قبل",
    "بعد",
    "ثم",
    "يعني",
    "بين",
    "از",
    "پس",
    "پيش",
    "بن",
    "ابن",
    "بنت",
    "عليه",
    "السلام",
    "ص",
    "ع",
}


@lru_cache(maxsize=200000)
def name(w):
    m = NAME.fullmatch(w)
    return ORDER[m[1]] if m else None


def ordered(w):
    res = []
    for i, a in enumerate(w):
        x = name(a)
        if not x:
            continue
        for j in range(i + 1, min(len(w), i + 6)):
            y = name(w[j])
            if y:
                if {x, y} in ({"A", "M"}, {"A", "N"}):
                    mid = w[i + 1 : j]
                    cat = (
                        "filial"
                        if any(PARENT.fullmatch(z) for z in mid)
                        else "direction"
                        if any(z in mid for z in ("قبل", "بعد", "پس", "پيش"))
                        else "linked"
                        if mid or w[j].startswith("و")
                        else "adjacent"
                    )
                    res.append((i, j, x + y, cat))
                break
            if w[j] not in PERMIT:
                break
    return res


def radius(w, i, j):
    return " ".join(w[max(0, i - 48) : j + 49])


def cues(s):
    return dict(
        broad_count=int(bool(ART.search(s))),
        letter_number=int(bool(MATH.search(s))),
        three=int(
            bool(
                THREEWAY.search(s)
                or any(THREE.fullmatch(z) or G3.search(z) for z in s.split())
            )
        ),
        twice=int(bool(TWICE.search(s))),
        two_names=int(bool(DUAL.search(s))),
        question=int(bool(ASK.search(s))),
        unseen=int(bool(HID.search(s))),
        visible=int(bool(VIS.search(s))),
        refrain=int(bool(REFRAIN.search(s))),
    )


def tagged(s):
    titles = {m[1] for z in s.split() if (m := JUST.fullmatch(z))}
    return dict(
        **cues(s),
        ali_muhammad=int(any("M" in pair for _, _, pair, _ in ordered(s.split()))),
        rb=int("رب" in titles),
        br=int("بر" in titles),
        prayer=int(bool(PRAY.search(s))),
        string=int(bool(STRING.search(s))),
        reduction=int(bool(MINUS.search(s))),
        target_numeral=int(bool(C76.search(s))),
    )


def form_tag(w):
    return "".join("A" if t == "علي" else "M" for t in w.split())


@lru_cache(maxsize=200000)
def word3(u):
    if 3 <= len(u) <= 7 and (m := STEM.fullmatch(u)) and value(m[1]) == 606:
        return m[1]
    return ""


def collect(base, folder, out, mask, show=False):
    sources = defaultdict(Counter)
    roots = Counter()
    witr, rev, named, verses, addr, decisions = [], [], [], [], [], []
    look = defaultdict(list)
    for r in mask:
        look[r["pin"]].append(r)
    for k, w, at in corpus(base, folder):
        panel = k[:2]
        cnt = sources[panel]
        cnt["books"] += 1
        cnt["tokens"] += len(w)
        # paragraph starts are needed even when earlier metadata paragraphs are skipped
        offsets = {p: i for i, (p, j) in enumerate(at) if j == 1}
        links = ordered(w)
        for i, j, typ, form in links:
            if "M" not in typ:
                continue
            s = radius(w, i, j)
            row = dict(**location(k, at, i, j), order=typ, relation=form, **cues(s))
            named.append(row)
            cnt["names"] += 1
            cnt[typ] += 1
            if (
                show
                and (row["twice"] or (row["two_names"] and row["question"]))
                and (row["visible"] and row["unseen"] or row["two_names"])
            ):
                print("pair", k, at[i], typ, s)
        for i, u in enumerate(w):
            if a := word3(u):
                roots[panel, a, u] += 1
            if u.endswith("وتر") and WITR.fullmatch(u):
                cnt["witr"] += 1
                s = radius(w, i, i)
                witr.append(dict(**location(k, at, i, i), spelling=u, **tagged(s)))
                if show:
                    print("wt", k, at[i], " ".join(w[max(0, i - 11) : i + 12]))
            if u.endswith(("رب", "بر")) and (m := REV.fullmatch(u)):
                for j in range(i + 1, min(len(w), i + 6)):
                    if not (n := REV.fullmatch(w[j])) or n[1] == m[1]:
                        continue
                    s = radius(w, i, j)
                    cnt["opposites"] += 1
                    rev.append(
                        dict(
                            **location(k, at, i, j),
                            first=u,
                            last=w[j],
                            witr=int(any(WITR.fullmatch(z) for z in s.split())),
                            **tagged(s),
                        )
                    )
                    if show:
                        print("rev", k, at[i], " ".join(w[max(0, i - 6) : j + 7]))
            if u.startswith("ربكما"):
                y = w[max(0, i - 4) : i + 2]
                if REFRAIN.search(" ".join(y)):
                    s = radius(w, i, i)
                    cnt["refrain"] += 1
                    verses.append(dict(**location(k, at, i, i), **tagged(s)))
            if u.endswith(("اسمين", "اسمان", "اسمينهما", "نام", "اسم")) and DUAL.search(
                " ".join(w[max(0, i - 1) : i + 1])
            ):
                s = radius(w, i, i)
                cnt["two_names"] += 1
                addr.append(dict(**location(k, at, i, i), **tagged(s)))
        for r in look[k]:
            p = int(r["p"])
            i = offsets[p] + int(r["first"]) - 1
            j = offsets[p] + int(r["last"]) - 1
            assert at[i] == (p, int(r["first"])) and at[j] == (p, int(r["last"]))
            matches = [
                (a, b, pair, kind)
                for a, b, pair, kind in links
                if p - 3 <= at[a][0] and at[b][0] <= p + 3
            ]
            way = form_tag(r["prediction"])
            have = {pair for a, b, pair, kind in matches if kind != "filial"}
            decisions.append(
                dict(
                    **r,
                    hits=" ".join(
                        f"{at[a][0]}.{at[a][1]}-{at[b][0]}.{at[b][1]}_{pair}_{kind}"
                        for a, b, pair, kind in matches
                    ),
                    same_order=int(way in have),
                    other_order=int(way[::-1] in have),
                    nabil=int(any("N" in pair for pair in have)),
                )
            )
            if show and panel in ("BB", "BH"):
                left = max(offsets[p], i - 7)
                print(
                    "dir",
                    k,
                    p,
                    i - offsets[p] + 1,
                    " ".join(w[left:i]),
                    "[",
                    " ".join(w[i : j + 1]),
                    "]",
                    " ".join(w[j + 1 : j + 7]),
                    " ".join(sorted(have)),
                )
    check = [
        dict(panel=group, base=base, token=u, n=n)
        for (group, base, u), n in sorted(roots.items())
    ]
    totals = [
        dict(
            panel=t,
            **{
                key: counts[key]
                for key in "books tokens witr names AM MA opposites refrain two_names".split()
            },
        )
        for t, counts in sorted(sources.items())
    ]
    # The full concordance is unnecessary for testing the two chains. Preserve all
    # local positives plus a control count for those with none of the key cues.
    keyhits = [
        r
        for r in named
        if r["twice"]
        or r["two_names"]
        or r["refrain"]
        or (r["unseen"] and r["visible"])
    ]
    for fn, rows in (
        ("witr", witr),
        ("opposites", rev),
        ("names", keyhits),
        ("refrain", verses),
        ("dual", addr),
        ("checked", decisions),
        ("roots", check),
        ("summary", totals),
    ):
        print(fn, len(rows))
        c.write(out / (fn + ".csv"), rows)
    return witr, rev, named, verses, addr, decisions, check, totals


if __name__ == "__main__":
    collect(
        Path(sys.argv[1]),
        Path(sys.argv[2]),
        HERE,
        c.read(HERE / "blind.csv"),
        "--contexts" in sys.argv[3:],
    )
