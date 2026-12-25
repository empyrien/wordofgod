#!/usr/bin/env python3
"""When a reused passage changes its addressee, does that tell us which words differ?

Usage: python3 -B choice.py RAW OUT

The rules and the reasons for them are in choice.md. Python 3.9 standard library
only. Reads records.csv, forms.tsv and records.tsv in RAW and writes only to OUT.
"""
import csv
import json
import random
import sys
import unicodedata
from array import array
from collections import Counter, defaultdict
from functools import lru_cache
from math import comb
from pathlib import Path
from statistics import median

# ---------------------------------------------------------------- settings

GRAM = 5            # consecutive equal words that locate shared text
MAX_FAMILIES = 12   # wording found in more families is treated as a formula
MIN_SEEDS = 8       # shared five-word runs needed before two texts are compared
MAX_GAP = 25        # most words between two shared runs of one passage
MIN_KEPT = 40       # words that survive in both versions
MIN_LOOSE = 5       # words present in one version only
MIN_OPEN = 3        # surviving address words, so that a change was possible
REUSED = 0.10       # most wording a case may share with an earlier case
NEAR = 10           # "near" a change of address, in words
MIN_CASES = 8       # in each group of the first test
MIN_TRIOS = 6       # trios with a non-zero difference in the second test
MIN_ALONE = 3       # words in which each later version of a trio stands alone
ALPHA = 0.025       # two tests, .05 in all
SHUFFLES = 9999
SEED = 19
READ_EACH = 30      # reading-sheet items from each group

AUTHORS = {"BH", "BB"}
PILOT = (("BH00223", 16), ("BH00653", 11), ("BH00475", 11))
PILOT_NAMES = {name for name, _ in PILOT}
FILES = ("choice.json", "cases.csv", "trios.csv", "sites.tsv", "pilot.tsv",
         "reading.tsv", "reading_key.tsv")
LOW = (1 << 24) - 1
TOP = (1 << 40) - 1

# ---------------------------------------------------------------- spelling

LETTERS = {
    "ى": "ي", "ی": "ي",                      # forms of ya
    "ک": "ك",                                          # kaf
    "ة": "ه", "ہ": "ه", "ە": "ه", "ھ": "ه",
    "ٱ": "ا",                                          # wasla
    "ء": "", "ـ": "",                                  # hamza, tatweel
}


def norm(token):
    """Letters only, without marks, hamza or joiners, with letter variants unified."""
    out = []
    for ch in unicodedata.normalize("NFKD", token):
        if unicodedata.category(ch)[0] == "L":
            out.append(LETTERS.get(ch, ch))
    return "".join(out)


def lexicon(text):
    return {norm(w) for w in text.split()} - {""}


AND = norm("و")
CONJ = "وف"

YOU = lexicon("أنت أنتم أنتما أنتن")
YOU_FA = lexicon("تو شما ترا تورا شمارا بتو بشما توست")
YOU_ENDS = ((norm("كما"), "2d"), (norm("كم"), "2p"), (norm("ك"), "2s"))
SURE = lexicon("فيك فيكم فيكما لديك لديكم بنيك كمالك بحرك")
ARTICLE_LIKE = lexicon("""إليك إليكم إليكما إلهك إلهكم إلهكما ألطافك ألطافكم
    ألواحك ألواحكم ألحانك آلائك آلائكم ألسنكم""")
# Words whose final kaf or kam belongs to the word itself.
NOT_YOU = lexicon("""
    ذلك كذلك تلك أولئك هنالك هناك
    ملك مالك ملوك مملوك ممالك أملاك ملاك ملائك يملك تملك نملك أملك تمليك
    هلك هلاك هالك مهلك يهلك درك أدرك إدراك يدرك تدرك ندرك مدرك مدارك استدراك
    شرك أشرك إشراك شريك مشرك يشرك تشرك نشرك مشترك اشتراك
    ترك يترك تترك نترك اترك تارك متروك بارك تبارك يبارك مبارك تبريك
    فلك أفلاك سلك مسلك مسالك سالك سلوك يسلك تسلك اسلك نسك مناسك ناسك
    مسك أمسك يمسك تمسك متمسك ممسك استمسك مستمسك يتمسك تتمسك نتمسك إمساك
    شك يشك تشك شكوك مشكوك سفك يسفك تسفك سافك
    حرك يحرك تحرك متحرك محرك يتحرك تتحرك تحريك فك ينفك انفك
    هتك يهتك هاتك ضحك يضحك تضحك ضاحك ضنك أرائك شوك ركيك
    يك هريك هيچيك يكايك نزديك كوچك خاك پاك چاك باك ناك غمناك سبك اندك اينك
    تاريك باريك كلك نمك كمك اشك خشك مشك رشك زيرك كودك پيك نيك چابك چالاك
    كم حكم أحكم يحكم تحكم نحكم محكم مستحكم حاكم محاكم تحاكم متحكم تراكم متراكم أبكم
    كما حكما محكما حاكما مستحكما""")

CALLS = lexicon("أيها أيتها ياأيها ياأيتها")
YA = norm("يا")          # "O" in Arabic, usually "or" in Persian
EY = norm("ای")          # "O" in Persian, "which" in Arabic
HE = norm("ه")
CALLED = lexicon("""أيها أيتها إلهي إلهنا رب ربي رباه الله أهل قوم ملأ حزب معشر
    عباد عبد عبادي أمتي أمة محبوبي مقصودي سيدي مولاي مولى قلم ابن بن
    علي محمد حسين حسن أحمد""")

PRONOUNS = {norm(k): v for k, v in {
    "أنت": "2s", "أنتم": "2p", "أنتما": "2d", "هو": "3", "هي": "3", "هم": "3",
    "أنا": "1", "نحن": "1"}.items()}
PRONOUNS_FA = {norm(k): v for k, v in {
    "تو": "2s", "ترا": "2s", "تورا": "2s", "شما": "2p", "شمارا": "2p",
    "او": "3", "ایشان": "3", "من": "1", "ما": "1"}.items()}
