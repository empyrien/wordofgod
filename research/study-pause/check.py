#!/usr/bin/env python3
"""Do the three Wisdom texts differ where choice.py says they do?

Usage: python3 -B check.py RAW OUT [CHOICE]

Starts again from the written words of BH00223 paragraph 16 and looks for it in the
whole of BH00653 and of BH00475. The spelling rules, word lists and alignment are its
own, not those of choice.py. Text lines of other records are skipped after their first
field. If CHOICE, the output folder of choice.py, is given, the two finished accounts
are compared place by place.

OUT must be new or empty. Python 3.9 standard library only. See choice.md.
"""
import csv
import json
import sys
import unicodedata
from collections import Counter, defaultdict
from difflib import SequenceMatcher
from pathlib import Path
from types import SimpleNamespace

# ---------------------------------------------------------------- fixed before any run

HUB = ("BH00223", 16)
VERSIONS = (("BH00653", 11), ("BH00475", 11))
NAMES = [HUB[0]] + [pin for pin, _ in VERSIONS]

EQUAL, CLOSE, FORM, UNLIKE = 12, 10, 6, -6    # same word, wa/fa differs, ending differs
OPEN, EXTEND = 8, 1                           # first and each further unmatched word
MIN_SAME = 10       # equal words needed in the named paragraph of each version
MIN_RATIO = 2       # score needed, as a multiple of the score with the order reversed
SIMILAR = 0.7       # replaced wording this alike in letters is flagged for a reader

CATALOGUE = ("Title", "Word count", "Language", "Date", "Period", "Recipient", "Place",
             "Manuscripts", "Publications", "Extract", "Authorized")
COLUMNS = ("version", "kind", "hub_after", "hub_place", "hub_n", "version_place",
           "version_n", "hub_words", "version_words", "address", "similar",
           "vowels_clash", "dataset_id", "firm")

# ---------------------------------------------------------------- writing

ALIF, WAW, FA, KAF, YA, HA, HAMZA = (
    "ا", "و", "ف", "ك", "ي", "ه", "ء")
LONE = "لب"                         # la- and bi-, which can carry a pronoun alone
SIGNS = "ٕٓٔ"                  # madda and hamza written as separate signs

# One letter with several character codes.
CODE = {"ی": YA, "ک": KAF, "ہ": HA, "ھ": HA, "ە": HA,
        "ٱ": ALIF}
# Spelling habits: final ya, ta marbuta, hamza. DROP keeps the letter that carries the
# hamza. SEAT keeps the hamza and ignores its carrier.
COMMON = {"ى": YA, "ة": HA, "ۀ": HA, "ۂ": HA,
          "ٓ": "", "ٔ": "", "ٕ": ""}
DROP = dict(COMMON, **{"أ": ALIF, "إ": ALIF, "آ": ALIF, "ؤ": WAW,
                       "ئ": YA, HAMZA: ""})
SEAT = dict(COMMON, **{"أ": HAMZA, "إ": HAMZA, "آ": HAMZA + ALIF,
                       "ؤ": HAMZA, "ئ": HAMZA})


def letters(token):
    """The letters as written, without vowel signs, joiners, tatweel or punctuation."""
    out = []
    for c in unicodedata.normalize("NFKC", token):
        group = unicodedata.category(c)
        if (group[0] == "L" and group != "Lm") or c in SIGNS:
            out.append(c)
    return "".join(out)


def fold(text, *tables):
    for table in tables:
        text = "".join(table.get(c, c) for c in text)
    return text


def keys(text):
    return {fold(letters(w), CODE, DROP) for w in text.split()}


PRONOUN = keys("ك كم كما كن ه ها هم هما هن ي ني نا")
PLURAL = keys("وا ون")
TAIL = PRONOUN | PLURAL | keys("ا ين ان ات ت تم") | {""}
YOU = keys("أنت أنتم أنتما أنتن تو شما ترا شمارا")
FREE = YOU | keys("هو هي هم هما أنا نحن ايشان")
COMMAND = {"قل": "قولوا", "كن": "كونوا", "قم": "قوموا", "خذ": "خذوا", "دع": "دعوا",
           "ضع": "ضعوا"}
COMMAND = {fold(letters(k), CODE, DROP): fold(letters(v), CODE, DROP)
           for k, v in COMMAND.items()}
