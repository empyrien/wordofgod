"""List every paragraph with the name Joseph in both authors' texts, and a sample with four other prophets' names.

Usage: python3 extract.py COLLECTION [--write FOLDER]
Without --write it prints counts only. With it, places.csv is written here and the reading sheets to FOLDER.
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

NAMES = {"joseph": "يوسف", "moses": "موسي", "abraham": "ابراهيم", "noah": "نوح", "jesus": "عيسي"}
PREFIX = "(?:و|ف|ب|ل|ك|يا|وال|بال|ال|لل|وب|ول)?"
FORMS = {n: re.compile(PREFIX + w) for n, w in NAMES.items()}
EACH = 40                        # comparison paragraphs drawn for each other name
BEFORE, AFTER, LONGEST = 40, 40, 130
KNOWN = {("BH00367", 14)}        # the place that suggested the question
SEED = 20261214


def letters(piece):
    return "".join(re.findall("[ء-ي]+", text.bare(piece)))


def places(folder, author, name):
    """One place for each paragraph, leaving out repeats of the same words around the name."""
    out, seen, repeats = [], set(), 0
    for pin, _, raw in inventory.records(folder, author):
        paras = [p.split() for p in inventory.paragraphs(raw)]
        for n, pieces in enumerate(paras, 1):
            words = [letters(p) for p in pieces]
            at = [i for i, w in enumerate(words) if FORMS[name].fullmatch(w)]
            if not at:
                continue
            around = tuple(words[max(0, at[0] - 4):at[0] + 5])
            if len(around) >= 6 and around in seen:
                repeats += 1
                continue
            seen.add(around)
            out.append(dict(pin=pin, paragraph=n, name=name, author=author, mentions=len(at),
                            known=int((pin, n) in KNOWN), sheet=show(paras, n, at)))
    return out, repeats


def show(paras, n, at):
    pieces = [f"⟦{p}⟧" if i in at else p for i, p in enumerate(paras[n - 1])]
    left = [w for p in paras[max(0, n - 3):n - 1] for w in p + ["¶"]]
    right = [w for p in paras[n:n + 2] for w in ["¶"] + p]
    body = pieces[at[0]:at[-1] + 1]
    if len(body) > LONGEST:
        body = body[:LONGEST - 40] + ["[…]"] + body[-40:]
    return " ".join((left + pieces[:at[0]])[-BEFORE:] + body + (pieces[at[-1] + 1:] + right)[:AFTER])


def main():
    folder, rng = Path(sys.argv[1]), random.Random(SEED)
    chosen = []
    for author in ("BH", "BB"):
        found, repeats = places(folder, author, "joseph")
        print(author, "joseph", len(found), "paragraphs in", len({p["pin"] for p in found}), "texts,", repeats, "repeats left out")
        chosen += found
    for name in list(NAMES)[1:]:
        found, repeats = places(folder, "BH", name)
        print("BH", name, len(found), "paragraphs,", repeats, "repeats left out")
        chosen += rng.sample(found, EACH)
    rng.shuffle(chosen)
    for i, p in enumerate(chosen, 1):
        p["id"] = f"N{i:03}"
        p["set"] = 1 + (i > len(chosen) // 2)
    print(len(chosen), "places;", Counter((p["author"], p["name"]) for p in chosen), "words", sum(len(p["sheet"].split()) for p in chosen))
    if "--write" in sys.argv:
        out = Path(sys.argv[sys.argv.index("--write") + 1])
        with open(HERE / "places.csv", "w", newline="", encoding="utf-8") as f:
            w = csv.DictWriter(f, ["id", "set", "author", "name", "pin", "paragraph", "mentions", "known"], extrasaction="ignore")
            w.writeheader()
            w.writerows(chosen)
        for s in (1, 2):
            (out / f"sheet-{s}.txt").write_text("".join(f"{p['id']}\n{p['sheet']}\n\n" for p in chosen if p["set"] == s), encoding="utf-8")


if __name__ == "__main__":
    main()
