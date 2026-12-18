"""Measured differences among circle designs, square readings and the inventories."""

from pathlib import Path
from sys import argv
import re
from collections import Counter, defaultdict
import numpy as np
from sentences import save, normalize
from materials import load
from letters import bank, Q, T, U, rules, decode
from circle_text import PLATES, A, B, ALT, printlist, joined
from caption import verses, cleanq
from rows import num, ROWS, occurrences
from number_words import (
    all_original,
    raw_digits,
    either,
    both,
    group,
    H,
    TH,
    SEV,
    FO,
    CO,
)
from square import lines
from inverse import EXAMPLE

# Page, actual source phrase, independently entered row-major readings, printed value if stated.
MANUAL = {
    330: (
        "لا اله الا هو يحيي ويميت",
        [
            155,
            159,
            162,
            148,
            161,
            149,
            154,
            160,
            150,
            164,
            157,
            153,
            158,
            152,
            151,
            163,
        ],
        None,
    ),
    333: (
        "انا فتحنا لك فتحا مبينا",
        [
            308,
            311,
            314,
            300,
            313,
            301,
            307,
            312,
            302,
            316,
            309,
            306,
            310,
            305,
            303,
            315,
        ],
        1233,
    ),
    335: (
        "عنت الوجوه للحي القيوم",
        [
            338,
            342,
            345,
            331,
            344,
            332,
            337,
            343,
            333,
            347,
            340,
            336,
            341,
            335,
            334,
            346,
        ],
        1356,
    ),
    338: (
        "ان كل نفس لما عليها حافظ",
        [
            366,
            369,
            373,
            359,
            372,
            360,
            365,
            370,
            361,
            375,
            367,
            364,
            368,
            363,
            362,
            374,
        ],
        1467,
    ),
    343: (
        "من شر النفاثات في العقد",
        [
            486,
            490,
            493,
            479,
            492,
            480,
            485,
            491,
            481,
            495,
            488,
            484,
            489,
            483,
            482,
            494,
        ],
        1948,
    ),
    347: (
        "اياك نعبد واياك نستعين",
        [
            195,
            198,
            201,
            188,
            200,
            189,
            194,
            199,
            190,
            203,
            196,
            193,
            197,
            192,
            191,
            202,
        ],
        782,
    ),
    351: (Q, list(EXAMPLE), 784),
}
KEYS = (784, 2370, 1073, 2745, 1114, 1021, 1031)
ARTS = re.compile("دائر|داير|دواير|دوائر|مربع|تربيع|اشكال|هيكل|شكل|وفق|اوفاق")
TRIGGER = re.compile(
    "بسم[لةه]|بسمالله|تسع[هة]?عشر|نوزده|عدد|اعداد|رقم|ارقام|رقوم|حروفست[هة]|اسماءست[هة]"
)
MATH = re.compile(
    "حساب|احتساب|عدده|عدتها|حاسب|احسب|حساب|مجمو|مجموع|ابجد|جمع|اجمع|جمعت|مبلغ|جمل[هة]?|تعداد|شمار|عد[هة]|بسط|بسطت|قيمة|قيمه"
)
TOTALS = {
    784: either(
        both(SEV + H, both(FO, "ثمان[يو]ن")), "هفتصد" + CO + "هشتاد" + CO + "چهار"
    ),
    2370: group(
        either("ا?لف[اي]ن", "دوهزار"),
        either(TH + H, "سيصد", "سهصد"),
        either("سبع[يو]ن", "هفتاد"),
    ),
}
TOTALS = {k: re.compile(v) for k, v in TOTALS.items()}


def extra(path):
    out = {}
    for a, b, raw in verses(path):
        ws = cleanq(raw).split()
        if b == 1 and a not in (1, 9):
            ws = ws[4:]
        for j, w in enumerate(ws):
            if not (w.startswith("و") and len(w) > 1):
                continue
            z = ""
            for c in ws[j:]:
                z += c
                if len(z) == 20:
                    out.setdefault(z[1:], []).append([a, b, j + 1])
                if len(z) >= 20:
                    break
    return out