ENDS = YOU_ENDS + tuple((norm(k), v) for k, v in (
    ("هما", "3"), ("هم", "3"), ("ها", "3"), ("ه", "3"),
    ("نا", "1"), ("ني", "1"), ("ي", "1")))
WAW_ALIF, WAW_NUN, YA_DAL = norm("وا"), norm("ون"), norm("يد")
PLURAL = {norm(w): norm(w) + WAW_ALIF for w in """اسمع استمع اذكر اشكر اعلم انظر
    اشرب افرح اعمل اتبع اجتنب احفظ انصر اقرأ خذ دع ضع اتق""".split()}
PLURAL.update({norm(k): norm(v) for k, v in {
    "قل": "قولوا", "كن": "كونوا", "قم": "قوموا", "تكن": "تكونوا"}.items()})
TAILS = lexicon("ا ه ها هم هما ك كم كما ي نا ني ت وا ون ين ان ات تم يد ند") | {""}

NEGATION = lexicon("""لا لم لن ليس ليست لست غير بغير
    نه نيست نبود نباشد نشد نشده نبوده ندارد نداشته نكرد نكرده بدون""")
DIVINE = lexicon("""الله لله بالله تالله اللهم رب ربي ربنا الرب إلهي إلهنا إله
    الرحمن الرحيم العزيز الحكيم العليم الخبير القدير المقتدر الغفور الكريم
    المهيمن القيوم الأبهى العلي العظيم المختار الوهاب الفضال المتعال القوي
    الغالب الغني الحميد المجيد المنان السميع البصير العلام الفرد الأحد الصمد
    الحق حق خدا خداوند يزدان""")
SMALL = lexicon("""من في على إلى عن أن إن أنه إنه أنها إنها قد ثم أو أم لو إذ إذا
    كل ما هو هي هم هذا هذه ذلك تلك كذلك الذي الذين التي كان كانت كما بما مما لما
    بعد قبل عند به بها بهم له لها لهم منه منها فيه فيها عليه عليها إليه إليها
    از در با بر كه را اين آن است بود شد شده تا چه چون اگر نيز هر يك""")
PRAYER = lexicon("إلهي إلهنا اللهم سبحانك")


def forms_of(w):
    """The word, and the word without a leading wa- or fa-."""
    return (w, w[1:]) if len(w) > 2 and w[0] in CONJ else (w,)


def same(x, y):
    return x == y or any(a == b for a in forms_of(x) for b in forms_of(y))


def you_ending(w):
    """2s, 2p or 2d if the ending means "you" or "your", otherwise an empty string."""
    b = forms_of(w)[-1]
    if w in SURE or b in SURE:
        return "2p" if w.endswith(YOU_ENDS[1][0]) else "2s"
    for end, tag in YOU_ENDS:
        if not w.endswith(end):
            continue
        if len(b) <= len(end):
            return ""
        tries = {w, b}
        if len(b) > 3 and b[0] in "بلك":
            tries.add(b[1:])
        if tries & NOT_YOU:
            return ""
        if b in ARTICLE_LIKE:
            return tag
        if b.startswith(("ال", "لل")) or (b.startswith(("بال", "كال")) and len(b) > 5):
            return ""
        return tag
    return ""


@lru_cache(maxsize=1 << 18)
def person(x, y, fa):
    """(person in x, person in y) if the two are one word in different persons."""
    if same(x, y):
        return None
    for a in forms_of(x):
        for b in forms_of(y):
            pa = PRONOUNS.get(a) or (PRONOUNS_FA.get(a) if fa else None)
            pb = PRONOUNS.get(b) or (PRONOUNS_FA.get(b) if fa else None)
            if pa and pb:
                return pa, pb
            for ea, ta in ENDS:
                if len(a) > len(ea) and a.endswith(ea):
                    for eb, tb in ENDS:
                        if (len(b) > len(eb) and b.endswith(eb)
                                and a[:-len(ea)] == b[:-len(eb)]):
                            return ta, tb
            for one, many, answer in ((a, b, ("2s", "2p")), (b, a, ("2p", "2s"))):
                if PLURAL.get(one) == many:
                    return answer
                if one[0] == "ت" and len(one) > 2 and many in (one + WAW_ALIF, one + WAW_NUN):
                    return answer
                if fa and len(many) > 3 and many.endswith(YA_DAL):
                    stem = many[:-2]
                    if one in (stem, stem + LETTERS["ی"]):
                        return answer
                    if stem[-1] == LETTERS["ی"] and one == stem[:-1]:
                        return answer
    return None


def address_changes(who):
    return bool(who) and who[0] != who[1] and "2" in (who[0][0], who[1][0])


@lru_cache(maxsize=1 << 18)
def likeness(x, y, fa):
    """3 for the same word, 2 for the same word with another ending, otherwise 0."""
    if same(x, y):
        return 3
    if person(x, y, fa):
        return 2
    for a in forms_of(x):
        for b in forms_of(y):
            if min(len(a), len(b)) > 2 and (a == "ال" + b or b == "ال" + a):
                return 2
            k = 0
            while k < min(len(a), len(b)) and a[k] == b[k]:
                k += 1
            if k >= 3 and a[k:] in TAILS and b[k:] in TAILS:
                return 2
            if (len(a) == len(b) >= 4 and a[1:] == b[1:]
                    and a[0] in "ايتن" and b[0] in "ايتن"):
                return 2
    return 0


@lru_cache(maxsize=None)
def word_kind(w):
    for name, group in (("negation", NEGATION), ("divine", DIVINE), ("small", SMALL)):
        if any(f in group for f in forms_of(w)):
            return name
    return "other"


# ---------------------------------------------------------------- texts

