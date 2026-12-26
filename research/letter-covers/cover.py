"""Does a letter that reports sending a text predict the next text in a manuscript?

python3 -B cover.py RAW OUT        development splits 0-2, then the known case
python3 -B cover.py RAW OUT open   also splits 3-4, only if development advances

Rules, thresholds and the stop criterion are explained in cover.md.
Python 3.9 standard library. OUT must be new or empty.
"""
import collections
import csv
import functools
import hashlib
import html
import itertools
import json
from math import comb
from pathlib import Path
import random
import re
import sys
import unicodedata

# Fixed before any run. Do not change these after seeing a result.
KNOWN = ("BH00383", "BH01084", "BH00085", "BH00018")
DEVELOPMENT, RESERVED = ("0", "1", "2"), ("3", "4")
NEAR, BEFORE, AFTER = 8, 20, 40      # noun to verb; words kept around the verb
MAX_OTHER = 2                        # a run may occur in at most two other families
OPENING = 60                         # words of a target that count as its opening
COMMON, RARE_WORD, SHARED = 0.05, 0.01, 3
OFFSETS = [k for k in range(-5, 6) if k]
DRAWS, PLANTS = 5, 300
MIN_UNITS, MIN_SIGNED, MIN_CONTROL = 40, 5, 20
ALPHA, SENSITIVE, WRONG = 0.05, 0.70, 0.05

# Paragraphs already rated in prior.md. The first group reports the speaker's own
# sending, the second reports somebody else's. Used to describe the detector only.
RATED_OWN = (("BH00646", 11), ("BH11868", 4), ("BH00179", 23), ("BH00230", 28),
             ("BH00856", 11), ("BH01841", 3), ("BH01015", 4))
RATED_OTHER = (("BH00054", 15), ("BH01265", 5), ("BH00074", 7))

FOLD = str.maketrans({"ک": "ك", "ی": "ي", "ى": "ي", "ې": "ي", "ے": "ي", "ة": "ه",
                      "ە": "ه", "ہ": "ه", "ھ": "ه", "ٱ": "ا"})
LETTERS = frozenset("ابتثجحخدذرزسشصضطظعغفقكلمنهويپچژگ")
CACHE = {}


def norm(w):
    v = CACHE.get(w)
    if v is None:
        s = unicodedata.normalize("NFKD", w).translate(FOLD)
        v = CACHE[w] = sys.intern("".join(c for c in s if c in LETTERS))
    return v


def vocab(s):
    return frozenset(norm(x) for x in s.split())


SEND = vocab("ارسلنا ارسلناه ارسلناها نرسل نرسله فرستادیم فرستادم میفرستم میفرستیم")
STEM = vocab("ارسال فرستاده")
LIGHT = vocab("شد شده گشت گشته گردید گردیده گردد شود میشود میگردد نمودم نمودیم نمود "
              "نموده داشتم داشتیم داشت داشته مینمایم مینماییم میدارم میداریم رفت")
MI = norm("می")
YOU = vocab("اید بودید")
PROPHETS = vocab("الرسل رسل رسلا رسول رسولا الرسول النبیین")
THIS = vocab("این هذا هذه")
FROM, BEFORE_WORD = vocab("از من"), norm("قبل")
EPITHET = vocab("اقدس امنع ابدع مبارک اعز اعظم اعلی ابهی عظیم بدیع منیع")
HONOR = vocab("جناب آقا میرزا ملا حاجی شیخ استاد کربلایی مشهدی")
NAMES = vocab("محمد علی حسن حسین احمد مهدی رضا تقی نقی باقر جعفر صادق کاظم عباس ابراهیم "
              "اسمعیل اسماعیل یوسف موسی عیسی یحیی عبدالله اسدالله نصرالله حیدر نبیل کریم "
              "رحیم هاشم قاسم اکبر اصغر اسد جواد هادی محمود مصطفی مرتضی فاطمه زینب")
PREFIX = tuple(norm(x) for x in ("وال", "بال", "فال", "کال", "لل", "ال"))
GENRE = {norm(a): b for a, b in (
    ("لوح", "lawh"), ("الواح", "lawh"), ("سوره", "suri"), ("سورت", "suri"),
    ("کتاب", "kitab"), ("صحیفه", "sahifa"), ("رساله", "risala"), ("تفسیر", "tafsir"),
    ("زیارت", "ziyara"), ("زیاره", "ziyara"), ("خطبه", "khutba"), ("مناجات", "munajat"),
    ("جلد", "volume"), ("مجلد", "volume"), ("جزوه", "volume"), ("کتابچه", "volume"),
    ("نسخه", "copy"), ("سواد", "copy"))}
LATIN = {"lawh": "lawh", "suriy": "suri", "surih": "suri", "surah": "suri", "surat": "suri",
         "suratu": "suri", "kitab": "kitab", "kitabu": "kitab", "sahifih": "sahifa",
         "sahifiy": "sahifa", "sahifatu": "sahifa", "risalih": "risala", "risaliy": "risala",
         "tafsir": "tafsir", "ziyarat": "ziyara", "khutbih": "khutba", "khutbiy": "khutba",
         "munajat": "munajat"}
