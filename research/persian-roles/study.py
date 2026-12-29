"""Prepare the Persian "who acts on whom" test described in next.md.

    python3 -B study.py RAW OUT

Preparation only: this reads no answers and scores no reader. Notes are in notes.md.
Python 3.9 standard library, offline, no other processes.

Optional files in RAW:
    used-paragraphs.tsv   pin TAB paragraph, the paragraphs shown on earlier cards
    role-marks.tsv        OUT/private/screen.tsv from a first run, with decisions filled in
"""
import csv
import hashlib
import json
import math
import sys
import unicodedata
from collections import Counter, defaultdict
from functools import lru_cache
from pathlib import Path

TAG = "role-order-v1"
CAP = 1500                # occurrences examined, from next.md
SIZES = (40, 35, 30)      # permitted final sizes, from next.md
WIDE = 12                 # words on a card
HEADER = "pin family panel lang split words paragraphs unknown".split()
PLANNED_CUTOFFS = {40: [37, 5], 35: [33, 5], 30: [28, 4]}

# ---------------------------------------------------------------- spelling

LETTERS = str.maketrans({"ي": "ی", "ى": "ی", "ئ": "ی", "ك": "ک", "أ": "ا", "إ": "ا",
                         "آ": "ا", "ٱ": "ا", "ؤ": "و", "ة": "ه", "ۀ": "ه", "ە": "ه"})
STOPS = set(".؟?!؛;:۔")


@lru_cache(maxsize=None)
def norm(word):
    """Search spelling only. Cards always show the written form."""
    word = unicodedata.normalize("NFKC", word).translate(LETTERS)
    return "".join(c for c in word if unicodedata.category(c)[0] == "L" and c != "ـ")


def listed(text):
    return [norm(w) for w in text.split()]


def stops(word):
    return word.strip().rstrip("»”\")]")[-1:] in STOPS


def punctuated(word):
    return any(unicodedata.category(c)[0] == "P" for c in word)


# ---------------------------------------------------------------- word lists
# These only decide which passages the program dares to propose. A passage they
# miss is "unresolved" and goes to a person. It is never rejected for that.

RA = norm("را")
JOIN = set(listed("و پس ولی ولکن لکن بلکه اما زیرا لهذا باری"))
SUBORDINATE = set(listed("که اگر چون چنانچه چنانکه هرگاه تا وقتی اینکه آنکه آنچه هرچه چه آیا کاش"))
PREPOSITION = set(listed("در از به با بر برای بدون بی جز پیش نزد نزدیک میان بین سوی بسوی زیر "
                         "من الی علی فی عن"))
POINTING = set(listed("این آن"))
PRONOUN = set(listed("او وی ایشان آنها اینها ما شما تو خود خویش یکدیگر"))
BETWEEN = [tuple(listed(x)) for x in (
    "نیز", "هم", "همیشه", "همواره", "پیوسته", "هرگز", "امروز", "الیوم", "اکنون", "هنوز",
    "البته", "ابداً", "دائماً", "لازال", "بالمره", "فوراً", "ناگاه", "ناگهان", "آنگاه",
    "فی الحقیقه", "فی الفور", "بار دیگر", "آن شب", "آن روز", "در این ایام", "در این یوم",
    "در این حین", "در آن حین", "در آن یوم", "در هر حین", "در هر آن", "در جمیع احیان",
    "در کل احیان", "در جمیع احوال", "به هیچ وجه", "بهیچ وجه")]
NAMES = set(listed(
    "الله خدا خداوند حق رب رحمن یزدان پروردگار محبوب مقصود معبود مظلوم قلم جمال مظهر مظاهر "
    "رسول نبی انبیا انبیاء پیغمبر محمد علی حسین حسن عیسی مسیح موسی ابراهیم نوح یوسف روح "
    "حضرت جناب آقا میرزا ملا شیخ سید حاجی سلطان عبد بنده غصن ورقه امه نقطه"))

