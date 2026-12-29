"""Route test: does the ORDER of a 361-row list of divine names locate bounded speech in prose?

run(forms, corpus) -> report dict     self_test() -> one planted and two unplanted synthetic corpora
Standard library only. No files, network or shell. Deterministic for a given seed.
"""
from bisect import bisect_left
from collections import Counter, defaultdict
from dataclasses import dataclass, replace
from heapq import nlargest
from itertools import accumulate
from math import log2
from random import Random
from statistics import fmean, pstdev
from time import perf_counter
from types import SimpleNamespace
from zlib import crc32

# Fixed in advance. Changing any of these after seeing a result makes the next run exploratory.
ROWS, GROUP = 361, 19
MIN_WORDS, MAX_WORDS = 12, 150         # length of a passage that can count as speech
MIN_NAMES, MAX_NAMES = 4, 24           # list names a passage needs; longer runs are sliced
STEP, LOOK = 6, 4                      # largest climb in rows; how many names back a link may reach
ON, OFF = log2(4 / 3), 2.0             # bits charged per name on / off the route (3 in 4 expected on)
MAX_BITS, CAP, TRIM = 10.0, 16.0, 2    # ceiling per name and per family; best families dropped per half
KAPPA, WALK = 5.0, 3                   # smoothing of usage counts; reordering moves per name
DRAWS, POOL, TRIALS = 199, 120, 20     # controls of each kind; planted passages; power trials
ALPHA, ALPHA_HALF, Q_MAX = 0.01, 0.05, 0.05
MIN_FAMILIES, MIN_READINGS, MAX_PASSAGES = 80, 5, 30_000
CLAIM = 0.02                           # the theory: at least 1 family in 50 holds a route

MEANING = {
    "SUPPORTED": "Order beats both controls in both halves; readings follow, sorted by list row.",
    "FORMAL ORDER ONLY": "Order beats both controls, but too few credible speech passages. No language claim.",
    "REFUTED": f"No order effect, though routes in {CLAIM:.0%} of families would have been detected.",
    "INCONCLUSIVE": f"No order effect, but this corpus could not reliably reveal routes in {CLAIM:.0%} of families.",
    "ABSTAIN": "Too few eligible passages to test.",
}

FOLD = str.maketrans({
    **dict.fromkeys("\u0623\u0625\u0622\u0671", "\u0627"),         # alif with hamza, madda, wasla
    **dict.fromkeys("\u064a\u0649\u0626", "\u06cc"),               # yeh, alif maqsura, yeh-hamza
    "\u0643": "\u06a9", "\u0624": "\u0648", "\u0629": "\u0647",    # kaf, waw-hamza, ta marbuta
    **dict.fromkeys([*map(chr, range(0x064B, 0x0660)), "\u0670", "\u0640", "\u200c"]),  # marks
})


def fold(text):
    return text.translate(FOLD).strip()


def markers(words):
    return frozenset(p + w for w in fold(words).split() for p in ("", "و", "ف"))


PREFIXES = fold("ال وال فال بال وبال کال لل ولل فلل").split()
NOT_NAMES = {"له", "الله"}             # "Allah" itself, with or without its article stripped
OPEN = {                               # in Persian یا is "or" and الهی is "divine", so both are left out
    "ar": markers("قل یا ایها ایتها اللهم سبحانک الهی تالله"),
    "fa": markers("قل بگو ای اللهم سبحانک الها پروردگارا"),
}
# The traditional ninety-nine names: a rival order that both authors inherited.
TRADITION = """
رحمن رحیم ملک قدوس سلام مومن مهیمن عزیز جبار متکبر خالق باری مصور غفار قهار وهاب رزاق فتاح علیم
قابض باسط خافض رافع معز مذل سمیع بصیر حکم عدل لطیف خبیر حلیم عظیم غفور شکور علی کبیر حفیظ مقیت
حسیب جلیل کریم رقیب مجیب واسع حکیم ودود مجید باعث شهید حق وکیل قوی متین ولی حمید محصی مبدی معید
محیی ممیت حی قیوم واجد ماجد واحد احد صمد قادر مقتدر مقدم موخر اول اخر ظاهر باطن والی متعالی بر
تواب منتقم عفو رووف مقسط جامع غنی مغنی مانع ضار نافع نور هادی بدیع باقی وارث رشید صبور
"""