POINTING = keys("ذلك كذلك بذلك لذلك تلك بتلك لتلك أولئك لأولئك هنالك ذلكم تلكم أولئكم")
FIXED = keys("الله اللهم")                    # not one word with two endings
CALLS = keys("يا أيها أيتها ياأيها ياأيتها ای")


class Word:
    """One written word, its place, and the spellings by which it is compared."""
    __slots__ = ("para", "place", "text", "joined", "key", "seat", "n", "id")

    def __init__(self, para, col, token, joined, n):
        lead, plain = WAW if joined else "", fold(letters(token), CODE)
        self.para, self.place = para, "%d:%d" % (para, col)
        self.text = unicodedata.normalize("NFC", token.strip())
        self.joined, self.n, self.id = joined, n, None
        self.key, self.seat = lead + fold(plain, DROP), lead + fold(plain, SEAT)


def read_words(rows):
    """Words of (paragraph, cells), and the number of filled cells.

    A separate "wa" is joined to the word after it, which keeps its own place.
    """
    out, n = [], 0
    for para, cells in rows:
        waiting = None
        for col, token in enumerate(cells, 1):
            if not token.strip():
                continue
            n += 1
            key = fold(letters(token), CODE, DROP)
            if key == WAW:
                if waiting is not None:
                    out.append(waiting)
                waiting = Word(para, col, token, False, n - 1)
            elif key:
                out.append(Word(para, col, token, waiting is not None, n - 1))
                waiting = None
        if waiting is not None:
            out.append(waiting)
    return out, n


# ---------------------------------------------------------------- comparing two words

def variants(key):
    return (key, key[1:]) if len(key) > 2 and key[0] in (WAW, FA) else (key,)


def relation(x, y):
    """How two different spellings are related, and whether "you" is involved."""
    forms = [(a, b) for a in variants(x) for b in variants(y)]
    if any(a == b for a, b in forms):
        return "conjunction", ""
    for a, b in forms:
        if a in FIXED or b in FIXED:
            continue
        if a in FREE and b in FREE:
            return "ending", "person" if a in YOU or b in YOU else ""
        if COMMAND.get(a) == b or COMMAND.get(b) == a:
            return "ending", "person"
        n = 0
        while n < min(len(a), len(b)) and a[n] == b[n]:
            n += 1
        for k in range(n, 0, -1):
            p, q = a[k:], b[k:]
            if p in PRONOUN and q in PRONOUN and (k > 1 or a[0] in LONE):
                you = KAF in (p[0], q[0]) and a not in POINTING and b not in POINTING
                return "ending", "person" if you else ""
        for k in range(n, 2, -1):
            p, q = a[k:], b[k:]
            if p in TAIL and q in TAIL:
                bare_side = "" in (p, q)
                plural = (p in PLURAL or q in PLURAL) and a[0] != YA
                added = KAF in (p[:1], q[:1])
                return "ending", "possible" if bare_side and (plural or added) else ""
    return "word", ""


def kind(x, y):
    """The smallest difference that accounts for two written words."""
    if x.key != y.key and x.seat != y.seat:
        return relation(x.key, y.key)
    if x.joined != y.joined:
        return "division", ""
    if x.text == y.text:
        return "same", ""
    a, b = letters(x.text), letters(y.text)
    if a == b:
        return "marks", ""
    return ("letter_code" if fold(a, CODE) == fold(b, CODE) else "spelling"), ""


def vowels_clash(x, y):
    """True if some letter carries signs in both words and the signs conflict."""
    def signs(text):
        out = []
        for c in unicodedata.normalize("NFKD", text):
            group = unicodedata.category(c)
            if group[0] == "L" and group != "Lm":
                out.append(set())
            elif group == "Mn" and out:
                out[-1].add(c)
        return out
    a, b = signs(x), signs(y)
    return len(a) == len(b) and any(
        p and q and not (p <= q or q <= p) for p, q in zip(a, b))


def reading(words):
    return "".join(w.key for w in words), "".join(w.seat for w in words)


def agree(x, y):
    return x[0] == y[0] or x[1] == y[1]


# ---------------------------------------------------------------- comparing two texts