LIGHT_PAST = "نمود فرمود کرد ساخت گردانید گرداند داشت"
LIGHT_PRESENT = "نمای فرمای کن ساز گردان دار"
PAST = LIGHT_PAST + (" آورد خواند دانست شناخت گرفت گذاشت گذارد رساند رسانید کشید سوخت پوشاند"
                     " پوشانید افکند شکست راند دید جست خواست پرورد ربود فریفت آزمود ستود گشود"
                     " زدود شمرد برد زد یافت پذیرفت نگاشت کشت بست نوشت شنید پسندید برداشت رهانید")
PRESENT = LIGHT_PRESENT + (" آور خوان دان شناس گیر گذار رسان کش سوز پوشان افکن شکن ران بین جوی"
                           " خواه پرور ربای فریب آزمای ستای گشای زدای شمار بر زن یاب پذیر نگار"
                           " بند نویس شنو پسند رهان")


def finite(past, present):
    """Third-person forms, singular and plural, with common prefixes."""
    bases = [p + e for p in listed(past) for e in ("", "ند", "هاند", "هاست")]
    bases += [p + e for p in listed(present) for e in ("د", "ند")]
    out = set()
    for b in bases:
        out.update(x + b for x in ("", "ن", "ب", "می", "نمی", "همی"))
        if b[0] == "ا":
            out.update(x + b for x in ("نی", "بی"))
    return out


LIGHT = finite(LIGHT_PAST, LIGHT_PRESENT)
TRANSITIVE = finite(PAST, PRESENT)
# داد, بخشید and گفت are here because را with them often means "to".
OTHER = finite("شد بود گشت گردید آمد رسید رفت گفت ماند داد بخشید افتاد",
               "شو باش گرد آی رس رو گوی ده بخش افت")
OTHER |= set(listed("است نیست نیستند هست هستند اند"))
FINITE = TRANSITIVE | OTHER
PAST_STEMS = set(listed(PAST))
PARTICIPLE = {x + p + "ه" for p in PAST_STEMS for x in ("", "ن")}
PERFECT = set(listed("است اند بود بودند باشد باشند"))
FUTURE = set(listed("خواهد خواهند نخواهد نخواهند"))


def verb_at(n, j):
    """(last index, base form) for a listed finite verb at j; base None if unsuitable."""
    w, after = n[j], (n[j + 1] if j + 1 < len(n) else "")
    if w in ("می", "نمی", "همی") and w + after in TRANSITIVE:
        return j + 1, w + after
    if w in FUTURE and after in PAST_STEMS:
        return j + 1, after
    if w in FUTURE and after in OTHER:
        return j + 1, None
    if w in PARTICIPLE and after in PERFECT:
        return j + 1, w[:-1]
    if w in TRANSITIVE:
        return j, w
    if w in OTHER:
        return j, None
    return None


def between_at(n, i):
    """Length of the longest listed adverbial starting at i, or 0."""
    return max((len(t) for t in BETWEEN if tuple(n[i:i + len(t)]) == t), default=0)


# ---------------------------------------------------------------- screening

