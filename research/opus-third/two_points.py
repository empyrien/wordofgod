"""A contiguous comparison with two free slots. See two-points-plan.md.
python3 -B two_points.py COLLECTION QURAN_JSON PRAYERS OUTPUT.json
"""
from collections import Counter
from pathlib import Path
import sys

from actions import pieces
from check_actions import streams
from order_check import encoded, put

SUFFIXES="ني ه ها كم هم نا".split()
START={"خلقت"+u:u for u in SUFFIXES}


def strip(word):
    return word[1:] if word[:1] in ("و","ف") else word


def find(pars):
    for seg in pieces(pars):
        for j,t in enumerate(seg):
            suf=START.get(strip(t.norm))
            if suf is None:
                continue
            group=seg[j:j+7]
            words=[strip(a.norm) for a in group]
            if words[1:3]!=["رزقت"+suf,"امت"+suf]:
                continue
            yield dict(suffix=suf,paragraph=t.par,word=t.word,
                       view=[list(z) for z in group],x=words[3] if len(words)>3 else "",
                       y=words[4] if len(words)>4 else "",believing=words[5:]==["مؤمنا","بك"])


def test():
    def m(t):return list(find([(2,t)]))
    one="خلقتني و رزقتني و أمتّني"
    assert m(one+" وأحييتني وابعثتني مؤمناً بك")[0]["believing"]
    assert not m(one+" ... و احييتني وبعثتني")[0]["x"]
    assert m("فخلقتنا فرزقتنا وامتنا انتهى واحببتنا")[0]["x"]==""
    assert m("خلقتني ورزقتني وامتنا")==m(one.replace("رزقتني","ثم رزقتني"))==[]
    assert m(one+" و احببتني")[0]["x"]=="احببتني"
    assert not m(one.replace("رزقتني","و و رزقتني"))
    assert not m(one+" و احييتني و ابتليتني عندك مؤمناً بك")[0]["believing"]


def run(folder,quran,prayers,dest):
    total=Counter()
    seen=[]
    for panel,pin,fam,paras in streams(folder,quran,prayers):
        total[panel]+=1
        for item in find(paras):
            seen.append(dict(item,panel=panel,pin=pin,family=fam))
    assert total==dict(BB=651,BH=11661,AB=10908,Quran=114,prayers=10)
    votes=[]
    taken=set()
    others=[]
    for m in sorted(seen,key=lambda a:(a["pin"],a["paragraph"],a["word"])):
        if m["pin"]=="BB00117":
            continue
        others.append(m)
        key=(m["family"],m["suffix"])
        if key in taken:
            continue
        votes.append(m)
        taken.add(key)
    counts={}
    for name,data in (("others",others),("by_family",votes)):
        counts[name]={}
        for u in SUFFIXES:
            rows=[r for r in data if r["suffix"]==u]
            counts[name][u]={k:Counter(r[k] for r in rows) for k in ("panel","x","y")}
    put(dest,encoded(dict(records=total,occurrences=seen,families=votes,counts=counts)))
    print("Total",total,len(seen))
    for k in counts:
        print(k,[(u,dict(d["panel"]),dict(d["x"])) for u,d in counts[k].items() if d["panel"]])
    print("Immediately followed",[(r["pin"],r["paragraph"]) for r in seen if r["believing"]])


if __name__=="__main__":
    test()
    if len(sys.argv)>1:
        run(*map(Path,sys.argv[1:]))