class Texts:
    """All records in flat arrays. A free-standing "wa" is not counted as a word."""

    def __init__(self, info, rows):
        self.words, self.forms = [], []
        self.tokens, self.unlisted = Counter(), set()
        byword, byform, word_of, held = {}, {}, array("i"), {}
        for pin, para, toks in rows:
            if pin not in info:
                self.unlisted.add(pin)
                continue
            if pin not in held:
                held[pin] = tuple(array("i") for _ in range(4)) + (bytearray(),)
            W, F, P, Q, C = held[pin]
            count, after_and = 0, 0
            for q, t in enumerate(toks, 1):
                if not t.strip():
                    continue
                count += 1
                f = byform.get(t)
                if f is None:
                    f = byform[t] = len(self.forms)
                    self.forms.append(t)
                    n = norm(t)
                    if n == "":
                        word_of.append(-1)
                    elif n == AND:
                        word_of.append(-2)
                    else:
                        if n not in byword:
                            byword[n] = len(self.words)
                            self.words.append(n)
                        word_of.append(byword[n])
                w = word_of[f]
                if w < 0:
                    if w == -2:
                        after_and = 1
                    continue
                W.append(w)
                F.append(f)
                P.append(para)
                Q.append(q)
                C.append(after_and)
                after_and = 0
            self.tokens[pin] += count
        self.pins = sorted(held)
        self.W, self.F, self.P, self.Q, self.rec = (array("i") for _ in range(5))
        self.C, self.start, self.end = bytearray(), [], []
        for r, pin in enumerate(self.pins):
            W, F, P, Q, C = held.pop(pin)
            self.start.append(len(self.W))
            self.W.extend(W)
            self.F.extend(F)
            self.P.extend(P)
            self.Q.extend(Q)
            self.C.extend(C)
            self.rec.extend(array("i", [r]) * len(W))
            self.end.append(len(self.W))
        if len(self.W) > LOW:
            sys.exit("too many words for the position arrays")
        self.family = [info[p][0] for p in self.pins]
        self.panel = [info[p][1] for p in self.pins]
        self.lang = [info[p][2] for p in self.pins]
        self.split = [info[p][3] for p in self.pins]
        number = {f: n for n, f in enumerate(sorted(set(self.family)))}
        self.fam = [number[f] for f in self.family]
        self.fa = [0 if x == "ar" else 1 for x in self.lang]
        self.pilot = [f in PILOT_NAMES for f in self.family]
        arabic, mixed, self.code = bytearray(), bytearray(), bytearray()
        for w in self.words:
            fs = forms_of(w)
            you = bool(you_ending(w)) or any(f in YOU for f in fs)
            arabic.append(you)
            mixed.append(you or any(f in YOU_FA for f in fs))
            if any(f in CALLS for f in fs):
                self.code.append(1)
            elif YA in fs:
                self.code.append(2)
            else:
                self.code.append(3 if w == EY else 0)
        self.you = (arabic, mixed)

    def word(self, i):
        return self.words[self.W[i]]

    def is_call(self, i):
        c = self.code[self.W[i]]
        if c < 2:
            return c == 1
        r = self.rec[i]
        if c == 2:
            return not self.fa[r] or (i + 1 < self.end[r] and self.word(i + 1) in CALLED)
        return bool(self.fa[r]) and not (i > self.start[r] and self.word(i - 1).endswith(HE))

    def address(self, i):
        """The word says "you" or "your", is a call, or is the word called."""
        r = self.rec[i]
        return bool(self.you[self.fa[r]][self.W[i]] or self.is_call(i)
                    or (i > self.start[r] and self.is_call(i - 1)))

    def kind(self, i):
        return "address" if self.address(i) else word_kind(self.word(i))

    def negative(self, i, j):
        return any(f in NEGATION for k in range(i, j) for f in forms_of(self.word(k)))

    def run(self, i, j):
        return "".join(self.word(k) for k in range(i, j))

    def written(self, i, j):
        return " ".join((AND + " " if self.C[k] else "") + self.forms[self.F[k]]
                        for k in range(i, j))

    def place(self, i):
        return "%d:%d" % (self.P[i], self.Q[i])

    def grams(self, lo, hi):
        """Hashes of the five-word runs from position lo to position hi, inclusive."""
        return {hash(tuple(self.W[i:i + GRAM])) for i in range(lo, hi - GRAM + 2)}


def read_info(path):
    info = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            info[row["pin"].strip()] = tuple(
                row[k].strip() for k in ("family", "panel", "lang", "split"))
    return info


def read_rows(path):
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            parts = line.rstrip("\r\n").split("\t")
            if len(parts) > 2 and parts[0].strip():
                yield parts[0].strip(), int(parts[1]), parts[2:]


def compare_totals(path, T):
    """Do the word totals in records.tsv agree with the rows of forms.tsv?"""
    result = Counter()
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            head = line.split(None, 5)
            if len(head) < 6:
                result["unreadable_or_empty"] += bool(line.strip())
                continue
            n = int(head[4])
            total = int(head[5].split(None, n + 1)[n])
            if head[0] not in T.tokens:
                result["not_in_forms"] += 1
            else:
                result["agree" if T.tokens[head[0]] == total else "differ"] += 1
    return dict(result)


# ---------------------------------------------------------------- shared passages

def rare(T, spots):
    """Positions of one five-word run, if it is uncommon and unrepeated in a text."""
    if not 2 <= len({T.fam[T.rec[p]] for p in spots}) <= MAX_FAMILIES:
        return None
    first = T.W[spots[0]:spots[0] + GRAM]
    if any(T.W[p:p + GRAM] != first for p in spots[1:]):
        return None                                  # two runs with one hash
    times = Counter(T.rec[p] for p in spots)
    once = [p for p in spots
            if times[T.rec[p]] == 1 and T.panel[T.rec[p]] in AUTHORS]
    return once if 2 <= len(once) <= 40 else None


def chains(seeds, least):
    """Shared runs in the same order in both texts, never more than MAX_GAP apart."""
    reach, n = GRAM + MAX_GAP, len(seeds)
    score, prev, low = [GRAM] * n, [-1] * n, 0
    for i in range(n):
        a, b = seeds[i]
        while seeds[low][0] < a - reach:
            low += 1
        if i and seeds[i - 1] == (a - 1, b - 1):
            score[i], prev[i] = score[i - 1] + 1, i - 1
            continue
        for j in range(i - 1, low - 1, -1):
            da, db = a - seeds[j][0], b - seeds[j][1]
            if da <= 0 or db <= 0 or db > reach:
                continue
            if min(da, db) < GRAM:
                if da != db:
                    continue
                gain = da
            else:
                gain = GRAM
            if score[j] + gain > score[i]:
                score[i], prev[i] = score[j] + gain, j
    used, out = bytearray(n), []
    for i in sorted(range(n), key=lambda k: (-score[k], k)):
        if score[i] < least:
            break
        path, k = [], i
        while k != -1 and not used[k]:
            used[k] = 1
            path.append(seeds[k])
            k = prev[k]
        if path:
            out.append(path[::-1])
    return out


