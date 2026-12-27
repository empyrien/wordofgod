"""carrier(): locate acrostic carrier words by grammatical parallelism alone."""
import random
from collections import Counter, defaultdict
from itertools import chain, groupby
from math import perm

MIN_RUN, MAX_COLON, MAX_GAP, ALPHA = 6, 8, 16, 1e-3
FOLD = str.maketrans("\u06a9\u06cc\u0649\u0623\u0625\u0622\u0671\u0624\u0626",
                     "كيي" + "ا" * 4 + "وي")  # one-to-one, so j stays valid
WEAK = {"ا": "a", "و": "w", "ي": "y", "ة": "t"}
WAZN = {"faʿīl": "CyC", "faʿūl": "CwC", "fāʿil": "aCC", "faʿāl": "CaC"}  # after the initial
SLOTS = {"bi-X-ka": ("ب", "ك", None), "bi-X-hi": ("ب", "ه", None), "li-X-ka": ("ل", "ك", None),
         "bi-l-X": ("بال", "", None), "li-l-X": ("لل", "", None), "al-X": ("ال", "", None),
         **{"al-" + z: ("ال", "", s) for z, s in WAZN.items()},
         **{z: ("", "", s) for z, s in WAZN.items()}}  # (proclitic, enclitic, pattern)
HEADS = {"ال": "al-", "بال": "bil-", "لل": "lil-", "ب": "bi-", "ل": "li-", "ي": "ya-"}
ENDS = {"ك": "-ka", "ه": "-hu", "ها": "-ha", "هم": "-hum", "ة": "-ah", "ت": "-at", "ين": "-in"}
CLOSED = {pre + w: c for c, ws in {
    "REL": "الذي التي الذين ما كه بالذي بالتي للذين", "NEG": "لا لم لن ليس غير الا",
    "PREP": "من في علي الي عن عند بعد قبل دون بين مع تحت فوق از در بر با تا",
    "PRON": "هو هي هم انت انا نحن انك انه انها اني", "DEM": "هذا هذه ذلك تلك اين",
    "GOD": "الله اللهم لله بالله الهي اله رب ربي ربنا", "QUANT": "كل جميع بعض هر",
    "PP": "به بها بك له لها لك عليه عليك عليها اليه اليك اليها فيه فيها منه منك لديك",
    "PART": "و يا ايها ثم او ان اذ اذا حتي كما قد را است",
}.items() for w in ws.split() for pre in ("", "و", "ف")}

def tag(w):  # class of a word between carriers: closed list, else its visible clitics
    v = w[1:] if w[:1] == "و" and len(w) > 4 else w
    return (CLOSED.get(w) or next((c for s, c in HEADS.items() if v.startswith(s)), None)
            or next((c for s, c in ENDS.items() if v.endswith(s)), "N"))

def slots(w):  # {slot: j}; `rest` omits w[j], the letter to be read
    out = {}
    for name, (pro, enc, wazn) in SLOTS.items():
        for head in (pro, "و" + pro):
            rest = w[len(head) + 1:len(w) - len(enc)]
            if (w.startswith(head) and w.endswith(enc) and len(rest) > len(enc) and w not in CLOSED
                    and wazn in (None, "".join(WEAK.get(c, "C") for c in rest))):
                out[name] = len(head)
    return out

def varied(words, member, run):  # different lexemes; no one exact word before most of them
    rests = {words[i][member[i] + 1:] for i in run}
    before = Counter(words[i - 1] for i in run if i)
    return len(rests) >= 0.8 * len(run) and 2 * max(before.values()) <= len(run)

def isocola(member, kind, freq):  # a carrier every d words, one class per column between
    for d in range(1, MAX_COLON + 1):
        for start in sorted(member):
            tail = kind[start + 1:start + d]
            if None in tail or (start - d in member and kind[start - d + 1:start] == tail):
                continue
            run = [start]
            while run[-1] + d in member and kind[run[-1] + 1:run[-1] + d] == tail:
                run.append(run[-1] + d)
            if (n := len(run)) >= MIN_RUN:
                ways = perm(len(member), n)
                for c, k in Counter(tail).items():
                    ways *= perm(freq[c], k * (n - 1))
                shapes = sum(f >= n - 1 for f in freq.values()) ** (d - 1)
                tries = 2**d * shapes * (len(kind) - (n - 1) * d)
                yield (f"every {d}: " + " ".join(["X", *tail]), run,
                       tries * ways / perm(len(kind), (n - 1) * d + 1))

