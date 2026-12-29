"""Find stated numbers of words with a doubled letter, and places that name a doubled letter.

Usage: python3 doubled.py COLLECTION
Writes votes.csv, named.csv and search.json. The rules are in protocol.md.
"""
import csv, json, re, sys, unicodedata
from collections import defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
ROOT = HERE.parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(ROOT / "partial-inventory"))
sys.path.insert(0, str(ROOT / "counted-words"))
sys.path.insert(0, str(ROOT / "article-rule"))
import inventory
from figures import value
import run as article_run
from run import numbers, number_word, tabled, WINDOW, SHIFTS

K = inventory.normalize
SHADDA = "ّ"
TOKEN = re.compile(r"\d+|[^\W\d_]+(?:[ً-ٰٟـ]*[^\W\d_]*)*|[ً-ٰٟ]+")
ANCHOR_NAMES = {"اسم", "اسمه", "اسمها", "اسمي", "اسمك"}
ALLAH = {"الله", "لله"}

# Letter names, fixed before the run.
LETTER_NAMES = {K(w) for w in (
    "الف باء با تاء تا ثاء ثا جيم حاء حا خاء خا دال ذال راء را زاء زاي زا سين شين صاد ضاد طاء طا ظاء ظا "
    "عين غين فاء فا قاف كاف لام ميم نون هاء ها واو ياء يا همزه همزة حرف الحرف حروف").split()}


def letters_with_marks(raw):
    """The letters of a token after normalisation, each with a flag: does a shadda follow it?"""
    out = []
    for ch in unicodedata.normalize("NFKC", raw):
        if ch == SHADDA:
            if out:
                out[-1][1] = True
            continue
        if unicodedata.category(ch).startswith("M") or ch in "ـ‌‍":
            continue
        k = K(ch)
        if k:
            out.append([k, False])
    return out


def tokenize(text):
    """Pairs of (normalised token or (number, digits), raw token)."""
    text = re.sub(r"^\W*\d+", " ", text)
    row = []
    for m in TOKEN.finditer(text):
        raw = m.group()
        if raw.isdigit():
            row.append(((int(raw), len(raw)), raw))
            continue
        k = K(raw)
        if not k:
            continue
        for part in k.split():
            row.append((part, raw))
    return row


def anchor(token):
    if not isinstance(token, str):
        return False
    if "عدد" in token or "حساب" in token:
        return True
    return token in ANCHOR_NAMES or (token[0] in "وبفل" and token[1:] in ANCHOR_NAMES)


def doubled_word(raw):
    """Once and twice values of a word with a doubled letter, or None."""
    marks = letters_with_marks(raw)
    word = "".join(c for c, _ in marks)
    if not word or K(raw) != word:
        return None
    group = "main"
    if word in ALLAH or (word[0] in "وفبت" and word[1:] in ALLAH):
        group = "allah"
        if word not in ALLAH:
            marks = marks[1:]
    else:
        if marks[0][0] in "وفبكل" and len(marks) > 3 and "".join(c for c, _ in marks[1:3]) == "ال":
            marks = marks[1:]
        if len(marks) > 3 and "".join(c for c, _ in marks[:2]) == "ال":
            marks = marks[2:]
            marks[0] = [marks[0][0], False]          # sun-letter assimilation of the article
    stem = "".join(c for c, _ in marks)
    once = value(stem)
    if not once or not any(f for _, f in marks):
        return None
    extra = sum(value(c) or 0 for c, f in marks if f)
    return group, stem, once, once + extra


def windows(row):
    idx = [i for i, (t, _) in enumerate(row) if anchor(t)]
    if not idx:
        return
    marks = sorted({j for i in idx for j in range(max(0, i - WINDOW), min(len(row), i + WINDOW + 1))})
    seg = []
    for j in marks:
        if seg and j != seg[-1] + 1:
            yield seg
            seg = []
        seg.append(j)
    if seg:
        yield seg