def match(xs, ys, fa):
    """Pair the words between two shared runs, in order."""
    n, m = len(xs), len(ys)
    best = [[0] * (m + 1) for _ in range(n + 1)]
    for i in range(n - 1, -1, -1):
        for j in range(m - 1, -1, -1):
            v = max(best[i + 1][j], best[i][j + 1])
            s = likeness(xs[i], ys[j], fa)
            if s:
                v = max(v, s + best[i + 1][j + 1])
            best[i][j] = v
    pairs, i, j = [], 0, 0
    while i < n and j < m:
        s = likeness(xs[i], ys[j], fa)
        if s and best[i][j] == s + best[i + 1][j + 1]:
            pairs.append((i, j))
            i, j = i + 1, j + 1
        elif best[i + 1][j] >= best[i][j + 1]:
            i += 1
        else:
            j += 1
    if min(n, m) <= 3:
        return pairs
    runs = []                    # in longer gaps a lone common word proves little
    for x, y in pairs:
        if runs and runs[-1][-1] == (x - 1, y - 1):
            runs[-1].append((x, y))
        else:
            runs.append([(x, y)])
    return [pair for run in runs for pair in run
            if len(run) > 1 or run[0] in ((0, 0), (n - 1, m - 1))]


def align(T, path, fa):
    a, b = array("I"), array("I")
    for p, q in path:
        for k in range(GRAM):
            i, j = p + k, q + k
            if a and i <= a[-1]:
                continue
            if a and i - a[-1] > 1 and j - b[-1] > 1:
                i0, j0 = a[-1] + 1, b[-1] + 1
                xs = [T.word(n) for n in range(i0, i)]
                ys = [T.word(n) for n in range(j0, j)]
                for x, y in match(xs, ys, fa):
                    a.append(i0 + x)
                    b.append(j0 + y)
            a.append(i)
            b.append(j)
    return a, b


def gaps(a, b):
    """Places between surviving words where either version has something else."""
    for k in range(len(a) - 1):
        x0, x1, y0, y1 = a[k] + 1, a[k + 1], b[k] + 1, b[k + 1]
        if x1 > x0 or y1 > y0:
            yield k, x0, x1, y0, y1


def examine(T, r, s, a, b):
    """Describe one passage: what survives, what is in one version only, and who is addressed."""
    fa = 1 if T.fa[r] or T.fa[s] else 0
    kept, loose, reworded, shifts = Counter(), Counter(), Counter(), []
    for i, j in zip(a, b):
        marked = T.address(i) or T.address(j)
        kept["address" if marked else T.kind(i)] += 1
        if T.W[i] != T.W[j]:
            who = person(T.word(i), T.word(j), fa)
            if address_changes(who):
                shifts.append((i, j, who[0] + ">" + who[1]))
    for k, x0, x1, y0, y1 in gaps(a, b):
        here = [*range(x0, x1), *range(y0, y1)]
        if x1 > x0 and y1 > y0:
            if T.run(x0, x1) == T.run(y0, y1):
                continue                             # only the word division differs
            reworded.update(T.kind(n) for n in here)
            if T.is_call(a[k]) and T.is_call(b[k]):
                shifts.append((a[k], b[k], "call"))
        else:
            loose.update(T.kind(n) for n in here)
    return {"ra": r, "rb": s, "a": a, "b": b, "shifts": shifts, "kept": kept,
            "loose": loose, "reworded": reworded,
            "n_kept": len(a), "n_loose": sum(loose.values())}


