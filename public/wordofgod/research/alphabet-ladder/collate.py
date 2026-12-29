"""Collate the ladder of letters in BB00029 ¶¶69-70 across four typed texts.

The Báb's commentary on the mystery of Há' (BB00029) gives each rank of
creation a letter, going down the abjad order. The Partial Inventory text
has «ثم للنار الصاد و للهواء و للماء و للتراب», with no letter for air,
water or earth. This script reads the same place in the typed Afnan
transcriptions of INBA 53, 67 and 86, extracts the letter given to each
rank, and measures how closely the whole commentary in each typed volume
agrees with the Partial Inventory text, to see which copies are separate.

Usage:
    python3 collate.py COLLECTION INBA53.txt INBA67.txt INBA86.txt

COLLECTION is the pinned PI_browser/data/collection folder. The three text
files are the typed volumes from bahai-library.com (INBA_typed_53, 67, 86),
saved as plain text. Writes ladder.csv, windows.json and result.json here.
"""

import csv
from difflib import SequenceMatcher
import json
from pathlib import Path
import re
import sys

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
from inventory import paragraphs, records, normalize  # noqa: E402

# Pages of BB00029 in each volume, from the Partial Inventory catalogue.
PAGES = {"INBA 53": (125, 156), "INBA 67": (52, 85), "INBA 86": (154, 193)}

DIGITS = str.maketrans("٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹", "01234567890123456789")
MARK = re.compile(r"^\s*ص\s*([0-9٠-٩۰-۹]+)\s*$")

# Ranks in the order the passage gives them, from the moon to man.
RANKS = ["moon", "fire", "air", "water", "earth",
         "mineral", "plant", "animal", "jinn", "angel", "man"]
ELEMENT = {"نار": "fire", "هوا": "air", "ما": "water", "تراب": "earth"}
ASCENT = {"معدن": "mineral", "نبات": "plant", "حيوان": "animal",
          "جن": "jinn", "ملك": "angel", "انسان": "man"}
NAMES = {"الف": "ا", "با": "ب", "تا": "ت", "ثا": "ث", "جيم": "ج", "حا": "ح",
         "خا": "خ", "دال": "د", "ذال": "ذ", "را": "ر", "زا": "ز", "سين": "س",
         "شين": "ش", "صاد": "ص", "ضاد": "ض", "طا": "ط", "ظا": "ظ", "عين": "ع",
         "غين": "غ", "فا": "ف", "قاف": "ق", "كاف": "ك", "لام": "ل", "ميم": "م",
         "نون": "ن", "واو": "و", "ها": "ه", "يا": "ي"}
ABJAD = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"


def fold(text):
    """Normalize as the inventory does, then drop hamza after alif and tashdid."""
    words = normalize(text).replace("اء", "ا").replace("آ", "ا").split()
    return [w for w in words if w]


def letter(word):
    """The letter named by a word such as «الصاد», or None."""
    stem = word[2:] if word.startswith("ال") else word
    stem = stem.rstrip("ء")
    return NAMES.get(stem)


def typed_pages(path, first, last):
    """Lines of a typed volume from page `first` to page `last`, markers dropped."""
    keep, page = [], None
    for line in Path(path).read_text(encoding="utf-8").splitlines():
        m = MARK.match(line)
        if m:
            page = int(m.group(1).translate(DIGITS))
            continue
        if page is not None and first <= page <= last:
            keep.append(line)
    return "\n".join(keep)


def window(words):
    """Words from «فلك القمر» to «رتبة الحروف» (first occurrence after it)."""
    for i in range(len(words) - 1):
        if words[i] == "فلك" and words[i + 1] == "القمر":
            start = max(0, i - 3)
            for j in range(i, len(words) - 1):
                if words[j] == "رتبة" and words[j + 1] == "الحروف":
                    return words[start:j + 2]
    raise ValueError("ladder not found")


