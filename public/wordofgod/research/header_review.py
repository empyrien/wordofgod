"""Recount Qayyúmu’l-Asmá’ letter openings in a UTF-8 text export of INBA 3."""

import argparse
import re
from collections import Counter
from fractions import Fraction
from math import comb
from pathlib import Path


ALPHABET = "ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
VALUES = dict(zip(ALPHABET, [*range(1, 10), *range(10, 100, 10), *range(100, 1100, 100)]))
FOLD = str.maketrans(dict(zip("أإآٱةىؤئکیپچژگۀ", "ااااهيويكيبجزكه")))
HEADING = re.compile(r"^[^\S\n]*[\[(]?[^\S\n]*سورة\s+[^\n]+", re.MULTILINE)
INDEX = re.compile(r"(?:^|\x07)(\d+)\x07\s*سورة[^\x07]*\x07(\d+)")
MODULUS = 171
PREFIX = "الم"


def letters(token):
    return "".join(c for c in token.translate(FOLD) if c in VALUES)


def score(form):
    return sum(VALUES[c] for c in form)


def opening(text):
    text = re.sub(r"(?:^|\s)ص\s*\d+\b", " ", text)
    segments = [part for part in text.split("*") if letters(part)]
    for part in segments[:6]:
        tokens = re.sub(r"\([^)]*\)", "", part).split()
        words = [word for word in tokens if letters(word)]
        if len(words) == 1:
            form = letters(words[0])
            if len(form) <= 10 and "بسم" not in form:
                return words[0], form
    return None


def extract(text):
    headings = list(HEADING.finditer(text))
    if len(headings) != 111:
        raise ValueError(f"Expected 111 chapter headings, found {len(headings)}. Check the export.")
    pages = {int(a): int(b) for a, b in INDEX.findall(text[:headings[0].start()])}
    if set(pages) != set(range(1, 112)):
        raise ValueError("Expected 111 page references in the table of contents.")
    rows = []
    for i, heading in enumerate(headings, 1):
        end = headings[i].start() if i < len(headings) else len(text)
        pair = opening(text[heading.end():end])
        if pair is not None:
            rows.append((i, pages[i], *pair))
    return rows


def exact_null(parts, fixed):
    """Sample positions without replacement per form and refill before the next form."""
    pool = "".join(parts)
    sizes = list(map(len, parts))
    max_size = max(sizes)
    # ways[k,r] counts k-position subsets giving residue r.
    ways = Counter({(0, 0): 1})
    for letter in pool:
        for (k, residue), count in list(ways.items()):
            if k < max_size:
                ways[k + 1, (residue + VALUES[letter]) % MODULUS] += count
    distribution = [Fraction(1)]
    for k in sizes:
        success = Fraction(ways[k, -fixed % MODULUS], comb(len(pool), k))
        updated = [Fraction(0)] * (len(distribution) + 1)
        for hits, mass in enumerate(distribution):
            updated[hits] += mass * (1 - success)
            updated[hits + 1] += mass * success
        distribution = updated
    observed = sum((fixed + score(part)) % MODULUS == 0 for part in parts)
    mean = sum(count * mass for count, mass in enumerate(distribution))
    return observed, mean, sum(distribution[observed:])


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("text", type=Path, help="UTF-8 output from macOS textutil")
    rows = extract(parser.parse_args().text.read_text(encoding="utf-8"))
    forms = sorted({form for _, _, _, form in rows})
    raw_count = len({raw for _, _, raw, _ in rows})
    print(f"111 chapters, {len(rows)} candidates, {raw_count} raw spellings, {len(forms)} normalized forms")
    print("Chapters without a candidate:", sorted(set(range(1, 112)) - {r[0] for r in rows}))
    print("All candidates divisible by 19 (chapter, manuscript page, raw form, value)")
    for chapter, page, raw, form in rows:
        if score(form) % 19 == 0:
            print(chapter, page, raw, score(form), sep="\t")
    suffixes = [form[len(PREFIX):] for form in forms if form.startswith(PREFIX) and form != PREFIX]
    for name, parts, fixed in [("All forms", forms, 0), ("ALM plus suffix", suffixes, score(PREFIX))]:
        observed, mean, tail = exact_null(parts, fixed)
        print(f"{name}: {observed}/{len(parts)}, null mean {float(mean):.6f}, upper tail {float(tail):.8f}")


if __name__ == "__main__":
    main()
