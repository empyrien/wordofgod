"""Does 'with the eye of truth' predict reversal? See eye-plan.md.
python3 -B eye.py                     # invented cases
python3 -B eye.py SOURCES NEW_OUTPUT [LOCAL]  # local excerpts for inspection only
"""
from collections import Counter,defaultdict
from fractions import Fraction as F
from functools import lru_cache
from itertools import combinations,product
from math import comb
from pathlib import Path
import csv,json,random,re,sys
from ending import inclusion,normalize,stream

SKIP=set('الله الذي التي اللذي اللتي الذين اللاتي اللائي اللتان اللذان اللتين اللذين'.split())
ART=re.compile(r'[وف]?(?:[بك]?ال|لل)(.+)$')
MASC=re.compile(r'[وف]?(?:[بك]?(?:ال)?|ل)(?:احاط|محيط)(?:ت|تا|وا|ا|ان|ون|ين|ه|هما|ها|هن|هم)?$')
CONJ=('ف','و')
SEE={'تري','فتري','وتري'}
KEY={'الحقيقه','الحق'}
FIRST={'بعين','وبعين','فبعين'}
KNOWN=inclusion.GROUPS['BB00005']['main']
EXTRA=['به چشم حقيقت','بچشم حقيقت','به چشم حق','بچشم حق','به عين حقيقت','بعين حقيقت']
PERSIAN=[x.split() for x in EXTRA]
FIELDS=['panel','pin','family','cue','width','word','paragraph','offset','surface','enough',
        'opportunities','reversed','kept','score','strong']
PAIRS=FIELDS[:9]+['x','y','left1','left2','right1','right2','reversed','strong']
LENS=(12,24,60)


def writed(dest,name,fields,rows):
    with (dest/(name+'.csv')).open("x",encoding="utf-8",newline="") as f:
        z=csv.DictWriter(f,fields,lineterminator="\n")
        z.writeheader()
        z.writerows(rows)


def normal(s):
    return normalize(s).replace("ة","ه").split()


@lru_cache(maxsize=75000)
def article(word):
    m=ART.fullmatch(word)
    if m:
        core=m[1]
        if core=='حق' or len(core)>=3 and 'ال'+core not in SKIP:
            return core


def cues(w):
    main=[];extra=[];fa=[]
    for i,z in enumerate(w):
        u=i-1 if z[0] not in CONJ and i and w[i-1] in CONJ else i
        if z in FIRST and i+1<len(w):
            v=w[i+1]
            if v in KEY:
                main.append((u,i+2))
            elif v.startswith("ال") and len(v)>2:
                extra.append((u,i+2))
        if z[0] in CONJ and len(z)>1:
            z=z[1:]
        if z in ("به","بچشم","بعين"):
            for pat in PERSIAN:
                if z==pat[0] and w[i+1:i+len(pat)]==pat[1:]:
                    fa.append((u,i+len(pat)))
    for j,k in main:
        yield "main",j,k
        if w[k-1]=='الحقيقه':
            yield "truth",j,k
    for j,k in main+extra:
        yield "all-eyes",j,k
    for j,k in extra:
        yield "blocked" if any(j-y<24 and x-k<24 for x,y in main) else "other",j,k
    for j,k in fa:
        yield "persian",j,k


def once(names,a,b):
    keep={}
    for i in range(a,b):
        v=names[i]
        if v:
            keep[v]=None if v in keep else i
    return {k:v for k,v in keep.items() if v is not None}


def pairs(names,words,j,k,width):
    assert j>=width and k+width<=len(words)
    a=once(names,j-width,j); b=once(names,k,k+width)
    for x,y in combinations((t for t in a if t in b),2):
        if a[y]-a[x]>6 or abs(b[y]-b[x])>6:
            continue
        rev=b[x]>b[y]
        def includes(s,t):
            return any(MASC.fullmatch(z)for z in words[min(s,t)+1:max(s,t)])
        strong=rev and includes(a[x],a[y]) and includes(b[x],b[y])
        yield dict(x=x,y=y,left1=a[x]+1,left2=a[y]+1,right1=b[x]+1,right2=b[y]+1,
                   reversed=int(rev),strong=int(strong))