def likeness(H, V):
    """For each hub word, the version's words that are that word or a form of it."""
    first, free = defaultdict(set), set()
    for v in V:
        for a in variants(v.key):
            first[a[0]].add((v.key, v.seat))
            if a in FREE:
                free.add((v.key, v.seat))
    table = {}
    for h in H:
        if (h.key, h.seat) in table:
            continue
        near = set()
        for a in variants(h.key):
            near |= first.get(a[0], set())
            if a in FREE:
                near |= free
        row = {}
        for y in near:
            if h.key == y[0] or h.seat == y[1]:
                row[y] = EQUAL
            else:
                what = relation(h.key, y[0])[0]
                if what != "word":
                    row[y] = CLOSE if what == "conjunction" else FORM
        table[(h.key, h.seat)] = row
    return table


def align(H, V, table):
    """Best local alignment with affine gaps. Path items are (i, j), (i, None), (None, j)."""
    m, none = len(V), -10 ** 9
    names = [(v.key, v.seat) for v in V]
    pair, skip, extra = ([none] * (m + 1) for _ in range(3))
    back, best, at = [], 0, None
    for i, h in enumerate(H, 1):
        row = table[(h.key, h.seat)]
        pair1, skip1, extra1 = ([none] * (m + 1) for _ in range(3))
        trace = bytearray(m + 1)
        for j in range(1, m + 1):
            d, t = 0, 0
            if pair[j - 1] > d:
                d, t = pair[j - 1], 1
            if skip[j - 1] > d:
                d, t = skip[j - 1], 2
            if extra[j - 1] > d:
                d, t = extra[j - 1], 3
            value = pair1[j] = d + row.get(names[j - 1], UNLIKE)
            s, ts = pair[j] - OPEN, 0
            if skip[j] - EXTEND > s:
                s, ts = skip[j] - EXTEND, 1
            skip1[j] = s
            e, te = pair1[j - 1] - OPEN, 0
            if extra1[j - 1] - EXTEND > e:
                e, te = extra1[j - 1] - EXTEND, 1
            if skip1[j - 1] - OPEN > e:
                e, te = skip1[j - 1] - OPEN, 2
            extra1[j] = e
            trace[j] = t | ts << 2 | te << 3
            if value > best:
                best, at = value, (i, j)
        back.append(trace)
        pair, skip, extra = pair1, skip1, extra1
    if at is None:
        return 0, []
    (i, j), state, path = at, 1, []
    while state:
        t = back[i - 1][j]
        if state == 1:
            path.append((i - 1, j - 1))
            i, j, state = i - 1, j - 1, t & 3
        elif state == 2:
            path.append((i - 1, None))
            i, state = i - 1, 2 if t & 4 else 1
        else:
            path.append((None, j - 1))
            j, state = j - 1, (1, 3, 2)[t >> 3]
    return best, path[::-1]


def span(U, lo, hi):
    if hi <= lo:
        return ""
    return U[lo].place + ("-" + U[hi - 1].place if hi - lo > 1 else "")


def show(U, lo, hi):
    """The words, cut in the middle if there are more than six."""
    words = [(WAW + " " if u.joined else "") + u.text for u in U[lo:hi]]
    if len(words) > 6:
        words = words[:2] + ["[%d more]" % (len(words) - 4)] + words[-2:]
    return " ".join(words)


