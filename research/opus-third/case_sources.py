"""Shared manuscript listings and panel sensitivity for the 64 pairs.
Descriptive after reading. See failed-pairs-plan.md.
python3 -B case_sources.py COLLECTION TRIAL NEW.json
"""
from collections import Counter
import html
from itertools import chain
from pathlib import Path
import re
import sys

from order_check import load,encoded,put
from more_context import sign
sys.path.insert(0,str(Path(__file__).resolve().parent.parent/"partial-inventory"))
import inventory


def volume(ref):
    # Limit to literal keys. No attempt to reconcile names or infer provenance.
    ref=re.sub(r"\s+\(=.*|\s+(p\.?|ff\.)\d+.*$", "", ref.strip())
    ref=re.sub(r"(?<=\d)x$","",ref)
    if ref.startswith("ALIB.folder"):
        return ref.split("p")[0]
    if ref.startswith(("CMB_Add.","CUL.","LEID.","BSB.","OXF.","NLI.")):
        return ref
    return re.split(r"[:#]|\.(?=\d)",ref)[0]


def listing(data):
    raw=html.unescape(re.sub("<[^>]*>","",data))
    codes=sorted({volume(s) for s in raw.split(",") if s.strip()})
    return {"index":raw.strip(),"volumes":codes}


def compare(rows):
    return {by:dict(Counter(y[w]["result"] for y in rows if y[w][by]=="crossed"))
            for w,by in (("32","overlap"),("32","address"))}


def paired(rows):
    g=l=0
    for row in rows:
        old,new=[row[w]["result"]=="original" for w in ("10","32")]
        g+=int(new and not old)
        l+=int(old and not new)
    return {"n":len(rows),"gain":g,"loss":l,"p":sign(g,l)}


def compute(collection,trial,out):
    base=load(trial/"far"/"window32.json")
    table=load(trial/"far-results.json")["rows"]
    assert set(base)==set(table) and len(base)==64
    cat=inventory.catalog(collection)
    details={}
    counts=Counter()
    readers=set()
    with_rec=without_rec=missing=0
    for q,entry in base.items():
        v=table[q]
        records={s["pin"]:listing(cat[s["pin"]]["Manuscripts"]) for s in entry["sources"]}
        both=sorted(set.intersection(*(set(x["volumes"]) for x in records.values())))
        compare_as="shared" if both else ("disjoint" if all(x["volumes"] for x in records.values())
                                         else "unlisted")
        votes=list(chain.from_iterable(v[w]["votes"] for w in ("10","32")))
        for vote in votes:
            readers.add(vote["panel"])
            missing+=vote["recognized"] not in ("yes","no")
        with_rec+=any(x["recognized"]=="yes" for x in votes)
        without_rec+=all(x["recognized"]=="no" for x in votes)
        decision=v["32"]["result"]
        for lab in [entry["author"],"all"]:
            counts["/".join((lab,compare_as,decision))]+=1
        details[q]=dict(author=entry["author"],records=records,shared=both,
                        category=compare_as,decision=decision)
    omitted={}
    for code in sorted(readers):
        take=[r for r in table.values() if all(x["panel"]!=code for w in ("10","32")
                                              for x in r[w]["votes"])]
        omitted[code]=paired(take)
        assert len(take)==56
    assert len(readers)==32
    assert with_rec+without_rec==64 and not missing
    all_rows=list(table.values())
    print(counts,with_rec,without_rec,compare(all_rows))
    put(out,encoded(dict(counts=counts,pairs=details,remove_one_reader=omitted,
                         with_recognition=with_rec,missing_recognition=missing,
                         original=paired(all_rows),alternative_crossed=compare(all_rows))))


if __name__=="__main__":
    compute(*map(Path,sys.argv[1:]))