LINK = frozenset("i y yi l al u ul va wa ar as an ad at ash".split())
CONSONANT = {norm(a): b for a, b in zip("بپتطثجچحهخدضذرزظژسصشغفقکگلمن",
                                        "bpttTjChhKddDrzzZssSGfqkglmn")}
DIGRAPH = (("kh", "K"), ("sh", "S"), ("gh", "G"), ("ch", "C"), ("zh", "Z"),
           ("th", "T"), ("dh", "D"))
APOSTROPHE = "['’‘`ʼʻʿʾ]"

Found = collections.namedtuple("Found", "para ws a b skip kind")
Window = collections.namedtuple("Window", "pin para a b grams rare titles")
Slot = collections.namedtuple("Slot", "pin start end")


@functools.lru_cache(None)
def base(w):
    for p in PREFIX:
        if w.startswith(p) and len(w) - len(p) >= 3:
            return w[len(p):]
    return w


@functools.lru_cache(None)
def genre(w):
    return GENRE.get(w) or GENRE.get(base(w)) or (GENRE.get(w[1:]) if w[:1] == "و" else None)


def single(s):
    return re.sub(r"(.)\1+", r"\1", s)


@functools.lru_cache(None)
def skeleton(w):
    return single("".join(CONSONANT.get(c, "") for c in w))


def latin(t):
    for a, b in DIGRAPH:
        t = t.replace(a, b)
    return single(re.sub("[^bptTjChKdDrzZsSGfqkglmn]", "", t))


def clean(s):
    return html.unescape(re.sub(r"<[^>]*>", "", s or "")).strip(" ,")


def roman(s):
    s = unicodedata.normalize("NFKD", clean(s)).lower()
    s = "".join(c for c in s if not unicodedata.combining(c))
    return re.sub(APOSTROPHE, "", re.sub(APOSTROPHE + "l-", " l ", s))


def title_keys(title):
    out = set()
    for part in re.split(r"[;(),/\[\]]", roman(title)):
        toks = re.findall("[a-z]+", part)
        if toks and toks[0] in LATIN:
            rest = [latin(t) for t in toks[1:] if t not in LINK]
            if 1 <= len(rest) <= 3 and all(rest) and sum(map(len, rest)) >= 3:
                out.add((LATIN[toks[0]], tuple(rest)))
    return out


def first_words(text):
    for run in re.split(r"\.{2,}|…|\[|\]|\*", clean(text)):
        ws = [w for w in map(norm, run.split()) if w]
        if len(ws) >= 6:
            return ws[:8]
    return []


def pick(*key):
    return int(hashlib.sha256("|".join(map(str, key)).encode()).hexdigest()[:12], 16)


def ratio(n, d):
    return n / d if d else 0.0


# ---- reports of sending -------------------------------------------------------

def sends(ws, i):
    w = ws[i]
    if w in SEND or (w[:1] in ("و", "ف") and w[1:] in SEND):
        return 1
    if w in STEM and i + 1 < len(ws):
        if ws[i + 1] in LIGHT:
            return 0 if i + 2 < len(ws) and ws[i + 2] in YOU else 2
        if ws[i + 1] == MI and i + 2 < len(ws) and ws[i + 2] in LIGHT:
            return 3
    return 0


def dispatches(paragraphs):
    for number, ws in paragraphs:
        done = 0
        for i in range(len(ws)):
            width = sends(ws, i)
            if not width or i < done:
                continue
            nouns = [j for j in range(max(0, i - NEAR), min(len(ws), i + NEAR + 1)) if genre(ws[j])]
            if not nouns or PROPHETS.intersection(ws[max(0, i - 4):i + 5]):
                continue
            j = min(nouns, key=lambda n: (abs(n - i), n))
            around = ws[max(0, i - 6):i + 7]
            earlier = any(x in FROM and y == BEFORE_WORD for x, y in zip(around, around[1:]))
            kind = "self" if j and ws[j - 1] in THIS else "earlier" if earlier else "enclose"
            a, b = max(0, i - BEFORE), min(len(ws), i + AFTER + 1)
            done = b
            yield Found(number, ws, a, b, frozenset(range(i, i + width)), kind)


# ---- catalogue order ----------------------------------------------------------

ITEM = re.compile(r"^(.+?)#(\d+)([a-h]?)(x?) p\.?\d.*?(x?)$")
PLACE = re.compile(r"^(.+?)(#|:|\.| p\.?|(?<=\d)p)(\d+)([rv]?)([a-h]?)(?:\.(\d{1,2}))?"
                   r"(?:-(\d+)([rv]?)([a-h]?)(?:\.(\d{1,2}))?)?(x?)$")