def study(H, V):
    """Every difference between the hub paragraph and one version."""
    table = likeness(H, V)
    score, path = align(H, V, table)
    side = {i: j for i, j in path if i is not None and j is not None}
    soft = {i: j for i, j in side.items() if kind(H[i], V[j])[0] != "word"}
    strict = [(i, j) for i, j in sorted(soft.items()) if H[i].key == V[j].key]

    second = set()                       # a different method, from the standard library
    for block in SequenceMatcher(None, [h.key for h in H], [v.key for v in V],
                                 autojunk=False).get_matching_blocks():
        second |= {(block.a + k, block.b + k) for k in range(block.size)}

    def firm(left, right):
        """Do both methods pair the nearest equal words on either side?"""
        flank = [p for p in strict if p[0] <= left][-1:]
        flank += [p for p in strict if p[0] >= right][:1]
        return "yes" if flank and all(p in second for p in flank) else "no"

    rows, points, order = [], [], sorted(soft)

    def add(what, who, after, h, v, sure, **more):
        quiet = what in ("marks", "letter_code")
        rows.append(dict({
            "kind": what, "hub_after": after, "hub_place": span(H, *h),
            "hub_n": h[1] - h[0], "version_place": span(V, *v), "version_n": v[1] - v[0],
            "hub_words": "" if quiet else show(H, *h),
            "version_words": "" if quiet else show(V, *v),
            "address": who, "similar": "", "vowels_clash": "", "dataset_id": "",
            "firm": sure}, **more))

    for n, i in enumerate(order):
        j = soft[i]
        what, who = kind(H[i], V[j])
        if what != "same":
            ids = ""
            if H[i].id is not None and V[j].id is not None and H[i].joined == V[j].joined:
                ids = "same" if H[i].id == V[j].id else "different"
            clash = what in ("marks", "spelling") and vowels_clash(H[i].text, V[j].text)
            add(what, who, "", (i, i + 1), (j, j + 1), firm(i - 1, i + 1),
                dataset_id=ids, vowels_clash="yes" if clash else "")
            if who:
                points.append((who, i, j))
        if n + 1 == len(order):
            break
        k = order[n + 1]
        h, v = (i + 1, k), (j + 1, soft[k])
        if h[0] == h[1] and v[0] == v[1]:
            continue
        x, y = reading(H[h[0]:h[1]]), reading(V[v[0]:v[1]])
        what, who, alike = "replaced", "", ""
        if h[0] == h[1]:
            what = "added"
        elif v[0] == v[1]:
            what = "omitted"
        elif agree(x, y):
            what = "division"
        else:
            if SequenceMatcher(None, x[0], y[0], autojunk=False).ratio() >= SIMILAR:
                alike = "yes"
            if all(any(a in CALLS for a in variants(w.key)) for w in (H[i], V[j])):
                who = "called"
                points.append((who, i, j))
        add(what, who, H[i].place, h, v, firm(i, k), similar=alike)
    return SimpleNamespace(score=score, reversed=align(H, V[::-1], table)[0], side=side,
                           soft=soft, strict=strict, rows=rows, points=points)


def summary(H, V, r, named):
    kinds = Counter(kind(H[i], V[j])[0] for i, j in r.soft.items())
    blocks = {}
    for what in ("added", "omitted", "replaced", "division"):
        mine = [x for x in r.rows if x["kind"] == what]
        blocks[what] = {"places": len(mine), "hub_words": sum(x["hub_n"] for x in mine),
                        "version_words": sum(x["version_n"] for x in mine)}
    ids = Counter("same" if H[i].id == V[j].id else "different" for i, j in r.strict
                  if H[i].id is not None and V[j].id is not None
                  and H[i].joined == V[j].joined)
    order = sorted(r.soft)
    return {
        "hub_range": "%s-%s" % (H[order[0]].place, H[order[-1]].place) if order else "",
        "version_range": "%s-%s" % (V[r.soft[order[0]]].place,
                                    V[r.soft[order[-1]]].place) if order else "",
        "hub_words_before_range": order[0] if order else len(H),
        "hub_words_after_range": len(H) - 1 - order[-1] if order else 0,
        "equal_words": len(r.strict),
        "equal_words_in_named_paragraph": sum(V[j].para == named for _, j in r.strict),
        "paired_words_by_version_paragraph": {
            str(k): n for k, n in sorted(Counter(V[j].para for j in r.soft.values()).items())},
        "paired_words_by_kind": dict(sorted(kinds.items())),
        "unpaired": blocks,
        "address": dict(sorted(Counter(who for who, _, _ in r.points).items())),
        "differences_firm": sum(x["firm"] == "yes" for x in r.rows),
        "differences": len(r.rows),
        "dataset_ids_of_equal_words": dict(sorted(ids.items())),
        "score": r.score, "score_with_order_reversed": r.reversed}


# ---------------------------------------------------------------- all three texts

