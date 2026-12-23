"""Test returns of frequent list subjects. See double-use-plan.md.
python3 -B double_use.py COLLECTION LOCAL_LIST_FOLDER NEW_DIRECTORY
"""
from pathlib import Path
from collections import Counter,defaultdict
from fractions import Fraction as F
from math import comb
import sys,hashlib,json
from positional import read,write
from same_leaf import witnesses
from ending import normalize,inclusion
from ink_manuscript import places,tokens as words

PRE=[""]+"ال ل لل ب بال ك كال ت ي ن ا م الم".split()
POST=[""]+"ه ها هم هن ك كم كن نا ي ان ون ين ات".split()


def key(w):
    return w[2:]if w.startswith("ال")else w


def eligible(w):
    return len(key(w))==3


def safe(t):
    return not(set(t)&set("واي"))and t[0]!=t[1]and t[1]!=t[2]


def forms(w):
    t=key(w)
    assert len(t)==3
    a,b,c=t
    stems={u+t for u in PRE}
    stems.update(u+r for u in ["","ال"] for r in ("ت"+a+"ا"+b+c,a+"ا"+b+c,
                                                    "مت"+a+"ا"+b+c,"م"+a+"ت"+b+c))
    return {z+s+p for s in stems for p in POST for z in ("","و","ف")}


def parse(subjects,windows):
    whole=Counter(t for t in subjects if t and eligible(t))
    stripped=Counter(key(t)for t in whole)
    need={u for w in windows for u in w}
    mentions=defaultdict(list)
    for w in whole:
        for token in forms(w)&need:
            mentions[token].append(w)
    return whole,{t:mentions[t][0]for t in need if len(mentions[t])==1 and stripped[key(mentions[t][0])]==1},stripped


def discovery(dest):
    table=[];detail=[];only=[]
    values=read("movement/words.csv")
    for src,tag,page,z in witnesses():
        raw=[u for i,row in enumerate(z["text"].split("/"),1)for u in words(row,page,i)]
        text=[r.text for r in raw]
        a=places(text,"من ذلك القرب".split())[0]+5
        j=places(text,"تحرك ذلك".split())[0]
        b=next(i+2 for i in range(j+2,len(text))if text[i]in ("واذا","اذا"))
        assert 0<b-a<=len(text)-a and len(text)-a>=64
        for clear in (0,1):
            subjects=[r["head"]for r in values if r["source"]==src and r["clear"]==str(clear)]
            assert len(subjects)==96
            row=[t.clear if clear else t.text for t in raw]
            contexts=[row[a:b],row[a:a+64]]
            counts,lookup,stripped=parse(subjects,contexts)
            for size,span in zip(("motion","64"),contexts):
                label=dict(source=src,reader=tag,clear=clear,window=size,width=len(span))
                found=Counter(lookup[t]for t in span if t in lookup)
                for k,x in enumerate(span):
                    if x in lookup:
                        w=lookup[x]
                        detail.append(dict(**label,index=k+1,line=raw[a+k].line,word=x,subject=w,
                                           times=counts[w],positions=" ".join(str(i)for i,v in enumerate(subjects,1)if v==w),
                                           strict=int(x==w),strong=int(safe(key(w)))))
                for mode in ("pattern","exact","strong"):
                    used={w for w in counts if stripped[key(w)]==1 and (mode!="strong"or safe(key(w)))}
                    seen=used&set(found)if mode!="exact"else used&set(span)
                    double={w for w in used if counts[w]==2}
                    table.append(dict(**label,mode=mode,eligible=len(used),matched=len(seen),doubles=len(double),
                                      hits=len(seen&double),found=" ".join(sorted(seen)),repeated=" ".join(sorted(seen&double))))
                if not clear:
                    for w in set(subjects)-set(counts):
                        if w and w in span:only.append(dict(**label,head=w,count=span.count(w)))
    write(dest,"discovery",table)
    write(dest,"tokens",detail)
    write(dest,"short",only,fields="source reader clear window width head count".split())
    for z in table:
        if z["clear"]==0 and z["mode"]=="pattern"and z["window"]=="motion":print(z["reader"],z["width"],z["found"])