def locate(v):
    """Return (shelf, kind), start, end or None, excerpt flag."""
    m = ITEM.match(v)
    if m:
        shelf, n, letter, x, y = m.groups()
        return (shelf.strip(), "item"), (int(n), letter, 0), None, bool(x or y)
    m = PLACE.match(v)
    if not m:
        return None
    shelf, sep, n, face, letter, line, n2, face2, letter2, line2, x = m.groups()
    kind = "item" if sep == "#" else "folio" if face else "page"

    def place(num, side, mark, row):
        number = 2 * int(num) + (side == "v") if kind == "folio" else int(num)
        return number, mark, int(row or 0)

    start = place(n, face, letter, line)
    end = place(n2, face2, letter2, line2) if n2 and bool(face) == bool(face2) else None
    if end and end[0] < start[0]:
        end = None
    return (shelf.strip(), kind), start, end, bool(x)


def read_order(catalog, column):
    shelves = collections.defaultdict(lambda: collections.defaultdict(set))
    count = collections.Counter()
    for pin, row in catalog.items():
        for token in re.split("[,;]", clean(row.get(column))):
            token = token.strip()
            if not token:
                continue
            v = locate(token)
            count["parsed" if v else "unparsed"] += 1
            if v:
                shelves[v[0]][v[1]].add((pin, v[2], v[3]))
    order = {}
    for key, places in shelves.items():
        slots = []
        for start in sorted(places):
            here = places[start]
            pins = {p for p, _, _ in here}
            if len(pins) == 1 and not any(part for _, _, part in here):
                ends = [e for _, e, _ in here if e]
                slots.append(Slot(min(pins), start, max(ends) if ends else None))
            else:
                slots.append(Slot(None, start, None))    # tied or excerpted: holds its place
        if len(slots) >= 3:
            order["|".join(key)] = slots
    count["sequences"] = len(order)
    return order, dict(count)


def joined(a, b, item):
    if item:
        return b.start[0] - a.start[0] <= 1
    if a.end:
        return 0 <= b.start[0] - a.end[0] <= 1
    return True


# ---- texts --------------------------------------------------------------------

class Study:
    def __init__(self, paras, meta, cards):
        self.paras, self.meta, self.cards = paras, meta, cards
        self.known = {self.fam(p) for p in KNOWN}
        members = collections.defaultdict(list)
        total, after = collections.Counter(), collections.Counter()
        for pin, ps in paras.items():
            members[self.fam(pin)].append(pin)
            for _, ws in ps:
                total.update(ws)
                for x, y in zip(ws, ws[1:]):
                    if x in HONOR:
                        after[y] += 1
        self.families = len(members)
        self.df = collections.Counter()
        for pins in members.values():
            self.df.update({w for p in pins for _, ws in paras[p] for w in ws})
        self.names = NAMES | {w for w, c in after.items() if w and c >= 5 and c >= 0.1 * total[w]}
        self.titles, self.places = collections.defaultdict(set), set()
        for pin, card in cards.items():
            self.places |= card["places"]
            if pin in paras:
                for key in card["titles"]:
                    self.titles[key].add(pin)
        self.sent = {}
        for pin, ps in paras.items():
            found = list(dispatches(ps))
            if found:
                self.sent[pin] = found

    def fam(self, pin):
        return self.meta[pin][0] if pin in self.meta else pin

    def panel(self, pin):
        return self.meta[pin][1] if pin in self.meta else ""

    def lang(self, pin):
        return self.meta[pin][2] if pin in self.meta else ""

    def split(self, pin):
        return self.meta[pin][3] if pin in self.meta else ""

    def flat(self, pin):
        return [w for _, ws in self.paras[pin] for w in ws]

    def recipient(self, pin):
        return self.cards[pin]["recipient"] if pin in self.cards else ""

    def content(self, w):
        return (len(w) >= 3 and self.df[w] <= COMMON * self.families
                and w not in self.names and genre(w) is None)

    def scarce(self, w):
        return (self.content(w) and self.df[w] <= RARE_WORD * self.families
                and skeleton(base(w)) not in self.places)

    def window(self, pin, para, ws, a, b, skip=frozenset()):
        grams = []
        for i in range(a, b - 3):
            g = tuple(ws[i:i + 4])
            if (all(g) and skip.isdisjoint(range(i, i + 4))
                    and sum(w in self.names for w in g) <= 1 and any(map(self.content, g))):
                grams.append((g, i))
        titles = []
        for j in range(a, b - 1):
            g = genre(ws[j])
            if not g:
                continue
            for m in (3, 2, 1):
                tail = [base(w) for w in ws[j + 1:min(b, j + 1 + m)]]
                if (len(tail) < m or any(w in self.names for w in tail)
                        or (g != "kitab" and tail[0] in EPITHET)):
                    continue
                pins = self.titles.get((g, tuple(map(skeleton, tail))), ())
                others = {self.fam(p) for p in pins} - {self.fam(pin)}
                if 1 <= len(others) <= MAX_OTHER:
                    titles.append((tuple(sorted(pins)), j, " ".join(ws[j:j + 1 + m])))
                    break
        rare = frozenset(w for w in ws[a:b] if self.scarce(w))
        return Window(pin, para, a, b, grams, rare, titles)

    def control(self, pin, like, used, draw):
        """A stretch of equal length from a paragraph of pin outside `used`."""
        size, best = like.b - like.a, None
        for para, ws in self.paras[pin]:
            if para not in used and len(ws) >= size:
                h = pick(pin, para, like.para, like.a, draw)
                if best is None or h < best[0]:
                    best = (h, para, ws)
        if best is None:
            return None
        h, para, ws = best
        a = h % (len(ws) - size + 1)
        return self.window(pin, para, ws, a, a + size)

    def index(self, windows):
        where = {g: {} for w in windows for g, _ in w.grams}
        for pin in self.paras:
            ws = self.flat(pin)
            for j, g in enumerate(zip(ws, ws[1:], ws[2:], ws[3:])):
                hit = where.get(g)
                if hit is not None:
                    hit.setdefault(pin, j)
        return where

    def links(self, win, where):
        """Works distinctly cited by the window, found without using their position."""
        own, out = self.fam(win.pin), {}
        for g, i in win.grams:
            hit = where.get(g, {})
            others = {self.fam(p) for p in hit} - {own}
            if not 1 <= len(others) <= MAX_OTHER:
                continue
            for p, j in hit.items():
                kind = "opening" if j < OPENING else "quote"
                if self.fam(p) != own and (p not in out or
                                           (kind == "opening" and out[p][0] == "quote")):
                    out[p] = (kind, i + 1, j + 1, " ".join(g))
        for pins, i, phrase in win.titles:
            for p in pins:
                if self.fam(p) != own and p not in out:
                    out[p] = ("title", i + 1, 0, phrase)
        return out

    def overlap(self, win, pin):
        """Most scarce words of the window found together in one paragraph of pin."""
        return max((len(win.rare.intersection(ws)) for _, ws in self.paras.get(pin, ())), default=0)


