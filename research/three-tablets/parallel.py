"""Match descriptions of past Tablets without consulting identity metadata.

python3 -B parallel.py RAW OUTPUT
Dhabih exclusions are read by id only. The independent census provides their IDs.
"""
from collections import defaultdict,Counter
from pathlib import Path
from itertools import groupby
import re
import sys
from context import fold, read, write, HERE

DOC=re.compile('^[وفبكل]?(?:ال)?(?:لوح|كتاب|ورق[هة]|صحيف[هة]|رسال[هة]|مكتوب|نامه)(?:ا|ي|ك|كم|نا)?$')
PAST=re.compile('^[وف]?(?:ال)?(?:قبل|سابق|پيش|پيشتر|پيشين|ماضي)(?:ا|ه|ها|ي)?$')
AR=set('اليك اليكم عليك عليكم لك لكم وقل قل امرناك امرناكم وصيناك وصيناكم امرتك كتبناك كتبناكم ذكرتك اوصيناك ذكرناك عرفناك ارسلناك'.split())
FA=set('تو شما جناب انجناب جنابتان بآن‌جناب بآنحضرت انحضرت ترا بتو بشما حضرتت'.split())
FA={fold(w) for w in FA}
VERB=('ارسال','نازل','نزول','فرستاد','مرقوم','مسطور','رقم','رسيد','وصول','واصل','صادر','نوشت','مذكور','ذكر')
ADD=set('يا اي ايها ايتها جناب حضرت سيد سيدي مولاي مولانا سيدنا ملا اقا شيخ بهاءاللہ'.split())
ADD={fold(w) for w in ADD}
BLOCK=7
RADIUS=70
K=4


def corpus(raw):
    for l in (raw/'forms.tsv').open():
        if not l.startswith('BH'):continue
        fields=l.split()
        if len(fields)<3:continue
        h,p,*a=fields
        yield h,int(p),tuple(map(fold,a))


def signals(u):
    for j,s in enumerate(u):
        if not DOC.fullmatch(s):
            continue
        env=u[max(0,j-BLOCK):j+BLOCK+1]
        if not any(PAST.fullmatch(t) for t in env): continue
        if not (set(env)&AR or any(t.endswith(('اليك','اليكم','عليك','عليكم')) for t in env)):
            if not (set(env)&FA and any(t.startswith(VERB) for t in env)):
                continue
        yield j


def grams(u,center=None):
    lo,hi=(0,len(u)) if center is None else (max(0,center-RADIUS),min(len(u),center+RADIUS+1))
    blocked=set()
    for j in range(max(0,lo-3),hi):
        if u[j] in ADD:
            blocked.update(range(j,j+4))
    if center is not None:
        blocked.update(range(center-BLOCK,center+BLOCK+1))
    for i in range(lo,hi-K+1):
        if not any(j in blocked for j in range(i,i+K)):
            g=u[i:i+K]
            if all(g):yield i,g


def design(raw,family,excluded):
    lead=[]
    controls={}
    for h,group in groupby(corpus(raw),key=lambda r:r[0]):
        if family[h] in excluded and h!='BH00646':continue
        rows={p:u for _,p,u in group}
        points=[(p,j) for p,u in rows.items() for j in signals(u)]
        if not points:continue
        hit={p for p,_ in points}
        others=sorted(p for p in rows if p not in hit)
        for p,j in points:
            record=(h,p,j)
            lead.append(record)
            if others:
                q=min(others,key=lambda n:(abs(len(rows[n])-len(rows[p])),n))
                # Quantile of a token center. The output stays inside the paragraph.
                controls[record]=q,(2*j+1)*len(rows[q])//(2*len(rows[p]))
    chosen={}
    panel=[]
    for h,p,j in sorted(lead):
        block=family[h]
        if block in excluded:continue
        winner=block not in chosen
        chosen.setdefault(block,(h,p,j))
        c,d=controls.get((h,p,j),(0,-1))
        panel.append(dict(pin=h,family=block,paragraph=p,word=j+1,
                          other=c,position=d+1,selected=int(winner)))
    # Separately test the known anaphor rather than the first for this family.
    cal=[r for r in lead if r[:2]==('BH00646',5)]
    assert len(cal)>=1
    trials={}
    for i,rec in enumerate(sorted(chosen.values()),1):
        trials[i,'pointer']=rec
        if rec in controls:
            trials[i,'matched']=(rec[0],*controls[rec])
    trials[0,'calibration']=cal[0]
    return trials,panel