@dataclass(slots=True)
class Passage:
    names: list                        # ids of list names, in the order the prose gives them
    gaps: list                         # 0 if within two words of the previous name, else 1
    at: list                           # word index of each name within its paragraph
    family: str
    half: int
    speech: bool
    ref: dict
    text: str
    disc: list | None = None           # bits by which usage already predicts each name
    hub: list | None = None            # starting point for the usage control


def half_of(family):
    return crc32(family.encode()) & 1


def lexicon(forms):
    forms = [tuple(row) for row in forms]
    if len(forms) != ROWS or any(len(row) != 4 for row in forms):
        raise ValueError("forms must be 361 rows of four strings")
    ids, rows_of, by_row, column, unused = {}, [], [], {}, 0
    for r, row in enumerate(forms):
        here = []
        for c, cell in enumerate(row):
            f = fold(cell or "")
            if " " in f or f in NOT_NAMES:
                unused += 1
            elif f:
                if f not in ids:
                    ids[f] = len(ids)
                    rows_of.append([])
                i = ids[f]
                if i not in here:
                    here.append(i)
                    rows_of[i].append(r)
                    column[i, r] = c + 1
        by_row.append(here)
    V = len(ids) + 1                   # the extra symbol marks the edges of a passage
    surface = {}                       # only forms carrying the article count as names
    for f, i in ids.items():
        for p in PREFIXES:
            surface.setdefault(p + f, i)
        if f[0] == "ل":                # lam + article before lam is written with two lams, not three
            for p in ("لل", "ولل", "فلل"):
                surface.setdefault(p + f[1:], i)
    # No link between names that share a row, or that tradition already places close together.
    blocked = {a * V + b for here in by_row for a in here for b in here}
    old = [ids.get(w) for w in fold(TRADITION).split()]
    blocked |= {a * V + b for k, a in enumerate(old) for b in old[k + 1:k + 4]
                if a is not None and b is not None}
    return SimpleNamespace(V=V, form=list(ids), rows_of=rows_of, by_row=by_row, column=column,
                           surface=surface, blocked=blocked, unused=unused)


def cut(words, opener):
    """Passages run from a speech marker (or paragraph start) to the next. The list plays no part."""
    start, opened = 0, any(w in opener for w in words[:3])
    for i, w in enumerate(words):
        if w in opener and i > start and (i - start >= MIN_WORDS or not opened):
            yield start, i, opened
            start, opened = i, True
    yield start, len(words), opened


def read_corpus(corpus, lex):
    cache, word_ids, frames_seen = {}, {}, set()
    passages, usage, data = [], {}, Counter()
    surface, V, edge = lex.surface, lex.V, lex.V - 1
    for work, family, lang, paragraphs in corpus:
        family = str(work if family is None else family)
        keys, opener = usage.setdefault(family, set()), OPEN.get(lang, OPEN["ar"])
        data["works"] += 1
        for p, raw in enumerate(paragraphs):
            words = [cache[w] if w in cache else cache.setdefault(w, fold(w)) for w in raw]
            data["words"] += len(words)
            for start, end, opened in cut(words, opener):
                at = [i for i in range(start, end) if words[i] in surface]
                if not at:
                    continue
                names = [surface[words[i]] for i in at]
                gaps = [1] + [int(b - a > 2) for a, b in zip(at, at[1:])]
                prev = edge
                for b, g in zip(names, gaps):          # usage: each pair counts once per family
                    keys.add((2 * prev + g) * V + b)
                    prev = b
                keys.add((2 * prev + 1) * V + edge)
                data["list names"] += len(names)
                size, hits = end - start, set(at)
                if len(names) < MIN_NAMES or size < MIN_WORDS:
                    continue
                # Copies are recognised with names masked, so this filter cannot favour any order.
                frame = [0 if i in hits else word_ids.setdefault(words[i], len(word_ids) + 1)
                         for i in range(start, end)]
                shingles = {hash(tuple(frame[i:i + 5])) for i in range(size - 4)}
                copied = 2 * len(shingles & frames_seen) >= len(shingles)
                frames_seen |= shingles
                if copied:
                    data["copies dropped"] += 1
                    continue
                speech = (opened and len(names) <= MAX_NAMES and size <= MAX_WORDS
                          and 4 * len(names) <= size)  # denser than 1 in 4 is a litany, not speech
                ref = {"work": work, "family": family, "lang": lang, "paragraph": p,
                       "words": (start, end)}
                text = " ".join(raw[start:end])
                for s in range(0, len(names), MAX_NAMES):
                    part = slice(s, s + MAX_NAMES)
                    if len(names[part]) >= MIN_NAMES:
                        passages.append(Passage(names[part], gaps[part], at[part], family,
                                                half_of(family), speech, ref, text))
    return passages, usage, dict(data)


