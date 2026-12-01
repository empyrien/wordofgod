"""Compare all 71 Arabic Hidden Words with Shoghi Effendi's English translation."""
from __future__ import annotations

import argparse
import csv
import hashlib
import json
import math
import random
import re
import statistics
import unicodedata
import urllib.request
import xml.etree.ElementTree as ET
from itertools import combinations
from pathlib import Path

HERE = Path(__file__).resolve().parent
PATH = "/library/authoritative-texts/bahaullah/hidden-words/hidden-words.xhtml"
SOURCES = {
    "ar": ("https://www.bahai.org/fa" + PATH, "fdb9d60b21f6becf690bffc270c590ff0623d00cef923259699f9350ebd943f0"),
    "en": ("https://www.bahai.org" + PATH, "796fecf426f637aca6e8539f15022b37f0a69ec7d1145c285ec6571307a4c2ff"),
}
BASE = dict(zip("ابجدهوزحطيكلمنسعفصقرشتثخذضظغ",
                [1,2,3,4,5,6,7,8,9,10,20,30,40,50,60,70,80,90,100,200,300,400,500,600,700,800,900,1000]))
ALIASES = str.maketrans({"أ":"ا", "إ":"ا", "آ":"ا", "ٱ":"ا", "ى":"ي", "ی":"ي",
                         "ک":"ك", "ؤ":"و", "ئ":"ي", "ٴ":None})
AR_VALUES = {**BASE, "ء":1, "ة":5}
TRIALS = 49_999
SEED = 191871


def clean_text(element):
    return " ".join("".join(element.itertext()).split())


def numbered_section(data, lang):
    root = ET.fromstring(data)
    expected = list(range(1, 72))
    for parent in root.iter():
        children = [ch for ch in parent if len(ch) and re.fullmatch(r"\d+\.?", clean_text(ch[0]))]
        if [int(clean_text(ch[0]).rstrip(".")) for ch in children] != expected:
            continue
        parent_intro = " ".join(clean_text(ch) for ch in parent if ch not in children)
        marker = {"ar": "کلمات مکنونهٔ عربی", "en": "From the Arabic"}[lang]
        if marker not in parent_intro:
            raise ValueError("Could not validate the part heading")
        passages = []
        for index, el in enumerate(children, 1):
            if lang == "ar":
                if len(el) != 3:
                    raise ValueError(f"Unexpected Arabic layout, section {index}")
                address, body = map(clean_text, el[1:])
            else:
                para = el.find("./{*}div/{*}p")
                if para is None or [item.tag.split("}")[-1] for item in para] != ["a", "a", "span", "br"]:
                    raise ValueError(f"Unexpected English layout, section {index}")
                if clean_text(para[0]) != str(index):
                    raise ValueError("English marginal and heading numbers disagree")
                address, body = clean_text(para[2]), (para[3].tail or "").strip()
            if not address or not body:
                raise ValueError(f"Incomplete section {index}")
            passages.append((address, body))
        return passages
    raise ValueError("Could not locate consecutive numbered sections 1 to 71")


def arabic_form(text):
    canonical = unicodedata.normalize("NFC", text).translate(ALIASES)
    unknown = {c for c in canonical if c.isalpha() and c not in AR_VALUES}
    if unknown:
        raise ValueError(f"Unscored letters: {unknown}")
    return " ".join("".join(c for c in s if c in AR_VALUES) for s in canonical.split())


def english_form(text):
    return " ".join(re.findall("[a-z]+", unicodedata.normalize("NFKD", text).lower()))


def extract(directory):
    sections = {}
    for lang, (url, digest) in SOURCES.items():
        if directory:
            data = (directory / f"abjad-hw-{lang}.xhtml").read_bytes()
        else:
            with urllib.request.urlopen(url, timeout=30) as response:
                data = response.read()
        if hashlib.sha256(data).hexdigest() != digest:
            raise ValueError(f"The {lang} XHTML differs from the analyzed edition. Inspect the revision.")
        sections[lang] = numbered_section(data, lang)

    ar_groups, en_groups = {}, {}
    rows = []
    for i, ((ar_open, ar_body), (en_open, en_body)) in enumerate(zip(sections["ar"], sections["en"]), 1):
        ar = arabic_form(ar_open + " " + ar_body).replace(" ", "")
        en = english_form(en_open + " " + en_body).replace(" ", "")
        ar_open = arabic_form(ar_open)
        en_open = english_form(en_open)
        rows.append(dict(section=i, ar_letters=len(ar), en_letters=len(en),
                         ar_sum=sum(AR_VALUES[c] for c in ar), en_sum=sum(ord(c)-96 for c in en),
                         free_hamza=ar.count("ء"), ta_marbuta=ar.count("ة"),
                         ar_ya_ibn=int(ar_open.startswith("يا ابن ")), en_o_son_of=int(en_open.startswith("o son of ")),
                         ar_address_group=ar_groups.setdefault(ar_open, i), en_address_group=en_groups.setdefault(en_open,i)))
    return rows


