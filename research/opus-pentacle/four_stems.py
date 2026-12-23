"""Find external windows, count overlap and compare order. See four-stems-plan.md.

python3 -B four_stems.py COLLECTION NEW_FOLDER
"""
from collections import Counter,defaultdict
from pathlib import Path
from itertools import permutations,combinations
from math import factorial
import random,csv,sys
from stem_crossing import normalize,inclusion,save

EARLY="BB00005"
LONG="BB00110"
SHORT="BB00245"
BOTH=[(LONG,8),(SHORT,4)]
ALTS={"المذج":"السذج","السزج":"السذج"}
GUESS="الجوهر الطرز الجرد السذج اليقن".split()
SIDE="المتجاهر المتطارز المتجارد المتساذج المتياقن".split()


def read():
    with Path("stems/links.csv").open(encoding="utf8")as f:
        rows=[x for x in csv.DictReader(f)if x["source"]=="print"]
    words=tuple(r["subject"]for r in rows)
    free=tuple(i for i,r in enumerate(rows)if not r["calendar"])
    assert len(set(words))==len(words)==24 and len(free)==8
    return words,free


def find(pin,family,paras):
    pos,ws=[],[]
    for n,para in paras:
        x=normalize(para).split()
        ws.extend(x)
        pos.extend((n,i+1)for i in range(len(x)))
    groups=[]
    for i in range(2,len(ws)):
        if ws[i-2]=="من" and ws[i-1] in ("ذلك","ذالك"):
            if not groups or i-groups[-1][-1]>12:
                groups.append([])
            groups[-1].append(i)
    windows=[]
    for run in groups:
        for j in range(len(run)-3):
            ix=run[j:j+4]
            prefix=[" ".join(ws[i-4:i-2]) if i>=4 else "" for i in ix]
            same=bool(prefix[0]) and len(set(prefix))==1
            windows.append(dict(pin=pin,family=family,first="%d.%d"%pos[ix[0]],last="%d.%d"%pos[ix[-1]],
                                prior=prefix[0]if same else "",same=int(same),heads=[ws[i]for i in ix]))
    return windows


def check_paras(records):
    guesses=[]
    groups=[]
    for pin,n in BOTH:
        d=records[pin]
        allrows=[]
        for k in range(n,11 if pin==LONG else 8):
            w=normalize(d[k]).split()
            for i in range(2,len(w)):
                if w[i-2]=="من"and w[i-1]in("ذلك","ذالك"):
                    pref=" ".join(w[i-4:i])
                    # Rubrics are known (four pairs). Printed word spacing and one
                    # spelling vary in BB00245. Retain all variants within a rubric.
                    if (not allrows or k!=allrows[-1][0]["paragraph"]
                            or (pin==LONG and k==8 and pref!=allrows[-1][0]["frame"])):
                        allrows.append([])
                    allrows[-1].append(dict(pin=pin,paragraph=k,index=i+1,frame=pref,word=w[i],following=w[i+1]))
        assert len(allrows)==4
        for k,seq in enumerate(allrows,1):
            groups.append(dict(pin=pin,group=k,expected=5 if k>1 else "",length=len(seq),
                               frame=seq[0]["frame"],spellings=" | ".join(dict.fromkeys(z["frame"]for z in seq)),order=" ".join(z["word"]for z in seq),
                               followers=" ".join(z["following"]for z in seq)))
        body=normalize(d[n]).split()
        for i,p in zip(((32,46,53) if pin==LONG else (40,54,61)),("البدع","الازل","القرب")):
            at=body[i-1]if len(body)>=i else ""
            before=" ".join(body[i-3:i-1]) if at else ""
            guesses.append(dict(pin=pin,paragraph=n,index=i,expected=p,actual=at,prior=before,
                                letter=int(p==at),framed=int(p==at and before in ("من ذلك","من ذالك"))))
    return guesses,groups


def shared(seq,others,fold,kind):
    n=len(seq)
    assert len(set(seq))==n==24
    hits=[]
    masks=set()
    for row in others:
        z=[ALTS.get(w,w)for w in row["heads"]]if fold else row["heads"]
        common=[1<<i for i,w in enumerate(seq)if w in z]
        mask=sum(common)
        if not mask:
            continue
        masks.add(mask)
        if len(common)<3:
            continue
        for j in range(n-3):
            q=list(seq[j:j+4])
            same=len(set(q)&set(z))
            if same>=3:
                hits.append(dict(scope=kind,variants=int(fold),**{k:v for k,v in row.items()if k!="heads"},
                                 text=" ".join(row["heads"]),start=j+1,shared=same,
                                 exact=int(z==q),swapped=int(z==[q[1],q[0],q[2],q[3]])))
    return masks,hits