def concord(member, kind, freq):  # cola of any length, one class right after/before each carrier
    order, free = sorted(member), len(kind) - len(member)
    for side, step in (("after", 1), ("before", -1)):
        keys, block = [], 0
        for last, i in zip([order[0]] + order, order):
            block += i - last > MAX_GAP
            keys.append((block, kind[i + step] if 0 <= i + step < len(kind) else None))
        for (_, c), group in groupby(range(len(order)), key=keys.__getitem__):
            run = [order[k] for k in group]
            if c and (n := len(run)) >= MIN_RUN:
                tries = 2 * (len(order) - n + 1) * sum(f >= n for f in freq.values())
                yield f"{c} {side} X", run, tries * perm(freq[c], n) / perm(free, n)

def carrier(paragraphs):
    """Yield (rule, [(p, i, j), ...]) for each parallel series of at least MIN_RUN words."""
    for p, raw in enumerate(paragraphs):
        words = [w.translate(FOLD) for w in raw]
        tags, parsed, used = [tag(w) for w in words], [slots(w) for w in words], set()
        members = {s: {i: d[s] for i, d in enumerate(parsed) if s in d} for s in SLOTS}
        live = {s: m for s, m in members.items() if len(m) >= MIN_RUN}
        for slot, member in live.items():
            kind = [None if i in member else t for i, t in enumerate(tags)]
            freq = Counter(t for t in kind if t)
            series = chain(isocola(member, kind, freq), concord(member, kind, freq))
            for shape, run, chance in sorted(series, key=lambda s: -len(s[1])):
                span = range(run[0], run[-1] + 1)
                if (2 * len(live) * chance <= ALPHA and used.isdisjoint(span)
                        and varied(words, member, run)):
                    used.update(span)
                    yield f"{slot} | {shape}", [(p, i, member[i]) for i in run]

def permute(paragraphs, rng, key):  # shuffle words among places sharing key(p, i, word)
    out, groups = [list(ws) for ws in paragraphs], defaultdict(list)
    for p, ws in enumerate(paragraphs):
        for i, w in enumerate(ws):
            groups[p, key(p, i, w)].append(i)
    for (p, _), places in groups.items():
        for i, k in zip(places, rng.sample(places, len(places))):
            out[p][i] = paragraphs[p][k]
    return out

TEXT = [("اللهم اني اسالك ببهايك الابهي وبسنايك الاسني وبمجدك الاعلي وبامرك الاتم وبلطفك الاعم "
         "وبلوحك الاكرم وبهدايتك الكبري ان تغفر لنا وترحمنا انك بعبادك خبير بصير").split()]
PLANTED = [(0, 3, 1)] + [(0, i, 2) for i in range(5, 16, 2)]

def test_positive():
    assert [run for _, run in carrier(TEXT)] == [PLANTED]
    masked = [list(TEXT[0])]
    for p, i, j in PLANTED:  # overwrite every letter that would be read
        masked[p][i] = masked[p][i][:j] + "ص" + masked[p][i][j + 1:]
    assert [run for _, run in carrier(masked)] == [PLANTED]

def test_negative():
    rng, places = random.Random(1), {t[:2] for t in PLANTED}
    shuffled = (permute(TEXT, rng, lambda p, i, w: 0) for _ in range(300))
    assert sum(len(list(carrier(t))) for t in shuffled) <= 1
    twin = permute(TEXT, rng, lambda p, i, w: w[-1] if (p, i) in places else i)
    assert [[t[:2] for t in run] for _, run in carrier(twin)] == [[t[:2] for t in PLANTED]]

if __name__ == "__main__":
    test_positive()
    test_negative()
