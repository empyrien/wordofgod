"""Arithmetic and paired expressions in a published commentary. Coordinates only.
python3 -B ends.py RAW QURAN OUT PRIVATE
"""
import sys,re,json,csv
from pathlib import Path
from collections import Counter,defaultdict
from itertools import groupby,permutations
from hashlib import sha256
from functools import cache
import numpy as np
from food import books,mark,norm,write

ALPH='ابجدهوزحطيكلمنسعفصقرشتثخذضظغ'
VAL={v:(i%9+1)*10**(i//9)for i,v in enumerate(ALPH)}
VAL.update({'ء':1,'ة':5,'پ':2,'چ':3,'ژ':7,'گ':20})
P=('هو','العلي','العظيم')
N=('الحي','القيوم')
LABELS=('عشر','عشرة','عشره','عشرا','ده','صدوده','عَشْرَةٍ')
DIGITS=set(VAL.values())
def ab(s):return sum(VAL[x]for x in s)
def he(x):return 'هو'if x=='وهو'else x
def defname(x):return x.startswith('ال')and len(x)>=4
def pair(a,i):return tuple(a[i:i+2])
def possible(a):
    return [i for i in range(len(a)-4) if he(a[i])=='هو'
            and defname(a[i+1])and defname(a[i+2])]

def event(work,line,w,loc):
    if len(w)<6 or not (defname(w[-2])and defname(w[-1])):return
    z=possible(w)
    if not z:return
    j=z[0]
    a,b=pair(w,j+1)
    x,y=pair(w,len(w)-2)
    forbidden=any(u in [N,P[1:]]for u in zip(w,w[1:]))
    target=[x[2:],y[2:]]
    prod=ab('هو')*(len(a)+len(b))
    m,n=map(ab,target)
    d=[prod-m,prod-n]
    return dict(work=work,paragraph=line,length=len(w),pronoun=loc[j],first=loc[-2],last=loc[-1],
                eligible=len(z),multiplier=len(a)+len(b),product=prod,penultimate=m,final=n,
                hit=''.join(str(i+1)for i,r in enumerate(d)if r==0),
                unit=''.join(str(i+1)for i,r in enumerate(d)if abs(r)==1),
                add=''.join(str(i+1)for i,r in enumerate(d)if r in DIGITS),
                remove=''.join(str(i+1)for i,r in enumerate(d)if any(-r==VAL[c]for c in target[i])),
                model=int(forbidden),signature=sha256(' '.join([a,b,x,y]).encode()).hexdigest(),
                text=sha256(' '.join(w).encode()).hexdigest())

def count_events(rows,which,cond,rng):
    n=len(rows)
    if n==0:return dict(collection=which,sample=cond,entries=0,unique_hits=0,hits=0,
                      penultimate=0,final=0,unit=0,add=0,remove=0,mean='',rank='',p='',passes='')
    idx=defaultdict(list)
    for i,r in enumerate(rows):
        idx[sum(r['length']>a for a in (15,30,60))].append(i)
    z=np.zeros(10000,np.int64)
    for pos in idx.values():
        x=np.array([rows[i]['product']for i in pos])
        y=np.array([[rows[i][a]for a in ('penultimate','final')]for i in pos])
        z[0]+=int(np.any(x[:,None]==y,axis=1).sum())
        for j in range(1,10000):
            z[j]+=np.any(x[:,None]==y[rng.permutation(len(x))],axis=1).sum()
    assert int(z[0])==sum(bool(r['hit'])for r in rows)
    uniq=len({r['signature']for r in rows if r['hit']})
    rank=int(np.sum(z>=z[0]))
    return dict(collection=which,sample=cond,entries=n,unique_hits=uniq,hits=z[0],
                penultimate=sum('1'in r['hit']for r in rows),final=sum('2'in r['hit']for r in rows),
                unit=sum(bool(r['unit'])for r in rows),add=sum(bool(r['add'])for r in rows),
                remove=sum(bool(r['remove'])for r in rows),mean=round(float(z[1:].mean()),7),
                rank=rank,p=rank/len(z),passes=int(rank/len(z)<=.01/3 and uniq>1))

def phrase_cases(pin,w,ptr,positions,snips):
    def loc(i):return '.'.join(map(str,ptr[i]))
    for i,x in enumerate(w):
        if he(x)in P and i+2<len(w):
            q=(he(x),*map(he,w[i+1:i+3]))
            if set(q)==set(P):
                order=''.join(str(1+P.index(a))for a in q)
                after=''.join(map(mark,w[i+3:i+103]))
                flag=int(set('567')<=set(after))
                positions.append(dict(work=pin,place=loc(i),case=order,he='',times='',number='',stage=after,flag=flag))
                if flag or order=='132':
                    snips.append([pin,loc(i),order,' '.join(w[max(0,i-15):i+103])])
        if x==N[0]and pair(w,i)==N:
            has=int(i>0 and he(w[i-1])=='هو')
            lo=max(0,i-has-100);hi=min(len(w),i+102)
            times=[j for j in range(lo,hi)if 'ضرب'in w[j]]
            labels=[j for j in range(lo,hi)if w[j].endswith(LABELS)]
            flag=int(bool(times and labels))
            positions.append(dict(work=pin,place=loc(i),case='life',he=has,
                times=' '.join(map(loc,times)),number=' '.join(map(loc,labels)),stage='',flag=flag))
            if flag:snips.append([pin,loc(i),'life',' '.join(w[lo:hi])])

def build(raw,quran,out,tmp):
    assert ab('هو')==11 and ab('علي')==110
    assert ab('اللسان')==ab('العالم')==172
    assert sha256(quran.read_bytes()).hexdigest()=='d8a8adff387f60ce3ff7dbe3238dd9b27120bfe29d8fcb07ad2e89cad37cefd4'
    positions=[];snips=[];rows=[]
    def add(pin,p,seq,pointers):
        r=event(pin,p,seq,pointers)
        if r:
            rows.append(r)
            if r['hit']or r['unit']or r['add']or r['remove']:
                i=pointers.index(r['pronoun'])
                snips.append([pin,p,'product',r['product'],r['hit'],r['unit'],r['add'],r['remove'],
                              ' '.join(seq[i:i+3]+['…']+seq[-2:])])
    for chapter in json.loads(quran.read_bytes()):
        for verse in chapter['verses']:
            pairs=[(t,x) for t,s in enumerate(verse['text'].split(),1) if (x:=norm(s))]
            add('Q'+str(chapter['id']),verse['id'],[x for t,x in pairs],[t for t,x in pairs])
    reference,=[r for r in rows if r['work']=='Q2'and r['paragraph']==255]
    assert reference['hit']=='1'and reference['product']==110
    for pin,w,ptr in books(raw):
        phrase_cases(pin,w,ptr,positions,snips)
        lo=0
        for p,grp in groupby(ptr,key=lambda x:x[0]):
            loc=[i for _,i in grp]
            add(pin,p,w[lo:lo+len(loc)],loc)
            lo+=len(loc)
        assert lo==len(w)
    rng=np.random.default_rng(27082911)
    results=[]
    for which in ('Q','BB','BH'):
        group=[r for r in rows if r['work'].startswith(which)and
           (not (r['work']=='Q2'and r['paragraph']==255)if which=='Q'else not r['model'])]
        results.append(count_events(group,which,'all',rng))
        distinct=list({r['text']:r for r in group}.values())
        results.append(count_events(distinct,which,'distinct',rng))
    hist=[]
    for which in ('BB','BH'):
        for case in [''.join(a)for a in permutations('123')]+['life','he_life']:
            a=[r for r in positions if r['work'].startswith(which)and
               (r['case']==case or case=='he_life'and r['case']=='life'and r['he'])]
            hist.append(dict(collection=which,case=case,instances=len(a),works=len({r['work']for r in a}),
                         cues=sum(r['flag']for r in a)))
    for label,table in [('products',rows),('product-counts',results),('anchors',positions),('order',hist)]:
        write(out/('ends-'+label+'.csv'),table)
    (tmp/'ends-look.json').write_text(json.dumps(snips,ensure_ascii=False,indent=1))
    print('candidates',len(rows),'look',len(snips))
    print(*results[::2],sep='\n')

if __name__=='__main__':build(*map(Path,sys.argv[1:]))
