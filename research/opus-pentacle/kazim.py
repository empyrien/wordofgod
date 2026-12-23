"""Recount three image readings and the inventory list before any comparison.

Normalized readings of images, written out independently of the PI file.
An image disagreement is never used to repair the source that was tested.
"""
from pathlib import Path
from itertools import combinations
import argparse
import csv

from same import save, weight

HERE = Path(__file__).resolve().parent
INBA = """
بهائك جلالك جمالك عظمتك نورك رحمتك كلماتك كمالك اسمائك عزتك مشيتك
ارادتك قدرك اذنك اجلك كتابك علمك قدرتك قوتك شانك شرفك سلطانك ملكك علائك
منك اياتك فضلك امثالك"""
PRINCETON = """
بهائك جلالك جمالك عظمتك نورك رحمتك كلماتك كمالك اسمائك عزتك مشيتك
ارادتك قدرك اذنك اجلك كتابك علمك قدرتك قولك مسائلك شرفك سلطانك ملكك علائك
منك اياتك فضلك امثالك"""
COLLECTION = """
بهائك جلالك جمالك عظمتك نورك رحمتك كلماتك كمالك اسمائك عزتك مشيتك
ارادتك قدرك قضائك اذنك اجلك كتابك علمك قدرتك قولك مسائلك شرفك سلطانك ملكك علائك
منك اياتك فضلك امثالك"""

MONTHS = """بهائك جلالك جمالك عظمتك نورك رحمتك كلماتك كمالك اسمائك عزتك مشيتك
علمك قدرتك قولك مسائلك شرفك سلطانك ملكك علائك""".split()
STAGES = "مشيتك ارادتك قدرك قضائك اذنك اجلك كتابك".split()


def rows(file):
    with file.open(encoding="utf-8") as f:
        return list(csv.DictReader(f))


def compare(views):
    for a,b in combinations(views,2):
        x,y = views[a],views[b]
        if len(x)!=28 or len(y)!=28:
            yield a,b,len(x),len(y),"","","","ineligible"
            continue
        hits = [i for i,(p,q) in enumerate(zip(x,y),1) if p==q]
        total = sum(weight(i) for i in hits)
        yield a,b,len(x),len(y),len(hits),total," ".join(map(str,hits)),int((len(hits),total)==(14,1000))


def compare_copies(sources):
    # Registers bookended by the same words. This is to display the
    # location of variants only, never to compute the numerical test.
    aligned={}
    for label,words in sources.items():
        assert words[12]=="قدرك" and words[-15]=="اذنك"
        aligned[label]=words[:13]+(["-"] if len(words)==28 else [])+words[13:]
        assert len(aligned[label])==29
    for i,words in enumerate(zip(*aligned.values()),1):
        n=i if i<=11 else i-6 if 18<=i<=25 else 0
        s=i-10 if 11<=i<=17 else 0
        yield i,*words,MONTHS[n-1] if n else "-",STAGES[s-1] if s else "-",int(len(set(words))==1)


def main(dest):
    dest.mkdir(exist_ok=True,parents=True)
    extents=rows(HERE/"same-extents.csv")
    assert len(extents)==1 and extents[0]["pin"]=="BB00451"
    copies={"PI":extents[0]["words"].split(),"INBA58":INBA.split(),
            "Pr3":PRINCETON.split(),"C3":COLLECTION.split()}
    assert copies["PI"]==copies["INBA58"]
    slots=rows(HERE/"waw-slots.csv")
    full=dict(copies)
    for series,word in (("comparison","no_conj2"),("request","no_conj1")):
        for bracket in ("first","editorial"):
            words=[r[word] for r in slots if r["series"]==series and r["bracket"]==bracket]
            assert len(words)==28
            if bracket=="editorial":
                if words==full[series]:
                    continue
                full[series+"_other"]=words
            else:
                full[series]=words
    save(dest,"kazim-copies.csv","location PI INBA58 Pr3 C3 month stages same",compare_copies(copies))
    save(dest,"kazim-tests.csv","first second n m hits total positions joint",compare(full))


if __name__=="__main__":
    parser=argparse.ArgumentParser()
    parser.add_argument("out",type=Path)
    main(parser.parse_args().out)