def table(names,words,focuses=None):
    # A matching form at indices a<b crosses a two-word pivot [j,j+2)
    # exactly when j is in the interval below. Distinctness is checked later.
    by=defaultdict(list)
    for i,name in enumerate(names):
        if name:
            by[name].append(i)
    cand=Counter()
    for idx in by.values():
        for m,a in enumerate(idx):
            for l in range(m+1,len(idx)):
                b=idx[l]
                if b-a>25:break
                low=max(12,a+1,b-13);high=min(len(names)-14,a+12,b-2)
                if high>=low:cand.update(range(low,high+1))
    for j,n in cand.items():
        if n>=2:
            group=list(pairs(names,words,j,j+2,12))
            if group:yield j,group


def verb(out,names,words):
    n=len(words)
    marks={j for j,t in enumerate(words)if t in SEE}
    near={i for j in marks for i in range(max(12,j-7),min(n-14,j+6)+1)}
    starts={i for i in marks if 12<=i<=n-14}
    for key,size in [("all",max(0,n-25)),("near",len(near)),("start",len(starts))]:
        out[key]["positions"]+=size
    for j,z in table(names,words):
        v=sum(t['reversed']for t in z)
        for key in (["all"]+(["near"] if j in near else [])+(["start"] if j in starts else [])):
            out[key].update(usable=1,pairs=len(z),reversed=v,opposite=int(v>0))


def signed(d):
    values=[v for v in d if v]
    n=len(values)
    if n==0:return "all tied" if d else "no pairs",None
    obs=sum(values)
    if n<=20:
        return 'exact',F(sum(sum(x)>=obs for x in product(*[(x,-x) for x in values])),2**n)
    rng=random.Random(13621362)
    hit=sum(sum(v if rng.getrandbits(1) else -v for v in values)>=obs for _ in range(99999))
    return "sample",F(hit+1,100000)


def sign_interval(k,n):
    # Two-sided Clopper-Pearson 95% interval on the fraction of positive non-ties.
    if not n:return (0.,1.)
    def lb(m):
        if not m:return 0.
        lo=0.;hi=1.
        for _ in range(53):
            p=(lo+hi)/2
            t=sum(comb(n,i)*p**i*(1-p)**(n-i) for i in range(m,n+1))
            if t<.025:lo=p
            else:hi=p
        return hi
    return lb(k),1.-lb(n-k)


def stats(rows,panels):
    for panel in panels:
        cases=defaultdict(list)
        for r in rows:
            if r['panel']==panel:cases[r["width"],r["cue"]].append(r)
        for width in LENS:
            stats={}
            for marker in ("main","truth","other","all-eyes","persian"):
                by=defaultdict(list)
                rs=cases[width,marker]
                for r in rs:
                    if r["opportunities"]:by[r["family"]].append(r["score"])
                stats[marker]={k:sum(s)/len(s) for k,s in by.items()}
                yield dict(panel=panel,width=width,cue=marker,occurrences=len(rs),full=sum(x["enough"] for x in rs),
                           usable=sum(map(len,by.values())),works=len(by),pairs=sum(x["opportunities"] for x in rs),
                           reversed=sum(x["reversed"]for x in rs),strong=sum(x["strong"]for x in rs),
                           works_reversed=len({x["family"]for x in rs if x["reversed"]}),
                           mean=str(sum(stats[marker].values())/len(by))if by else "")


def differences(rows,panel):
    sample=[x for x in rows if x['panel']==panel and x["width"]==12 and x["opportunities"]]
    opposite={x["family"]for x in sample if x["cue"]=="main" and x["reversed"]}
    def avg(label):
        by=defaultdict(list)
        for r in sample:
            if r["cue"]==label:by[r["family"]].append(r["score"])
        return {k:sum(t)/len(t) for k,t in by.items()}
    a,b=avg("main"),avg("other")
    keys=sorted(a.keys()&b.keys())
    d=[a[k]-b[k] for k in keys]
    n=len(d);m=sum(bool(x)for x in d);k=sum(x>0 for x in d)
    mode,p=signed(d)
    z=sum(d)/n if d else None
    lo,hi=sign_interval(k,m)
    return dict(panel=panel,eligible=n,paired_positive=k,nonties=m,reversing_paired=len(opposite&set(keys)),
                difference=str(z)if n else "",positive_lower=lo,positive_upper=hi,
                scheme=mode,upper=float(p)if p is not None else "",
                passes=int(n>=10 and len(opposite&set(keys))>=3 and z>0 and p is not None and p<=F(1,40)),
                paired_works=" ".join(keys))


