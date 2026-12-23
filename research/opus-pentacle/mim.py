"""Check explicit parallels using only the pinned, original-script inventory.

python3 -B research/opus-pentacle/mim.py .work/collection .work/mim
Outputs positions and small tables. Use --contexts to reconstruct requested
search contexts locally. The extra digits in the number stream shift word
positions, so those word indices are labelled separately.
"""
from collections import Counter, defaultdict
from pathlib import Path
from hashlib import sha256
import argparse
import csv
import json
import re
import sys
import unicodedata

HERE = Path(__file__).resolve().parent
sys.path.insert(0, str(HERE.parent / "all-records"))
import inclusion
from predict import FOLD, normalize

# 'wa/fa', preposition, definite article / contracted lam, h-m-d, ending.
PRAISE = re.compile(r"[وف]?[بكل]?(?:ال|ل)?حمد(?:ي|نا|ك|كما|كم|كن|ه|ها|هما|هم|هن|ش|ت|م|شان|مان|تان)?")
DROP = "حذف محو رفع طرح نقص فصل كسر اسقاط سقط اخذ اسلب ازاله بدون بغير بردار برداشت گير انداز كم منها كاه بركن".split()
COUNT = "عدد اعداد حساب حروف حرف ابجد قيمت قيمة نقطه نقطة هجاء حروفات لفظ رسم اسماء هندسه هندسة".split()
MIM = re.compile(r"ميم")
DIGITS = "0123456789"
TRANS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", DIGITS * 2)
TWOS = "اثنان اثنين اثني اثنا اثنتان اثنتين اثنتا اثنتي ثنتان ثنتين ثنتا ثنتي".split()


def value_forms():
    v = {str(n): n for n in (40, 52, 92)}
    for w in ("اربعين", "اربعون", "چهل"):
        v[w] = 40
    for n, tens, fa in ((52, "خمس", "پنجاه"), (92, "تسع", "نود")):
        for joiner in ("و", ""):
            v[fa + joiner + "دو"] = n
            for u in TWOS:
                for ending in ("ون", "ين"):
                    v[u + joiner + tens + ending] = n
    return v


VALUES = value_forms()


def keep_numbers(s):
    chars = []
    for ch in unicodedata.normalize("NFKC", s).translate(FOLD).translate(TRANS):
        if unicodedata.category(ch).startswith("M") or ch in "ـ\u200c\u200d":
            continue
        chars.append(ch if ch in DIGITS or
                     (ch.isalpha() and "ARABIC" in unicodedata.name(ch, "")) else " ")
    return re.findall(r"[0-9]+|[^0-9 ]+", "".join(chars))


def key(w):
    tags = set()
    if "محمد" in w:
        tags.add("name")
    if w == "م" or MIM.search(w):
        tags.add("mim")
    if PRAISE.fullmatch(w):
        tags.add("praise")
    return tags


def tagger(words, add_numbers=False):
    """Events use inclusive zero-based ends in memory, one-based in the CSV."""
    marks = defaultdict(list)
    relevant = []
    for i, w in enumerate(words):
        for label in key(w):
            marks[label].append((i, i))
            relevant.append(i)
        if not add_numbers:
            continue
        bare = w[1:] if w.startswith(("و", "ف")) else w
        if bare.startswith("ال"):
            bare = bare[2:]
        if bare in VALUES:
            marks[str(VALUES[bare])].append((i, i))
        if bare in TWOS or bare in ("نود", "پنجاه"):
            for j in (i+1, i+2):
                if j >= len(words):
                    break
                m = bare + "".join(words[i+1:j+1])
                if m in VALUES:
                    marks[str(VALUES[m])].append((i, j))
    if not add_numbers:
        for a, b in zip(relevant, relevant[1:]):
            if a == b or b-a >= 60:
                continue
            for k in range(max(0, b - 59), min(len(words), a + 60)):
                w = words[k]
                if any(x in w for x in DROP):
                    marks["remove"].append((k, k))
                if any(x in w for x in COUNT):
                    marks["value"].append((k, k))
    for t in marks:
        marks[t] = sorted(set(marks[t]))
    return marks


def findsets(marks, required):
    """Enumerate every combination with inclusive span shorter than 61."""
    labels = sorted(required, key=lambda k: (len(marks.get(k, ())), k))
    def extend(pos, start, end, group):
        if pos == len(labels):
            yield start, end, group
            return
        t = labels[pos]
        for i, j in marks.get(t, ()):
            if i >= start + 60:
                break
            if j <= end - 60:
                continue
            lo, hi = min(i, start), max(j, end)
            if hi - lo < 60:
                yield from extend(pos+1, lo, hi, group + [(t, i, j)])
    yield from extend(0, 10**10, -1, [])


WORDS = [("name", "mim")] + [
    (a, "praise", cue) for a in ("name", "mim") for cue in ("value", "remove")]
NUMBERS = [("52", "92")] + [
    ("40", value, anchor)
    for value in ("52", "92") for anchor in ("name", "praise", "mim")]