def named(row):
    """Places that name a doubled letter (Sample C)."""
    words = [t for t, _ in row if isinstance(t, str)]
    def bare(w):
        for p in ("وال", "بال", "فال", "ال", "و", "ب", "ف"):
            if w.startswith(p) and len(w) - len(p) >= 3:
                return w[len(p):]
        return w
    hits = []
    for i, w in enumerate(words):
        b = bare(w).replace("ة", "ه")
        near = {bare(x) for x in words[max(0, i - 3):i] + words[i + 1:i + 4]} | set(words[max(0, i - 3):i + 4])
        if "تشديد" in w or b in ("مشدد", "مشدده"):
            hits.append((i, w))
        elif b in ("شده", "شدت", "شد") and i and (words[i - 1] in LETTER_NAMES or bare(words[i - 1]) in LETTER_NAMES):
            hits.append((i, w))
        elif (b.startswith("مضاعف") or b.startswith("مكرر")) and near & LETTER_NAMES:
            hits.append((i, w))
    return [(i, w, " ".join(words[max(0, i - 15):i + 16])) for i, w in hits]


def seen_places():
    # Changed on 18 December 2026: read from ../article-rule/seen-places.csv. See the addendum in protocol.md.
    return article_run.seen_places("doubled-letters")


def main(folder):
    seen = seen_places()
    votes = defaultdict(list)
    chance = defaultdict(set)
    counts = defaultdict(int)
    named_rows = []
    for pin, _, raw in inventory.records(folder):
        author = pin[:2]
        for k, text in enumerate(inventory.paragraphs(raw), 1):
            row = tokenize(text)
            for i, w, ctx in named(row):
                named_rows.append(dict(author=author, pin=pin, paragraph=k, word=w, context=ctx, link=inventory.link(pin, k)))
            sample = "seen" if (pin, k) in seen or tabled(pin, k) else "main"
            for seg in windows(row):
                win = [row[j][0] for j in seg]
                counts[sample, author, "windows"] += 1
                nums = numbers(win)
                if not nums:
                    continue
                counts[sample, author, "windows with a number"] += 1
                for j in seg:
                    t, r = row[j]
                    if not isinstance(t, str) or anchor(t) or number_word(t):
                        continue
                    d = doubled_word(r)
                    if not d:
                        continue
                    group, stem, once, twice = d
                    if once == twice:
                        continue
                    g = group if group == "allah" else sample
                    counts[g, author, "doubled words"] += 1
                    for form, v in (("once", once), ("twice", twice)):
                        if v in nums:
                            votes[g, author, stem, v, form].append((pin, k, t, " ".join(
                                str(x[0]) if isinstance(x, tuple) else x for x in win)))
                        for s in SHIFTS:
                            if v + s in nums:
                                chance[g, author, form, s].add((stem, v + s))
    rows = []
    for (g, author, stem, v, form), places in sorted(votes.items()):
        pin, k, token, text = places[0]
        rows.append(dict(sample=g, author=author, word=token, stem=stem, number=v, form=form, places=len(places),
                         pin=pin, paragraph=k, link=inventory.link(pin, k), window=text,
                         all_places="; ".join(f"{p} ¶{q}" for p, q, *_ in places)))
    summary = {"counts": {" / ".join(key): n for key, n in sorted(counts.items())}, "votes": {}, "chance": {}}
    for g in ("main", "seen", "allah"):
        for author in ("BB", "BH"):
            for form in ("once", "twice"):
                summary["votes"][f"{g} / {author} / {form}"] = sum(1 for r in rows if (r["sample"], r["author"], r["form"]) == (g, author, form))
                summary["chance"][f"{g} / {author} / {form}"] = round(sum(len(chance[g, author, form, s]) for s in SHIFTS) / len(SHIFTS), 2)
    summary["named places"] = {a: sum(1 for r in named_rows if r["author"] == a) for a in ("BB", "BH")}
    (HERE / "search.json").write_text(json.dumps(summary, ensure_ascii=False, indent=1) + "\n", encoding="utf-8")
    for name, data, fields in (("votes.csv", rows, list(rows[0]) if rows else ["sample"]),
                               ("named.csv", named_rows, ["author", "pin", "paragraph", "word", "context", "link"])):
        with open(HERE / name, "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, fieldnames=fields)
            w.writeheader()
            w.writerows(data)
    print(json.dumps(summary, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main(Path(sys.argv[1]))