def screen(words, n, r):
    """Return (status, reason, parse) for the را at index r.

    "rejected" is used only where no card could satisfy rule 4.
    """
    def unresolved(reason):
        return "unresolved", reason, None

    if r == 0:
        return "rejected", "nothing_before_ra", None
    fits = [s for s in range(max(0, r - 10), r) if s + WIDE <= len(n)]
    if not fits:
        return "rejected", "under_12_words_to_paragraph_end", None
    fits = [s for s in fits if n[s:s + WIDE].count(RA) == 1]
    if not fits:
        return "rejected", "second_ra_in_every_window", None

    # Clause start: paragraph start, or after a sentence stop or a listed finite verb.
    s = r
    while s > 0 and r - s < 12 and not (n[s - 1] in FINITE or stops(words[s - 1])):
        s -= 1
    while s < r and n[s] in JOIN:
        s += 1
    if s == r:
        return unresolved("clause_start_unclear")
    if n[s] in SUBORDINATE:
        return unresolved("subordinate_clause")
    if s not in fits:
        return unresolved("no_card_from_apparent_clause_start")

    hit, v = None, r + 1
    while v < s + WIDE:
        if n[v] in JOIN or n[v] in SUBORDINATE:
            return unresolved("clause_breaks_before_verb")
        hit = verb_at(n, v)
        if hit:
            break
        if stops(words[v]) or n[v] in PARTICIPLE:
            return unresolved("clause_breaks_before_verb")
        v += 1
    if not hit or hit[0] >= s + WIDE:
        return unresolved("no_listed_verb_in_card")
    last, base = hit
    if base is None:
        return unresolved("verb_not_in_transitive_list")

    # "praise made" needs its noun, or the question on the card means nothing.
    act = v
    if base in LIGHT:
        if v - 1 == r or n[v - 1] in PREPOSITION or between_at(n, v - 1):
            return unresolved("light_verb_without_its_noun")
        act = v - 1

    first = next((i for i in range(s, r) if between_at(n, i)), None)
    if first is not None:                       # doer, adverbial, object, را
        d0, d1, o0 = s, first - 1, first
        while o0 < r and between_at(n, o0):
            o0 += between_at(n, o0)
    else:                                       # object, را, adverbial, doer
        o0, d0 = s, r + 1
        while d0 < act and between_at(n, d0):
            d0 += between_at(n, d0)
        if d0 == r + 1:
            return unresolved("no_listed_word_between_phrases")
        d1 = next((i for i in range(d0, act) if n[i] in PREPOSITION), act) - 1

    for a, b in ((d0, d1), (o0, r - 1)):
        if not 1 <= b - a + 1 <= 3:
            return unresolved("phrase_not_one_to_three_words")
        phrase = n[a:b + 1]
        if (any(not w or w in JOIN or w in SUBORDINATE or w in PREPOSITION or w in PRONOUN
                for w in phrase)
                or any(w in POINTING for w in phrase[1:])
                or (len(phrase) == 1 and phrase[0] in POINTING)
                or any(punctuated(w) for w in words[a:b + 1])):
            return unresolved("phrase_boundary_unclear")
        if any(w in NAMES for w in phrase):
            return unresolved("possible_person_or_sacred_name")
    return "proposed", "", {"card": s, "d0": d0, "d1": d1, "o0": o0,
                            "act": act, "v0": v, "v1": last}


# Parse keys (index from 0) and their columns in the worksheet (numbered from 1).
PLACES = [("card", "card_start"), ("d0", "doer_start"), ("d1", "doer_end"),
          ("o0", "object_start"), ("act", "action_start"),
          ("v0", "verb_start"), ("v1", "verb_end")]


def problem(words, r, p):
    """Structural rules that a marked passage must meet, whoever marked it."""
    c, d0, d1, o0, act, v0, v1 = (p[k] for k, _ in PLACES)
    n = [norm(w) for w in words]
    card = n[max(c, 0):c + WIDE]
    if d0 < o0:
        apart = c <= d0 and d1 + 1 < o0
    else:
        apart = d0 > r + 1
    rules = [
        ("card is not twelve words", c >= 0 and len(card) == WIDE),
        ("card needs exactly one ra, after the object", card.count(RA) == 1 and c <= o0 < r),
        ("a phrase is not one to three words", 1 <= d1 - d0 + 1 <= 3 and 1 <= r - o0 <= 3),
        ("no word between the phrases", apart),
        ("verb does not follow both phrases within the card",
         max(r, d1) < act <= v0 <= v1 < c + WIDE),
        ("the two phrases are the same", n[d0:d1 + 1] != n[o0:r]),
    ]
    return "; ".join(name for name, ok in rules if not ok)