def three_way(H, A, B, a, b, names):
    """Where the three texts are not all alike, which one stands alone?

    The labels say who differs. They do not say who changed.
    """
    common, found = sorted(set(a) & set(b)), []

    def note(what, spans):
        h, x, y = (reading(U[lo:hi]) for U, (lo, hi) in zip((H, A, B), spans))
        if agree(h, x) and agree(h, y):
            return
        if agree(h, y):
            who = names[1] + " alone"
        elif agree(h, x):
            who = names[2] + " alone"
        else:
            who = names[0] + " alone" if agree(x, y) else "all differ"
        found.append((what, who, spans))

    for n, i in enumerate(common):
        kinds = {kind(H[i], A[a[i]])[0], kind(H[i], B[b[i]])[0]}
        note("ending" if "ending" in kinds else "conjunction",
             ((i, i + 1), (a[i], a[i] + 1), (b[i], b[i] + 1)))
        if n + 1 < len(common):
            k = common[n + 1]
            note("words", ((i + 1, k), (a[i] + 1, a[k]), (b[i] + 1, b[k])))
    return found


def alone_places(H, A, B, found, names):
    """Words simply added or left out by one version where the hub and the other agree."""
    out = {names[1]: set(), names[2]: set()}
    for what, who, spans in found:
        for n, (name, U) in enumerate(((names[1], A), (names[2], B)), 1):
            if what != "words" or who != name + " alone":
                continue
            hub, own = spans[0], spans[n]
            if own[0] == own[1]:
                out[name] |= {(names[0], H[x].place) for x in range(*hub)}
            elif hub[0] == hub[1]:
                out[name] |= {(name, U[x].place) for x in range(*own)}
    return out


# ---------------------------------------------------------------- against choice.py

def compare(folder, H, texts, results, alone):
    with open(folder / "choice.json", encoding="utf-8") as f:
        pilot = json.load(f)["pilot"]
    if not pilot["located"]:
        return {"verdict": "NO_COMPARISON", "why": "choice.py did not locate the case"}
    used = [pilot["hub"]] + [v["record"] for v in pilot["versions"]]
    if used != NAMES:
        return {"verdict": "NO_COMPARISON", "why": "choice.py used other records",
                "records": used}
    with open(folder / "pilot.tsv", encoding="utf-8", newline="") as f:
        table = list(csv.DictReader(f, delimiter="\t"))
    out, clean, at = {}, True, {w.place: i for i, w in enumerate(H)}

    def beyond(pairs, others):
        """Pairs before the first or after the last hub word that the other account pairs."""
        spots = [at[p] for p, _ in others if p in at]
        return {x for x in pairs if spots and x[0] in at
                and not min(spots) <= at[x[0]] <= max(spots)}

    for name, version in zip(NAMES[1:], pilot["versions"]):
        V, r = texts[name], results[name]
        theirs = {(x["hub_place"], x[name + "_place"]) for x in table
                  if x["hub_place"] and x[name + "_place"]}
        beside = {(H[i].place, V[j].place) for i, j in r.side.items()}
        mine = {(H[i].place, V[j].place) for i, j in r.soft.items() if H[i].key != WAW}
        changes = {(x["hub"], x["here"]) for x in version["address_changes"]}
        sure = {(H[i].place, V[j].place) for who, i, j in r.points if who != "possible"}
        maybe = {(H[i].place, V[j].place) for who, i, j in r.points if who == "possible"}
        listed = {tuple(x.split(" ")[:2]) for x in version["stands_alone_in"]["list"]}
        edge = beyond(mine - theirs, theirs) | beyond(theirs - beside, mine)
        disputed = {
            "pairs_placed_differently": sorted(theirs - beside - edge),
            "pairs_only_here": sorted(mine - theirs - edge),
            "address_only_in_choice": sorted(changes - sure - maybe),
            "address_only_here": sorted(sure - changes),
            "alone_only_in_choice": sorted(listed - alone[name]),
            "alone_only_here": sorted(alone[name] - listed)}
        clean = clean and not any(disputed.values())
        out[name] = dict({
            "pairs_in_both": len(theirs & mine),
            "address_in_both": len(changes & sure),
            "alone_in_both": len(listed & alone[name]),
            "pairs_beyond_the_other_range": sorted(edge),
            "address_for_a_reader": sorted(changes & maybe),
            "one_word_for_choice_two_here": sorted((theirs & beside) - mine)}, **disputed)
    return {"verdict": "AGREES" if clean else "DIFFERS", "versions": out}


# ---------------------------------------------------------------- files