def ladder(words):
    """Rank -> letter as written (None where the text names no letter)."""
    out = {rank: None for rank in RANKS}
    # Added after the first run: INBA 67 is typed «هوالثاء», with no space.
    split = []
    for w in words:
        split.extend(["هو", w[2:]] if w.startswith("هوال") else [w])
    words = split
    out["moon"] = letter(words[words.index("فلك") - 2]) if "فلك" in words else None
    for i, w in enumerate(words):
        for key, rank in ELEMENT.items():
            if w in ("لل" + key, "و" + "لل" + key, "ولل" + key):
                nxt = words[i + 1] if i + 1 < len(words) else ""
                out[rank] = letter(nxt)
        if w == "حرف" and i + 1 < len(words):
            nxt = words[i + 1]
            stem = nxt[2:] if nxt.startswith("ال") else nxt
            if stem in ASCENT:
                # «حرف المعدن» ... «و هو الثاء» or «حرف التاء و هو حرف المعدن»
                # Added after the first run: only «و هو X» directly after the rank.
                rest = words[i + 2:i + 5]
                if rest[:2] == ["و", "هو"] and len(rest) == 3 and letter(rest[2]):
                    out[ASCENT[stem]] = letter(rest[2])
            elif letter(nxt):
                rest = words[i + 2:i + 6]
                for k, r in enumerate(rest):
                    s = r[2:] if r.startswith("ال") else r
                    if s in ASCENT:
                        out[ASCENT[s]] = letter(nxt)
                        break
    return out


def upper(words):
    """Added after the first run: letters from Alif to the moon, and the words after «الالف في مقام»."""
    text = " ".join(words)
    i = text.find("الالف في مقام")
    j = text.find("فلك القمر", i)
    seg = text[i:j + len("فلك القمر")].split()
    found = [letter(w) for k, w in enumerate(seg)
             if letter(w) and k + 1 < len(seg) and seg[k + 1] in ("حرف", "فلك", "في")]
    return {"letters": "".join(found), "station_word": seg[3] if len(seg) > 3 else None}


def whole(words_a, words_b):
    m = SequenceMatcher(None, words_a, words_b, autojunk=False)
    same = sum(b.size for b in m.get_matching_blocks())
    return {"words_a": len(words_a), "words_b": len(words_b), "matching_words": same,
            "share_of_shorter": round(same / min(len(words_a), len(words_b)), 4)}


def main():
    collection, *volumes = sys.argv[1:]
    if len(volumes) != 3:
        raise SystemExit(__doc__)
    pi = None
    for pin, _, raw in records(Path(collection), "BB00029"):
        if pin == "BB00029":
            pi = paragraphs(raw)
    texts = {"PI": fold(" ".join(pi))}
    for name, path in zip(PAGES, volumes):
        texts[name] = fold(typed_pages(path, *PAGES[name]))

    windows = {name: window(words) for name, words in texts.items()}
    ladders = {name: ladder(words) for name, words in windows.items()}

    # Restoration recorded by the letter-recipes study on 13 December 2026.
    predicted = dict(ladders["PI"])
    predicted.update({"air": "ق", "water": "ر", "earth": "ش"})

    with (HERE / "ladder.csv").open("w", newline="", encoding="utf-8") as f:
        out = csv.writer(f)
        out.writerow(["rank", "abjad_if_unbroken"] + list(ladders) + ["restoration"])
        for k, rank in enumerate(RANKS):
            out.writerow([rank, ABJAD[16 + k]] + [ladders[n][rank] or "" for n in ladders]
                         + [predicted[rank] or ""])

    (HERE / "windows.json").write_text(json.dumps(
        {n: " ".join(w) for n, w in windows.items()}, ensure_ascii=False, indent=1) + "\n",
        encoding="utf-8")

    names = list(texts)
    agreement = {f"{a} / {b}": whole(texts[a], texts[b])
                 for i, a in enumerate(names) for b in names[i + 1:]}
    window_agreement = {f"{a} / {b}": whole(windows[a], windows[b])
                        for i, a in enumerate(names) for b in names[i + 1:]}

    def letters(lad):
        return [lad[r] for r in RANKS]

    result = {
        "ranks": RANKS,
        "ladders": {n: letters(l) for n, l in ladders.items()},
        "restoration": letters(predicted),
        "abjad_if_unbroken": list(ABJAD[16:16 + len(RANKS)]),
        "restoration_matches_abjad": letters(predicted) == list(ABJAD[16:16 + len(RANKS)]),
        "witnesses_matching_restoration_at_air_water_earth": [
            n for n, l in ladders.items()
            if [l["air"], l["water"], l["earth"]] == ["ق", "ر", "ش"]],
        "witnesses_with_qaf_ra_shin_in_order": [
            n for n, l in ladders.items()
            if "".join(x or "-" for x in letters(l)).find("قرش") >= 0],
        "upper_ladder": {n: upper(w) for n, w in texts.items()},
        "whole_commentary_agreement": agreement,
        "ladder_window_agreement": window_agreement,
    }
    (HERE / "result.json").write_text(json.dumps(result, ensure_ascii=False, indent=1) + "\n",
                                      encoding="utf-8")
    print(json.dumps(result, ensure_ascii=False, indent=1))


if __name__ == "__main__":
    main()