def arrange(words, r, p):
    """The original card and its five forms, as in the table in next.md."""
    c, d0, d1, o0 = p["card"], p["d0"], p["d1"], p["o0"]
    end = c + WIDE
    doer, obj, ra = words[d0:d1 + 1], words[o0:r], [words[r]]
    if d0 < o0:
        pre, mid, tail = words[c:d0], words[d1 + 1:o0], words[r + 1:end]
    else:
        pre, mid, tail = words[c:o0], words[r + 1:d0], words[d1 + 1:end]
    return words[c:end], {
        1: pre + doer + mid + obj + ra + tail,
        2: pre + obj + ra + mid + doer + tail,
        3: pre + obj + mid + doer + ra + tail,
        4: pre + doer + ra + mid + obj + tail,
        5: pre + ra + doer + mid + obj + tail,
    }


# The composed example in next.md. It is not a quotation and is never used as an item.
EXAMPLE = {
    1: "میزبان آن شب نیز میهمان را پیش همه یاران به نیکی ستود",
    2: "میهمان را آن شب نیز میزبان پیش همه یاران به نیکی ستود",
    3: "میهمان آن شب نیز میزبان را پیش همه یاران به نیکی ستود",
    4: "میزبان را آن شب نیز میهمان پیش همه یاران به نیکی ستود",
    5: "را میزبان آن شب نیز میهمان پیش همه یاران به نیکی ستود",
}


def example_works():
    table = {k: v.split() for k, v in EXAMPLE.items()}
    for form in (1, 2):
        words = table[form]
        r = words.index("را")
        status, _, parse = screen(words, [norm(w) for w in words], r)
        if status != "proposed" or problem(words, r, parse):
            return False
        if arrange(words, r, parse)[1] != table:
            return False
    return True


# ---------------------------------------------------------------- files

def digest(*parts):
    return hashlib.sha256("/".join([TAG] + [str(p) for p in parts]).encode("utf-8")).hexdigest()


def paragraphs(path):
    with open(path, encoding="utf-8-sig", newline="\n") as f:
        for line in f:
            cells = line.rstrip("\r\n").split("\t")
            words = cells[2:]
            while words and not words[-1].strip():
                words.pop()
            if words:
                yield cells[0], int(cells[1]), words


def read_records(path):
    with open(path, encoding="utf-8-sig", newline="") as f:
        reader = csv.DictReader(f)
        missing = [h for h in HEADER if h not in (reader.fieldnames or [])]
        if missing:
            raise SystemExit("records.csv lacks: " + ", ".join(missing))
        return {row["pin"]: row for row in reader}


def indexed_totals(path):
    """Token totals in records.tsv, and the number of lines that do not add up."""
    totals, bad = {}, 0
    with open(path, encoding="utf-8-sig") as f:
        for line in f:
            x = line.split()
            if not x:
                continue
            try:
                n = int(x[4])
                total = int(x[5 + n])
                if len(x) != 6 + n + total or (n and int(x[4 + n]) != total):
                    bad += 1
                totals[x[0]] = total
            except (ValueError, IndexError):
                bad += 1
    return totals, bad


def read_used(path):
    if not path.exists():
        return None
    with open(path, encoding="utf-8-sig") as f:
        rows = [line.split("\t") for line in f if line.strip()]
    return {(row[0].strip(), int(row[1])) for row in rows}


def read_marks(path):
    if not path.exists():
        return None
    marks = {}
    with open(path, encoding="utf-8-sig", newline="") as f:
        for row in csv.DictReader(f, delimiter="\t"):
            decision = (row["decision"] or "").strip()
            key = (row["pin"], int(row["paragraph"]), int(row["ra_word"]))
            if decision.lower() == "accept":
                marks[key] = "proposed", "", {k: int(row[col]) - 1 for k, col in PLACES}
            elif decision:
                marks[key] = "rejected", decision, None
    return marks


def write(path, text):
    path.parent.mkdir(parents=True, exist_ok=True)
    path.write_text(text, encoding="utf-8")