def read_forms(path):
    rows = {pin: [] for pin in NAMES}
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            pin = line.split("\t", 1)[0].strip()
            if pin in rows:
                parts = line.rstrip("\r\n").split("\t")
                if len(parts) > 2:
                    rows[pin].append((int(parts[1]), parts[2:]))
    return rows


def read_records(path):
    """Metadata of the three records, and the other members of their families."""
    info, members = {}, defaultdict(list)
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f):
            pin, family = row["pin"].strip(), row["family"].strip()
            members[family].append(pin)
            if pin in NAMES:
                info[pin] = {k: row[k].strip() for k in ("family", "panel", "lang", "split")}
    for pin, x in info.items():
        x["others_in_family"] = sorted(p for p in members[x["family"]] if p != pin)
    return info


def read_ids(path):
    """The dataset's own word numbers, used as a second opinion on spelling."""
    out = {}
    if path.exists():
        with open(path, encoding="utf-8-sig") as f:
            for line in f:
                head = line.split(None, 1)
                if head and head[0] in NAMES:
                    cells = line.split()
                    try:
                        n = int(cells[4])
                        total, ids = int(cells[5 + n]), cells[6 + n:]
                    except (IndexError, ValueError):
                        continue
                    if len(ids) == total:
                        out[head[0]] = ids
    return out


def read_catalogue(path):
    out = {}
    if path.exists():
        csv.field_size_limit(1 << 24)
        with open(path, encoding="utf-8-sig", newline="") as f:
            for row in csv.DictReader(f):
                pin = (row.get("PIN") or "").strip()
                if pin in NAMES:
                    out[pin] = {k: (row.get(k) or "").strip() for k in CATALOGUE}
    return out


def write_table(path, header, rows):
    with open(path, "w", encoding="utf-8", newline="") as f:
        w = csv.writer(f, delimiter="\t", lineterminator="\n")
        w.writerow(header)
        w.writerows(rows)


# ---------------------------------------------------------------- self-check

def self_check():
    """Invented sentences with answers worked out by hand."""
    failed = []

    def want(name, got, expected):
        if got != expected:
            failed.append("%s: got %r, expected %r" % (name, got, expected))

    def words(text):
        return read_words([(1, text.split())])[0]

    def pair(x, y):
        return kind(words(x)[0], words(y)[0])

    want("code", pair("کتاب", "كتاب"), ("letter_code", ""))
    want("marks", pair("كِتاب", "كتاب"), ("marks", ""))
    want("carrier", pair("مسئول", "مسؤول"), ("spelling", ""))
    want("other word", pair("علم", "عالم"), ("word", ""))
    want("case", pair("كتاب", "كتابا"), ("ending", ""))
    want("person", pair("لك", "لكم"), ("ending", "person"))
    want("pointing", pair("ذلك", "ذلكم"), ("ending", ""))
    want("command", pair("اسمع", "اسمعوا"), ("ending", "possible"))
    want("clash", [vowels_clash("كُتب", "كَتب"), vowels_clash("كُتب", "كتب")],
         [True, False])

    H = words("يا علي اسمع ندائي من شطر السجن ثم اشكر ربك العزيز الحكيم")
    A = words("يا حسن اسمع ندائي من شطر السجن ثم اشكر ربكم العزيز الحكيم")
    B = words("يا علي اسمع نداءي من شطر السجن الأعظم و ثم اشكر ربك الحكيم")
    names = ["H", "A", "B"]
    a, b = study(H, A), study(H, B)
    want("first", [(x["kind"], x["address"], x["hub_n"], x["version_n"], x["firm"])
                   for x in a.rows],
         [("replaced", "called", 1, 1, "yes"), ("ending", "person", 1, 1, "yes")])
    want("second", [(x["kind"], x["hub_place"], x["version_place"]) for x in b.rows],
         [("spelling", "1:4", "1:4"), ("added", "", "1:8"), ("conjunction", "1:8", "1:10"),
          ("omitted", "1:11", "")])
    found = three_way(H, A, B, a.soft, b.soft, names)
    want("three", [(what, who) for what, who, _ in found],
         [("words", "A alone"), ("words", "B alone"), ("conjunction", "B alone"),
          ("ending", "A alone"), ("words", "B alone")])
    want("alone", alone_places(H, A, B, found, names),
         {"A": set(), "B": {("B", "1:8"), ("H", "1:11")}})
    return failed