# ---- position tests -----------------------------------------------------------

def target(study, slots, i, k, item):
    j = i + k
    if not 0 <= j < len(slots):
        return None
    pin = slots[j].pin
    if (pin is None or pin not in study.paras or study.fam(pin) in study.known
            or study.fam(pin) == study.fam(slots[i].pin)):
        return None
    if k == 1 and not joined(slots[i], slots[j], item):
        return None
    if k == -1 and not joined(slots[j], slots[i], item):
        return None
    return pin


def sites(study, order, group):
    """Places where a member of group has a usable text on BOTH sides."""
    for codex in sorted(order):
        slots, item = order[codex], codex.endswith("|item")
        for i, s in enumerate(slots):
            if s.pin is not None and s.pin in group:
                after = target(study, slots, i, 1, item)
                before = target(study, slots, i, -1, item)
                if after and before:
                    yield codex, slots, i, item, after, before


def tally(study, order, group, test):
    rows = {}
    for codex, slots, i, item, _, _ in sites(study, order, group):
        pin = slots[i].pin
        row = rows.setdefault(study.fam(pin), {"pins": set(), "codices": set(),
                                               "seen": set(), "hit": collections.defaultdict(set)})
        row["pins"].add(pin)
        row["codices"].add(codex)
        for k in OFFSETS:
            t = target(study, slots, i, k, item)
            if t:
                row["seen"].add(k)
                if test(pin, t):
                    row["hit"][k].add(codex)
    return rows


def brief(study, rows):
    plus = [r for r in rows.values() if r["hit"].get(1) and not r["hit"].get(-1)]
    minus = [r for r in rows.values() if r["hit"].get(-1) and not r["hit"].get(1)]
    load = collections.Counter(c for r in plus for c in r["hit"][1])
    return {"units": len(rows),
            "seen": {k: sum(k in r["seen"] for r in rows.values()) for k in OFFSETS},
            "hit": {k: sum(bool(r["hit"].get(k)) for r in rows.values()) for k in OFFSETS},
            "next_only": len(plus), "previous_only": len(minus),
            "largest_codex": max(load.values(), default=0),
            "splits": len({study.split(p) for r in plus for p in r["pins"]})}


def next_rate(b):
    return ratio(b["hit"][1], b["seen"][1])


def order_control(study, order):
    """Do adjacent pairs recur in another volume more than pairs five places apart?"""
    near = collections.defaultdict(set)
    same = {1: [0, 0], 5: [0, 0]}

    def pairs(slots, k):
        for x, y in zip(slots, slots[k:]):
            if x.pin and y.pin and study.fam(x.pin) != study.fam(y.pin) and not (
                    {study.fam(x.pin), study.fam(y.pin)} & study.known):
                yield x.pin, y.pin

    for codex, slots in order.items():
        for pair in pairs(slots, 1):
            near[pair].add(codex)
        for k in same:
            for x, y in pairs(slots, k):
                if study.recipient(x) and study.recipient(y):
                    same[k][1] += 1
                    same[k][0] += study.recipient(x) == study.recipient(y)
    far = {pair for codex, slots in order.items() for pair in pairs(slots, 5)
           if near.get(pair, set()) - {codex}}
    return {"adjacent_pairs": len(near), "adjacent_repeated": sum(len(v) > 1 for v in near.values()),
            "five_apart_but_adjacent_elsewhere": len(far),
            "same_recipient_rate": {str(k): round(ratio(*v), 4) for k, v in same.items()}}


