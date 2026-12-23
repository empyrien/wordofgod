"""Measure printed phrases, and align the eight otherwise corresponding formulas.

Run with pypdf 6.21.4. No Arabic text is stored in the result. This reads the
identified visual-order PDF. A change in line segmentation must stop the audit.
"""
import argparse
import csv
from hashlib import sha256
import json
import logging
from pathlib import Path
import unicodedata as ud

from pypdf import PdfReader

from limbs import HERE, LENGTHS, IDS
from mim import inclusion, normalize
from paper import SOURCE

# Group printed lines by visual verse. Slide 11 stores verse 8 before 7.
# The order is irrelevant *within* a phrase for these two counts.
SPLIT = {5: ((0,1),(2,),(3,)), 6: ((0,), (1,2)), 7: ((0,1),(2,3)), 8: ((0,),(1,)),
         9: ((0,1),(2,3)), 10: ((0,), (1,2), (3,4)), 11: ((0,), (2,3), (1,)),
         12: ((0,1),(2,3)), 13: ((0,1),(2,3)), 14: ((0,1),)}
# Correct visible word breaks. The PDF concatenates عليما and شئ on slide 10.
# By convention a standalone conjunction و belongs with the following word.
# The displaced, attached conjunction in ولاو on slides 6 and 12 does not
# change that count. Short consonantal letter forms are scored as printed.
CORRECTIONS = {(10,4):1, (10,5):1}
BB = {("I",1):2, ("I",2):3, ("I",3):4, ("I",5):5, ("I",6):6, ("I",7):7,
      ("II",1):8, ("II",2):9}


def extract(page, layout):
    lines = []
    for s in page.extract_text().splitlines():
        raw = ud.normalize("NFKC", s[::-1])
        words = normalize(raw).split()
        if words:
            lines.append(words)
    if sorted(i for row in layout for i in row) != list(range(len(lines))):
        raise ValueError("Unexpected line segmentation")
    for group in layout:
        words = [w for i in group for w in lines[i]]
        yield sum(map(len, words)), sum(w != "و" for w in words)


def run(source, folder):
    if sha256(source.read_bytes()).hexdigest() != SOURCE:
        raise ValueError("Different edition")
    logging.getLogger("pypdf").setLevel(logging.ERROR)
    pdf = PdfReader(source)
    lens = iter((k,*v) for k, layout in SPLIT.items() for v in extract(pdf.pages[k-1], layout))
    bb = {}
    for pin, _, paras in inclusion.readings(folder):
        if pin == "BB00126":
            for num, text in paras:
                line = normalize(text).split()
                bb[num] = (sum(map(len,line)), sum(w != "و" for w in line))
            break
    assert set(bb) == set(range(1,10))
    data = []
    with (HERE/"verses.csv").open(encoding="utf8") as f:
        for r in csv.DictReader(f):
            s, k = r["sector"], int(r["number"])
            page, letters, words = next(lens)
            assert page == int(r["slide"])
            if page in (5,7,8):
                # Printed ولله becomes a waw and punctuation. Add three letters
                # and recover the word lost in the standalone-waw rule.
                letters += 3
                words += 1
            words += CORRECTIONS.get((page,k),0)
            assert letters == LENGTHS[IDS.index(s)][k-1], (s,k,letters)
            q = BB.get((s,k))
            if q:
                assert (letters,words) == bb[q], (s,k,letters,words,bb[q])
            data.append(dict(sector=s, slide=page, verse=k, times=int(r["multiplicity"]),
                             words=words, letters=letters, BB00126_paragraph=q))
    assert next(lens,None) is None and len(data)==22
    sums = {}
    for s in list(IDS)+["all"]:
        group = [r for r in data if s in ("all",r["sector"])]
        sums[s] = {unit:dict(local_types=sum(r[unit] for r in group),
                             with_repeats=sum(r[unit]*r["times"] for r in group))
                   for unit in ("words","letters")}
    return dict(slides=data,region_sums=sums)


if __name__=="__main__":
    p = argparse.ArgumentParser(description=__doc__)
    p.add_argument("pdf",type=Path)
    p.add_argument("source",type=Path)
    p.add_argument("--check",action="store_true")
    args = p.parse_args()
    data = json.dumps(run(args.pdf,args.source), indent=2)+"\n"
    if args.check:
        if data != (HERE/"lengths.json").read_text(encoding="utf8"):
            raise SystemExit("Length mismatch")
        print("All 22 displayed lengths and 8 catalogue comparisons agree.")
    else:
        print(data,end="")