def totals(path, out):
    base = load(out / "inverse.json")["enlarged"]["criteria"]
    assert len(set(tuple(d["totals"]) for d in base.values())) == 1
    assert all(d["n"] == 1 for d in base.values())
    total = base["suffix"]["totals"][0]
    residual = total - num(A) - num(B)
    assert residual == num(T)
    db = bank(path)
    ext = extra(path)
    tests = {}
    for k, keys in (
        ("ordinary", db),
        ("minus_waw", dict.fromkeys(list(db) + list(ext))),
    ):
        picks = {}
        for v in [residual, total]:
            candidates = [s for s in keys if num(s) == v]
            six = [
                s
                for s in candidates
                if any(a == 6 for _, w in db.get(s, []) for a, *_ in w)
                or (k == "minus_waw" and any(a == 6 for a, *_ in ext.get(s, [])))
            ]
            agree = {
                str(i): [s for s in candidates if s[:i] == T[:i]] for i in (1, 2, 4, 5)
            }
            picks[str(v)] = dict(candidates=candidates, sura_six=six, prefix=agree)
        tests[k] = dict(n=len(keys), cases=picks)
    return dict(known=[num(A), num(B)], square=total, remainder=residual, tests=tests)


def rank_order(mat):
    return [1 + sorted(mat).index(x) for x in mat]


def pattern(k, phrase):
    assert len(joined(phrase)) == 19
    return dict(
        label=k, text=phrase, single=num(phrase), combined=num(phrase) + num(A) + num(B)
    )


def manual(path, original, out):
    db = bank(path)
    larger = set(db) | set(extra(path))
    bab = printlist(original)
    ankara = load(out / "inverse.json")["enlarged"]["criteria"]["digits"]["matrices"][0]
    results = []
    for n, (words, m, printed) in MANUAL.items():
        t = lines(m)
        v = t[0]
        base, left = divmod(v - 30, 4)
        numbers = [i + base + (i >= 16 - 4 * left) for i in range(16)]
        target = joined(words)
        assert len(target) == 19
        r = dict(
            page=n,
            entries=m,
            lines=t,
            printed=printed,
            value=num(words),
            phrase=words,
            delta=v - num(words),
            rank=rank_order(m),
            same_784=rank_order(m) == rank_order(EXAMPLE),
            same_ankara=rank_order(m) == rank_order(ankara),
            expected=sorted(m) == numbers,
            candidates_BB=[i for i, w in bab.items() if num(w) == v],
            source_BB=[i for i, w in bab.items() if joined(w) == target],
        )
        for k, x in [("normal", set(db)), ("extended", larger)]:
            r[k] = dict(
                known=target in x,
                direct=sum(num(s) == v for s in x),
                three=sum(num(s) + 1586 == v for s in x),
            )
        results.append(r)
    bb = []
    for k, v in {
        **{f"BB{i}": w for i, w in bab.items()},
        **{f"alt{i}": w for i, w in ALT.items()},
    }.items():
        bb.append([k, len(joined(v)), num(v), num(v) + 1586])
    return dict(
        manual=results,
        BB00032=bb,
        eight_bands=dict(
            texts=ROWS, values=list(map(num, ROWS)), combined=sum(map(num, ROWS))
        ),
        plates=[pattern(n, w) for n, w in PLATES.items()],
    )


def inventory(collection, path):
    # Look also for all eleven same-value alternatives, including more than one word spacing.
    wanted = {
        T: "q6.122",
        U: "q6.99",
        T[4:]: "without_opening",
        T[7:]: "last_two",
        T[11:]: "last_word",
        T[:11]: "first_three",
        T[:7]: "first_two",
        T.replace("يي", "ي"): "one_ya",
        A + B: "two_bands",
        T + "وجعلنا": "extends",
        A + B + T: "three_bands",
        B + T: "names_then_quote",
        joined(ROWS[1]): "other_names",
    }
    for t in bank(path):
        if num(t) in [784, 2370]:
            wanted.setdefault(t, t)
    out = {
        k: dict(
            paragraphs=0,
            records=0,
            locations=defaultdict(list),
            digits=[],
            spelled=[],
            screen=[],
            by_shape=Counter(),
        )
        for k in ("BB", "BH", "AB")
    }
    nums = {}
    seen = set()
    screens = {}
    for pin, n, raw in all_original(collection):
        row = out[pin[:2]]
        row["paragraphs"] += 1
        if pin not in seen:
            row["records"] += 1
            seen.add(pin)
        t = normalize(raw)
        u = joined(t)
        hits = raw_digits(raw) if re.search(r"\d", raw) else set()
        if hits:
            nums[pin, n] = sorted(hits & set(KEYS))
        if hits & set(KEYS):
            row["digits"].append([pin, n, sorted(hits & set(KEYS))])
        for val, rx in TOTALS.items():
            if match := rx.search(u):
                row["spelled"].append([pin, n, val, match.group()])
        for term, label in wanted.items():
            if term in u:
                for i, j in occurrences(u, term):
                    bounds = {0}
                    for w in t.split():
                        bounds.add(max(bounds) + len(w))
                    row["locations"][label].append(
                        [pin, n, i + 1, j, i in bounds and j in bounds]
                    )
        if not ARTS.search(t):
            continue
        shape = sorted(set(ARTS.findall(t)))
        a = sorted(set(TRIGGER.findall(u)))
        b = sorted(set(MATH.findall(u)))
        screens[pin, n] = [shape, a, b]
        if (a or hits) and b:
            row["screen"].append([pin, n, shape, a, b])
            row["by_shape"].update(shape)
    for row in out.values():
        near = []
        for k in [
            "q6.122",
            "q6.99",
            "first_three",
            "last_two",
            "one_ya",
            "two_bands",
            "other_names",
        ]:
            for pin, n, *_ in row["locations"].get(k, []):
                near.append(
                    [
                        k,
                        pin,
                        n,
                        [
                            [i, nums.get((pin, i)), screens.get((pin, i))]
                            for i in [n - 1, n, n + 1]
                        ],
                    ]
                )
        row["near"] = near
    return dict(terms=wanted, data=out)