def estimate(z,text,sample):
    start,end=z["start"]-1,z["end"]
    assert text[start:start+2]==z["anchor"].split()and text[end-1]==z["words"][-1]
    prior=text[max(0,start-64):start]
    after=text[end:end+68]
    names=z["words"]
    counts,lookup,strip=parse(names,[prior,after])
    for mode in ("pattern","exact","strong","no_last_two","skip4"):
        post=after[4:68]if mode=="skip4"else after[:64]
        keep={w for w in counts if strip[key(w)]==1 and counts[w]<=2}
        if mode=="strong":keep={w for w in keep if safe(key(w))}
        if mode=="no_last_two":keep-=set(names[-2:])
        before=keep&set(prior)if mode=="exact"else keep&{lookup.get(t)for t in prior}
        later=keep&set(post)if mode=="exact"else keep&{lookup.get(t)for t in post}
        label=dict(panel=sample,method=mode,id=z["id"],pin=z["pin"],family=z["family"],
                   before=len(prior),after=len(post),complete=int(len(prior)==len(post)==64))
        d=[]
        for n in [1,2]:
            group={w for w in keep if counts[w]==n}
            pre=len(group&before)
            nxt=len(group&later)
            d.append(F(nxt-pre,len(group))if group else None)
            label.update({k+str(n):v for k,v in dict(subjects=len(group),prior=pre,later=nxt,
                          previous=" ".join(sorted(group&before)),following=" ".join(sorted(group&later))).items()})
        delta=d[1]-d[0]if None not in d and label["complete"]else None
        yield dict(**label,difference=str(delta)if delta is not None else "",
                   sign=""if delta is None else (delta>0)-(delta<0))


def run(collection,base,dest):
    f=base/"lists.jsonl"
    assert hashlib.sha256(f.read_bytes()).hexdigest()==Path("position-runs/sha256.txt").read_text().strip()
    cases=[json.loads(s)for s in f.read_text().splitlines()]
    dest.mkdir()
    discovery(dest)
    chosen=defaultdict(list)
    for k in ("main","wide"):
        for z in cases:
            if z[k]and not z["discovery"]:chosen[z["pin"]].append((k,z))
    result=[]
    for pin,family,p in inclusion.readings(collection):
        if pin not in chosen:continue
        text=[w for _,s in p for w in normalize(s).split()]
        for k,z in chosen.pop(pin):
            assert z["family"]==family
            result.extend(estimate(z,text,k))
    assert not chosen
    write(dest,"lists",result)
    summary=[]
    for k in ("main","wide"):
        for author in ("BB","BH"):
            for mode in ("pattern","exact","strong","no_last_two","skip4"):
                r=[x for x in result if x["method"]==mode and x["panel"]==k and x["pin"][:2]==author]
                c=Counter(x["sign"]for x in r)
                n=c[1]+c[-1];p=F(sum(comb(n,a)for a in range(c[1],n+1)),2**n)
                usable=[x for x in r if x["sign"]!=""]
                row=dict(panel=k,author=author,method=mode,lists=len(r),full=sum(x["complete"]for x in r),
                         comparable=len(usable),up=c[1],equal=c[0],down=c[-1],one_sided=float(p),
                         passes=int(n>=5 and p<=F(1,40)))
                for keyname in ("subjects1","prior1","later1","subjects2","prior2","later2"):
                    row[keyname]=sum(z[keyname]for z in usable)
                summary.append(row)
                if mode=="pattern":print(*row.values())
    write(dest,"tests",summary)


def tests():
    for w,tokens in [("السكن",["يسكن","تسكن","ويسكن","المستكن","المتساكن"]),
                     ("القرب",["التقارب","والتقارب","المقترب","تقارب"]),
                     ("العلم",["علم","العلم","المعتلم","المتعالم"])]:
        assert set(tokens)<=forms(w)
    assert not parse(["قرب","القرب"],[["القرب"]])[1]
    assert safe("قرب")and not safe("شيء")and not safe("عزز")
    assert "خالق" not in parse(["العلم"],[["خالق"]])[1]


if __name__=="__main__":
    tests()
    run(*(Path(s)for s in sys.argv[1:]))