def write_table(path, header, rows):
    path.parent.mkdir(parents=True, exist_ok=True)
    with open(path, "w", encoding="utf-8", newline="") as f:
        out = csv.writer(f, delimiter="\t", lineterminator="\n")
        out.writerow(header)
        out.writerows(rows)


# ---------------------------------------------------------------- selection

def choose(top, marks, text, records):
    """Work down the hash order. Returns every row's outcome and the chosen items."""
    rows, chosen, families = [], [], set()
    for rank, (code, pin, par, r, status, reason, parse) in enumerate(top, 1):
        if marks is not None and status != "rejected":
            status, reason, parse = marks.get((pin, par, r + 1), ("undecided", "", None))
        if status == "proposed":
            fault = problem(text[pin, par], r, parse)
            if fault:
                status, reason = "invalid", fault
        family = records[pin]["family"]
        if len(chosen) == SIZES[0]:
            if marks is not None:
                status, reason = "not_reached", ""
            elif status == "proposed":
                status = "reserve"
        elif status == "proposed":
            if family in families:
                status, reason = "held", "family_already_used"
            else:
                families.add(family)
                status = "chosen"
                chosen.append({"rank": rank, "id": code, "pin": pin, "family": family,
                               "panel": records[pin]["panel"], "split": records[pin]["split"],
                               "paragraph": par, "r": r, "parse": parse})
        start = parse["card"] + 1 if parse else ""
        rows.append([rank, code, pin, family, records[pin]["panel"], par, r + 1,
                     status, reason, start])
    return rows, chosen


def grams(words, r, p):
    """Four-word runs of the card that contain the whole verb or a whole phrase."""
    spans = [(p["d0"], p["d1"]), (p["o0"], r - 1), (p["v0"], p["v1"])]
    return {tuple(norm(w) for w in words[a:a + 4])
            for a in range(p["card"], p["card"] + WIDE - 3)
            if any(x >= a and y < a + 4 for x, y in spans)}


def complete(items, text, forms_path, records):
    """Add wording, distance and recurrence to each item."""
    wanted = set()
    for it in items:
        words, r, p = text[it["pin"], it["paragraph"]], it["r"], it["parse"]
        it["original"], it["forms"] = arrange(words, r, p)
        it["original_form"] = 1 if p["d0"] < p["o0"] else 2
        it["doer"] = " ".join(words[p["d0"]:p["d1"] + 1])
        it["object"] = " ".join(words[p["o0"]:r])
        it["action"] = " ".join(words[p["act"]:p["v1"] + 1])
        first_end = p["d1"] if p["d0"] < p["o0"] else r - 1
        it["words_to_verb"] = p["v0"] - first_end - 1
        it["distance"] = ("near" if it["words_to_verb"] <= 4
                          else "far" if it["words_to_verb"] >= 7 else "middle")
        end = p["card"] + WIDE
        it["next"] = words[end:end + 15]
        it["grams"] = grams(words, r, p)
        wanted |= it["grams"]
    seen = defaultdict(set)
    if wanted:
        for pin, _, words in paragraphs(forms_path):
            n = [norm(w) for w in words]
            family = records[pin]["family"] if pin in records else pin
            for g in zip(n, n[1:], n[2:], n[3:]):
                if g in wanted:
                    seen[g].add(family)
    for it in items:
        it["other_families"] = max(len(seen[g] - {it["family"]}) for g in it.pop("grams"))
        it["recurring"] = it["other_families"] >= 3


# ---------------------------------------------------------------- packets

PROMPT = """Read the twelve words exactly as written. They may stop before the sentence ends. \
Do not repair them or rely on a source you recognize.

1. Do they read as connected Persian? Y, U or N.
2. Who or what performs the marked action? (a), (b) or (c).

Answer every card on its own line: card number, answer to 1, answer to 2.
"""
RECALL = """Each card shows twelve words from a published text. Write the next three words \
exactly as they appear in that text. If you do not know them, write "unknown".
"""


