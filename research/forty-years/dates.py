#!/usr/bin/env python3
"""Does "N years" in Bahá'u'lláh's letters keep time with the catalogue dates?

Usage: python3 -B dates.py RAW OUT

Python 3.9 standard library only. No network and no subprocesses.
The rules are explained in dates.md and were fixed before any data were seen.
OUT receives coordinates, counts and short catalogue metadata, never source text.
"""
import csv
import html
import json
import math
import random
import re
import sys
import unicodedata
from collections import Counter, defaultdict
from datetime import date, timedelta
from itertools import groupby
from pathlib import Path
from statistics import median, median_low

TARGET = "BH00383"
WINDOW = 30            # words on each side used to judge the subject
RUN = 8                # shared words that make two passages one source
SHUFFLES = 4999
SEED = 20261224
LUNAR = 354.36667 / 365.2425
SOLAR = 1.0
MIN_UNITS, MIN_FORTY, MIN_OTHER, MIN_NUMBERS = 12, 5, 4, 3
MIN_HALF_WIDTH = 3.0   # years; no reported range may be narrower on either side


# ---------------------------------------------------------------- calendar

def hijri(y, m, d):
    """Tabular (civil) Islamic date to Gregorian. Can differ from sighting by a day or so."""
    return date.fromordinal(
        d + (59 * (m - 1) + 1) // 2 + (y - 1) * 354 + (3 + 11 * y) // 30 + 227014)


def dec(d):
    first = date(d.year, 1, 1)
    return d.year + (d - first).days / (date(d.year + 1, 1, 1) - first).days


DEATH = date(1892, 5, 29)
EARLIEST_FORTY = hijri(1295, 5, 5)   # 35 lunar years after 5 Jumádá I 1260

# From general knowledge, not from the study files. Check before citing.
EVENTS = [
    ("bab_declaration", (1260, 5, 5)),
    ("shah_accession_approx", (1264, 10, 6)),
    ("bab_execution", (1266, 8, 28)),
    ("attempt_on_shah", (1268, 10, 28)),
    ("arrival_baghdad", (1269, 6, 28)),
    ("ridvan_declaration", (1279, 11, 3)),
    ("arrival_akka", (1285, 5, 12)),
]
EVENT_POINTS = [(name, dec(hijri(*ymd))) for name, ymd in EVENTS]


def mark(ymd, years, calendar):
    if calendar == "lunar":
        return hijri(ymd[0] + years, ymd[1], ymd[2])
    d = hijri(*ymd)
    return d.replace(year=d.year + years)


# ------------------------------------------------------------------- words

LETTERS = str.maketrans({
    "ي": "ی", "ى": "ی", "ئ": "ی", "ك": "ک", "ة": "ه", "ۀ": "ه", "ۃ": "ه",
    "ہ": "ه", "ھ": "ه", "ە": "ه", "أ": "ا", "إ": "ا", "آ": "ا", "ٱ": "ا",
    "ؤ": "و", "ء": None, "ـ": None,
})
CACHE = {}


def words(token):
    """Search spelling of one written token; a joined token can give several words."""
    if token in CACHE:
        return CACHE[token]
    text = unicodedata.normalize("NFKC", token)
    kept = []
    for c in text:
        kind = unicodedata.category(c)
        if kind in ("Mn", "Me"):
            continue
        if kind == "Cf":
            if c == "‌":
                kept.append(" ")
            continue
        kept.append(c)
    result = tuple(re.findall(r"[^\W_]+", "".join(kept).translate(LETTERS)))
    CACHE[token] = result
    return result


def wordlist(text):
    return [w for t in text.split() for w in words(t)]


def table(pairs):
    return {words(k)[0]: v for k, v in pairs.items()}


UNITS_FA = table({"یک": 1, "دو": 2, "سه": 3, "چهار": 4, "پنج": 5, "شش": 6,
                  "هفت": 7, "هشت": 8, "نه": 9})
UNITS_AR = table({"احدی": 1, "احد": 1, "اثنتین": 2, "اثنین": 2, "ثلاث": 3, "ثلث": 3,
                  "اربع": 4, "خمس": 5, "ست": 6, "سبع": 7, "ثمان": 8, "ثمانی": 8,
                  "تسع": 9})
TEENS = table({"ده": 10, "یازده": 11, "دوازده": 12, "سیزده": 13, "چهارده": 14,
               "پانزده": 15, "شانزده": 16, "هفده": 17, "هجده": 18, "هیجده": 18,
               "نوزده": 19})
TENS_FA = table({"بیست": 20, "سی": 30, "چهل": 40, "پنجاه": 50, "شصت": 60})
TENS_AR = table({"عشرین": 20, "عشرون": 20, "ثلاثین": 30, "ثلاثون": 30, "ثلثین": 30,
                 "ثلثون": 30, "اربعین": 40, "اربعون": 40, "خمسین": 50, "خمسون": 50,
                 "ستین": 60, "ستون": 60})
TEN_AR = set(wordlist("عشر عشره"))
BIG = set(wordlist("صد دویست سیصد هزار الف مائه مئه الاف"))
YEAR = set(wordlist("سنه سال عام عاما سنین سنوات اعوام"))
MONTH_WORDS = set(wordlist(
    "شهر محرم صفر ربیع جمادی رجب شعبان رمضان شوال ذی ذیقعده ذیحجه"))
NEARLY = set(wordlist("قریب قریبا قرب نزدیک تقریبا حدود"))
OVER = set(wordlist("ازید زیاده زیادتر بیش بیشتر متجاوز اکثر افزون"))
AGE = set(wordlist("عمر عمرش عمرم سن سنش بلغ بالغ"))
SCRIPTURE = set(wordlist("یتیهون تیه اسرائیل"))

VIOLENCE = set(wordlist("نزاع جدال فساد قتل قتال حرب محاربه مجادله جنگ سفک دماء فتنه "
                        "ضرب غارت نهب سیف سلاح اسلحه"))
PREVENT = set(wordlist("منع نهی ممنوع منهی نهینا منعنا نهیناهم منعناهم نهیناکم منعناکم "
                       "حرام حرمنا رفع مرتفع اجتناب"))
KING = set(wordlist("سلطان سلاطین ملوک پادشاه پادشاهان شاه شهریار"))
PROTECT = set(wordlist("حفظ حفاظت حراست محافظت محافظه صیانت حفظنا حفظناه حمایت محفوظ "
                       "مصون نجات"))

STEMS = {}


def stems(t):
    """The word with and without common one-letter prefixes and the article."""
    if t not in STEMS:
        found = {t}
        for prefixes in (("و", "ف"), ("ب", "ل", "ک")):
            for s in list(found):
                if len(s) > 3 and s[0] in prefixes:
                    found.add(s[1:])
        for s in list(found):
            if len(s) > 4 and s[:2] in ("ال", "لل"):
                found.add(s[2:])
        STEMS[t] = found
    return STEMS[t]


def tens(t):
    if t in TENS_FA:
        return TENS_FA[t]
    if t[:1] == "و" and t[1:] in TENS_FA:
        return TENS_FA[t[1:]]
    # "بسی" means "many", so a joined b- is not accepted before thirty.
    if t[:1] == "ب" and t[1:] in TENS_FA and TENS_FA[t[1:]] != 30:
        return TENS_FA[t[1:]]
    return None


def raw_number(w, j):
    i = j - 1
    if i < 0:
        return None
    t = w[i]
    if t.isdecimal():
        return int(t), i
    if t in TEN_AR:
        if i and w[i - 1] in UNITS_AR:
            return 10 + UNITS_AR[w[i - 1]], i - 1
        return 10, i
    if t in TEENS:
        return TEENS[t], i
    joined = t not in TENS_AR and t[:1] == "و" and t[1:] in TENS_AR
    arabic = t[1:] if joined else t
    if arabic in TENS_AR:
        k = i - 1
        if not joined and k >= 0 and w[k] == "و":
            joined, k = True, k - 1
        if joined and k >= 0 and w[k] in UNITS_AR:
            return TENS_AR[arabic] + UNITS_AR[w[k]], k
        return TENS_AR[arabic], i
    joined = t not in UNITS_FA and t[:1] == "و" and t[1:] in UNITS_FA
    unit = t[1:] if joined else t
    if unit in UNITS_FA:
        k = i - 1
        if not joined and k >= 0 and w[k] == "و":
            joined, k = True, k - 1
        if joined and k >= 0 and tens(w[k]):
            return tens(w[k]) + UNITS_FA[unit], k
        return None
    if tens(t):
        return tens(t), i
    return None


def number_before(w, j):
    """Number written directly before the year word at j, or None."""
    got = raw_number(w, j)
    if not got:
        return None
    n, start = got
    if not 10 <= n <= 60:
        return None
    if start:
        before = w[start - 1]
        if before in BIG or before in TEENS or tens(before):
            return None                      # 140, or "thirty, forty years"
        if before == "و" and start > 1 and w[start - 2] in BIG:
            return None
    return n, start


def find_statements(w):
    found = []
    for j, t in enumerate(w):
        if t not in YEAR:
            continue
        got = number_before(w, j)
        if not got:
            continue
        n, start = got
        following = w[j + 1] if j + 1 < len(w) else ""
        if following.isdecimal() or following in BIG:
            continue                         # "20, year 1300" is a date
        if w[start].isdecimal() and any(
                x in MONTH_WORDS for x in w[max(0, start - 4):start]):
            continue
        before, after = w[max(0, start - 3):start], w[j + 1:j + 3]
        if any(x in OVER for x in before + after):
            wording = "over"
        elif any(x in NEARLY for x in before):
            wording = "nearly"
        else:
            wording = "bare"
        use = "since"
        if any(x in AGE for x in w[max(0, start - 6):start] + w[j + 1:j + 4]):
            use = "age"
        elif any(x in SCRIPTURE for x in w[max(0, start - 12):j + 13]):
            use = "scripture"
        near = set()
        for x in w[max(0, start - WINDOW):j + 1 + WINDOW]:
            near |= stems(x)
        violence = bool(near & VIOLENCE and near & PREVENT)
        king = bool(near & KING and near & PROTECT)
        subject = ("both" if violence and king else "violence" if violence
                   else "king" if king else "none")
        runs = [tuple(w[k:k + RUN]) for k in range(max(0, j - RUN + 1), start + 1)
                if k + RUN <= len(w)]
        found.append({"start": start, "n": n, "wording": wording, "use": use,
                      "subject": subject, "runs": runs})
    return found


def written_year(w):
    """Latest four-digit Hijrí year written just after a year word, if any."""
    years = []
    for j, t in enumerate(w):
        if t in YEAR:
            for x in w[j + 1:j + 3]:
                if x.isdecimal() and 1260 <= int(x) <= 1309:
                    years.append(int(x))
    return max(years) if years else None


# --------------------------------------------------------- catalogue fields

TAG = re.compile(r"<[^>]*>")
DASHES = str.maketrans({c: "-" for c in "‐‑‒–—−"})
ONE_SIDED = re.compile(
    r"\b(?:bef|before|aft|after|ante|post|by|until|till|since|from|earliest|latest)\b|[<>]")
APPROX = re.compile(
    r"\b(?:c|ca|circa|abt|about|approx|approximately|prob|probably|poss|possibly|"
    r"perhaps|maybe)\b|\bca?\.?\s*(?=\d)|[~?≈]")
MONTHS = re.compile(
    r"\b(jan|feb|mar|apr|may|jun|jul|aug|sept|sep|oct|nov|dec)"
    r"(?:uary|ruary|ch|il|e|y|ust|tember|ober|ember)?\b")
MONTH_KEYS = ["jan", "feb", "mar", "apr", "may", "jun",
              "jul", "aug", "sep", "oct", "nov", "dec"]
CODEX = re.compile(r"(?<![\w.:#-])([A-Za-z]\w*)[.:#](?=\w)", re.ASCII)


def clean(value):
    value = html.unescape(TAG.sub(" ", value or ""))
    value = "".join(str(unicodedata.decimal(c)) if c.isdecimal() else c for c in value)
    return " ".join(value.split())


def codices(value):
    return set(CODEX.findall(html.unescape(TAG.sub(" ", value or ""))))


def year_span(y, last=None):
    return dec(date(y, 1, 1)), dec(date((last or y) + 1, 1, 1))


def month_span(y, m):
    end = date(y + 1, 1, 1) if m == 12 else date(y, m + 1, 1)
    return dec(date(y, m, 1)), dec(end)


def gregorian(text, years):
    y = years[0]
    if len(years) > 1:
        return ("range",) + year_span(y, years[-1])
    days = re.findall(r"%d-(\d\d)-(\d\d)(?!\d)" % y, text)
    if len(days) == 1:
        m, d = int(days[0][0]), int(days[0][1])
        if m == 0:
            return ("year",) + year_span(y)
        if d == 0:
            return ("month",) + month_span(y, m)
        day = date(y, m, d)
        return "day", dec(day), dec(day + timedelta(1))
    if not days:
        tail = re.search(r"%d\s?[-/]\s?(\d{1,2})(?!\d)" % y, text)
        if tail:
            digits = tail.group(1)
            v = int(digits)
            if len(digits) == 2 and 1 <= v <= 12:
                return ("month",) + month_span(y, v)
            last = (y // 100 * 100 if len(digits) == 2 else y // 10 * 10) + v
            if last <= y:
                raise ValueError("ambiguous ending")
            return ("range",) + year_span(y, last)
        names = {m[:3] for m in MONTHS.findall(text)}
        if len(names) == 1:
            return ("month",) + month_span(y, MONTH_KEYS.index(names.pop()) + 1)
    return ("year",) + year_span(y)


def hijri_dates(text, years):
    y, last = years[0], years[-1]
    if last > y:
        return "range", dec(hijri(y, 1, 1)), dec(hijri(last + 1, 1, 1))
    days = re.findall(r"%d-(\d\d)-(\d\d)(?!\d)" % y, text)
    if len(days) == 1:
        m, d = int(days[0][0]), int(days[0][1])
        if not (1 <= m <= 12 and 1 <= d <= 30):
            raise ValueError("not a Hijri date")
        day = hijri(y, m, d)
        return "day", dec(day - timedelta(1)), dec(day + timedelta(2))
    if re.search(r"%d\s?[-/]\s?\d" % y, text):
        raise ValueError("ambiguous ending")
    return "year", dec(hijri(y, 1, 1)), dec(hijri(y + 1, 1, 1))


def parse_date(raw):
    text = clean(raw).translate(DASHES)
    out = {"text": text[:40], "kind": "blank", "lo": None, "hi": None}
    text = text.lower()
    if not text:
        return out
    numbers = {int(x) for x in re.findall(r"(?<!\d)\d{4}(?!\d)", text)}
    greg = sorted(y for y in numbers if 1840 <= y <= 1899)
    hij = sorted(y for y in numbers if 1255 <= y <= 1312)
    if not numbers:
        out["kind"] = "unparsed"
    elif len(numbers) != len(greg) + len(hij):
        out["kind"] = "unclear"
    elif re.search(r"\d{3}0s", text):
        out["kind"] = "decade"
    elif ONE_SIDED.search(text):
        out["kind"] = "one_sided"
    else:
        try:
            kind, lo, hi = gregorian(text, greg) if greg else hijri_dates(text, hij)
        except ValueError:
            out["kind"] = "unclear"
            return out
        if greg and hij:
            if dec(hijri(hij[0], 1, 1)) >= hi or dec(hijri(hij[-1] + 1, 1, 1)) <= lo:
                out["kind"] = "conflict"
                return out
        if APPROX.search(text):
            kind, lo, hi = "approx", lo - 2, hi + 2
        limit = dec(DEATH + timedelta(1))
        if lo >= limit:
            out["kind"] = "after_death"
            return out
        out.update(kind=kind, lo=lo, hi=min(hi, limit))
    return out


def usable(d, mode):
    """Midpoint of the catalogue interval if this comparison may use it."""
    if not d or d["lo"] is None:
        return None
    allowed = {"strict": ("day", "month"), "main": ("day", "month", "year"),
               "loose": ("day", "month", "year", "range", "approx")}[mode]
    if d["kind"] not in allowed or d["hi"] - d["lo"] > 5.01:
        return None
    return (d["lo"] + d["hi"]) / 2


# --------------------------------------------------------------- comparison

def build_units(statements, dates, catalog, mode, scope, banned):
    """Join letters that share the sentence, or a date that was probably assigned together."""
    by_family = defaultdict(list)
    for s in statements:
        if s["family"] in banned or s["use"] != "since":
            continue
        if scope == "subject" and s["subject"] == "none":
            continue
        if usable(dates.get(s["family"]), mode) is not None:
            by_family[s["family"]].append(s)
    parent = {f: f for f in by_family}

    def root(f):
        while parent[f] != f:
            f = parent[f]
        return f

    first = {}
    for f in sorted(by_family):
        row, shown = catalog.get(f, {}), dates[f]["text"].lower()
        keys = [("run", r) for s in by_family[f] for r in s["runs"]]
        keys += [("codex", shown, c) for c in codices(row.get("Manuscripts"))]
        recipient = clean(row.get("Recipient")).lower()
        if recipient:
            keys.append(("recipient", shown, recipient))
        for key in keys:
            other = first.setdefault(key, f)
            a, b = root(other), root(f)
            if a != b:
                parent[max(a, b)] = min(a, b)
    groups = defaultdict(list)
    for f in sorted(by_family):
        groups[root(f)].append(f)
    units = []
    for name in sorted(groups):
        members = groups[name]
        longest = {f: max(by_family[f], key=lambda s: s["n"]) for f in members}
        units.append({
            "name": name, "families": members,
            "date": median([usable(dates[f], mode) for f in members]),
            "n": median_low([longest[f]["n"] for f in members]),
            "wording": longest[name]["wording"],
            "split": by_family[name][0]["split"],
            "early_forty": any(
                s["n"] == 40 and dates[f]["hi"] < dec(EARLIEST_FORTY)
                for f in members for s in by_family[f]),
        })
    return units


def spread(errors):
    sizes = sorted(abs(e) for e in errors)
    if not sizes:
        return None
    return {"n": len(sizes), "median": round(median(sizes), 1),
            "p80": round(sizes[math.ceil(0.8 * len(sizes)) - 1], 1),
            "largest": round(sizes[-1], 1)}


def start_of(units, length):
    return median([u["date"] - length * u["n"] for u in units])


def leave_one_out(units, length):
    rows = []
    for i, u in enumerate(units):
        rest = units[:i] + units[i + 1:]
        starts = [v["date"] - length * v["n"] for v in rest]
        event = min(EVENT_POINTS,
                    key=lambda e: (median([abs(s - e[1]) for s in starts]), e[0]))
        rows.append({
            "clock": u["date"] - (median(starts) + length * u["n"]),
            "constant": u["date"] - median([v["date"] for v in rest]),
            "event": u["date"] - (event[1] + length * u["n"]),
            "event_name": event[0],
        })
    return rows


def shuffled_p(units, length):
    """How often shuffled dates agree on a starting point as well as the real dates do."""
    def scatter(days):
        starts = [d - length * u["n"] for d, u in zip(days, units)]
        middle = median(starts)
        return sum(abs(s - middle) for s in starts)
    days = [u["date"] for u in units]
    seen = scatter(days)
    rng, hits = random.Random(SEED), 0
    for _ in range(SHUFFLES):
        rng.shuffle(days)
        hits += scatter(days) <= seen + 1e-9
    return (hits + 1) / (SHUFFLES + 1)


def evaluate(units, length):
    numbers = Counter(u["n"] for u in units)
    n, forty = len(units), numbers[40]
    out = {"units": n, "families": sum(len(u["families"]) for u in units),
           "numbers": {str(k): numbers[k] for k in sorted(numbers) if numbers[k]},
           "enough": (n >= MIN_UNITS and forty >= MIN_FORTY and n - forty >= MIN_OTHER
                      and sum(1 for v in numbers.values() if v) >= MIN_NUMBERS)}
    if n < 3:
        return out, []
    rows = leave_one_out(units, length)
    out["estimated_start_year"] = math.floor(start_of(units, length))
    out["clock"] = spread([r["clock"] for r in rows])
    out["constant_date"] = spread([r["constant"] for r in rows])
    out["event_chosen_from_list"] = spread([r["event"] for r in rows])
    out["events_chosen"] = dict(Counter(r["event_name"] for r in rows))
    # Unrounded values decide; the rounded ones above are for reading.
    out["_clock"] = median([abs(r["clock"]) for r in rows])
    out["_constant"] = median([abs(r["constant"]) for r in rows])
    out["clock_closer"] = sum(abs(r["clock"]) < abs(r["constant"]) - 1e-9 for r in rows)
    out["constant_closer"] = sum(abs(r["constant"]) < abs(r["clock"]) - 1e-9 for r in rows)
    out["shuffle_p"] = round(shuffled_p(units, length), 4)
    signed = defaultdict(list)
    for u, r in zip(units, rows):
        signed[u["wording"]].append(r["clock"])
    out["signed_clock_error_by_wording"] = {
        k: {"n": len(v), "median": round(median(v), 1)} for k, v in sorted(signed.items())}
    folds = []
    for s in sorted({u["split"] for u in units}):
        train = [u for u in units if u["split"] != s]
        if len(train) >= 3:
            start = start_of(train, length)
            folds += [u["date"] - start - length * u["n"]
                      for u in units if u["split"] == s]
    out["clock_by_split"] = spread(folds)
    only = [u for u in units if u["n"] == 40]
    if len(only) >= 3:
        out["forty_only"] = spread([r["constant"] for r in leave_one_out(only, length)])
        out["forty_years_seen"] = [math.floor(min(u["date"] for u in only)),
                                   math.floor(max(u["date"] for u in only))]
    return out, rows


def target_range(units, rows):
    """Whole years, from the wider of the lunar, solar and forty-only results."""
    sizes = sorted(abs(r["clock"]) for r in rows)
    k = math.ceil(0.8 * (len(sizes) + 1))
    half = max(MIN_HALF_WIDTH, sizes[min(k, len(sizes)) - 1])
    centres = [start_of(units, LUNAR) + 40 * LUNAR, start_of(units, SOLAR) + 40]
    forty = [u["date"] for u in units if u["n"] == 40]
    lo = math.floor(min(min(centres) - half, min(forty)))
    hi = min(DEATH.year, math.floor(max(max(centres) + half, max(forty))))
    return [lo, hi] if lo <= hi else None


MEANING = {
    "self_check_failed": "An invented example was misread. Fix the script first.",
    "target_wording_not_found": "The two forty-year phrases were not found in BH00383.",
    "target_context_not_recognised": "The subject word lists miss BH00383 itself.",
    "forty_used_too_early": "Forty occurs on this subject before a count from 1844 allows it.",
    "same_sentence_at_different_dates": "One forty-year sentence recurs across five or more years.",
    "too_few_dated_letters": "There are too few independent dated examples to decide.",
    "number_does_not_track_date": "The stated number did not predict dates well enough.",
    "broad_clue": "The stated numbers track the dates. The range is approximate.",
}


def decide(problems, target, main, strict, early, repeated):
    if problems:
        return "self_check_failed"
    if not target["wording_found"]:
        return "target_wording_not_found"
    if not target["context_recognised"]:
        return "target_context_not_recognised"
    if early >= 2:
        return "forty_used_too_early"
    if repeated:
        return "same_sentence_at_different_dates"
    if not main["enough"]:
        return "too_few_dated_letters"
    if main["_clock"] > 0.75 * main["_constant"] or main["shuffle_p"] > 0.01:
        return "number_does_not_track_date"
    if strict["units"] >= 8 and strict["_clock"] >= strict["_constant"]:
        return "number_does_not_track_date"
    return "broad_clue"


# -------------------------------------------------------------- self-checks

def self_check():
    """Invented phrases and public calendar equivalents. None is a quotation."""
    bad = []

    def check(name, got, want):
        if got != want:
            bad.append("%s: got %r, expected %r" % (name, got, want))

    check("1260", hijri(1260, 5, 5), date(1844, 5, 23))
    check("1266", hijri(1266, 8, 28), date(1850, 7, 9))
    check("1268", hijri(1268, 10, 28), date(1852, 8, 15))
    check("1269", hijri(1269, 6, 28), date(1853, 4, 8))
    check("1300", hijri(1300, 5, 5), date(1883, 3, 14))
    check("1309", hijri(1309, 11, 2), DEATH)

    def brief(text):
        return [(s["n"], s["wording"], s["use"], s["subject"])
                for s in find_statements(wordlist(text))]

    for text, want in [
        ("قریب چهل سنه", [(40, "nearly", "since", "none")]),
        ("ازید از چهل سنه", [(40, "over", "since", "none")]),
        ("سی و پنج سنه", [(35, "bare", "since", "none")]),
        ("خمس وثلاثين سنة", [(35, "bare", "since", "none")]),
        ("خمس عشرة سنة", [(15, "bare", "since", "none")]),
        ("بلغ أربعين سنة", [(40, "bare", "age", "none")]),
        ("صد و چهل سنه", []),
        ("بسی سال", []),
        ("سی چهل سال", []),
        ("۲۰ سنه ۱۳۰۰", []),
        ("سنه چهل", []),
        ("چهل سنه از نزاع منع شد", [(40, "bare", "since", "violence")]),
        ("چهل سنه حفظ سلطان", [(40, "bare", "since", "king")]),
    ]:
        check("phrase " + text, brief(text), want)
    check("written year", written_year(wordlist("فی سنه ۱۳۰۶")), 1306)

    for text, want in [
        ("", "blank"), ("1888", "year"), ("1888-03", "month"), ("1888-03-12", "day"),
        ("1888-00-00", "year"), ("12 Mar 1888", "month"), ("1888-90", "range"),
        ("1888/9", "range"), ("1888 – 1890", "range"), ("ca. 1889", "approx"),
        ("c1889", "approx"), ("bef. 1870", "one_sided"), ("1880s", "decade"),
        ("1306", "year"), ("1306-08-28", "day"), ("1888 (1306)", "year"),
        ("1870 (1306)", "conflict"), ("1888, printed 1920", "unclear"),
        ("undated", "unparsed"), ("1895", "after_death"),
    ]:
        check("date " + text, parse_date(text)["kind"], want)

    check("codices", codices('BLIB_Or11097#065, <a href="x">INBA98:174.06-176.13</a>, '
                             '<a href="x">Berlin3655.116r-117v</a>, '
                             '<a href="x">NLAI_BH1.171x</a>'),
          {"BLIB_Or11097", "INBA98", "Berlin3655", "NLAI_BH1"})

    def unit(n, day):
        return {"name": "x", "families": ["x"], "n": n, "date": day,
                "wording": "bare", "split": 0}

    timed = [unit(n, 1844.4 + LUNAR * n) for n in range(20, 46)]
    rows = leave_one_out(timed, LUNAR)
    check("clock world", max(abs(r["clock"]) for r in rows) < 1e-6
          and median([abs(r["constant"]) for r in rows]) > 3, True)
    fixed = [unit(40, 1865.0 + k) for k in range(20)]
    check("forty alone cannot separate the two readings",
          all(abs(r["clock"] - r["constant"]) < 1e-6 for r in leave_one_out(fixed, LUNAR)),
          True)
    return bad


# -------------------------------------------------------------------- files

def read_csv(path):
    with path.open(encoding="utf-8-sig", newline="") as f:
        yield from csv.DictReader(f)


def read_records(path, wanted):
    """Yield each wanted record as search words with (paragraph, word) coordinates."""
    def rows():
        with path.open(encoding="utf-8-sig") as f:
            for line in f:
                parts = line.rstrip("\r\n").split("\t")
                if len(parts) > 2 and any(parts[2:]):
                    yield parts
    for pin, group in groupby(rows(), key=lambda p: p[0]):
        if pin not in wanted:
            continue
        found, places = [], []
        for parts in group:
            for index, token in enumerate(parts[2:], 1):
                for word in words(token):
                    found.append(word)
                    places.append((parts[1], index))
        yield pin, found, places


def write_tsv(path, header, rows):
    with path.open("w", encoding="utf-8", newline="\n") as f:
        for row in [header] + rows:
            f.write("\t".join(" ".join(str(x).split()) for x in row) + "\n")


def main():
    if len(sys.argv) != 3:
        sys.exit("usage: python3 -B dates.py RAW OUT")
    raw, out = Path(sys.argv[1]), Path(sys.argv[2])
    if raw.resolve() == out.resolve():
        sys.exit("RAW and OUT must be different directories")
    out.mkdir(parents=True, exist_ok=True)
    csv.field_size_limit(10 ** 9)
    problems = self_check()

    catalog = {}
    for row in read_csv(raw / "catalog.csv"):
        pin = clean(row.get("PIN"))
        if pin.startswith("BH"):
            catalog[pin] = {k: row.get(k) or "" for k in ("Date", "Recipient", "Manuscripts")}
    dates = {pin: parse_date(row["Date"]) for pin, row in catalog.items()}

    wanted = {}
    for row in read_csv(raw / "records.csv"):
        if row["panel"].strip() == "BH":
            wanted[row["pin"].strip()] = (row["family"].strip(), row["split"].strip())

    statements, year_in_text, pieces = [], {}, Counter()
    for pin, w, places in read_records(raw / "forms.tsv", wanted):
        pieces[pin] += 1
        family, split = wanted[pin]
        found = find_statements(w)
        for s in found:
            s.update(family=family, pin=pin, split=split,
                     paragraph=places[s["start"]][0], word=places[s["start"]][1])
            statements.append(s)
        if found:
            y = written_year(w)
            if y:
                year_in_text[family] = max(y, year_in_text.get(family, 0))

    # The letter to be dated, and any other letter repeating its sentence.
    own = [s for s in statements if s["family"] == TARGET and s["n"] == 40]
    per_pin = Counter(s["pin"] for s in own)
    own_runs = {r for s in own for r in s["runs"]}
    parallels = sorted({s["family"] for s in statements
                        if s["family"] != TARGET and own_runs.intersection(s["runs"])})
    banned = {TARGET} | set(parallels)
    recipient = clean(catalog.get(TARGET, {}).get("Recipient"))
    same = [usable(dates[f], "main") for f, row in catalog.items()
            if recipient and f != TARGET and clean(row["Recipient"]) == recipient]
    same = [x for x in same if x is not None]
    target = {
        "wording_found": bool(per_pin and max(per_pin.values()) >= 2
                              and any(s["wording"] == "nearly" for s in own)),
        "context_recognised": any(s["subject"] != "none" and s["use"] == "since" for s in own),
        "places": [{"pin": s["pin"], "paragraph": s["paragraph"], "word": s["word"],
                    "wording": s["wording"], "subject": s["subject"], "use": s["use"]}
                   for s in own],
        "catalogue_date": dates.get(TARGET, {}).get("text", "not in catalogue"),
        "letters_repeating_its_sentence": [
            {"family": f, "catalogue_date": dates.get(f, {}).get("text", "")}
            for f in parallels],
        "other_dated_letters_with_same_recipient_field": {
            "n": len(same), "first": math.floor(min(same)) if same else None,
            "last": math.floor(max(same)) if same else None},
    }

    runs, kept = [], {}
    for scope in ("subject", "all"):
        for mode in ("main", "strict", "loose"):
            units = build_units(statements, dates, catalog, mode, scope, banned)
            for calendar, length in (("lunar", LUNAR), ("solar", SOLAR)):
                result, rows = evaluate(units, length)
                kept[scope, mode, calendar] = (units, result, rows)
                runs.append(dict({"scope": scope, "dates": mode, "calendar": calendar},
                                 **{k: v for k, v in result.items() if k[0] != "_"}))
    units, first_result, rows = kept["subject", "main", "lunar"]
    early = sum(u["early_forty"] for u in units)

    sharing = defaultdict(set)
    for s in statements:
        if (s["n"] == 40 and s["use"] == "since" and s["subject"] != "none"
                and s["family"] != TARGET
                and usable(dates.get(s["family"]), "main") is not None):
            for r in s["runs"]:
                sharing[r].add(s["family"])
    repeated = set()
    for families in sharing.values():
        days = [usable(dates[f], "main") for f in families]
        if len(families) >= 3 and max(days) - min(days) >= 5:
            repeated.add(tuple(sorted(families)))

    decision = decide(problems, target, first_result,
                      kept["subject", "strict", "lunar"][1], early, repeated)

    checked = Counter()
    for u in units:
        for f in u["families"]:
            y = year_in_text.get(f)
            if not y:
                checked["no_year_written"] += 1
            elif (dec(hijri(y, 1, 1)) < dates[f]["hi"]
                  and dec(hijri(y + 1, 1, 1)) > dates[f]["lo"]):
                checked["agrees"] += 1
            else:
                checked["differs"] += 1

    results = {
        "decision": decision,
        "meaning": MEANING[decision],
        "bh00383_years": target_range(units, rows) if decision == "broad_clue" else None,
        "conditional_bracket": {
            "from": EARLIEST_FORTY.strftime("%Y-%m"), "to": DEATH.strftime("%Y-%m"),
            "assumes": "the count starts between 1844 and 1853 and forty means at least 35",
            "contradicted_by_early_forty": early >= 2},
        "self_check_problems": problems,
        "target": target,
        "early_forty_units": early,
        "repeated_sentence_groups": [list(g) for g in sorted(repeated)],
        "year_written_in_text_against_catalogue": dict(checked),
        "comparisons": runs,
        "counts": {
            "bh_catalogue_rows": len(catalog),
            "bh_records_listed": len(wanted),
            "bh_records_read": len(pieces),
            "records_in_separate_pieces": sum(v > 1 for v in pieces.values()),
            "families_missing_from_catalogue": len(
                {f for f, _ in wanted.values()} - set(catalog)),
            "statements": len(statements),
            "statements_by_use": dict(Counter(s["use"] for s in statements)),
            "statements_by_subject": dict(Counter(s["subject"] for s in statements)),
            "date_kinds": dict(Counter(d["kind"] for d in dates.values())),
        },
    }
    with (out / "results.json").open("w", encoding="utf-8", newline="\n") as f:
        json.dump(results, f, ensure_ascii=False, indent=1)
        f.write("\n")

    unit_of = {f: u["name"] for u in units for f in u["families"]}
    write_tsv(out / "statements.tsv",
              ["family", "pin", "paragraph", "word", "number", "wording", "use", "subject",
               "catalogue_date", "date_kind", "hijri_year_in_text", "main_unit"],
              [[s["family"], s["pin"], s["paragraph"], s["word"], s["n"], s["wording"],
                s["use"], s["subject"], dates.get(s["family"], {}).get("text", ""),
                dates.get(s["family"], {}).get("kind", "no_row"),
                year_in_text.get(s["family"], ""), unit_of.get(s["family"], "")]
               for s in sorted(statements, key=lambda s: (s["family"], s["pin"]))])

    write_tsv(out / "loo.tsv",
              ["unit", "families", "year", "number", "wording", "clock_error",
               "constant_date_error", "event_error", "event_chosen"],
              [[u["name"], ",".join(u["families"]), math.floor(u["date"]), u["n"],
                u["wording"], "%.1f" % r["clock"], "%.1f" % r["constant"],
                "%.1f" % r["event"], r["event_name"]] for u, r in zip(units, rows)])

    table_rows = []
    for calendar, length in (("lunar", LUNAR), ("solar", SOLAR)):
        for (name, ymd), (_, point) in zip(EVENTS, EVENT_POINTS):
            errors = [u["date"] - point - length * u["n"] for u in units]
            low, high = mark(ymd, 35, calendar), mark(ymd, 40, calendar)
            table_rows.append([
                name, hijri(*ymd).isoformat(), calendar, low.strftime("%Y-%m"),
                high.strftime("%Y-%m"), "yes" if low <= DEATH else "no",
                "yes" if high <= DEATH else "no", len(errors),
                "%.1f" % median(errors) if errors else "",
                "%.1f" % median([abs(e) for e in errors]) if errors else "",
                sum(abs(e) <= 2 for e in errors)])
    write_tsv(out / "anchors.tsv",
              ["event", "event_date", "calendar", "after_35", "after_40",
               "35_possible", "40_possible", "units", "median_signed_error",
               "median_error", "units_within_2_years"], table_rows)

    print(decision)
    for problem in problems:
        print(problem, file=sys.stderr)


if __name__ == "__main__":
    main()