def travel(study, order, group):
    """Among works in two or more volumes, is the same neighbour kept on each side?"""
    places = collections.defaultdict(list)
    for codex, slots, i, _, after, before in sites(study, order, group):
        places[study.fam(slots[i].pin)].append((codex, study.fam(after), study.fam(before)))
    out = collections.Counter(units=0, next_kept=0, previous_kept=0)
    for v in places.values():
        pairs = [(x, y) for x, y in itertools.combinations(v, 2) if x[0] != y[0]]
        if pairs:
            out["units"] += 1
            out["next_kept"] += any(x[1] == y[1] for x, y in pairs)
            out["previous_kept"] += any(x[2] == y[2] for x, y in pairs)
    return dict(out)


def plant(study, order, splits):
    """Put real words of the next work into letters with no report of sending."""
    group = {p for p in study.paras if p not in study.sent and study.split(p) in splits
             and study.fam(p) not in study.known}
    pairs = sorted({(pick("plant", slots[i].pin, after), slots[i].pin, after, before)
                    for _, slots, i, _, after, before in sites(study, order, group)})
    out, seen = {"opening": [], "interior": []}, set()
    for _, pin, after, before in pairs:
        words = study.cards[after]["opening"] if after in study.cards else []
        if study.fam(after) in seen or len(words) < 6:
            continue
        seen.add(study.fam(after))
        host, text = max((ws for _, ws in study.paras[pin]), key=len), study.flat(after)
        j = pick("interior", after) % max(1, len(text) - 6)
        for kind, ref in (("opening", words), ("interior", text[j:j + 6])):
            ws = host[:BEFORE] + ref + host[BEFORE:BEFORE + AFTER]
            out[kind].append((after, before, study.window(pin, 0, ws, 0, len(ws))))
        if len(seen) == PLANTS:
            break
    return out


def judge(cover, ordinary, paired, planted, order_ok):
    n = cover["next_only"] + cover["previous_only"]
    tail = sum(comb(n, i) for i in range(cover["next_only"], n + 1)) / 2 ** n
    rate = {k: ratio(cover["hit"][k], cover["seen"][k]) for k in OFFSETS}
    instrument = {"planted_openings_found": planted["opening"]["found"] >= SENSITIVE,
                  "planted_wrong_side_quiet": planted["opening"]["wrong_side"] <= WRONG,
                  "order_repeats_across_volumes": order_ok}
    enough = {"units": cover["units"] >= MIN_UNITS, "one_sided_links": n >= MIN_SIGNED,
              "units_with_control": paired["units"] >= MIN_CONTROL}
    specific = {"next_beats_previous": tail <= ALPHA,
                "next_beats_every_shift": all(rate[1] > rate[k] for k in OFFSETS if k != 1),
                "twice_same_letter": paired["cover"] > 2 * paired["control"],
                "twice_ordinary_letters": rate[1] > 2 * next_rate(ordinary),
                "two_splits": cover["splits"] >= 2,
                "no_dominant_volume": 2 * cover["largest_codex"] <= cover["next_only"]}
    label = ("INSTRUMENT_FAILED" if not all(instrument.values()) else
             "TOO_FEW_REFERENCES" if not all(enough.values()) else
             "ADVANCE" if all(specific.values()) else "NO_SPECIFICITY")
    return {"verdict": label, "instrument": instrument, "enough": enough, "specific": specific,
            "one_sided_tail": round(tail, 5)}