def one(points):
    """Each point is a matching four-word start pair with a family count."""
    groups=defaultdict(list)
    for i,j,df in points:
        groups[i-j].append((i,j,df))
    best=None
    for row in groups.values():
        row.sort()
        for _,g in groupby(enumerate(row),key=lambda x:x[1][0]-x[0]):
            a=[p for _,p in g]
            rank=(-len(a),min(z for i,j,z in a),a[0][0],a[0][1])
            if best is None or rank<best:best=rank
    if best is None:return 0,0,-1,-1
    return (-best[0],*best[1:])


def two(points):
    a,f,x,y=one(points)
    b,g,u,v=one([(i,j,d) for i,j,d in points
                if (i>=x+a+3 or i+4<=x) and (j>=y+a+3 or j+4<=y)])
    return (a+b,a,b,x+1,y+1,u+1,v+1,f,g)


def gather(raw,ts,family,excluded):
    sources=defaultdict(list)
    for t,(h,p,j) in ts.items():
        sources[h,p].append((t,j))
    lookup=defaultdict(list)
    for h,p,u in corpus(raw):
        for t,j in sources.get((h,p),[]):
            for i,g in grams(u,j):
                lookup[g].append((t,i))
    family_hits=defaultdict(set)
    targets=defaultdict(list)
    for h,p,u in corpus(raw):
        for i,g in grams(u):
            if g not in lookup:continue
            family_hits[g].add(family[h])
            if len(family_hits[g])<=20:
                targets[g].append((h,p,i))
    matched=defaultdict(list)
    for g,s in lookup.items():
        df=len(family_hits[g])
        if 2<=df<=20:
            for t,i in s:
                for h,p,j in targets[g]:
                    if family[h]==family[ts[t][0]]:continue
                    if t[0] and family[h] in excluded:continue
                    matched[t,h,p].append((i,j,df))
    return matched


def score(ts,matched,family):
    matches=[]
    primary=[]
    results=defaultdict(list)
    for (t,h,p),pts in matched.items():
        s=two(pts)
        results[t].append((s,h,p))
    for t in sorted(ts):
        h,p,j=ts[t]
        base=dict(trial=t[0],arm=t[1],source=h,paragraph=p,word=j+1)
        scored=sorted(results[t],key=lambda b:(-b[0][0],-b[0][1],b[1],b[2]))
        reps={}
        for (n,a,b,x,y,u,v,f,g),target,k in scored:
            key=family[target]
            matches.append(dict(**base,target=target,section=k,family=key,score=n,
                                first=a,second=b,x=x,y=y,u=u,v=v,df1=f,df2=g,
                                representative=int(key not in reps)))
            reps.setdefault(key,(n,target,k))
        s,q,r=next(iter(reps.values()),(0,'',''))
        tied=sum(n==s for n,_,_ in reps.values())
        primary.append(dict(**base,candidates=len(reps),best=s,tied=tied,
                            target=q if tied==1 else '',section=r if tied==1 else '',
                            call=int(s>=5 and tied==1)))
    return matches,primary


def fixture():
    assert list(signals(tuple(map(fold,'و لقد انزلنا لک من قبل لوحا و فیه'.split()))))==[6]
    assert list(signals(tuple(map(fold,'در لوح قبل مخصوص آن جناب نازل شد'.split()))))==[1]
    assert not list(signals(tuple(map(fold,'کتابی در پیش او مرقوم شد'.split()))))
    assert two([(a,a,2) for a in range(6)])[:3]==(6,6,0)
    assert two([(0,12,2),(1,13,2),(5,1,4),(6,2,4)])==(4,2,2,1,13,6,2,2,4)
    assert two([(0,0,5),(1,1,3),(3,9,2),(4,10,2)])[:4]==(2,2,0,4)
    assert not list(grams(tuple('a'*14),7))
    assert [i for i,g in grams(('a','b','c','d','يا','e','f','g','h','i','j','k'))]==[0,8]


def main(raw,out):
    fixture()
    fam={r['pin']:r['family'] for r in read(raw/'records.csv') if r['pin'].startswith('BH')}
    excluded={fam[r['pin']] for r in read(HERE/'data/recipients.csv')}
    ts,cohort=design(raw,fam,excluded)
    cells=gather(raw,ts,fam,excluded)
    matches,calls=score(ts,cells,fam)
    out.mkdir(exist_ok=True,parents=True)
    write(out/'pointers.csv','pin family paragraph word other position selected',cohort)
    base='trial arm source paragraph word '
    write(out/'pairs.csv',base+'target section family score first second x y u v df1 df2 representative',matches)
    write(out/'calls.csv',base+'candidates best tied target section call',calls)
    print(len(cohort),'pointers,',len(set(t[0] for t in ts if t[0])),'families')
    print(Counter((r['arm'],r['call']) for r in calls))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