def corr(x, y):
    mx, my = statistics.mean(x), statistics.mean(y)
    return sum((a-mx)*(b-my) for a,b in zip(x,y)) / math.sqrt(
        sum((a-mx)**2 for a in x) * sum((b-my)**2 for b in y))


def analyze(rows):
    n = len(rows)
    if [r["section"] for r in rows] != list(range(1,72)):
        raise ValueError("Exact set of 71 sections required")
    def column(key):
        return [r[key] for r in rows]
    a, e = column("ar_sum"), column("en_sum")
    la, le = column("ar_letters"), column("en_letters")
    x = [v/l for v,l in zip(a, la)]
    y = [v/l for v,l in zip(e, le)]
    ar_residues = [v % 19 for v in a]
    en_residues = [v % 19 for v in e]
    order = sorted(range(n), key=lambda i: (la[i], i))
    # Seven contiguous rank bands with sizes 10 or 11. Section number breaks ties.
    bands = [order[j*n//7:(j+1)*n//7] for j in range(7)]
    perm = list(range(n))
    xmean, ymean = statistics.mean(x), statistics.mean(y)
    xc, yc = [v-xmean for v in x], [v-ymean for v in y]
    denom = math.sqrt(sum(v*v for v in xc)*sum(v*v for v in yc))
    def stats():
        return (sum(xc[i]*yc[j] for i,j in enumerate(perm))/denom,
                sum(ar_residues[i]==en_residues[j] for i,j in enumerate(perm)))
    observed = stats()
    null_corr, null_matches = [], []
    rng = random.Random(SEED)
    for _ in range(TRIALS):
        for band in bands:
            shuffled = band.copy()
            rng.shuffle(shuffled)
            for i,j in zip(band,shuffled):
                perm[i] = j
        r, matches = stats()
        null_corr.append(r)
        null_matches.append(matches)
    tests = {}
    for key, val, null in zip(("value_per_letter_r", "equal_residues_count"), observed, (null_corr, null_matches)):
        ranked = sorted(null)
        tests[key] = {"observed": val, "shuffle_mean": statistics.mean(null),
                      "central_95pct_shuffle_interval": [ranked[int(TRIALS*q)] for q in (0.025,0.975)],
                      "p_one_sided": (1 + sum(v>=val-1e-12 for v in null))/(TRIALS+1)}
    small, large = sorted(tests, key=lambda k: tests[k]["p_one_sided"])
    tests[small]["p_holm"] = min(1, 2*tests[small]["p_one_sided"])
    tests[large]["p_holm"] = max(tests[small]["p_holm"],tests[large]["p_one_sided"])

    open_counts = {f"ar_{i}_en_{j}": sum(r["ar_ya_ibn"]==i and r["en_o_son_of"]==j for r in rows)
                   for i in (0,1) for j in (0,1)}
    groups = list(zip(column("ar_address_group"), column("en_address_group")))
    repeat_table = {f"ar_{i}_en_{j}": 0 for i in (0,1) for j in (0,1)}
    for (a1,e1),(a2,e2) in combinations(groups,2):
        repeat_table[f"ar_{int(a1==a2)}_en_{int(e1==e2)}"] += 1
    variants = {}
    for name, correction, delta in [("free_hamza_zero", "free_hamza", -1),("ta_marbuta_400", "ta_marbuta", 395)]:
        values = [v+delta*c for v,c in zip(a,column(correction))]
        variants[name] = {"value_per_letter_r": corr([v/l for v,l in zip(values,la)], y),
                          "equal_residues_count": sum(v%19==w%19 for v,w in zip(values,e))}
    return {"n": n, "permutations": TRIALS, "seed": SEED, "band_sizes":list(map(len,bands)),
            "tests":tests, "letter_count_r":corr(la,le), "raw_sum_r":corr(a,e),
            "singular_vocative_table":open_counts, "address_repeat_pair_table":repeat_table,
            "address_distinct_ar":len(set(column("ar_address_group"))),
            "address_distinct_en":len(set(column("en_address_group"))), "orthographic_sensitivity":variants}


def main():
    parser = argparse.ArgumentParser(description=__doc__)
    group = parser.add_mutually_exclusive_group()
    group.add_argument("--download", action="store_true", help="retrieve the published XHTML and rebuild metrics")
    group.add_argument("--source-dir", type=Path, help="use abjad-hw-{ar,en}.xhtml from this directory")
    args = parser.parse_args()
    metrics = HERE/"metrics.csv"
    if args.source_dir or args.download:
        rows = extract(args.source_dir)
        with metrics.open("w", newline="", encoding="utf8") as out:
            writer = csv.DictWriter(out, fieldnames=list(rows[0]))
            writer.writeheader()
            writer.writerows(rows)
    else:
        with metrics.open(encoding="utf8") as src:
            rows = [{k:int(v) for k,v in row.items()} for row in csv.DictReader(src)]
    result = json.dumps(analyze(rows), indent=2)
    (HERE/"results.json").write_text(result+"\n", encoding="utf8")
    print(result)


if __name__ == "__main__":
    main()