def usage_model(usage, lex):
    """For each half of the families, name habits learned only from the OTHER half."""
    V, out = lex.V, []
    for half in (0, 1):
        n = Counter()
        for family, keys in usage.items():
            if half_of(family) != half:
                n.update(keys)
        after, uni = [0] * (2 * V), [0.5] * V
        for key, c in n.items():
            after[key // V] += c
            uni[key % V] += c
        total = sum(uni)
        pair = {key: log2((c * total / uni[key % V] + KAPPA) / (after[key // V] + KAPPA))
                for key, c in n.items()}
        miss = [log2(KAPPA / (c + KAPPA)) for c in after]
        names = total - uni[V - 1]
        # A name is worth the rarity of its ROW; the choice among four forms is credited to usage.
        worth = [min(MAX_BITS, log2(names / sum(uni[f] for f in row))) - ON if row else 0.0
                 for row in lex.by_row]
        out.append((pair, miss, worth))
    return out


def predicted(names, gaps, pair, V):
    """Bits by which usage already expects each name, given the one before it."""
    out, a = [], V - 1
    for b, g in zip(names, gaps):
        out.append(max(0.0, pair.get((2 * a + g) * V + b, 0.0)))
        a = b
    return out


def route(names, disc, worth, pos, lex):
    """Best climb through one passage: (bits, last step). It must account for every name present."""
    rows_of, blocked, V = lex.rows_of, lex.blocked, lex.V
    n, best, top, end = len(names), [], 0.0, None
    for k, f in enumerate(names):
        here = []
        for r in rows_of[f]:
            p, s, back = pos[r], -OFF * k, None
            gain = worth[r] - disc[k]
            for j in range(max(0, k - LOOK), k):
                for c in best[j]:
                    d = p - c[1]
                    if 0 < d <= STEP:
                        t = c[0] + gain - d - OFF * (k - j - 1)
                        if t > s and names[j] * V + f not in blocked:
                            s, back = t, c
            here.append((s, p, r, k, back))
            if s - OFF * (n - 1 - k) > top:
                top, end = s - OFF * (n - 1 - k), here[-1]
        best.append(here)
    return top, end


def redeal(names, gaps, pair, miss, V, rnd):
    """Metropolis walk: same names, same slots, in orders weighted by common usage."""
    def fit(x):
        total, a = 0.0, V - 1
        for b, g in zip(x, gaps):
            ctx = 2 * a + g
            total += pair.get(ctx * V + b, miss[ctx])
            a = b
        ctx = 2 * a + 1
        return total + pair.get(ctx * V + V - 1, miss[ctx])

    x, n = list(names), len(names)
    now = fit(x)
    for _ in range(WALK * n):
        i, j = int(rnd() * n), int(rnd() * n)
        if x[i] != x[j]:
            x[i], x[j] = x[j], x[i]
            new = fit(x)
            if new >= now or rnd() < 2.0 ** (new - now):
                now = new
            else:
                x[i], x[j] = x[j], x[i]
    return x


def scramble(rng):
    """Same 19 groups with the same members; only the order inside each group changes."""
    pos = []
    for g in range(0, ROWS, GROUP):
        block = list(range(g, g + GROUP))
        rng.shuffle(block)
        pos += block
    return pos


def tally(groups, score):
    """Per stratum and half: capped family totals, the largest few, and all positive passage scores."""
    out = {}
    for key, families in groups.items():
        totals, hits = [], []
        for members in families:
            got = [s for s in map(score, members) if s > 0]
            if got:
                totals.append(min(CAP, sum(got)))
                hits += got
        out[key] = (sum(totals), nlargest(TRIM, totals), hits)
    return out


def stat(t, extra=()):
    """Total bits after throwing away the best families, so no showpiece can carry the result."""
    total, top, _ = t
    return total + sum(extra) - sum(nlargest(TRIM, [*top, *extra]))


def pval(x, draws):
    return (1 + sum(d >= x - 1e-9 for d in draws)) / (1 + len(draws))


def judge(real, nulls, speech, picks=()):
    """Real list against both controls, overall and by half. picks = planted passages, for power."""
    split = [[c for c in picks if c["half"] == h] for h in (0, 1)]
    bits = [stat(real[speech, h], [c["real"] for c in split[h]]) for h in (0, 1)]
    out = {}
    for kind, draws in nulls.items():
        sims = [[stat(t[speech, h], [c[kind][i] for c in split[h]]) for i, t in enumerate(draws)]
                for h in (0, 1)]
        both = [a + b for a, b in zip(*sims)]
        out[kind] = {"bits": round(sum(bits), 1), "control mean": round(fmean(both), 1),
                     "control sd": round(pstdev(both), 1), "p": pval(sum(bits), both),
                     "p by half": [pval(bits[h], sims[h]) for h in (0, 1)]}
    out["pass"] = all(v["p"] <= ALPHA and max(v["p by half"]) <= ALPHA_HALF for v in out.values())
    return out


def plant(spoken, lex, seen, rng):
    """A real passage in which about 3 in 4 later names are replaced from the list's next rows."""
    live = [any(seen[f] for f in row) for row in lex.by_row]
    for _ in range(200):
        u = rng.choice(spoken)
        names, row = list(u.names), rng.choice(lex.rows_of[u.names[0]])
        for k in range(1, len(names)):
            if rng.random() < 0.25:
                continue
            ahead = [r for r in range(row + 1, min(ROWS, row + STEP + 1)) if live[r]]
            if not ahead:
                break
            row = rng.choices(ahead, [2.0 ** (row - r) for r in ahead])[0]
            names[k] = rng.choices(lex.by_row[row], [seen[f] for f in lex.by_row[row]])[0]
        else:
            return replace(u, names=names)
    return None


def q_values(scores, nulls):
    """scores high to low -> expected share of chance finds among passages scoring at least as high."""
    chance = [sorted(s for t in draws for h in (0, 1) for s in t[True, h][2])
              for draws in nulls.values()]
    out, low = [], 1.0
    for rank in range(len(scores), 0, -1):
        floor = scores[rank - 1] - 1e-9
        expected = (1 + max(len(c) - bisect_left(c, floor) for c in chance)) / (1 + DRAWS)
        low = min(low, expected / rank)
        out.append(low)
    return out[::-1]


def describe(u, bits, end, q, lex):
    """Word positions are 0-based within the paragraph, end exclusive; rows and columns are 1-based."""
    steps = []
    while end:
        steps.append(end)
        end = end[4]
    path = [{"word": u.at[k], "name": lex.form[u.names[k]], "row": r + 1, "group": r // GROUP + 1,
             "place": r % GROUP + 1, "column": lex.column[u.names[k], r]}
            for _, _, r, k, _ in reversed(steps)]
    return {**u.ref, "half": u.half, "bits": round(bits, 1), "q": round(q, 4), "route": path,
            "names off route": len(u.names) - len(path), "text": u.text}


def run(forms, corpus, seed=19):
    began, lex, rng = perf_counter(), lexicon(forms), Random(seed)
    passages, usage, data = read_corpus(corpus, lex)
    if len(passages) > MAX_PASSAGES:   # bounds the run time; families are chosen blind, by checksum
        passages.sort(key=lambda u: crc32(b"thin" + u.family.encode()))
        data["passages left out"] = len(passages) - MAX_PASSAGES
        del passages[MAX_PASSAGES:]
    spoken = [u for u in passages if u.speech]
    families = len({u.family for u in spoken})
    data.update({"cells not used": lex.unused, "speech passages": len(spoken),
                 "speech families": families, "other passages": len(passages) - len(spoken)})
    if families < MIN_FAMILIES:
        return {"verdict": "ABSTAIN", "meaning": MEANING["ABSTAIN"], "data": data, "readings": []}
    model, V, truth = usage_model(usage, lex), lex.V, list(range(ROWS))

    def prepare(u):
        pair, miss, _ = model[u.half]
        u.disc = predicted(u.names, u.gaps, pair, V)
        # Besag-Clifford: walk to a hub, then afresh from the hub for each control. Under the usage
        # model the real order and its controls are then exchangeable, however slowly the walk mixes.
        u.hub = redeal(u.names, u.gaps, pair, miss, V, rng.random)
        return u

    def with_list(pos):
        return lambda u: route(u.names, u.disc, model[u.half][2], pos, lex)[0]

    def with_usage(u):
        pair, miss, worth = model[u.half]
        x = redeal(u.hub, u.gaps, pair, miss, V, rng.random)
        return route(x, predicted(x, u.gaps, pair, V), worth, truth, lex)[0]

    groups = {(s, h): defaultdict(list) for s in (True, False) for h in (0, 1)}
    for u in passages:
        groups[u.speech, u.half][u.family].append(prepare(u))
    groups = {key: list(v.values()) for key, v in groups.items()}
    lists = [scramble(rng) for _ in range(DRAWS)]
    real = tally(groups, with_list(truth))
    nulls = {"scrambled list": [tally(groups, with_list(p)) for p in lists],
             "usage reorder": [tally(groups, with_usage) for _ in lists]}
    speech, other = judge(real, nulls, True), judge(real, nulls, False)
    backwards = tally(groups, with_list(truth[::-1]))

    # Sensitivity: add planted passages to the real corpus and ask whether the same rule fires.
    seen, pool, power = Counter(key % V for keys in usage.values() for key in keys), [], {}
    for _ in range(POOL):
        u = plant(spoken, lex, seen, rng)
        if u is None:
            break
        prepare(u)
        pool.append({"half": u.half, "real": min(CAP, with_list(truth)(u)),
                     "scrambled list": [min(CAP, with_list(p)(u)) for p in lists],
                     "usage reorder": [min(CAP, with_usage(u)) for _ in lists]})
    for share in (0.005, 0.01, CLAIM, 0.04, 0.08):
        k = max(1, round(share * families))
        power[share] = fmean(judge(real, nulls, True, rng.choices(pool, k=k))["pass"]
                             for _ in range(TRIALS)) if pool else 0.0

    scored = []
    for u in spoken:
        bits, end = route(u.names, u.disc, model[u.half][2], truth, lex)
        if bits > 0:
            scored.append((bits, end, u))
    scored.sort(key=lambda x: -x[0])
    qs = q_values([x[0] for x in scored], nulls)
    finds = [describe(u, bits, end, q, lex) for (bits, end, u), q in zip(scored, qs)]
    readings = sorted((d for d in finds if d["q"] <= Q_MAX and len(d["route"]) >= MIN_NAMES),
                      key=lambda d: d["route"][0]["row"])

    broad = (len({d["family"] for d in readings}) >= MIN_READINGS
             and {d["half"] for d in readings} == {0, 1})
    if speech["pass"] and broad:
        verdict = "SUPPORTED"
    elif speech["pass"] or other["pass"]:
        verdict = "FORMAL ORDER ONLY"
    elif power[CLAIM] >= 0.8:
        verdict = "REFUTED"
    else:
        verdict = "INCONCLUSIVE"
    data["seconds"] = round(perf_counter() - began, 1)
    return {"verdict": verdict, "meaning": MEANING[verdict], "data": data,
            "speech": speech, "other": other,
            "reversed list bits": round(sum(stat(backwards[True, h]) for h in (0, 1)), 1),
            "power": power, "readings": readings if verdict == "SUPPORTED" else [],
            "audit": [{k: v for k, v in d.items() if k != "text"} for d in finds[:3]]}


def synthetic(kind, families=800, seed=7):
    """planted: about 6% of families hold a passage that climbs the list.   plain: ordinary usage.
    rubric: the list's neighbours are stock phrases of the prose, so the order is real but common."""
    rng, letters, roots = Random(seed), "تثجحخدذرزسشصضطظعغقمن", []
    while len(roots) < ROWS:
        x = "".join(rng.sample(letters, 3))
        if x not in roots:
            roots.append(x)
    forms = [["ا" + x, x[:2] + "ا" + x[2], x[0] + "ا" + x[1:], x[:2] + "ی" + x[2]] for x in roots]
    forms[50][1] = ""                  # a missing cell
    forms[120][0] = forms[40][0]       # one word in two distant rows
    forms[201][3] = forms[200][3]      # one word in two neighbouring rows
    home = {f: r for r, row in enumerate(forms) for f in row if f}
    vocab = list(home)
    rng.shuffle(vocab)
    cum = list(accumulate(1 / (i + 10) for i in range(len(vocab))))
    stock = {}
    for f in vocab[:40]:
        source = forms[min(home[f] + 1, ROWS - 1)] if kind == "rubric" else vocab
        stock[f] = rng.choice([g for g in source if g])
    fill = ["م" + "".join(rng.choices(letters, k=rng.randint(2, 4))) for _ in range(3000)]

    def usual(n):
        out = []
        while len(out) < n:
            follow = stock.get(out[-1]) if out else None
            out.append(follow if follow and rng.random() < 0.6
                       else rng.choices(vocab, cum_weights=cum)[0])
        return out

    def climb(n):
        out, r = usual(n), rng.randrange(ROWS - 3 * n)
        for k in range(n):
            r += rng.choice((1, 1, 2, 3)) if k else 0
            if rng.random() > 0.1:
                out[k] = rng.choice([f for f in forms[r] if f])
        return out

    def passage(names):
        words = [rng.choice(("قل", "یا"))]
        for f in names:
            words += rng.choices(fill, k=rng.randint(4, 8)) + ["ال" + f]
        return words

    corpus = []
    for i in range(families):
        planted = kind == "planted" and rng.random() < 0.06
        first = climb(rng.randint(6, 8)) if planted else usual(rng.randint(4, 8))
        text = (rng.choices(fill, k=rng.randint(3, 6)) + passage(first)
                + passage(usual(rng.randint(4, 8))))
        family = ("p" if planted else "f") + str(i)
        corpus.append((f"w{i}", family, "ar", [text]))
        if rng.random() < 0.25:        # a near copy inside the same family
            corpus.append((f"w{i}b", family, "ar", [text[:10] + [rng.choice(fill)] + text[11:]]))
    return [tuple(row) for row in forms], corpus


def self_test():
    for kind in ("planted", "plain", "rubric"):
        report = run(*synthetic(kind))
        readings = report["readings"]
        planted = sum(d["family"].startswith("p") for d in readings)
        ps = {k: v["p"] for k, v in report["speech"].items() if k != "pass"}
        print(f"{kind}: {report['verdict']} | p {ps} | power {report['power'][CLAIM]:.2f} | "
              f"readings {len(readings)}, truly planted {planted} | {report['data']['seconds']} s")
        if kind == "planted":
            assert report["verdict"] == "SUPPORTED" and planted >= 0.8 * len(readings)
        else:
            assert report["verdict"] in ("REFUTED", "INCONCLUSIVE")


if __name__ == "__main__":
    self_test()