def windows(terms, numeric=False):
    mm = tagger(terms, numeric)
    events = {}
    for req in (NUMBERS if numeric else WORDS):
        for i, j, grp in findsets(mm, req):
            # Pool all relevant positions belonging to exactly the same span.
            events.setdefault((i, j), set()).add("+".join(req))
    for (i, j), hits in sorted(events.items()):
        tags = [(a, b, label) for label, idx in mm.items()
                for a, b in idx if i <= a <= b <= j]
        yield i, j, "|".join(sorted(hits)), " ".join(
            f"{label}@{a+1}" + (f"-{b+1}" if b != a else "") for a, b, label in sorted(tags)
        )


def self_check():
    for s in ("حمد", "والحمد", "للحمد", "بحمده", "وحمدی"):
        assert key(normalize(s)) == {"praise"}
    for s in ("محمد", "محمود", "احمد", "فمحمد"):
        assert "praise" not in key(s)
    for s in ("٥٢ / ٩۲", "پنجاه و دو و نود و دو", "اثنان وخمسون واثنتين و تسعين"):
        assert [v[2] for v in windows(keep_numbers(s), True)] == ["52+92"]
    assert bool(list(windows(["محمد"] + ["هذا"] * 58 + ["ميم"])))
    assert not list(windows(["محمد"] + ["هذا"] * 59 + ["ميم"]))
    assert not list(windows(["محمد","حمد"]))
    assert list(windows(["حمد", "از", "محمد", "بردار"]))
    assert list(windows(["حمد", "از", "ميم", "بردار"]))
    assert list(windows(keep_numbers("چهل برای محمد و ۹۲"), True))


def txt(rows, directory, title, columns):
    with (directory / title).open("w", encoding="utf8", newline="") as fp:
        wr = csv.writer(fp, lineterminator="\n")
        wr.writerow(columns.split())
        wr.writerows(rows)

def inspect(base, destination, contexts=False):
    destination.mkdir(exist_ok=True, parents=True)
    all_stats = {a: Counter() for a in ("BB", "BH")}
    all_files, all_hits, metadata = [], [], []
    catalog = inclusion.inv.catalog(base)
    focus = ("BB00126", "BB00312")
    for pin in focus:
        ref = catalog.get(pin, {})
        metadata.append([pin, bool(ref), ref.get("Manuscripts", ""),
                         ref.get("Publications", "")])
    seen = []
    for pin, label, paras in inclusion.readings(base):
        counts = all_stats[pin[:2]]
        counts.update(records=1, paragraphs=len(paras))
        if pin in focus:
            seen.append((pin,len(paras),len(normalize(" ".join(p[1] for p in paras)).split())))
            if contexts:
                print("Opening", pin, paras[0][1][:240])
        for numeric in (False, True):
            stream = "numbers" if numeric else "words"
            terms, pidx, os = [], [], []
            for q, s in paras:
                line = keep_numbers(s) if numeric else normalize(s).split()
                terms.extend(line)
                pidx.extend([q] * len(line))
                os.extend(range(1, len(line)+1))
            counts[stream] += len(terms)
            if not numeric:
                all_files.append([pin, label, len(paras), len(terms)])
                counts.update(t for word in terms for t in key(word))
            for i, j, kind, marks in windows(terms, numeric):
                all_hits.append([pin, label, stream, i+1, j+1, pidx[i], os[i],
                                 pidx[j], os[j], kind, marks])
                counts.update(kind.split("|"))
                if contexts:
                    print(len(all_hits), pin, pidx[i], kind, i+1, j+1,
                          " ".join(terms[max(i-8,0):j+9]))
    assert len(all_files) == 12312
    n = {a: len({r[0] for r in all_hits if r[0].startswith(a)}) for a in all_stats}
    groups = {a: len({r[1] for r in all_hits if r[0].startswith(a)}) for a in all_stats}
    for author, counts in all_stats.items():
        counts.update(records_with_hits=n[author], families_with_hits=groups[author])
    txt(all_hits, destination, "windows.csv",
        "pin family stream start end paragraph1 word1 paragraph2 word2 tests positions")
    txt(all_files, destination, "covered.csv", "pin family paragraphs words")
    txt(metadata, destination, "plates.csv", "pin in_catalog manuscripts publications")
    summary = dict(panel=all_stats, available=seen, windows=len(all_hits),
                   manifest=inclusion.inv.SNAPSHOT["commit"],
                   coverage_sha256=sha256((destination/"covered.csv").read_bytes()).hexdigest())
    report = json.dumps(summary, sort_keys=True, ensure_ascii=False, indent=2)
    (destination / "mim.json").write_text(report + "\n", encoding="utf8")
    print(report)


if __name__ == "__main__":
    self_check()
    ap = argparse.ArgumentParser(description=__doc__)
    ap.add_argument("base", type=Path)
    ap.add_argument("destination", type=Path)
    ap.add_argument("--contexts", action="store_true")
    a = ap.parse_args()
    inspect(a.base, a.destination, a.contexts)