def make_packets(items, folder):
    """Item i (from 1) appears in packet k as form ((i + k) mod 5) + 1."""
    key = []
    for k in range(5):
        cards = []
        for i, it in enumerate(items, 1):
            form = (i + k) % 5 + 1
            options = [it["doer"], it["object"]]
            right = 2 if form == 5 else 0 if form in (1, 2) else 1
            if int(digest("answers", k, it["id"]), 16) % 2:
                options.reverse()
                right = right if right == 2 else 1 - right
            cards.append((digest("cards", k, it["id"]), i, form, options, "abc"[right]))
        cards.sort()
        parts = [PROMPT]
        for number, (_, i, form, options, answer) in enumerate(cards, 1):
            it = items[i - 1]
            parts.append("## Card %d\n\n%s\n\nMarked action: %s\n\n- (a) %s\n- (b) %s\n"
                         "- (c) The words as written do not settle it.\n"
                         % (number, " ".join(it["forms"][form]), it["action"],
                            options[0], options[1]))
            key.append({"packet": k, "card": number, "item": i, "form": form, "answer": answer,
                        "altered": form != it["original_form"]})
        write(folder / ("packet-%d.md" % k), "\n".join(parts))
    return key


def make_recall(items, out):
    """Original cards for the later recall session, and the words withheld from it."""
    ready = sorted((it for it in items if len(it["next"]) >= 3),
                   key=lambda it: digest("recall", it["id"]))
    parts, withheld = [RECALL], []
    for number, it in enumerate(ready, 1):
        it["recall_card"] = number
        parts.append("## Card %d\n\n%s\n" % (number, " ".join(it["original"])))
        withheld.append([number, " ".join(it["next"][:3]), " ".join(it["next"][3:])])
    write(out / "after-reading" / "recall.md", "\n".join(parts))
    write_table(out / "withheld" / "continuation.tsv",
                ["recall_card", "next_three_words", "up_to_twelve_more"], withheld)
    return len(ready)


def make_worksheet(top, text, out):
    rows = []
    for rank, (_, pin, par, r, status, reason, parse) in enumerate(top, 1):
        if status == "rejected":
            continue
        words = text[pin, par]
        numbered = " ".join("%d=%s" % (i + 1, words[i])
                            for i in range(max(0, r - 10), min(len(words), r + 11)))
        places = [parse[k] + 1 if parse else "" for k, _ in PLACES]
        rows.append([rank, pin, par, r + 1, status, reason, ""] + places
                    + [numbered, " ".join(words[max(0, r - 25):r + 26])])
    write_table(out / "private" / "screen.tsv",
                ["order", "pin", "paragraph", "ra_word", "machine_status", "machine_reason",
                 "decision"] + [col for _, col in PLACES] + ["numbered_words", "context"], rows)


# ---------------------------------------------------------------- report

def upper_tail(n, k, p):
    return sum(math.comb(n, x) * p ** x * (1 - p) ** (n - x) for x in range(k, n + 1))


def cutoffs(n):
    """[least count called adequate, greatest count called no evidence]"""
    high = next(k for k in range(n + 1) if upper_tail(n, k, 0.8) < 0.05)
    low = next(k for k in range(n + 1) if upper_tail(n, k, 1 / 16) < 0.05) - 1
    return [high, low]


def file_hash(path):
    return hashlib.sha256(path.read_bytes()).hexdigest()


