"""Test whether a number stated near «عدد» fits a word without its article. Usage: python3 run.py COLLECTION"""
import csv, json, math, re, sys
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "partial-inventory"))
sys.path.insert(0, str(ROOT / "counted-words"))
import inventory
from figures import tokens, value

WINDOW, SHIFTS = 10, [d for d in range(-15, 16) if d]

# The number words, fixed before the run. Normalised spelling (آأإ → ا, ی → ي, ک → ك).
UNITS = {1: "واحد واحدة واحده احد احدي", 2: "اثنان اثنين اثنتين اثنتان اثني اثنا اثنتا",
         3: "ثلث ثلاث ثلثة ثلاثة ثلثه ثلاثه", 4: "اربع اربعة اربعه", 5: "خمس خمسة خمسه",
         6: "ست ستة سته", 7: "سبع سبعة سبعه", 8: "ثمان ثماني ثمانية ثمانيه ثمنية ثمنيه",
         9: "تسع تسعة تسعه", 10: "عشر عشرة عشره"}
TENS = {20: "عشرين عشرون", 30: "ثلثين ثلاثين ثلثون ثلاثون", 40: "اربعين اربعون", 50: "خمسين خمسون",
        60: "ستين ستون", 70: "سبعين سبعون", 80: "ثمانين ثمانون ثمنين ثمنون", 90: "تسعين تسعون"}
HUNDRED = "مائة مائه مئة مئه ماية مايه ماة ماءة".split()
STEMS = {3: "ثلث ثلاث", 4: "اربع", 5: "خمس", 6: "ست", 7: "سبع", 8: "ثمان ثمن", 9: "تسع"}
PERSIAN = {1: "يك", 2: "دو", 3: "سه", 4: "چهار", 5: "پنج", 6: "شش", 7: "هفت", 8: "هشت", 9: "نه", 10: "ده",
           11: "يازده", 12: "دوازده", 13: "سيزده", 14: "چهارده", 15: "پانزده", 16: "شانزده", 17: "هفده",
           18: "هيجده هجده", 19: "نوزده", 20: "بيست", 30: "سي", 40: "چهل", 50: "پنجاه", 60: "شصت",
           70: "هفتاد", 80: "هشتاد", 90: "نود", 100: "صد", 200: "دويست", 300: "سيصد", 400: "چهارصد",
           500: "پانصد", 600: "ششصد", 700: "هفتصد", 800: "هشتصد", 900: "نهصد"}
WORDS = {}
for table in (UNITS, TENS, PERSIAN):
    for v, forms in table.items():
        for w in forms.split():
            WORDS.setdefault(w, (v, "unit" if v < 10 else "add"))
for h in HUNDRED:
    WORDS[h] = (100, "hundred")
for w in "مائتين مائتان مايتين ماتين ماتان مئتين مئتان".split():
    WORDS[w] = (200, "add")
for v, forms in STEMS.items():
    for s in forms.split():
        for h in HUNDRED:
            WORDS[s + h] = (v * 100, "add")
WORDS.update({"الف": (1000, "thousand"), "هزار": (1000, "thousand"), "الفين": (2000, "add"),
              "الفان": (2000, "add"), "الاف": (1000, "thousands"), "الوف": (1000, "thousands")})


def number_word(token):
    if not isinstance(token, str):
        return None
    if token in WORDS:
        return WORDS[token]
    if token[0] in "وبلف" and token[1:] in WORDS:
        return WORDS[token[1:]]
    return None


def numbers(window):
    """Every digit run, every number word, and every run of number words read as one number."""
    found = set()
    run, total, current, last = [], 0, 0, None
    def close():
        nonlocal run, total, current, last
        if len(run) > 1:
            found.add(total + current)
        run, total, current, last = [], 0, 0, None
    for token in window:
        if isinstance(token, tuple):
            close()
            found.add(token[0])
            continue
        if token == "و" and run:
            last = "and"
            continue
        hit = number_word(token)
        if not hit:
            close()
            continue
        v, kind = hit
        found.add(v)
        joined = last == "unit" and not token.startswith("و")
        if kind == "hundred":
            current = current * 100 if joined and current else current + 100
        elif kind == "thousand":
            if last in ("unit", "add", "hundred") and not token.startswith("و") and current:
                total, current = total + current * 1000, 0
            else:
                current += 1000
        elif kind == "thousands":
            total, current = total + (current or 1) * 1000, 0
        else:
            current += v
        run.append(token)
        last = kind
    close()
    return found


PREFIX = re.compile(r"^(?:[وفبكل]?ال|لل)(..+)$")


def candidates(window, skip):
    for i, token in enumerate(window):
        if not isinstance(token, str) or i in skip or "عدد" in token or number_word(token):
            continue
        m = PREFIX.match(token)
        if not m:
            continue
        stem = m.group(1)
        bare = value(stem)
        if bare:
            yield token, stem, bare, bare + value("ال")