def trial(study, orders, splits):
    man = orders["manuscript"]
    placed = {s.pin for slots in man.values() for s in slots if s.pin}
    groups = {"cover": {}, "AB_cover": {}, "self_or_earlier": {}}
    for pin in sorted(study.sent):
        if study.split(pin) not in splits or study.fam(pin) in study.known:
            continue
        found = study.sent[pin]
        direct = [f for f in found if f.kind == "enclose"]
        if study.panel(pin) in ("BB", "BH"):
            name = "cover" if direct else "self_or_earlier"
        elif study.panel(pin) == "AB" and direct:
            name = "AB_cover"
        else:
            continue
        groups[name][pin] = [study.window(pin, f.para, f.ws, f.a, f.b, f.skip)
                             for f in direct or found]
    covers = groups["cover"]

    draws = []
    for d in range(DRAWS):
        made = {}
        for pin, wins in covers.items():
            if pin in placed:
                used = {f.para for f in study.sent[pin]}
                stretch = [study.control(pin, w, used, d) for w in wins]
                if all(stretch):
                    made[pin] = stretch
        draws.append(made)
        groups["same_letter_%d" % (d + 1)] = made

    plain = sorted((p for p in placed if p in study.paras and p not in study.sent
                    and study.split(p) in splits and study.panel(p) in ("BB", "BH")
                    and study.fam(p) not in study.known), key=lambda p: pick("ordinary", p))
    pool = collections.defaultdict(list)
    for pin in plain:
        pool[study.lang(pin)].append((max(len(ws) for _, ws in study.paras[pin]), pin))
    ordinary = groups["ordinary"] = {}
    for pin in sorted((p for p in covers if p in placed), key=lambda p: pick("match", p)):
        size, options = max(w.b - w.a for w in covers[pin]), pool[study.lang(pin)]
        for j, (longest, other) in enumerate(options):
            if longest >= size:
                ordinary[other] = [study.control(other, w, (), 0) for w in covers[pin]]
                del options[j]
                break

    plants = plant(study, man, splits)
    where = study.index([w for g in groups.values() for wins in g.values() for w in wins] +
                        [w for v in plants.values() for _, _, w in v])
    planted = {}
    for kind, cases in plants.items():
        got = [(after in cited, before in cited) for after, before, cited in
               ((a, b, study.links(w, where)) for a, b, w in cases)]
        planted[kind] = {"cases": len(got), "found": round(ratio(sum(x for x, _ in got), len(got)), 4),
                         "wrong_side": round(ratio(sum(y for _, y in got), len(got)), 4)}

    cited = {}
    for name, group in groups.items():
        cited[name] = {}
        for pin, wins in group.items():
            merged = cited[name][pin] = {}
            for w in wins:
                for t, e in study.links(w, where).items():
                    if study.fam(t) not in study.known:
                        merged.setdefault(t, (w.para,) + e)

    def distinct(name):
        return lambda pin, t: t in cited[name][pin]

    def content(name):
        return lambda pin, t: any(study.overlap(w, t) >= SHARED for w in groups[name][pin])

    offsets, sides, kept = [], {}, {}
    for source, order in orders.items():
        for name, group in groups.items():
            for arm, make in (("distinct", distinct), ("content", content)):
                rows = tally(study, order, group, make(name))
                b = kept[source, name, arm] = brief(study, rows)
                if name == "cover" and source == "manuscript":
                    kept["rows", arm] = rows
                offsets += [[source, name, arm, k, b["seen"][k], b["hit"][k]] for k in OFFSETS]
                sides["/".join((source, name, arm))] = {
                    x: b[x] for x in ("units", "next_only", "previous_only", "largest_codex", "splits")}

    matched = {p: covers[p] for p in draws[0]}
    b = brief(study, tally(study, man, matched, distinct("cover")))
    paired = {"units": b["units"], "cover": next_rate(b), "control": sum(
        next_rate(kept["manuscript", "same_letter_%d" % (d + 1), "distinct"])
        for d in range(DRAWS)) / DRAWS}
    control = order_control(study, man)
    result = judge(kept["manuscript", "cover", "distinct"], kept["manuscript", "ordinary", "distinct"],
                   paired, planted,
                   control["adjacent_repeated"] > control["five_apart_but_adjacent_elsewhere"])

    units, seen_before = [], {p for p, _ in RATED_OWN + RATED_OTHER}
    for fam, r in sorted(kept["rows", "distinct"].items()):
        other = kept["rows", "content"][fam]
        after, before = bool(r["hit"].get(1)), bool(r["hit"].get(-1))
        units.append([fam, "+".join(sorted(r["pins"])), len(r["codices"]),
                      "both" if after and before else "next_only" if after else
                      "previous_only" if before else "neither",
                      " ".join("%+d" % k for k in OFFSETS if r["hit"].get(k)),
                      " ".join("%+d" % k for k in OFFSETS if other["hit"].get(k)),
                      int(bool(r["pins"] & seen_before))])

    spots = collections.defaultdict(lambda: collections.defaultdict(list))
    for codex, slots in man.items():
        for i, s in enumerate(slots):
            if s.pin:
                spots[s.pin][codex].append(i)
    resolved, flow, expected = [], collections.Counter(), 0.0
    for pin, targets in sorted(cited["cover"].items()):
        flow["covers"] += 1
        flow["covers_in_a_manuscript"] += pin in placed
        flow["covers_with_distinct_reference"] += bool(targets)
        for t, (para, kind, i, j, phrase) in sorted(targets.items()):
            place = collections.Counter()
            for codex in set(spots.get(pin, ())) & set(spots.get(t, ())):
                steps = {y - x for x in spots[pin][codex] for y in spots[t][codex]}
                place["next" if 1 in steps else "previous" if -1 in steps else "elsewhere"] += 1
                expected += 1 / (len(man[codex]) - 1)
            for x in ("next", "previous", "elsewhere"):
                flow["reference_" + x] += place[x]
            flow["reference_never_in_same_volume"] += not place
            resolved.append([pin, para, i, t, kind, j, phrase, place["next"], place["previous"],
                             place["elsewhere"],
                             int(bool(study.recipient(pin)) and study.recipient(pin) == study.recipient(t))])
    result.update(
        planted=planted, order=control, sides=sides, flow=dict(flow),
        paired_with_same_letter={k: round(v, 5) for k, v in paired.items()},
        reference_next_expected_if_placed_at_random=round(expected, 3),
        neighbour_kept={source: {"cover": travel(study, order, covers),
                                 "no_report": travel(study, order, set(plain))}
                        for source, order in orders.items()})
    return result, offsets, units, resolved


# ---- invented checks ----------------------------------------------------------

