"""Direct recount, with no feature, extraction or value code from the study.

Imports only the public records iterator. Compares the arithmetic frame, two
forms of the fraction, the three continuations, the five-word result and all
six main retrieval ranks to the checked-in files. See the note about scope in
the report. Only a reproduction of the primary comparison, not new evidence.
"""
from collections import Counter,defaultdict
from functools import lru_cache
from math import log,sqrt,fsum,isclose
from pathlib import Path
import argparse
import csv
import re
import sys
import unicodedata as u

HERE=Path(__file__).resolve().parent
sys.path.insert(0,str(HERE.parent/"partial-inventory"))
from inventory import records,paragraphs

JUNK=dict.fromkeys(list(range(8234,8239))+[8206,8207,1564]+list(range(8294,8298)))
FOLD=str.maketrans("آأإٱیکىۀ٠١٢٣٤٥٦٧٨٩۰۱۲۳۴۵۶۷۸۹","اااايكيه01234567890123456789")
LETTERS="ابجدهوزحطيكلمنسعفصقرشتثخذضظغ"
VALUE={c:(1+i%9)*10**(i//9) for i,c in enumerate(LETTERS)}
VALUE.update(dict(zip("پچژگةؤئء",(2,3,7,20,5,6,10,0))))
GROUPS={a+b+"عدد" for a in ("","و","ف","ب","ل","وب","ول","فب","فل") for b in ("","ال")}
MASK={p+b+c+x for p in ("","و","ف") for b in ("","ب") for c in ("","ال")
      for x in "اغفر هو غرس غريس وتر دال مقت را فرض عدد اسم نقص شد".split()} | GROUPS
QUERY={"BB00001.1278","BB00242.9","BH00004.346","BH00001.21","BH01964.2"}
FRACTION="تسعتسععشرعشر"
WAIT=re.compile(FRACTION+"(دقيقه|ثانيه|تاسعه|ان|اني|ساعت|ساعه|لحظه)صبر")


def get(t):
    with (HERE/t).open(encoding="utf8") as f:
        return list(csv.DictReader(f))


def val(word):
    return sum(VALUE[c] for c in word) if all(c in VALUE for c in word) else None


@lru_cache(maxsize=4096)
def usable(c):
    if c in "ـ‌‍" or u.category(c)[0]=="M":
        return ""
    if c.isalpha() and "ARABIC" in u.name(c,""):
        return c
    if c in "0123456789":
        return c
    return " "


def decoded(raw):
    for p,para in enumerate(paragraphs(raw),1):
        t=u.normalize("NFKC",para.translate(JUNK)).translate(FOLD)
        # Preserve gaps as barriers without counting them toward word offsets.
        lines=re.split(r"(?:[.]{3,})",t)
        doc=[]
        for i,line in enumerate(lines):
            if i:
                doc.append(None)
            clean="".join(usable(ch) for ch in line)
            tokens=re.findall("[0-9]+|[^0-9 ]+",clean)
            doc.extend("" if x=="انتهي" else x for x in tokens)
        yield p,doc


def bare(s):
    return s[2:] if len(s)>2 and s[:2]=="ال" else s


def walk(base,check):
    for key,entry,raw in records(base):
        seq=[]
        for p,words in decoded(raw):
            features=Counter()
            count=0
            num=False
            prev=None
            for word in words:
                if word is None:
                    prev=None
                    if check is not None:
                        seq.append("|")
                    continue
                count+=1
                if not word or word.isdecimal():
                    prev=None
                    if check is not None:
                        seq.append("|")
                    continue
                if check is not None:
                    seq.append(word)
                if prev in GROUPS:
                    num=True
                    if check is not None:
                        check["frame"].append((key,f"{p}.{count}",word,prev,val(word),val(bare(word))))
                elif word not in MASK:
                    for k in range(3,len(word)):
                        features[word[k-3:k+1]]+=1
                if check is not None and prev not in GROUPS and key.startswith("BH"):
                    if 1270 in (val(word),val(bare(word))):
                        check["outside"].append((key,p,word))
                prev=word
            if any(w and not w.isdigit() for w in words):
                yield f"{key}.{p}",features,num
        if check is not None:
            flat="".join(seq).replace("ة","ه")
            side=key[:2]
            check["simple"][side]+=flat.count(FRACTION)
            check["minute"][side]+=flat.count(FRACTION+"دقيقه")
            for match in WAIT.finditer(flat):
                check["wait"][key,match[1]]+=1


def run(base):
    check={"frame":[],"minute":Counter(),"simple":Counter(),"wait":Counter(),"outside":[]}
    freq=defaultdict(Counter)
    n=Counter()
    anchor={"BB00001.1278","BB00242.9"}
    testing={}
    for key,doc,num in walk(base,check):
        side=key[:2]
        n[side]+=1
        freq[side].update(doc.keys())
        if num:
            anchor.add(key)
        if key in QUERY:
            testing[key]=doc
    rows=get("reduced-frame.csv")
    frame=[(r["pin"],r["word"],r["form"],r["mark"],int(r["full"]) if r["full"] else None,
            int(r["value"]) if r["value"] else None) for r in rows]
    assert frame==check["frame"],(len(frame),len(check["frame"]))
    assert len(check["outside"])==73
    assert check["simple"]==Counter({"BB":34,"BH":1})
    assert check["minute"]==Counter({"BB":1,"BH":1})
    assert check["wait"]==Counter({("BB00001","ثانيه"):1,("BB00001","تاسعه"):1,("BH00004","دقيقه"):1})
    assert {r[2] for r in frame if r[0].startswith("BH") and 1270 in r[4:]}=={"غريس"}
    assert val("اغفر")-val("هو")==val("غريس")==1270
    assert val("وتر")-val("دال")==val("المقت") and val("مقت")==540
    print("frame",len(frame),"other 1270s",len(check["outside"]),"four and unit",check["simple"],check["minute"])
    expected=[r for r in get("prose-scores.csv") if r["mode"]=="four"]
    @lru_cache(maxsize=210000)
    def wt(side,g,c):
        return (1+log(c))*(1+log(n[side]+1)-log(1+freq[side][g]))
    def energy(vector):
        return sqrt(fsum(v*v for v in vector.values()))
    vectors={}
    indexed=defaultdict(set)
    for r in expected:
        key=r["query"]
        side=r["candidate"][:2]
        indexed[side].add(key)
        vectors[key]={g:wt(side,g,c) for g,c in testing[key].items()}
    observed=defaultdict(dict)
    for key,doc,num in walk(base,None):
        side=key[:2]
        cur={g:wt(side,g,c) for g,c in doc.items()}
        y=energy(cur)
        for q in indexed[side]:
            x=vectors[q]
            cross=x.keys() & cur.keys()
            observed[q][key]=fsum(x[z]*cur[z] for z in cross)/(energy(x)*y) if cross else 0
    for r in expected:
        a,b=r["query"],r["candidate"]
        results=observed[a]
        scope=results.keys() if r["panel"]=="all" else results.keys() & anchor
        ordinal=sum(results[t]+1e-12>=results[b] for t in scope)
        assert ordinal==int(r["rank"]) and len(scope)==int(r["size"])
        assert isclose(results[b],float(r["cosine"]),abs_tol=1e-10)
    assert len(expected)==12
    print("retrieval",n,len(expected),"rank checks passed")


if __name__=="__main__":
    parser=argparse.ArgumentParser(description=__doc__)
    parser.add_argument("collection",type=Path)
    run(parser.parse_args().collection)
