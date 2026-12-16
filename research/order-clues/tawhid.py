"""Complete-verse controls for BB00075 and the explicit values in this commentary."""

import sys, re
from collections import Counter
from itertools import permutations
from kawthar import data, load, groups
from positions import val
from stage import read
from number_lookup import write

TOTALS = (220, 231, 240, 311)
CLAUSES = (
    "قل",
    "هو",
    "الله",
    "احد",
    "الله",
    "الصمد",
    "لم يلد",
    "ولم يولد",
    "ولم يكن له كفوا احد",
)
DIRECT = {
    30: ("ستة وستين", "اثني عشر", "ثلاثة"),
    32: ("ثلاثة عشر", "اربعة"),
    38: ("مائة واربعة وثلثين", "سبعة عشر", "ثمانية"),
    40: ("مائة واربعة عشر",),
    43: ("مائة وعشرين",),
    46: ("ثلث مائة واحد عشر",),
}
N = (66, 13, 134, 114, 120, 311)
CANDIDATES = {
    "article_on_samad": "الصمد",
    "article_off": "صمد",
    "with_waw": "ولم يولد",
    "without_waw": "لم يولد",
    "full": "ولم يكن له كفوا احد",
    "heading": "ولم يكون له كفوا احد",
    "omit_alif": "ولم يكن له كفو احد",
    "no_waw": "لم يكن له كفوا احد",
}


def profile(phrase):
    def digits(n):
        return sum(map(int, str(n)))

    ls = [val(c) for c in phrase.replace(" ", "")]
    assert min(ls) > 0
    first = sum(ls)
    second = sum(map(digits, ls))
    third = second
    while third > 9:
        third = digits(third)
    return [first, second, third]


def detail(cache):
    text = {p: t for k, p, t in read(cache) if k == "BB00075"}
    for p, nums in DIRECT.items():
        assert all(n.replace(" ", "") in text[p].replace(" ", "") for n in nums), (p, nums)
    assert text[45].replace(" ", "") == "ولميكونلهكفوااحد"
    assert "ولميكنلهكفوااحد" in text[46].replace(" ", "")
    allterms = (
        list(CLAUSES)
        + list(CANDIDATES.values())
        + "الاعلي اعلي الكافي كافي كفي".split()
        + ["بسم الله الرحمن الرحيم"]
    )
    d = {s: profile(s) for s in allterms}
    assert d["صمد"] == [134, 17, 8] and d["الله"] == [66, 12, 3] and d["احد"] == [13, 13, 4]
    names = "الله احد صمد".split()
    return dict(
        profiles=d,
        reported_middle={"الله": [12], "احد": [4, 13], "صمد": [17]},
        counted=[{"p": p, "readings": v, "number": n} for (p, v), n in zip(DIRECT.items(), N)],
        simple_digit_sums={s: sum(map(int, str(d[s][0]))) for s in names},
        with_invocation=sum(TOTALS) + d["بسم الله الرحمن الرحيم"][0],
        length=len("بسماللهالرحمنالرحيم"),
        leftover=311 - sum(val(u) for u in "ولم يكن له احد".split()),
    )


def test(v):
    chapters = groups({k: [sum(b)] for k, b in v.items()})
    units = {len(t): [] for t in [TOTALS[:i] for i in range(1, 5)]}
    for cid, chapter in chapters.items():
        for n, t in units.items():
            t.extend((cid, j + 1, chapter[j : j + n]) for j in range(len(chapter) - n + 1))
    outputs = []
    for n, spans in units.items():
        opts = {}
        for i in range(5 - n):
            target = TOTALS[i : i + n]
            for order in permutations(target):
                counts = [0] * 7
                egs = []
                for c, j, s in spans:
                    err = max(abs(a - b) for a, b in zip(order, s))
                    if err <= 6:
                        counts[err] += 1
                        if err == 0 or (c == 112 and j == i + 1):
                            egs.append([c, j, s])
                opts["-".join(map(str, order))] = [counts, egs]
        outputs.append(dict(length=n, windows=len(spans), orders=opts))
    return dict(chapter=chapters[112], totals=sum(chapters[112]), table=outputs)


def checks(cache):
    # The inventory is heterogeneous in spacing. Search both individual words and
    # full spans. Keep identifiers and pointers, not long strings from editions.
    parts = {}
    upper = re.compile(r"(?<!\S)(?:[وفبكل]{0,2})(?:ال)?اعلي(?=\s|$)")
    enough = re.compile(r"(?<!\S)(?:[وفبكل]{0,2})(?:ال)?كافي(?=\s|$)")
    qul = re.compile(r"(?<!\S)(?:[وفب]{0,2})قل(?=\s|$)")
    basmala = re.compile(r"بسم\s*الله\s*الرحمن\s*الرحيم")
    metric = re.compile(
        r"عد[ةهت]|عدد|عداد|حساب|ابجد|شمار|مطابق|حرف|حروف|احرف|يساوي|مساوي|برابر|هيكل"
    )
    verse = re.compile(
        r"(?<!\S)(?:[وفبكل]{0,2})(?:ال)?(?:اي[ةه]|ايت|كلم[هة]|كلمت|بسم\s*الله|سور[ةه]|سورت|قوله)(?=\s|$)"
    )
    strict = re.compile(r"عدد|اعداد|ابجد|شمار|حساب|عدته|عدتها")
    quantity = re.compile(
        r"مائ[ةه]|ما[ةه]|مي[ةه]|ماي[ةه]|مئ[ةه]|ثلثم|ثلاثم|دويست|صد و|مات[اي]ن|مائت[اي]ن|الف و"
    )
    naming = []
    candidates = []
    for k, p, t in read(cache):
        if not metric.search(t):
            continue
        qa = bool(qul.search(t))
        nm = bool(upper.search(t))
        kf = bool(enough.search(t))
        b = bool(basmala.search(t))
        if (nm and kf) or (qa and nm and b) or (qa and kf and b):
            naming.append([k, p, qa, nm, kf, b, bool(strict.search(t))])
        if not (strict.search(t) and verse.search(t) and quantity.search(t)):
            continue
        tt = {
            m: [x.start() for x in r.finditer(t)]
            for m, r in [("strict", strict), ("verse", verse), ("quantity", quantity)]
        }
        lo = min(
            max([a, b, c]) - min([a, b, c])
            for a in tt["strict"]
            for b in tt["verse"]
            for c in tt["quantity"]
        )
        candidates.append([k, p, lo])
    parts["candidates"] = sorted(candidates, key=lambda x: (x[2], x[0], x[1]))
    parts["near_counts"] = dict(Counter(k[:2] for k, p, e in candidates if e <= 120))
    parts["names"] = naming
    return parts


def run(main, uth, full, cache):
    answer = {"claims": detail(cache), "inventory": checks(cache)}
    for f, p, kind in [(main, full, "simple"), (uth, uth, "uthmani")]:
        q, r = load(f, p, kind)
        answer[kind] = {}
        for rule in ("written", "all", "lexical"):
            v = data(q, r, False, rule)
            answer[kind][rule] = test(v)
        answer[kind]["target_words"] = {k: w for k, w in q.items() if k.startswith("112.")}
        if kind == "simple":
            assert tuple(answer[kind]["written"]["chapter"]) == TOTALS
    return answer


if __name__ == "__main__":
    write(run(*sys.argv[1:5]), sys.argv[5])