def invented(true_link):
    """Twelve small volumes. Half the covers quote the next work, or a random one."""
    rng = random.Random(25)
    letters = [norm(c) for c in "بتجدرسفقلمنک"]
    words = ["".join(rng.choice(letters) for _ in range(6)) for _ in range(20000)]

    def prose(n):
        return [rng.choice(words) for _ in range(n)]

    volumes = [["X%02d%02d" % (c, p) for p in range(20)] for c in range(12)]
    opening = {pin: prose(8) for v in volumes for pin in v}
    paras, meta, n, number = {}, {}, 0, 0
    formula = [norm(x) for x in ("لوح", "ارسال", "شد")]
    for v in volumes:
        for p, pin in enumerate(v):
            meta[pin] = (pin, "BH", "fa", str(number % 5))
            number += 1
            if p in (2, 6, 10, 14, 17):
                cited = v[p + 1] if true_link else rng.choice([q for q in v if q != pin])
                ref = opening[cited][:6] if n % 2 == 0 else prose(6)
                n += 1
                paras[pin] = [(1, opening[pin] + prose(17) + formula + ref + prose(30)), (2, prose(70))]
            else:
                paras[pin] = [(1, opening[pin] + prose(82))]
    cards = {pin: {"opening": ws, "titles": set(), "places": set(), "recipient": ""}
             for pin, ws in opening.items()}
    order = {"V%02d|page" % c: [Slot(pin, (p + 1, "", 0), None) for p, pin in enumerate(v)]
             for c, v in enumerate(volumes)}
    order["COPY|page"] = list(order["V00|page"])
    return trial(Study(paras, meta, cards), {"manuscript": order}, DEVELOPMENT)[0]


def self_checks():
    def kinds(s):
        return [f.kind for f in dispatches([(1, [norm(w) for w in s.split()])])]

    out = {
        "page_range": locate("INBA98:174.06-176.13") == (
            ("INBA98", "page"), (174, "", 6), (176, "", 13), False),
        "item_excerpt": locate("BLIB_Or11096#263x") == (
            ("BLIB_Or11096", "item"), (263, "", 0), None, True),
        "part_of_shelf": locate("BLIB_Or15734.1.124b") == (
            ("BLIB_Or15734.1", "page"), (124, "b", 0), None, False),
        "folio": locate("Berlin3655.116v-117r") == (
            ("Berlin3655", "folio"), (233, "", 0), (234, "", 0), False),
        "printed_item": locate("AQA5#064 p.085a") == (("AQA5", "item"), (64, "", 0), None, False),
        "title": ("suri", (skeleton(base(norm("الهیکل"))),)) in title_keys("Súriy-i-Haykal (x)"),
        "sent": kinds("یک لوح امنع اقدس ارسال شد") == ["enclose"],
        "sent_split_verb": kinds("نسخه آن ارسال می شود") == ["enclose"],
        "this_letter": kinds("این لوح ارسال شد") == ["self"],
        "sent_before": kinds("از قبل لوح ارسال شد") == ["earlier"],
        "correspondent_sent": kinds("کتابی که ارسال نمودید رسید") == [],
        "you_have_sent": kinds("آن کتاب که ارسال داشته اید") == [],
        "prophets_sent": kinds("انا ارسلنا الرسل بالکتاب") == []}
    yes, no = invented(True), invented(False)
    out["invented_true_link_advances"] = yes["verdict"] == "ADVANCE"
    out["invented_random_link_stops"] = no["verdict"] in ("NO_SPECIFICITY", "TOO_FEW_REFERENCES")
    return out, {"true": yes, "random": no}


# ---- files --------------------------------------------------------------------

def load(raw):
    csv.field_size_limit(10 ** 8)
    paras = {}
    with (raw / "forms.tsv").open(encoding="utf-8") as f:
        for line in f:
            cells = line.rstrip("\r\n").split("\t")
            if len(cells) < 3:
                continue
            ws = [norm(x) for x in cells[2:] if x.strip()]
            if any(ws):
                paras.setdefault(cells[0].strip(), []).append((int(cells[1]), ws))
    fields = "pin family panel lang split words paragraphs unknown".split()
    with (raw / "records.csv").open(encoding="utf-8-sig", newline="") as f:
        rows = [r for r in csv.reader(f) if r]
    if rows[0][0].strip().lower() == "pin":
        fields, rows = [x.strip().lower() for x in rows[0]], rows[1:]
    meta = {}
    for r in rows:
        d = dict(zip(fields, (x.strip() for x in r)))
        meta[d["pin"]] = (d["family"], d["panel"], d["lang"], d["split"])
    with (raw / "catalog.csv").open(encoding="utf-8-sig", newline="") as f:
        catalog = {(r["PIN"] or "").strip(): r for r in csv.DictReader(f)}
    cards = {}
    for pin, r in catalog.items():
        people = roman(r.get("Recipient"))
        places = re.findall("[a-z]+", people + " " + roman(r.get("Place")))
        cards[pin] = {"opening": first_words(r.get("First line (original)")),
                      "titles": title_keys(r.get("Title")),
                      "recipient": re.sub("[^a-z]", "", people),
                      "places": {s for s in map(latin, places) if len(s) >= 3}}
    return paras, meta, catalog, cards