# ---------------------------------------------------------------- main

def main():
    if len(sys.argv) not in (3, 4):
        sys.exit("usage: python3 -B check.py RAW OUT [CHOICE]")
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    if out.exists() and (not out.is_dir() or any(out.iterdir())):
        sys.exit("OUT must be new or empty")
    if len(sys.argv) == 4 and not all(
            (Path(sys.argv[3]) / name).is_file() for name in ("choice.json", "pilot.tsv")):
        sys.exit("CHOICE must hold choice.json and pilot.tsv")
    failed = self_check()
    if failed:
        sys.exit("self-check failed, nothing read\n" + "\n".join(failed))

    info, forms, ids = (read_records(raw / "records.csv"), read_forms(raw / "forms.tsv"),
                        read_ids(raw / "records.tsv"))
    texts, about, reasons = {}, {}, []
    for pin in NAMES:
        words, filled = read_words(forms[pin])
        numbered = len(ids.get(pin, ())) == filled > 0
        if numbered:
            for w in words:
                w.id = ids[pin][w.n]
        texts[pin] = words
        paragraphs = Counter(para for para, _ in forms[pin])
        about[pin] = dict(info.get(pin, {}), written_words=filled,
                          paragraphs=len(paragraphs), dataset_ids_usable=numbered,
                          repeated_paragraph_numbers=sorted(
                              p for p, n in paragraphs.items() if n > 1))
        if pin not in info or not words:
            reasons.append(pin + " is missing from records.csv or forms.tsv")

    H = [w for w in texts[HUB[0]] if w.para == HUB[1]]
    if not H:
        reasons.append("%s has no paragraph %d" % HUB)
    result = {
        "status": "", "reasons": reasons,
        "scope": "Description of one known case. It tests no hypothesis and opens no "
                 "other record's text.",
        "texts": about, "hub_paragraph_words": len(H),
        "families_distinct": len({x["family"] for x in info.values()}) == len(NAMES),
        "catalogue": read_catalogue(raw / "catalog.csv") or "not available"}

    changes, triples = [], []
    if not reasons:
        results = {}
        result["versions"] = {}
        for pin, named in VERSIONS:
            r = results[pin] = study(H, texts[pin])
            s = result["versions"][pin] = summary(H, texts[pin], r, named)
            changes += [[dict(x, version=pin)[c] for c in COLUMNS] for x in r.rows]
            if s["equal_words_in_named_paragraph"] < MIN_SAME:
                reasons.append("%s: too few equal words in paragraph %d" % (pin, named))
            if r.score < MIN_RATIO * r.reversed:
                reasons.append(pin + ": the match is not clear of the reversed text")
        A, B = texts[NAMES[1]], texts[NAMES[2]]
        found = three_way(H, A, B, results[NAMES[1]].soft, results[NAMES[2]].soft, NAMES)
        alone = alone_places(H, A, B, found, NAMES)
        counts = defaultdict(Counter)
        for what, who, spans in found:
            counts[what][who] += 1
            row = [what, who]
            for U, (lo, hi) in zip((H, A, B), spans):
                row += [span(U, lo, hi), hi - lo, show(U, lo, hi)]
            triples.append(row)
        result["three_way"] = {
            "places": {k: dict(sorted(v.items())) for k, v in sorted(counts.items())},
            "words_simply_added_or_omitted_alone": {k: len(v) for k, v in alone.items()}}
        result["comparison"] = (
            compare(Path(sys.argv[3]), H, texts, results, alone) if len(sys.argv) == 4
            else {"verdict": "NOT_REQUESTED"})
    result["status"] = "CANNOT_CHECK" if reasons else "CHECKED"

    out.mkdir(parents=True, exist_ok=True)
    write_table(out / "changes.tsv", COLUMNS, changes)
    header = ["kind", "pattern"]
    for pin in NAMES:
        header += [pin + "_place", pin + "_n", pin + "_words"]
    write_table(out / "threeway.tsv", header, triples)
    with open(out / "check.json", "w", encoding="utf-8") as f:
        json.dump(result, f, ensure_ascii=False, indent=2)
        f.write("\n")
    print(result["status"], result.get("comparison", {}).get("verdict", ""))


if __name__ == "__main__":
    main()
