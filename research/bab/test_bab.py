"""Test Arabic/English Qayyúmu’l-Asmá’ selections. Python standard library only.

Run without arguments for the saved measurements. To regenerate those
measurements supply the two official web pages saved as HTML, Arabic first.
"""
import argparse
import csv
import html
import random
import re
import statistics
import unicodedata
from collections import Counter, defaultdict
from pathlib import Path

HERE = Path(__file__).resolve().parent
DATA = HERE / "passages.csv"
BASE = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
                [1, 2, 3, 4, 5, 6, 7, 8, 9, 10, 20, 30, 40, 50, 60, 70, 80,
                 90, 100, 200, 300, 400, 500, 600, 700, 800, 900, 1000]))
BASE.update({"ء": 1, "أ": 1, "إ": 1, "آ": 1, "ؤ": 6, "ئ": 10, "ى": 10,
             "ة": 5, "ک": 20, "ی": 10})
REPETITIONS = 19999
SEED = 687432


def abjad(text):
    unknown = {c for c in text if c.isalpha() and c not in BASE and c != "ـ"}
    if unknown:
        raise ValueError(f"Unmapped letters: {unknown}")
    return sum(BASE.get(c, 0) for c in text)


def english_words(text):
    folded = "".join(c for c in unicodedata.normalize("NFKD", text.lower())
                     if not unicodedata.combining(c))
    return re.findall(r"[a-z]+(?:[’'-][a-z]+)*", folded)


def as_text(fragment):
    return html.unescape(re.sub("<[^>]+>", "", fragment)).strip()


def sections(path):
    source = path.read_text()
    blocks = re.findall(r'<div data-unit="section"[^>]*>(.*?)</div>', source, re.S)
    if len(blocks) != 58 or any("<div" in block for block in blocks):
        raise ValueError("The edition's section markup changed. Inspect before comparing.")
    return blocks


def measurements(arabic, english):
    records = []
    for i, (ar, en) in enumerate(zip(sections(arabic), sections(english)), 1):
        citations = re.findall(r'<span class="brl-italic">Chapter ([IVXLCDM]+)\.</span>', en)
        if len(citations) != 1:
            raise ValueError(f"Missing or duplicate chapter citation in excerpt {i}")
        en = re.sub(r'<span class="brl-italic">Chapter [IVXLCDM]+\.</span>', "", en)
        en = re.sub(r'<sup\b[^>]*>.*?</sup>', "", en, flags=re.S)
        ar_paras, en_paras = [re.findall(r"<p\b[^>]*>(.*?)</p>", block, re.S)
                              for block in (ar, en)]
        if len(ar_paras) != len(en_paras):
            raise ValueError(f"Different paragraph counts in excerpt {i}")
        for j, (ar_para, en_para) in enumerate(zip(ar_paras, en_paras), 1):
            # Preserve the library's paragraph links to permit a manual audit.
            ar_id, en_id = [re.search(r'<a\b[^>]*\bid="(\d+)"', p)[1]
                            for p in (ar_para, en_para)]
            a = as_text(ar_para)
            # Square brackets mark translators' explanatory insertions.
            e = re.sub(r"\[[^\[\]]*\]", "", as_text(en_para))
            # For word-end descriptions only, map Arabic-script letters to
            # themselves and treat all marks as diacritics and punctuation as breaks.
            aw = re.findall(r"[^\W\d_]+", "".join(c for c in a if
                            not unicodedata.combining(c) and c not in "ـ\u200c\u200d"),
                            re.UNICODE)
            ew = english_words(e)
            latin = [c for w in ew for c in w if "a" <= c <= "z"]
            records.append(dict(excerpt=i, chapter=citations[0], paragraph=j,
                                arabic_id=ar_id, english_id=en_id,
                                arabic_letters=sum(c in BASE for c in a),
                                arabic_sum=abjad(a), hamzas=a.count("ء"),
                                ta_marbuta=a.count("ة"),
                                english_sum=sum(ord(c) - 96 for c in latin),
                                arabic_end=aw[-1][-1], english_end=ew[-1][-1],
                                ar_words=len(aw), ar_alif_ends=sum(w.endswith("ا") for w in aw)))
    return records


def stat(rows, group, variant):
    values = defaultdict(lambda: [0, 0, 0])
    for row in rows:
        item = values[row[group]]
        a = int(row["arabic_sum"])
        if variant == "no independent hamza":
            a -= int(row["hamzas"])
        elif variant == "ta marbuta 400":
            a += 395 * int(row["ta_marbuta"])
        item[0] += a
        item[1] += int(row["english_sum"])
        item[2] += int(row["arabic_letters"])
    # Condition on original length: keep the same empirical English residues in
    # each of four equal-count strata. Ties keep the stable publication order.
    pairs = sorted(values.values(), key=lambda x: x[2])
    n = len(pairs)
    groups = [pairs[k*n//4:(k+1)*n//4] for k in range(4)]
    arabic = [[a % 19 for a, _, _ in g] for g in groups]
    english = [[e % 19 for _, e, _ in g] for g in groups]
    def matches():
        return sum(a == b for a_group, b_group in zip(arabic, english)
                   for a, b in zip(a_group, b_group))
    observed = matches()
    expected = sum(sum(a == b for a in ag for b in eg) / len(ag)
                   for ag, eg in zip(arabic, english))
    rng = random.Random(SEED)
    extreme = 0
    for _ in range(REPETITIONS):
        for eg in english:
            rng.shuffle(eg)
        extreme += matches() >= observed
    p = (1 + extreme) / (1 + REPETITIONS)
    print(f"{group:<8} | {variant:<20} | n={n} | matched={observed} | "
          f"null expected={expected:.3f} | one-sided p={p:.5f}")


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    parser.add_argument("--rebuild", nargs=2, type=Path,
                        metavar=("ARABIC_HTML", "ENGLISH_HTML"))
    args = parser.parse_args()
    if args.rebuild:
        result = measurements(*args.rebuild)
        with DATA.open("w", newline="") as f:
            writer = csv.DictWriter(f, result[0])
            writer.writeheader()
            writer.writerows(result)
    with DATA.open() as f:
        rows = list(csv.DictReader(f))
    for term in ["حين", "قيّوم", "يوسف"]:
        print(term, "+".join(str(BASE[c]) for c in term if c in BASE), "=", abjad(term))
    print("Paragraphs:", len(rows))
    for lang in ("arabic_end", "english_end"):
        print(lang, Counter(r[lang] for r in rows).most_common())
    ordinary = [int(r["ar_alif_ends"]) / int(r["ar_words"]) for r in rows]
    print("Mean alif rate for one uniformly chosen word in each Arabic paragraph:",
          f"{statistics.mean(ordinary):.4f}")
    for variant in ("base", "no independent hamza", "ta marbuta 400"):
        stat(rows, "chapter", variant)
    stat(rows, "excerpt", "base")


if __name__ == "__main__":
    main()
