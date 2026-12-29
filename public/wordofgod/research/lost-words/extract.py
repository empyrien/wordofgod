"""Find places where Bahá'u'lláh names the Báb, or the Qur'an, as the speaker of words he gives.

Usage: python3 extract.py COLLECTION QURAN_JSON [--write FOLDER]
Without --write it prints counts only.
"""
import csv
import random
import re
import sys
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
sys.dont_write_bytecode = True
sys.path.insert(0, str(HERE.parent / "partial-inventory"))
sys.path.insert(0, str(HERE.parent / "changed-word-reading"))
import inventory
import text

RUN, AFTER, BEFORE, NEAR = 8, 90, 20, 60
MOST_BAB, MOST_QURAN, SEED = 260, 120, 20261214
TITLE = {
    "bab": r"(?:(?:ال|لل|بال)?نقط[هة] (?:ال)?(?:بيان|اولي)|(?:حضرت|حضره|جمال|طلعت|طلعه) (?:اعلي|الاعلي)|رب اعلي|ربي (?:العلي )?الاعلي|"
           r"(?:ال|لل)?مبشر(?:ي|هم|نا)?|(?:مظهر|ظهور) (?:ال)?قبل(?:ي|م)?|(?:مظهري|ظهوري) (?:ال)?قبل)",
    "quran": r"(?:(?:ال|لل)?فرقان|(?:ال|لل)?قران|(?:قال|قوله|يقول)(?: الله)? (?:تعالي|عز وجل|جل وعز|تبارك وتعالي))",
}
SAY = (r"(?:و|ف)?(?:قال|قوله|قولي|يقول|ميفرمايد|ميفرمايند|مي فرمايد|مي فرمايند|فرموده|فرموده اند|فرمودهاند|فرمودند|فرمايد|فرمود|"
       r"نازل|نزل|انزل|نزلت|نازله|مذكور|مسطور|مرقوم)")
L, R = r"(?<![ء-ي])", r"(?![ء-ي])"


def cue(kind):
    t = TITLE[kind]
    return re.compile(rf"{L}(?:و|ف|ب|ل|ك)?{t}{R}(?: [ء-ي]+){{0,14}}? {SAY}{R}|{L}{SAY}(?: [ء-ي]+){{0,4}}? {t}{R}"
                      + (rf"|{L}(?:و|ف)?(?:قال|قوله|يقول)(?: الله)? (?:تعالي|عز وجل|جل وعز|تبارك وتعالي){R}" if kind == "quran" else ""))


CUES = {k: cue(k) for k in TITLE}


def grams(keys, n=RUN):
    return [tuple(keys[i:i + n]) for i in range(len(keys) - n + 1)]


def stream(raw):
    """The whole text as pieces, with ¶ between paragraphs; for each bare word its piece number and paragraph."""
    pieces, words, at, par = [], [], [], []
    for n, p in enumerate(inventory.paragraphs(raw), 1):
        if n > 1:
            pieces.append("¶")
        for piece in p.split():
            for w in re.findall("[ء-ي]+", text.bare(piece).replace("‌", "")):
                if w in "وف":  # typed apart in one text and joined in another
                    continue
                words.append(w)
                at.append(len(pieces))
                par.append(n)
            pieces.append(piece)
    return pieces, words, at, par


def keyed(words):
    """Matching forms of bare words; a word that vanishes is kept as it is so that positions stay aligned."""
    return [text.key(text.reduce(w)) or w for w in words]


def bab_streams(folder):
    out = {}
    for pin, _, raw in inventory.records(folder, "BB"):
        pieces, words, at, par = stream(raw)
        out[pin] = (pieces, keyed(words), at, par)
    return out


def quran_keys(path):
    tokens, refs, _ = text.quran(path)
    return [text.key(t) for t in tokens], refs


def places(folder, kind):
    for pin, row, raw in inventory.records(folder, "BH"):
        pieces, words, at, par = stream(raw)
        body, last = " ".join(words), -999
        for m in CUES[kind].finditer(body):
            start = body.count(" ", 0, m.start())
            end = body.count(" ", 0, m.end()) + 1
            if start - last < NEAR:
                continue
            last = start
            yield dict(kind=kind, pin=pin, paragraph=par[start], cue_start=start, cue_end=end, pieces=pieces, at=at, keys=keyed(words[end:end + AFTER]))


def main():
    folder = Path(sys.argv[1])
    sources = {"bab": set(), "quran": set(grams(quran_keys(sys.argv[2])[0]))}
    for _, keys, _, _ in bab_streams(folder).values():
        sources["bab"].update(grams(keys))
    rng, kept, sheet = random.Random(SEED), [], []
    for kind, most in (("bab", MOST_BAB), ("quran", MOST_QURAN)):
        seen = {}
        for p in places(folder, kind):
            k = tuple(p["keys"][:NEAR])
            if k in seen:
                seen[k]["copies"] += 1
                continue
            seen[k] = p
            p["copies"] = 1
            p["first_step"] = "found" if any(g in sources[kind] for g in grams(p["keys"])) else ""
        rows = list(seen.values())
        rest = [p for p in rows if not p["first_step"]]
        drawn = rng.sample(rest, most) if len(rest) > most else rest
        for p in drawn:
            p["first_step"] = "read"
        for p in rest:
            p["first_step"] = p["first_step"] or "not drawn"
        print(kind, len(rows), "places in", len({p["pin"] for p in rows}), "texts", Counter(p["first_step"] for p in rows),
              "copies", sum(p["copies"] for p in rows) - len(rows), "top", Counter(p["pin"] for p in rows).most_common(5))
        kept += rows
        sheet += drawn
    rng.shuffle(sheet)
    for i, p in enumerate(sheet, 1):
        p["id"] = f"L{i:03}"
    if "--write" not in sys.argv:
        return
    fields = ["id", "kind", "pin", "paragraph", "cue_start", "cue_end", "copies", "first_step"]
    with open(HERE / "places.csv", "w", newline="", encoding="utf-8") as f:
        w = csv.DictWriter(f, fields, restval="", extrasaction="ignore")
        w.writeheader()
        w.writerows(sorted(kept, key=lambda p: (p["kind"], p["pin"], p["cue_start"])))
    out, half = Path(sys.argv[sys.argv.index("--write") + 1]), (len(sheet) + 1) // 2
    for n, part in enumerate((sheet[:half], sheet[half:]), 1):
        with open(out / f"list-{n}.txt", "w", encoding="utf-8") as f:
            for p in part:
                a, b = p["at"][p["cue_start"]], p["at"][p["cue_end"] - 1] + 1
                left, right = p["pieces"][max(0, a - BEFORE):b], p["pieces"][b:b + AFTER]
                f.write(f"{p['id']}\n{' '.join(left)} ⟦⟧ {' '.join(right)}\n\n")


if __name__ == "__main__":
    main()