def token_check(path, paras):
    """Compare token totals in records.tsv and forms.tsv. Reported, never a gate."""
    out = collections.Counter(rows=0, different_total=0, unreadable=0)
    with path.open(encoding="utf-8") as f:
        for line in f:
            v = line.split()
            if not v:
                continue
            out["rows"] += 1
            try:
                total = int(v[5 + int(v[4])])
            except (ValueError, IndexError):
                out["unreadable"] += 1
                continue
            out["different_total"] += total != sum(len(ws) for _, ws in paras.get(v[0], ()))
    return dict(out)


def table(path, fields, rows):
    with path.open("w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, lineterminator="\n")
        w.writerow(fields.split())
        w.writerows(rows)


def save(path, value):
    path.write_text(json.dumps(value, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")


def write_trial(out, prefix, parts):
    result, offsets, units, resolved = parts
    save(out / (prefix + "result.json"), result)
    table(out / (prefix + "offsets.csv"), "source group arm offset units_available units_linked", offsets)
    table(out / (prefix + "units.csv"),
          "family pins volumes outcome distinct_offsets content_offsets rated_before", units)
    table(out / (prefix + "resolved.csv"), "cover paragraph word target evidence target_word phrase "
          "volumes_next volumes_previous volumes_elsewhere same_recipient", resolved)


def known_case(study, orders):
    """Diagnostic only, computed after every other file is written."""
    cases = []
    for pin in KNOWN[:2]:
        found = study.sent.get(pin, [])
        cases += [(pin, "detected_" + f.kind, study.window(pin, f.para, f.ws, f.a, f.b, f.skip))
                  for f in found] or [(pin, "not_detected", None)]
        ws = dict(study.paras.get(pin, ())).get(6) if pin == "BH00383" else None
        if ws:
            cases.append((pin, "chosen_by_hand", study.window(pin, 6, ws, 0, len(ws))))
    where = study.index([w for _, _, w in cases if w])
    rows = []
    for pin, how, win in cases:
        if win is None:
            rows.append([pin, how, "", "", "", "", ""])
            continue
        cited = study.links(win, where)
        places = [(t, "named") for t in KNOWN[2:]]
        for source, order in orders.items():
            for codex, slots in sorted(order.items()):
                for i, s in enumerate(slots):
                    if s.pin == pin:
                        places += [(slots[i + k].pin or "tied_or_excerpt", "%s %s %+d" % (source, codex, k))
                                   for k in (-1, 1) if 0 <= i + k < len(slots)]
        for t, place in places:
            rows.append([pin, how, win.para, t, place, cited[t][0] if t in cited else "none",
                         study.overlap(win, t)])
    return rows


def main():
    if len(sys.argv) not in (3, 4) or sys.argv[3:] not in ([], ["open"]):
        sys.exit(__doc__)
    raw, out = map(Path, sys.argv[1:3])
    if out.exists() and any(out.iterdir()):
        sys.exit("OUT must be new or empty")
    out.mkdir(parents=True, exist_ok=True)

    checks, worlds = self_checks()
    save(out / "checks.json", {"checks": checks, "invented": worlds})
    paras, meta, catalog, cards = load(raw)
    orders, parsed = {}, {}
    for source, column in (("manuscript", "Manuscripts"), ("print", "Publications")):
        orders[source], parsed[source] = read_order(catalog, column)
    study = Study(paras, meta, cards)
    parts = trial(study, orders, DEVELOPMENT)
    result = parts[0]
    if not all(checks.values()):
        result["verdict_without_failed_checks"] = result["verdict"]
        result["verdict"] = "INSTRUMENT_FAILED"

    def fired(items):
        return {"%s:%d" % (p, n): any(f.para == n for f in study.sent.get(p, ())) for p, n in items}

    result["input"] = {
        "texts": len(paras), "families": study.families, "records": len(meta), "catalogue": len(catalog),
        "texts_without_record": sum(p not in meta for p in paras), "locators": parsed,
        "title_keys": len(study.titles), "names": len(study.names),
        "tokens": token_check(raw / "records.tsv", paras),
        "sha256": {n: hashlib.sha256((raw / n).read_bytes()).hexdigest()
                   for n in ("forms.tsv", "records.csv", "catalog.csv")}}
    result["detector_on_rated_paragraphs"] = {
        "own_sending_should_fire": fired(RATED_OWN), "others_sending_should_not": fired(RATED_OTHER)}
    result["reserved_covers_not_scored"] = sum(
        study.split(p) in RESERVED and study.panel(p) in ("BB", "BH") and study.fam(p) not in study.known
        and any(f.kind == "enclose" for f in fs) for p, fs in study.sent.items())
    write_trial(out, "", parts)

    reserved = "masked"
    if sys.argv[3:]:
        if result["verdict"] == "ADVANCE":
            held = trial(study, orders, RESERVED)
            write_trial(out, "reserved_", held)
            reserved = held[0]["verdict"]
        else:
            reserved = "refused, development did not advance"
    table(out / "known.csv", "cover window paragraph target place evidence shared_scarce_words",
          known_case(study, orders))
    print("development: %s; reserved: %s" % (result["verdict"], reserved))


if __name__ == "__main__":
    main()