def find(T):
    """Every shared passage between different families by the same author."""
    buckets = [array("Q") for _ in range(256)]
    for r in range(len(T.pins)):
        w, at = T.W[T.start[r]:T.end[r]], T.start[r]
        for k, g in enumerate(zip(w, w[1:], w[2:], w[3:], w[4:])):
            h = hash(g) & TOP
            buckets[h & 255].append((h << 24) | (at + k))
    flat, cuts = array("I"), array("I", [0])
    for n in range(256):
        items = sorted(buckets[n])
        buckets[n] = None
        i = 0
        while i < len(items):
            h, j = items[i] >> 24, i + 1
            while j < len(items) and items[j] >> 24 == h:
                j += 1
            if j - i > 1:
                good = rare(T, [x & LOW for x in items[i:j]])
                if good:
                    flat.extend(good)
                    cuts.append(len(flat))
            i = j

    def links():
        for c in range(len(cuts) - 1):
            spots = flat[cuts[c]:cuts[c + 1]]
            for x in range(len(spots)):
                p = spots[x]
                r = T.rec[p]
                for q in spots[x + 1:]:
                    s = T.rec[q]
                    if T.fam[r] != T.fam[s] and T.panel[r] == T.panel[s]:
                        yield r, p, s, q

    tally = array("H", bytes(2 * (1 << 24)))         # can only overcount
    for r, _, s, _ in links():
        slot = (r * 1000003 + s) & LOW
        if tally[slot] < 65535:
            tally[slot] += 1
    pairs = defaultdict(lambda: array("Q"))
    for r, p, s, q in links():
        if tally[(r * 1000003 + s) & LOW] >= MIN_SEEDS or (T.pilot[r] and T.pilot[s]):
            pairs[(r, s)].append((p << 24) | q)
    out = []
    for r, s in sorted(pairs):
        seeds = [(x >> 24, x & LOW) for x in sorted(pairs.pop((r, s)))]
        known = T.pilot[r] and T.pilot[s]            # easier to list, never tested
        need = 15 if known else MIN_KEPT
        if len(seeds) < (3 if known else MIN_SEEDS):
            continue
        fa = 1 if T.fa[r] or T.fa[s] else 0
        for path in chains(seeds, need // 2):
            a, b = align(T, path, fa)
            if len(a) >= need:
                out.append(examine(T, r, s, a, b))
    return out


# ---------------------------------------------------------------- independent cases

def pilot_wording(T):
    used = set()
    for r in range(len(T.pins)):
        if T.pilot[r]:
            used |= T.grams(T.start[r], T.end[r] - 1)
    return used


def pick(T, candidates, used):
    """Take candidates in the given order. No family and no wording is used twice."""
    used, families, out = set(used), set(), []
    for c in candidates:
        if c["families"] & families:
            continue
        grams = set()
        for lo, hi in c["spans"]:
            grams |= T.grams(lo, hi)
        if not grams or len(grams & used) > REUSED * len(grams):
            continue
        used |= grams
        families |= c["families"]
        out.append(c)
    return out


def choose_cases(T, passages, used):
    ready = []
    for p in passages:
        if T.pilot[p["ra"]] or T.pilot[p["rb"]]:
            continue
        if p["n_loose"] < MIN_LOOSE or p["kept"]["address"] < MIN_OPEN:
            continue
        p["families"] = {T.fam[p["ra"]], T.fam[p["rb"]]}
        p["spans"] = [(p["a"][0], p["a"][-1]), (p["b"][0], p["b"][-1])]
        ready.append(p)
    ready.sort(key=lambda p: (-p["n_loose"], p["ra"], p["rb"], p["a"][0]))
    return ready, pick(T, ready, used)


def side(p, n):
    """Positions in the hub text and in the other text. n = 0 if the hub is first."""
    return (p["a"], p["b"]) if n == 0 else (p["b"], p["a"])


def alone(one, two, lo, hi):
    """Words added or left out by version one where the hub and version two agree."""
    s1, o1 = one
    hold = {s: o for s, o in zip(*two) if lo <= s <= hi}
    out = []
    for k in range(len(s1) - 1):
        s, t, o, u = s1[k], s1[k + 1], o1[k], o1[k + 1]
        if s < lo or t > hi:
            continue
        if u == o + 1 and t > s + 1:
            out.extend(i for i in range(s + 1, t) if i in hold)
        elif (t == s + 1 and u > o + 1 and s in hold and t in hold
              and hold[t] == hold[s] + 1):
            out.extend(range(o + 1, u))
    return out


def make_trio(T, passages, hub, x, y, lo, hi):
    """Two versions of the same stretch of the hub, only one of which changes the address."""
    p, q, np, nq = passages[x[2]], passages[y[2]], x[3], y[3]
    changed_p = any(lo <= z[np] <= hi for z in p["shifts"])
    changed_q = any(lo <= z[nq] <= hi for z in q["shifts"])
    if changed_p == changed_q:
        return None
    if changed_q:
        p, q, np, nq = q, p, nq, np
    rp = p["rb"] if np == 0 else p["ra"]
    rq = q["rb"] if nq == 0 else q["ra"]
    if T.fam[rp] == T.fam[rq]:
        return None
    one, two = side(p, np), side(q, nq)
    still = sum(1 for i, j in zip(*two)
                if lo <= i <= hi and (T.address(i) or T.address(j)))
    if still < MIN_OPEN:
        return None
    first, second = alone(one, two, lo, hi), alone(two, one, lo, hi)
    if min(len(first), len(second)) < MIN_ALONE:
        return None
    af, sec = sum(map(T.address, first)), sum(map(T.address, second))
    return {"hub": hub, "changed": rp, "steady": rq, "lo": lo, "hi": hi,
            "n_changed": len(first), "address_changed": af,
            "n_steady": len(second), "address_steady": sec,
            "difference": af / len(first) - sec / len(second),
            "families": {T.fam[hub], T.fam[rp], T.fam[rq]}, "spans": [(lo, hi)]}


def choose_trios(T, passages, used):
    by = defaultdict(list)
    for n, p in enumerate(passages):
        if T.pilot[p["ra"]] or T.pilot[p["rb"]]:
            continue
        by[p["ra"]].append((p["a"][0], p["a"][-1], n, 0))
        by[p["rb"]].append((p["b"][0], p["b"][-1], n, 1))
    ready = []
    for hub in sorted(by):
        items = sorted(by[hub])
        for x in range(len(items)):
            for y in range(x + 1, len(items)):
                if items[y][0] > items[x][1]:
                    break
                lo, hi = items[y][0], min(items[x][1], items[y][1])
                if hi - lo + 1 < MIN_KEPT:
                    continue
                t = make_trio(T, passages, hub, items[x], items[y], lo, hi)
                if t:
                    ready.append(t)
    ready.sort(key=lambda t: (-(t["n_changed"] + t["n_steady"]),
                              t["hub"], t["changed"], t["steady"], t["lo"]))
    return ready, pick(T, ready, used)


# ---------------------------------------------------------------- tests

def lean(c, name):
    """Share of a kind among words in one version only, minus its share among survivors."""
    return c["loose"][name] / c["n_loose"] - c["kept"][name] / c["n_kept"]


def contrast(cases, name):
    """Compare passages with and without a change of address, shuffling the label
    among passages with a similar share of address words and a similar amount of change."""
    labels = [bool(c["shifts"]) for c in cases]
    yes, no = sum(labels), len(labels) - sum(labels)
    if not yes or not no:
        return None
    values = [lean(c, name) for c in cases]
    share = [c["kept"]["address"] / c["n_kept"] for c in cases]
    amount = [c["n_loose"] / c["n_kept"] for c in cases]
    ms, ma = median(share), median(amount)
    bins = defaultdict(list)
    for i in range(len(cases)):
        bins[(share[i] > ms, amount[i] > ma)].append(i)
    total = sum(values)

    def difference(lab):
        s = sum(v for v, on in zip(values, lab) if on)
        return s / yes - (total - s) / no

    real, rng, null = difference(labels), random.Random(SEED), []
    for _ in range(SHUFFLES):
        lab = labels[:]
        for key in sorted(bins):
            part = [labels[i] for i in bins[key]]
            rng.shuffle(part)
            for i, on in zip(bins[key], part):
                lab[i] = on
        null.append(difference(lab))
    null.sort()
    s = sum(v for v, on in zip(values, labels) if on)
    return {
        "passages_with_change": yes, "passages_without": no,
        "mean_with_change": round(s / yes, 4),
        "mean_without": round((total - s) / no, 4),
        "difference": round(real, 4),
        "p_higher": (1 + sum(x >= real - 1e-12 for x in null)) / (SHUFFLES + 1),
        "p_lower": (1 + sum(x <= real + 1e-12 for x in null)) / (SHUFFLES + 1),
        "difference_needed": round(null[int((1 - ALPHA) * SHUFFLES)], 4),
        "strata": [{"with_change": sum(labels[i] for i in bins[k]),
                    "without": sum(not labels[i] for i in bins[k])} for k in sorted(bins)],
    }


def verdict(result, enough):
    if not enough:
        return "TOO_FEW"
    if result["p_higher"] <= ALPHA:
        return "PREDICTED"
    if result["p_lower"] <= ALPHA:
        return "OPPOSITE"
    return "NOT_SHOWN"


def test_across(cases):
    result = contrast(cases, "address")
    if result is None:
        return {"verdict": "TOO_FEW",
                "passages_with_change": sum(bool(c["shifts"]) for c in cases),
                "passages_without": sum(not c["shifts"] for c in cases)}
    enough = min(result["passages_with_change"], result["passages_without"]) >= MIN_CASES
    return {"verdict": verdict(result, enough), **result}


def test_within(trios):
    up = sum(t["difference"] > 1e-12 for t in trios)
    down = sum(t["difference"] < -1e-12 for t in trios)
    n = up + down
    result = {
        "trios": len(trios), "higher": up, "lower": down, "equal": len(trios) - n,
        "p_higher": sum(comb(n, k) for k in range(up, n + 1)) / 2 ** n,
        "p_lower": sum(comb(n, k) for k in range(down, n + 1)) / 2 ** n,
        "median_difference": round(median(t["difference"] for t in trios), 4) if trios else None}
    return {"verdict": verdict(result, n >= MIN_TRIOS), **result}


def overall(across, within, usable):
    both = {across["verdict"], within["verdict"]}
    if not usable:
        return "COULD_NOT_TEST"
    if {"PREDICTED", "OPPOSITE"} <= both:
        return "MIXED"
    for name in ("PREDICTED", "OPPOSITE"):
        if name in both:
            return "ADDRESS_HELPS" if name == "PREDICTED" else "OPPOSITE"
    return "TOO_FEW" if both == {"TOO_FEW"} else "NOT_SHOWN"


# ---------------------------------------------------------------- description

def describe(cases):
    """Pooled counts of word kinds. Long passages weigh more here than in the tests."""
    out = {}
    for title, on in (("address_changes", True), ("address_same", False)):
        group = [c for c in cases if bool(c["shifts"]) == on]
        table = {"passages": len(group)}
        for part, label in (("loose", "in_one_version_only"), ("reworded", "reworded"),
                            ("kept", "survive")):
            total = Counter()
            for c in group:
                total.update(c[part])
            table[label] = {k: total[k] for k in
                            ("address", "negation", "divine", "small", "other")}
        out[title] = table
    return out


def loose_positions(T, c):
    first, second = [], []
    for _, x0, x1, y0, y1 in gaps(c["a"], c["b"]):
        if y1 == y0:
            first.extend(range(x0, x1))
        elif x1 == x0:
            second.extend(range(y0, y1))
    return first, second


def near_and_far(T, cases):
    """In passages with a change, are the extra words near it more often address words?"""
    out = {k: {"words": 0, "address": 0} for k in ("near", "far")}
    for c in cases:
        if not c["shifts"]:
            continue
        for n, spots in enumerate(loose_positions(T, c)):
            marks = [z[n] for z in c["shifts"]]
            for i in spots:
                key = "near" if min(abs(i - m) for m in marks) <= NEAR else "far"
                out[key]["words"] += 1
                out[key]["address"] += T.address(i)
    return out


def moved(T, c):
    """Extra content words that the other version has elsewhere in its own differing text."""
    sides = [Counter(), Counter()]
    for _, x0, x1, y0, y1 in gaps(c["a"], c["b"]):
        sides[0].update(forms_of(T.word(i))[-1] for i in range(x0, x1))
        sides[1].update(forms_of(T.word(i))[-1] for i in range(y0, y1))
    found = total = 0
    for n, spots in enumerate(loose_positions(T, c)):
        for i in spots:
            if word_kind(T.word(i)) == "other":
                total += 1
                found += sides[1 - n][forms_of(T.word(i))[-1]] > 0
    return found, total


def site_rows(T, number, c):
    a, b, r, s = c["a"], c["b"], c["ra"], c["rb"]
    called = {i for i, _, label in c["shifts"] if label == "call"}
    events = [(i, "person " + label, i, i + 1, j, j + 1)
              for i, j, label in c["shifts"] if label != "call"]
    for k, x0, x1, y0, y1 in gaps(a, b):
        if x1 > x0 and y1 > y0:
            if T.run(x0, x1) == T.run(y0, y1):
                continue
            kind = "called" if a[k] in called else "reworded"
        else:
            kind = "only_first" if x1 > x0 else "only_second"
        events.append((x0, kind, x0, x1, y0, y1))
    for _, kind, x0, x1, y0, y1 in sorted(events):
        flag = "negation" if T.negative(x0, x1) != T.negative(y0, y1) else ""
        yield [number, T.pins[r], T.place(x0), T.pins[s], T.place(y0), kind,
               T.written(max(T.start[r], x0 - 5), x0), T.written(x0, x1),
               T.written(y0, y1), T.written(x1, min(T.end[r], x1 + 5)), flag]


def reading_rows(T, cases):
    """One extra run of three words or more per passage, in random order."""
    rng, chosen = random.Random(SEED + 1), []
    for on in (True, False):
        pool = []
        for number, c in enumerate(cases, 1):
            if bool(c["shifts"]) != on:
                continue
            runs = []
            for _, x0, x1, y0, y1 in gaps(c["a"], c["b"]):
                if y1 == y0 and x1 - x0 >= 3:
                    runs.append((x0, x1))
                elif x1 == x0 and y1 - y0 >= 3:
                    runs.append((y0, y1))
            if runs:
                pool.append((number, on) + rng.choice(runs))
        rng.shuffle(pool)
        chosen += pool[:READ_EACH]
    rng.shuffle(chosen)
    sheet, key = [], []
    for item, (number, on, i, j) in enumerate(chosen, 1):
        r = T.rec[i]
        sheet.append([item, T.written(max(T.start[r], i - 12), i), T.written(i, j),
                      T.written(j, min(T.end[r], j + 12)), "", "", ""])
        key.append([item, number, T.pins[r], T.place(i), "yes" if on else "no"])
    return sheet, key


def pilot_report(T, passages):
    """The named trio, word by word. It takes no part in the tests."""
    hub_name, hub_par = PILOT[0]
    wanted = dict(PILOT[1:])
    seen = defaultdict(dict)
    for p in passages:
        for n in (0, 1):
            hub, other = (p["ra"], p["rb"]) if n == 0 else (p["rb"], p["ra"])
            name = T.family[other]
            if T.family[hub] != hub_name or name not in wanted:
                continue
            s, o = side(p, n)
            inside = sum(T.P[i] == hub_par and T.P[j] == wanted[name] for i, j in zip(s, o))
            if inside >= 10 and inside > seen[hub].get(name, {"inside": 0})["inside"]:
                changes = {}
                for z in p["shifts"]:
                    label = z[2] if n == 0 else ">".join(reversed(z[2].split(">")))
                    changes[z[n]] = (z[1 - n], label)
                seen[hub][name] = {"inside": inside, "view": (s, o), "rec": other,
                                   "changes": changes}
    report = {"note": "Description only. Excluded from both tests.", "located": False,
              "words_in_named_paragraphs": {T.pins[h]: {k: v["inside"] for k, v in d.items()}
                                            for h, d in seen.items() if d}}
    full = [h for h in sorted(seen) if len(seen[h]) == len(wanted)]
    if not full:
        return report, []
    hub = max(full, key=lambda h: sum(v["inside"] for v in seen[h].values()))
    found = [seen[hub][name] for name, _ in PILOT[1:]]
    here = [i for i in range(T.start[hub], T.end[hub]) if T.P[i] == hub_par]
    lo = max([here[0]] + [f["view"][0][0] for f in found])
    hi = min([here[-1]] + [f["view"][0][-1] for f in found])
    report.update(located=True, hub=T.pins[hub], versions=[])
    maps, extra = [], []
    for n, f in enumerate(found):
        s, o = f["view"]
        maps.append(dict(zip(s, o)))
        extra.append({s[k]: range(o[k] + 1, o[k + 1]) for k in range(len(s) - 1)})
        words = alone(f["view"], found[1 - n]["view"], lo, hi)
        report["versions"].append({
            "record": T.pins[f["rec"]],
            "address_changes": [
                {"hub": T.place(i), "hub_word": T.written(i, i + 1),
                 "here": T.place(j), "word": T.written(j, j + 1), "change": label}
                for i, (j, label) in sorted(f["changes"].items()) if here[0] <= i <= here[-1]],
            "stands_alone_in": {
                "words": len(words), "address_words": sum(map(T.address, words)),
                "list": ["%s %s %s" % (T.pins[T.rec[i]], T.place(i), T.written(i, i + 1))
                         for i in words]}})
    rows = []
    for i in here:
        row = [T.place(i), T.written(i, i + 1)]
        notes = []
        for n, f in enumerate(found):
            j = maps[n].get(i)
            row += ["", ""] if j is None else [T.place(j), T.written(j, j + 1)]
            if i in f["changes"]:
                notes.append(T.pins[f["rec"]] + " " + f["changes"][i][1])
        rows.append(row + ["; ".join(notes)])
        for n in range(len(found)):
            for j in extra[n].get(i, ()):
                blank = [""] * 7
                blank[2 + 2 * n], blank[3 + 2 * n] = T.place(j), T.written(j, j + 1)
                rows.append(blank)
    return report, rows


# ---------------------------------------------------------------- self-check

def self_check():
    """A small invented case with answers worked out by hand."""
    failed = []

    def want(name, got, expected):
        if got != expected:
            failed.append({"check": name, "got": repr(got), "expected": repr(expected)})

    n = norm
    want("one to many", person(n("لك"), n("لكم"), 0), ("2s", "2p"))
    want("you to he", person(n("أنت"), n("هو"), 0), ("2s", "3"))
    want("his and her", address_changes(person(n("كتابه"), n("كتابها"), 0)), False)
    want("that", you_ending(n("ذلك")), "")
    want("the kingdom", you_ending(n("الملك")), "")
    want("to you", you_ending(n("إليك")), "2s")
    want("in you", you_ending(n("فيك")), "2s")
    want("and he said", same(n("وقال"), n("قال")), True)
    plain = [x + y + "ث" for x in "بجدرسشصطعغ" for y in "حخذضظ"]
    one = (plain[:10] + ["لك"] + plain[10:20] + ["ربك", "معك"] + plain[20:40]
           + ["كتابك"] + plain[40:])
    two = plain[:10] + ["لكم"] + plain[10:40] + ["كتابكم"] + plain[40:]
    three = [w for w in one if w != plain[25]]
    info = {"T%d" % k: ("T%d" % k, "BH", "ar", "0") for k in (1, 2, 3, 4)}
    T = Texts(info, [("T1", 1, one), ("T2", 1, two), ("T3", 1, three),
                     ("T4", 1, ["يا", plain[0], plain[5]])])
    want("call", [T.address(i) for i in range(T.start[3], T.end[3])], [True, True, False])
    found = {(p["ra"], p["rb"]): p for p in find(T)}
    want("pairs", sorted(found), [(0, 1), (0, 2), (1, 2)])
    if (0, 1) in found and (0, 2) in found:
        p, q = found[(0, 1)], found[(0, 2)]
        want("survivors", (p["n_kept"], p["kept"]["address"]), (52, 2))
        want("extra", dict(p["loose"]), {"address": 2})
        want("changes", [z[2] for z in p["shifts"]], ["2s>2p", "2s>2p"])
        want("no change", q["shifts"], [])
        want("second alone", alone(side(p, 0), side(q, 0), 0, 53), [21, 22])
        want("third alone", alone(side(q, 0), side(p, 0), 0, 53), [28])
    return failed


# ---------------------------------------------------------------- main

def write_table(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t" if path.suffix == ".tsv" else ",",
                       lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: python3 -B choice.py RAW OUT")
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    out.mkdir(parents=True, exist_ok=True)
    present = [name for name in FILES if (out / name).exists()]
    if present:
        sys.exit("will not overwrite in OUT: " + ", ".join(present))

    failed = self_check()
    T = Texts(read_info(raw / "records.csv"), read_rows(raw / "forms.tsv"))
    totals = compare_totals(raw / "records.tsv", T)
    passages = find(T)
    pilot, pilot_rows = pilot_report(T, passages)
    known = pilot_wording(T)
    ready, cases = choose_cases(T, passages, known)
    ready_trios, trios = choose_trios(T, passages, known)
    across, within = test_across(cases), test_within(trios)

    case_rows, sites, shifted, moved_words, content = [], [], Counter(), 0, 0
    for number, c in enumerate(cases, 1):
        r, s, a, b = c["ra"], c["rb"], c["a"], c["b"]
        c["prayer"] = sum(any(f in PRAYER for f in forms_of(T.word(i)))
                          for lo, hi in c["spans"] for i in range(lo, hi + 1))
        labels = Counter(z[2] for z in c["shifts"])
        shifted.update(set(labels))
        x, y = loose_positions(T, c)
        found, total = moved(T, c)
        moved_words, content = moved_words + found, content + total
        case_rows.append([
            number, T.pins[r], T.pins[s], T.panel[r], T.lang[r], T.lang[s],
            T.split[r], T.split[s], T.place(a[0]), T.place(a[-1]), T.place(b[0]),
            T.place(b[-1]), c["n_kept"], c["kept"]["address"], len(x),
            sum(map(T.address, x)), len(y), sum(map(T.address, y)),
            " ".join("%s=%d" % z for z in sorted(labels.items())),
            round(lean(c, "address"), 4), c["prayer"]])
        sites.extend(site_rows(T, number, c))
    plain = [c for c in cases if not c["prayer"]]
    sheet, key = reading_rows(T, cases)

    usable = not failed and pilot["located"]
    answer = overall(across, within, usable)
    result = {
        "answer": answer,
        "self_check": failed or "passed",
        "pilot": pilot,
        "tests": {"across_passages": across, "within_trios": within},
        "comparison_outcomes": {
            "note": "The first test repeated for other kinds of word. No decision rests on these.",
            "divine": contrast(cases, "divine"), "small": contrast(cases, "small")},
        "without_prayer_words": contrast(plain, "address"),
        "word_kinds": describe(cases),
        "extra_words_near_a_change": near_and_far(T, cases),
        "extra_content_words_found_elsewhere": {"found": moved_words, "of": content},
        "places_where_one_side_has_a_negation": sum(bool(row[-1]) for row in sites),
        "passages_by_type_of_change": dict(sorted(shifted.items())),
        "counts": {
            "records": len(T.pins), "families": len(set(T.fam)), "words_used": len(T.W),
            "passages_found": len(passages), "passages_eligible": len(ready),
            "independent_passages": len(cases), "by_author": dict(sorted(Counter(
                T.panel[c["ra"]] for c in cases).items())),
            "trios_eligible": len(ready_trios), "independent_trios": len(trios)},
        "input": {"records_tsv_totals": totals, "pins_not_in_records_csv": len(T.unlisted)},
        "settings": {
            "GRAM": GRAM, "MAX_FAMILIES": MAX_FAMILIES, "MIN_SEEDS": MIN_SEEDS,
            "MAX_GAP": MAX_GAP, "MIN_KEPT": MIN_KEPT, "MIN_LOOSE": MIN_LOOSE,
            "MIN_OPEN": MIN_OPEN, "REUSED": REUSED, "NEAR": NEAR, "MIN_CASES": MIN_CASES,
            "MIN_TRIOS": MIN_TRIOS, "MIN_ALONE": MIN_ALONE, "ALPHA": ALPHA,
            "SHUFFLES": SHUFFLES, "SEED": SEED},
    }

    write_table(out / "cases.csv", [
        "case", "first", "second", "author", "lang_first", "lang_second", "split_first",
        "split_second", "first_from", "first_to", "second_from", "second_to", "survive",
        "survive_address", "only_first", "only_first_address", "only_second",
        "only_second_address", "address_changes", "lean_to_address", "prayer_words"], case_rows)
    write_table(out / "trios.csv", [
        "trio", "hub", "changed", "steady", "hub_from", "hub_to", "changed_alone",
        "changed_alone_address", "steady_alone", "steady_alone_address", "difference"],
        [[n, T.pins[t["hub"]], T.pins[t["changed"]], T.pins[t["steady"]], T.place(t["lo"]),
          T.place(t["hi"]), t["n_changed"], t["address_changed"], t["n_steady"],
          t["address_steady"], round(t["difference"], 4)] for n, t in enumerate(trios, 1)])
    write_table(out / "sites.tsv", [
        "case", "first", "first_place", "second", "second_place", "kind", "before",
        "first_words", "second_words", "after", "flag"], sites)
    write_table(out / "pilot.tsv", [
        "hub_place", "hub_word", PILOT[1][0] + "_place", PILOT[1][0] + "_word",
        PILOT[2][0] + "_place", PILOT[2][0] + "_word", "address_change"], pilot_rows)
    write_table(out / "reading.tsv", [
        "item", "before", "extra_words", "after", "what_do_they_do",
        "same_sense_without_them", "notes"], sheet)
    write_table(out / "reading_key.tsv", ["item", "case", "record", "place",
                                          "address_changes"], key)
    with open(out / "choice.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(answer)


if __name__ == "__main__":
    main()