def bounds(masks):
    # Compute maximal external overlap once for each possible set, irrespective of order.
    table={}
    for c in combinations((1<<n for n in range(24)),4):
        bits=sum(c)
        table[bits]=max([bin(bits & m).count("1")for m in masks]or[0])
    return table


def statistic(table,a):
    return max(table[x+y+z+t]for x,y,z,t in zip(a,a[1:],a[2:],a[3:]))


def trials(masks,free):
    ref=[1<<n for n in range(24)]
    value=bounds(masks)
    observed=statistic(value,ref)
    rng=random.Random(400524)
    result=[]
    for label in ("fixed", "free"):
        h=Counter()
        if label=="fixed":
            x=ref.copy()
            for a in permutations([ref[i]for i in free]):
                for i,y in zip(free,a):
                    x[i]=y
                h[statistic(value,x)]+=1
        else:
            for _ in range(100000):
                x=ref.copy()
                rng.shuffle(x)
                h[statistic(value,x)]+=1
        n=sum(h.values())
        assert n==(factorial(8) if label=="fixed" else 100000)
        ge=sum(v for k,v in h.items()if k>=observed)
        result.append(dict(kept=label,maximum=observed,at_least=ge,shuffles=n,
                           histogram=" ".join("%d=%d"%(k,h[k])for k in sorted(h)),
                           tail_numerator=ge+int(label=="free"),tail_denominator=n+int(label=="free")))
    return result


def ordering(seq,others,fold):
    def heads(z):
        return tuple(ALTS.get(w,w) if fold else w for w in z)
    partners={heads(r["heads"])for r in others if set(heads(r["heads"]))==set(seq[:4])}
    if not partners:
        return {"partners":0,"actual_direct":"","actual_either":"","all":"","either":"","direct":""}
    def score(q):
        return q in partners,(q[1],q[0],q[2],q[3]) in partners
    x,y=score(seq[:4])
    steps=[score(q)for q in permutations(seq[:4])]
    return dict(partners=len(partners),actual_direct=int(x),actual_either=int(x or y),all=len(steps),
                either=sum(any(z)for z in steps),direct=sum(z[0]for z in steps))


def run(src,dest):
    dest.mkdir()
    seq,free=read()
    other=[]
    known={}
    total=Counter()
    for pin,family,paras in inclusion.readings(src):
        if pin[:2]not in ("BB","BH"):continue
        total[pin[:2]]+=1
        if pin in (EARLY,LONG,SHORT):
            known[pin]=dict(paras)
        if family==inclusion.GROUPS[EARLY]["main"]:
            continue
        other+=find(pin,family,paras)
    print("Records",total,"windows",len(other))
    gs,labels=check_paras(known)
    save(dest,"guesses",gs)
    save(dest,"groups",labels)
    at=normalize(known[EARLY][487]+" "+known[EARLY][488]).split()
    j=at.index("الطرز")
    assert j>=60
    left=at[j-60:j]
    marks=("السلط","سلط","السلطان","الاربعة","اربعة","اربع","الاربع","اربعين","الخمسة","خمسة","خمس","الخمس","شاء","شاءالله","المشية","مشية","الامر","امر")
    found=[dict(token=m,count=left.count(m),distance=" ".join(str(60-i)for i,w in enumerate(left)if w==m))for m in marks]
    save(dest,"before",found)
    hits=[]
    reports=[]
    for kind,rows in [("fixed",[r for r in other if r["same"]]),("all",other)]:
        for v in (False,True):
            masks,these=shared(seq,rows,v,kind)
            hits.extend(these)
            adj=ordering(seq,rows,v)
            runs=trials(masks,free)
            for trial in runs:
                reports.append(dict(scope=kind,variants=int(v),windows=len(rows),pins=len({r["pin"]for r in rows}),
                                    **trial,**adj))
            print(kind,v,[(x["maximum"],x["at_least"])for x in runs],len(these),
                  sorted(set((z["pin"],z["shared"])for z in these))[:12],adj)
    save(dest,"windows",hits)
    save(dest,"null",reports)


if __name__=="__main__":
    q=tuple(range(1,25))
    assert ordering(q,[{"heads":[2,1,3,4]}],False)["either"]==2
    assert statistic({15:3,30:4},[1,2,4,8,16])==4
    run(*(Path(x)for x in sys.argv[1:]))