def study(base,dest,local=None):
    dest.mkdir(); rows=[];links=[];excerpts=[]
    texts=defaultdict(Counter)
    verbs=defaultdict(lambda:defaultdict(Counter))
    seen=Counter()
    for panel,pin,family,paragraphs in stream(base):
        if panel in ('BB','BH'):
            seen[panel]+=1
            if family==KNOWN:panel="calibration"
        words=[];address=[]
        for n,line in paragraphs:
            w=normal(line)
            words.extend(w);address.extend((n,i+1) for i in range(len(w)))
        art=[article(w) for w in words]
        texts[panel].update(records=1,tokens=len(words))
        if panel in ('BB','BH','calibration'):verb(verbs[panel],art,words)
        for label,j,k in cues(words):
            names=art if label!="persian" else [s if len(s)>=3 else None for s in words]
            for width in LENS:
                q,o=address[j]
                meta=dict(panel=panel,pin=pin,family=family,cue=label,width=width,
                          word=j+1,paragraph=q,offset=o,surface=" ".join(words[j:k]))
                full=j>=width and k+width<=len(words)
                chosen=list(pairs(names,words,j,k,width)) if full else []
                m=len(chosen); rev=sum(x['reversed']for x in chosen)
                rows.append(dict(**meta,enough=int(full),opportunities=m,reversed=rev,kept=m-rev,
                            score=F(2*rev-m,m)if m else '',strong=sum(x['strong']for x in chosen)))
                for link in chosen:
                    links.append(dict(**meta,**link))
                if local and label in ("main","other","persian") and width==12 and (label=="main" or m):
                    excerpts.append(dict(**meta,x=" ".join(words[max(0,j-24):k+24]),pairs=chosen))
    assert seen=={"BB":651,"BH":11661}
    writed(dest,"sites",FIELDS,rows)
    writed(dest,"pairs",PAIRS,links)
    sums=list(stats(rows,sorted(texts)))
    writed(dest,"counts",list(sums[0]),sums)
    test=[differences(rows,p)for p in ["BB","BH"]]
    writed(dest,"transfer",list(test[0]),test)
    details=[]
    for key,d in sorted(verbs.items()):
        for label,x in sorted(d.items()):
            details.append(dict(panel=key,check=label,**{k:x[k] for k in ('positions','usable','pairs','reversed','opposite')}))
    writed(dest,"sight",list(details[0]),details)
    with (dest/"coverage.json").open("x",encoding="utf8") as f:
        json.dump(texts,f,ensure_ascii=False,indent=1,sort_keys=True);f.write("\n")
    if local:
        with local.open("x",encoding="utf8") as f:
            for ex in excerpts:f.write(json.dumps(ex,ensure_ascii=False)+'\n')
    for x in sums:
        if x['cue']=="main"and x["width"]==12:print(*x.values())
    print("Known",[(r['pin'],r['paragraph'],r['x'],r['y'],r['strong']) for r in links
                   if r["width"]==12 and r["panel"]=="calibration" and r["cue"]=="main"][:9])
    for t in test:print(t)


def check():
    w=normal("الهواء قد احاط ذلك الهيكل ولكن في ذلك لو تري بعين الحقيقة تري الهيكل محيط بالهواء")
    a=["هو"]*4+w+["لم"]*12
    v=[article(s)for s in a];r=list(cues(a))
    assert r[0][0]=="main" and len(r)==3
    j,k=r[0][1:]
    p=list(pairs(v,a,j,k,12))
    assert len(p)==1 and p[0]["strong"]==p[0]["reversed"]==1
    assert article("وللكتاب")=="كتاب" and article("والله")==None and article("فبالحق")=="حق"
    assert list(cues(normal("به چشم حقیقت")))==[("persian",0,3)]
    assert list(cues(normal("فبعين الحق")))[0]==("main",0,2)
    assert signed([F(1),F(1),F(1)])==("exact",F(1,8))
    assert signed([F(1),F(-1),F(0)])==("exact",F(3,4))
    assert abs(sign_interval(0,10)[1]-.3084971078187608)<1e-9
    rnd=random.Random(4521)
    for repeat in range(80):
        a=rnd.choices("الهواء الماء الكتاب العلم الرأس القلب احاط هو هي عن مثل ما".split(),k=repeat+12)
        ns=[article(t) for t in a]
        slow={j:p for j in range(12,len(a)-13) if (p:=list(pairs(ns,a,j,j+2,12)))}
        assert dict(table(ns,a))==slow
    print("Eye controls passed")


if __name__=="__main__":
    check()
    if len(sys.argv)>1:study(*(Path(x)for x in sys.argv[1:]))