# Changed on 18 December 2026: the list is read from a file. Before, it was collected from whatever the repository
# held at the moment of the run, and so it grew with every new study. See the addendum in protocol.md.
SEEN_FROM = ["article-rule", "doubled-letters", "doubled-letters stage 2"]


def seen_places(search="article-rule"):
    """Places that earlier studies had cited when the named search was run. Each later list contains the one before."""
    upto = SEEN_FROM[:SEEN_FROM.index(search) + 1]
    with open(HERE / "seen-places.csv", encoding="utf-8") as f:
        return {(r["pin"], int(r["paragraph"])) for r in csv.DictReader(f) if r["seen_from"] in upto}


def tabled(pin, k):
    return pin == "BB00108" or pin == "BB00005" and (1424 <= k <= 1435 or 1509 <= k <= 1527) or pin == "BB00047" and k == 23


def windows(folder):
    for pin, _, raw in inventory.records(folder):
        for k, text in enumerate(inventory.paragraphs(raw), 1):
            row = tokens(re.sub(r"^\W*\d+", " ", text))
            anchors = [i for i, t in enumerate(row) if isinstance(t, str) and "عدد" in t]
            if not anchors:
                continue
            marks = sorted({j for i in anchors for j in range(max(0, i - WINDOW), min(len(row), i + WINDOW + 1))})
            segment = []
            for j in marks:
                if segment and j != segment[-1] + 1:
                    yield pin, k, [row[x] for x in segment]
                    segment = []
                segment.append(j)
            if segment:
                yield pin, k, [row[x] for x in segment]


def binom_tail(k, n, p):
    return sum(math.comb(n, i) * p ** i * (1 - p) ** (n - i) for i in range(k, n + 1))


def show(window):
    return " ".join(str(t[0]) if isinstance(t, tuple) else t for t in window)


def main(folder):
    seen = seen_places()
    votes = defaultdict(lambda: defaultdict(list))   # sample -> (author, stem, number, form) -> places
    chance = defaultdict(lambda: defaultdict(set))   # sample -> (author, form, d) -> votes
    counts = defaultdict(int)
    for pin, k, window in windows(folder):
        author = pin[:2]
        sample = "seen" if (pin, k) in seen or tabled(pin, k) else "main"
        counts[sample, author, "windows"] += 1
        nums = numbers(window)
        if not nums:
            continue
        counts[sample, author, "windows with a number"] += 1
        for token, stem, bare, full in candidates(window, set()):
            group = "allah" if stem == "له" else sample
            for form, v in (("without", bare), ("with", full)):
                if v in nums:
                    votes[group][author, stem, v, form].append((pin, k, token, show(window)))
                for d in SHIFTS:
                    if v + d in nums:
                        chance[group][author, form, d].add((stem, v + d))
    result, rows = {"rule": "protocol.md", "counts": {" / ".join(key): n for key, n in sorted(counts.items())}}, []
    for group in ("main", "seen", "allah"):
        result[group] = {}
        for author in ("BB", "BH"):
            k = sum(1 for (a, _, _, f) in votes[group] if a == author and f == "without")
            n = sum(1 for (a, *_ ) in votes[group] if a == author)
            mean = {f: sum(len(chance[group][author, f, d]) for d in SHIFTS) / len(SHIFTS) for f in ("without", "with")}
            p0 = mean["without"] / (mean["without"] + mean["with"]) if sum(mean.values()) else None
            p = binom_tail(k, n, p0) if n >= 5 and p0 else None
            result[group][author] = dict(without=k, with_=n - k, votes=n, chance_mean_without=round(mean["without"], 2),
                                         chance_mean_with=round(mean["with"], 2), p0=p0 and round(p0, 3),
                                         p=p and round(p, 5), ratio_without=round(k / mean["without"], 2) if mean["without"] else None)
        for (author, stem, number, form), places in sorted(votes[group].items()):
            pin, k, token, text = places[0]
            rows.append(dict(sample=group, author=author, word=token, stem=stem, number=number, form=form,
                             places=len(places), pin=pin, paragraph=k, link=inventory.link(pin, k), window=text,
                             all_places="; ".join(f"{p} ¶{q}" for p, q, *_ in places)))
    tests = [(a, result["main"][a]["p"]) for a in ("BB", "BH") if result["main"][a]["p"] is not None]
    order = sorted(tests, key=lambda t: t[1])
    running = 0
    for i, (a, p) in enumerate(order):
        running = max(running, min(1, p * (len(order) - i)))
        result["main"][a]["holm"] = round(running, 5)
        result["main"][a]["passes"] = running < .05 and result["main"][a]["ratio_without"] >= 3
    (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    with open(HERE / "votes.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fieldnames=list(rows[0]) if rows else ["sample"])
        w.writeheader()
        w.writerows(rows)
    print(json.dumps({g: result[g] for g in ("main", "seen", "allah")}, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