def flexible(candidates, votes):
    # Compare direct order with all 361 ways to drop one character at each side.
    alphabet = sorted(set("".join(candidates)))
    ix = {c: i for i, c in enumerate(alphabet)}
    x = np.array([[ix[c] for c in t] for t in candidates])
    weights = np.array([[v[c] for c in alphabet] for v in votes], dtype=np.int16)
    direct = weights[np.arange(19), x].sum(1)
    # Left and right straddles for each possible interval.
    one = weights[np.arange(19), x]
    left = weights[np.arange(18), x[:, 1:]] - one[:, :-1]
    right = weights[np.arange(1, 19), x[:, :-1]] - one[:, 1:]

    def cumsum(a):
        return np.c_[np.zeros(len(x), int), a.cumsum(1)]

    a, b = cumsum(left), cumsum(right)
    chosen = direct.copy()
    for i in range(19):
        for j in range(i + 1, 19):
            # skip candidate i / observed j, then candidate j / observed i
            chosen = np.maximum(chosen, direct + a[:, j] - a[:, i] - one[:, j])
            chosen = np.maximum(chosen, direct + b[:, j] - b[:, i] - one[:, i])
    return direct, chosen


def grade(path, original):
    tab = {k: joined(v) for k, v in printlist(original).items() if len(joined(v)) == 19}
    text = tab[5]
    db = bank(path)
    more = extra(path)
    grading = {}
    for mode in ("primary", "options"):
        votes = rules(decode("Konya"), mode)["together"]
        row = {}
        for label, candidates in [
            ("BB", list(tab.values())),
            ("Q", list(db)),
            ("Qw", sorted(set(db) | set(more))),
        ]:
            score, adjusted = flexible(candidates, votes)
            for m, s in (("fixed", score), ("one_gap", adjusted)):
                r = dict(
                    n=len(s),
                    best=int(s.max()),
                    winners=[candidates[i] for i in np.where(s == s.max())[0]],
                )
                if text in candidates:
                    pv = int(s[candidates.index(text)])
                    r.update(
                        grade=pv, better=int((s > pv).sum()), tied=int((s == pv).sum())
                    )
                row[f"{label}_{m}"] = r
        # separate complete audit of gap locations on the proposed phrase
        attempts = [
            (
                sum(
                    v.get(t, 0)
                    for v, t in zip(
                        votes[:j] + votes[j + 1 :], text[:i] + text[i + 1 :]
                    )
                ),
                i + 1,
                j + 1,
            )
            for i in range(19)
            for j in range(19)
        ]
        best = max(t[0] for t in attempts)
        assert max(best, row["BB_fixed"]["grade"]) == row["BB_one_gap"]["grade"]
        row["at"] = [r for r in attempts if r[0] == best]
        grading[mode] = row
    return dict(text=text, score=grading)


def main(path, original, collection, out):
    data = dict(
        math=totals(path, out),
        cases=manual(path, original, out),
        alternative=grade(path, original),
    )
    save(out / "transfer.json", data)
    save(out / "nearby.json.gz", inventory(collection, path))


if __name__ == "__main__":
    main(*map(Path, argv[1:]))
