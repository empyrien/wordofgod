"""Inventory passages that mention alif, yāʾ or Arabic orthographic change."""
import argparse
import csv
import hashlib
import re
import unicodedata
from pathlib import Path

FOLD = str.maketrans("أإآٱیک", "اااايك") | dict.fromkeys((0x640, 0x200C, 0x200D))
WORD = re.compile(r"[\u0621-\u063a\u0641-\u064a\u0671-\u06cc]+")
PAGE = re.compile(r"\s*ص\s*(\d+)\s*")
YA = re.compile(r"[وفبكل]?(?:ال)?ياء(?:ات|ين|ان)?|[وفبكل]?ياي")
ALIF = re.compile(r"[وفبكل]?(?:ال)?الف(?:ا|ين|ان)?|[وفبكل]?(?:ال)?الفات")
OPERATIONS = re.compile(
    r"(?:بدل|بدال|تبد[يى]ل|قلب|قل[ايويى]ب|تحو[يى]ل|تغير|تغي[يى]ر|[يىت]حو[يى]ل|"
    r"انقل[ا]?ب|ا?عل[ا]?ل|تعو[يى]ض|عوض|حذف|اسقاط|[وفت]حول|[فوت]?اجعل|[يفت]جعل|"
    r"اكتب|استخراج|استخرج|[بو]صورت|[بو]شكل|برگرد|مبدل|جايگز[يى]ن)"
)
GRAMMAR = re.compile(r"(?:ال)?(?:مقصور\w*|ممدود\w*|معتل\w*|عل[لةه]|لين(?:[ةهي]|ية|يه)?)")
GRAMMAR_PREFIX = re.compile(r"[وفبكل]?(?:ال)?(?:احرف|حروف|حرف|الف)(?:\w)?")
WINDOW = 12


def tokens(text):
    page = None
    for number, line in enumerate(text.splitlines(), 1):
        marker = PAGE.fullmatch(line)
        if marker:
            page = int(marker[1])
            continue
        folded = unicodedata.normalize("NFKC", line).translate(FOLD)
        bare = "".join(c for c in folded if not unicodedata.category(c).startswith("M"))
        for word in WORD.findall(bare):
            yield number, page, word


def loci(words):
    retained = set()
    for idx, (_, _, word) in enumerate(words):
        before = max(0, idx - WINDOW)
        after = idx + WINDOW + 1
        contexts = words[before:after]
        nearby = [w for _, _, w in contexts]
        if YA.fullmatch(word) or (word in {"يا", "ياي"} and idx > 0 and
                                  GRAMMAR_PREFIX.fullmatch(words[idx - 1][2])):
            labels = ["yāʾ spelling"]
            if any(ALIF.fullmatch(w) for w in nearby):
                labels.append("letter pair")
            if any(OPERATIONS.search(w) for w in nearby):
                labels.append("operation near yāʾ")
            retained.add((idx, ";".join(labels)))
        if ALIF.fullmatch(word) and any(OPERATIONS.search(w) for w in nearby):
            if any(GRAMMAR_PREFIX.fullmatch(w) for w in nearby if w != word):
                retained.add((idx, "operation near alif and a letter name"))
        if GRAMMAR.fullmatch(word) and idx > 0 and GRAMMAR_PREFIX.fullmatch(words[idx - 1][2]):
            retained.add((idx, "weak letters or shortened alif"))
    return sorted(retained)


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("sources", nargs="+", type=Path)
    parser.add_argument("--out", type=Path, required=True)
    args = parser.parse_args()
    with args.out.open("w", newline="", encoding="utf-8") as destination:
        writer = csv.writer(destination)
        writer.writerow(("source", "line", "page_marker", "labels", "token", "context"))
        for source in args.sources:
            data = source.read_bytes()
            words = list(tokens(data.decode("utf-8-sig")))
            matches = loci(words)
            print(f"{source.name}\t{len(words)}\t{len(matches)}\t{hashlib.sha256(data).hexdigest()}")
            for idx, label in matches:
                number, page, word = words[idx]
                context = words[max(0, idx - WINDOW):idx + WINDOW + 1]
                writer.writerow((source.name, number, page, label, word, " ".join(w for _, _, w in context)))


if __name__ == "__main__":
    main()