def main(raw, out):
    if out.exists() and any(out.iterdir()):
        raise SystemExit("OUT must be new or empty: %s" % out)
    out.mkdir(parents=True, exist_ok=True)
    forms_path = raw / "forms.tsv"
    records = read_records(raw / "records.csv")
    used = read_used(raw / "used-paragraphs.tsv")
    marks = read_marks(raw / "role-marks.tsv")
    pool = {pin for pin, row in records.items()
            if row["lang"] == "fa" and row["panel"] in ("BH", "BB")}

    # Pass 1: count everything and list every standalone را in the pool.
    tokens, paras, odd, pool_words = Counter(), Counter(), Counter(), Counter()
    last, found = {}, []
    for pin, par, words in paragraphs(forms_path):
        tokens[pin] += len(words)
        paras[pin] += 1
        odd["blank_cells"] += sum(1 for w in words if not w.strip())
        odd["paragraphs_out_of_order"] += par <= last.get(pin, 0)
        last[pin] = par
        if pin not in pool:
            odd["paragraphs_without_a_record"] += pin not in records
            continue
        if used and (pin, par) in used:
            odd["earlier_card_paragraphs_left_out"] += 1
            continue
        pool_words[records[pin]["panel"]] += len(words)
        n = [norm(w) for w in words]
        for r, w in enumerate(n):
            if w == RA:
                found.append((digest(pin, par, r + 1), pin, par, r) + screen(words, n, r))
    found.sort(key=lambda x: x[:4])
    top = found[:CAP]

    # Pass 2: fetch the text of the occurrences examined.
    need = {(x[1], x[2]) for x in top}
    text = {(pin, par): words for pin, par, words in paragraphs(forms_path)
            if (pin, par) in need}

    rows, chosen = choose(top, marks, text, records)
    draft = marks is None
    size = len(chosen) if draft else next((s for s in SIZES if len(chosen) >= s), 0)
    items = chosen[:size]
    for it in chosen[size:]:
        rows[it["rank"] - 1][7] = "accepted_not_used"

    # Pass 3: how often the chosen wording recurs in other families.
    complete(items, text, forms_path, records)

    write_table(out / "coordinates.tsv",
                ["order", "sha256", "pin", "family", "panel", "paragraph", "ra_word",
                 "status", "reason", "card_start"], rows)
    key, recall = [], 0
    if items:
        key = make_packets(items, out / ("packets-draft" if draft else "packets"))
        recall = make_recall(items, out)
        shown = []
        for i, it in enumerate(items, 1):
            places = {col: it["parse"][k] + 1 for k, col in PLACES}
            entry = {"item": i, "ra_word": it["r"] + 1, "positions": places}
            entry.update({k: v for k, v in it.items() if k not in ("r", "parse", "next", "forms")})
            entry["original"] = " ".join(it["original"])
            entry["forms"] = {str(f): " ".join(w) for f, w in it["forms"].items()}
            shown.append(entry)
        write(out / "private" / "key.json",
              json.dumps({"items": shown, "cards": key}, ensure_ascii=False, indent=1) + "\n")
    if draft:
        make_worksheet(top, text, out)

    checks = []

    def check(name, observed, expected, ok=None):
        checks.append({"name": name, "observed": observed, "expected": expected,
                       "pass": observed == expected if ok is None else ok})

    totals, bad = indexed_totals(raw / "records.tsv")
    check("worked example in next.md gives its five forms", example_works(), True)
    check("cut-offs recomputed exactly match next.md",
          {str(s): cutoffs(s) for s in SIZES}, {str(s): PLANNED_CUTOFFS[s] for s in SIZES})
    check("records whose words differ between records.csv and forms.tsv",
          sum(int(row["words"]) != tokens[pin] for pin, row in records.items()), 0)
    check("records whose paragraphs differ between records.csv and forms.tsv",
          sum(int(row["paragraphs"]) != paras[pin] for pin, row in records.items()), 0)
    check("records whose words differ between records.tsv and forms.tsv",
          sum(totals.get(pin, 0) != tokens[pin] for pin in records), 0)
    check("lines in records.tsv that do not add up", bad, 0)
    for name in ("blank_cells", "paragraphs_out_of_order", "paragraphs_without_a_record"):
        check(name, odd[name], 0)
    check("list of paragraphs used on earlier cards was supplied", used is not None, True)
    check("every examined occurrence has an outcome", len(rows), min(CAP, len(found)))
    check("marked passages that break a structural rule",
          sum(row[7] == "invalid" for row in rows), 0)
    if draft:
        check("draft passages within the supported range", len(items), "24 to 40",
              24 <= len(items) <= 40)
    else:
        check("undecided occurrences before the stopping point",
              sum(row[7] == "undecided" for row in rows), 0)
        listed_keys = {(x[1], x[2], x[3] + 1) for x in top}
        check("human decisions that match no listed occurrence",
              sum(k not in listed_keys for k in marks), 0)
        check("accepted passages reach the planned minimum", len(chosen), "30 or more",
              len(chosen) >= SIZES[-1])
    if items:
        check("each form uses exactly the card's twelve words",
              all(len(f) == WIDE and sorted(f) == sorted(it["original"])
                  for it in items for f in it["forms"].values()), True)
        check("the author's wording is form 1 or form 2",
              all(it["forms"][it["original_form"]] == it["original"] for it in items), True)
        check("the five forms of each item differ",
              all(len({tuple(f) for f in it["forms"].values()}) == 5 for it in items), True)
        everyone = set(range(1, len(items) + 1))
        check("each packet holds each item once",
              all(sorted(c["item"] for c in key if c["packet"] == k) == sorted(everyone)
                  for k in range(5)), True)
        check("each item appears once in each form",
              all(sorted(c["form"] for c in key if c["item"] == i) == [1, 2, 3, 4, 5]
                  for i in everyone), True)
        check("source families among the items", len({it["family"] for it in items}), len(items))
        check("different cards among the items",
              len({tuple(norm(w) for w in it["original"]) for it in items}), len(items))

    if draft:
        outcome = "draft: machine proposals only, no item accepted"
    elif items:
        outcome = "%d marked items, ready for the two-person check" % len(items)
    else:
        outcome = "not feasible under next.md: fewer than 30 accepted items, no packets written"
    inputs = [p for p in (raw / name for name in ("records.csv", "forms.tsv", "records.tsv",
                                                  "used-paragraphs.tsv", "role-marks.tsv"))
              if p.exists()]
    summary = {
        "plan": "next.md",
        "outcome": outcome,
        "failed_checks": [c["name"] for c in checks if not c["pass"]],
        "checks": checks,
        "still_needs_people": [
            "all eight rules in next.md, for every passage not rejected by the program",
            "two readers of classical Persian, working apart, on all five forms",
            "comparison with the earlier reports named in next.md",
        ],
        "coverage": {
            "records": len(records),
            "pool_records": dict(Counter(records[p]["panel"] for p in pool)),
            "pool_words": dict(pool_words),
            "earlier_card_paragraphs_left_out": odd["earlier_card_paragraphs_left_out"],
            "ra_in_pool": len(found),
            "ra_examined": len(top),
            "examined_by_panel": dict(Counter(row[4] for row in rows)),
            "examined_by_status": dict(Counter(row[7] for row in rows)),
            "examined_by_reason": dict(Counter(row[8] for row in rows if row[8])),
            "machine_status_whole_list": dict(Counter(x[4] for x in found)),
            "machine_reason_whole_list": dict(Counter(x[5] for x in found if x[5])),
        },
        "items": {
            "number": len(items),
            "by_panel": dict(Counter(it["panel"] for it in items)),
            "original_form": dict(Counter(str(it["original_form"]) for it in items)),
            "distance": dict(Counter(it["distance"] for it in items)),
            "recurring": sum(it["recurring"] for it in items),
            "with_three_words_to_recall": recall,
        },
        "sha256_inputs": {p.name: file_hash(p) for p in inputs},
        "sha256_program": file_hash(Path(__file__)),
        "sha256_outputs": {p.relative_to(out).as_posix(): file_hash(p)
                           for p in sorted(out.rglob("*")) if p.is_file()},
    }
    write(out / "summary.json", json.dumps(summary, ensure_ascii=False, indent=1) + "\n")


if __name__ == "__main__":
    if len(sys.argv) != 3:
        raise SystemExit("usage: python3 -B study.py RAW OUT")
    main(Path(sys.argv[1]), Path(sys.argv[2]))
