"""Decode all seven inheritance allocations in paragraph 20 of the Kitáb-i-Aqdas.

Python 3.9+. With no arguments, fetch the published pages. To use saved HTML,
pass the Arabic paragraph 20 page, English paragraph 20 page, and English Q&A 5
page as three positional arguments, in that order.
"""

from hashlib import sha256
from html.parser import HTMLParser
from math import lcm
from pathlib import Path
import re
import sys
import unicodedata
from urllib.request import urlopen


LIBRARY = "https://www.bahai.org"
BOOK = "/library/authoritative-texts/bahaullah/kitab-i-aqdas/"
SOURCES = (
    (LIBRARY + "/fa" + BOOK + "6", "155557124"),
    (LIBRARY + BOOK + "5", "673024498"),
    (LIBRARY + BOOK + "9", "859838773"),
)
ALPHABET = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
VALUES = dict(zip(ALPHABET, [*range(1, 10), *range(10, 100, 10), *range(100, 1100, 100)]))
# Arabic names of letters used as signs in this paragraph.
LETTER_NAMES = {
    "طاء": "ط", "حاء": "ح", "زاء": "ز", "واو": "و", "هاء": "ه",
    "دال": "د", "جيم": "ج", "تاء": "ت", "فاء": "ف", "كاف": "ك",
    "شين": "ش", "راء": "ر", "ميم": "م", "قاف": "ق",
}
NUMBER_WORDS = {
    "one": 1, "two": 2, "three": 3, "four": 4, "five": 5, "six": 6,
    "seven": 7, "eight": 8, "nine": 9, "twenty": 20, "forty": 40,
    "sixty": 60, "eighty": 80, "and": 0,
}


class Paragraph(HTMLParser):
    """Collect visible text after a BRL location anchor in the same paragraph."""

    def __init__(self, anchor):
        super().__init__()
        self.anchor = anchor
        self.active = False
        self.parts = []
        self.hit_count = 0

    def handle_starttag(self, tag, attrs):
        if tag == "a" and dict(attrs).get("id") == self.anchor:
            self.active = True
            self.hit_count += 1

    def handle_data(self, data):
        if self.active:
            self.parts.append(data)

    def handle_endtag(self, tag):
        if tag == "p":
            self.active = False


def source_texts(paths):
    if paths and len(paths) != len(SOURCES):
        raise SystemExit("Supply either no paths or three saved HTML pages in source order.")
    texts = []
    for idx, (url, anchor) in enumerate(SOURCES):
        if paths:
            data = Path(paths[idx]).read_bytes()
        else:
            with urlopen(url, timeout=30) as response:
                data = response.read()
        parser = Paragraph(anchor)
        parser.feed(data.decode("utf-8"))
        parser.close()
        if parser.hit_count != 1 or not parser.parts:
            raise ValueError(f"Could not identify paragraph at {url}#{anchor}")
        paragraph = " ".join("".join(parser.parts).split())
        digest = sha256(paragraph.encode("utf-8")).hexdigest()
        print(f"{url}#{anchor}\n  Paragraph SHA-256: {digest}")
        texts.append(paragraph)
    return texts


def normalize_arabic(text):
    folded = text.translate(str.maketrans("آأإکیى", "اااكيي"))
    return "".join(ch for ch in folded if unicodedata.category(ch) != "Mn")


def decode_expression(phrase):
    signs = []
    for token in phrase.split(" و "):
        if not token.startswith("ال"):
            raise ValueError(f"Expected a definite article in {token}")
        name = token[2:]
        # The text alternates named alphabet letters with two lexical number words.
        if name in {"مقت", "رفيع"}:
            signs.append(name)
        else:
            signs.append(LETTER_NAMES[name])
    return "+".join(signs), sum(VALUES[ch] for sign in signs for ch in sign)


def english_integer(words):
    value = 0
    for word in words.split():
        if word == "hundred":
            value *= 100
        else:
            value += NUMBER_WORDS[word]
    return value


def main(paths):
    arabic, english, answer = source_texts(paths)
    opening = normalize_arabic(arabic).split(" كذلك ", 1)[0]
    arabic_slots = re.findall(r"من كتاب (ال\S+) (?:علي )?عدد (ال\S+(?: و ال\S+)?)", opening)
    english_slots = re.findall(
        r"to the (\w+), (?:We have allotted )?(\w+) parts (?:comprising|or) ([\w ]+) shares",
        english,
    )
    if len(arabic_slots) != 7 or len(english_slots) != 7:
        raise ValueError("The text must contain exactly seven allocations in each language.")
    if decode_expression(re.search(r"المواريث علي عدد (ال\S+)", opening)[1])[1] != len(arabic_slots):
        raise ValueError("Category count does not match its opening Arabic cue.")
    if english_integer(re.search(r"inheritance into (\w+) categories", english)[1]) != len(english_slots):
        raise ValueError("Category count does not match English.")
    total = 0
    for (part, share), (heir, en_part, en_share) in zip(arabic_slots, english_slots):
        part_sign, parts = decode_expression(part)
        share_sign, shares = decode_expression(share)
        if (parts, shares) != (english_integer(en_part), english_integer(en_share)):
            raise ValueError(f"Arabic and English differ for {heir}.")
        if shares != 60 * parts:
            raise ValueError(f"The ratio differs for {heir}.")
        print(f"{heir:9s} {part_sign} = {parts}, {share_sign} = {shares}")
        total += shares
    stated_total = int(re.search(r"divided into ([\d,]+) shares", answer)[1].replace(",", ""))
    if total != stated_total or total != lcm(*range(1, 10)):
        raise ValueError("Sum does not agree with Q&A 5.")
    print(f"7/7 parts and 7/7 shares agree; total = LCM(1..9) = {total:,}.")


if __name__ == "__main__":
    main(sys.argv[1:])
