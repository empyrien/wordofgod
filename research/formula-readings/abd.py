"""Frozen positional comparison around BB00027 ¶86. python3 -B abd.py RAW OUT PRIVATE
Indices in the position tables count normalized tokens from 1 in the whole work.
"""
from pathlib import Path
from collections import Counter
from hashlib import sha256
import csv,sys
from bisect import bisect_right
from physician import save
sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'after-nineteen'))
from stream import alphabet,records


def frames(words):
    for i,x in enumerate(words):
        if x not in PREFIX or i+3>=len(words):continue
        one=PREFIX[x];other='بعد' if one=='قبل'else 'قبل'
        j=i+2
        sep='none'
        if words[j]=='و':
            j+=1
            sep='separate'
        elif words[j]=='و'+other:sep='joined'
        if j+1>=len(words):continue
        if words[j]!=('و' if sep=='joined'else '')+other:continue
        if one=='بعد':yield i,j+1,sep,i+1,j+1
        else:yield i,j+1,sep,j+1,i+1

def trim(x):
    if len(x)>1 and x[0]in 'وف':x=x[1:]
    if len(x)>2 and x.startswith('ال'):x=x[2:]
    return x

def locate(t,a,b,key):
    return max((j for j in range(a,b) if key==t[j]),default=-1)

def coverage(t,i,r,u,l):
    if t[r]==t[u]:return 'same',-1,-1
    a=locate(t,l,i,t[r]);c=locate(t,l,i,t[u])
    if min(a,c)<0:return 'absent',a,c
    return ('reversed'if a>c else 'eligible'),a,c

def mid(t,a,c,i,rule):
    def f(s):
        if rule==0:return s
        if rule==1:return trim(s)
        g=trim(s)
        return g[:3]if len(g)>=3 else ''
    ends={f(t[a]),f(t[c]),''}
    # Retain distinct positions even if a type occurs at multiple sites.
    return [(j,k)for j in range(a+1,c)for k in range(max(i-8,c+1),i)
            if f(t[j])not in ends and f(t[j])==f(t[k])]

PREFIX={p+r:r for p in ('','و','ف','ب','ل','ك')for r in ('بعد','قبل')}

def tests():
    for pattern in ('بعد علمه و قبل دوامه','بعد علمه وقبل دوامه','قبل دوامه بعد علمه'):
        w=('علمه بهائه دوامه ذات بهاالله '+pattern).split()
        [(i,b,s,j,k)]=list(frames(w))
        assert w[j]=='علمه'and w[k]=='دوامه'and coverage(w,i,j,k,0)==('eligible',0,2)
        assert mid(w,0,2,5,0)==[]and mid(w,0,2,5,1)==[]and mid(w,0,2,5,2)==[(1,4)]
    assert not list(frames('بعد واحد وقبل'.split()))
    assert not list(frames('بعد واحد و بعد اثنين'.split()))
    assert coverage('ب ا ا ب'.split(),2,2,3,0)==('reversed',1,0)

def main(raw,out,private):
    tests()
    _,f=alphabet(raw)
    rows=[];detail=[];texts=[]
    def make(j,k):return str(j+1)+'~'+str(k+1)
    prior=set(r['text']for r in csv.DictReader((Path(__file__).resolve().parents[1]/'letter-meanings/passages.csv').open()))
    explicit=set(r['work']for r in csv.DictReader((Path(__file__).resolve().parent/'data/pair-labels.csv').open()))
    for p,fam,lang,b,words in records(raw,('BB','BH','AB')):
        t=[f[x]for x in words]
        soft=None
        for i,e,s,j,k in frames(t):
            g=bisect_right(b,i);h=bisect_right(b,e)
            l=b[g-1]if g else 0
            start=max(i-64,0)
            key=f'P{len(rows)+1:04}'
            lo=max(l,start)
            base,a,c=coverage(t,i,j,k,lo)
            excerpt=' '.join(t[start:e+1])
            row=dict(id=key,work=p,family=fam,panel=p[:2],paragraph=g+1,start=i+1,last=e+1,
                 unit=int(g==h),conjunction=s,direction='after_before' if j<k else 'before_after',
                 first=t[j],last_term=t[k],source=int(p in prior),glosses=int(p in explicit),
                 status=base,a=a+1,c=c+1,sha256=sha256(excerpt.encode()).hexdigest())
            rows.append(row)
            if soft is None:soft=list(map(trim,t))
            for code,view,limit in [('paragraph',t,lo),('wider',t,start),('trim',soft,lo),('wider_trim',soft,start)]:
                status,a,c=coverage(view,i,j,k,limit)
                if status not in ('reversed','eligible'):continue
                x=dict(id=key,work=p,mode=code,adjacent=int(i==c+1),status=status,
                       a=a+1,c=c+1,gap=c-a,extends=int(a<l or c<l or h!=g))
                for r,v in enumerate(('exact','bare','three')):
                    items=mid(t,a,c,i,r)if status=='eligible'else[]
                    x[v]=' '.join(make(m,n) for m,n in items)
                detail.append(x)
            texts.append(f'{key} {p} {g+1} '+' '.join(t[start:i])+' [ '+' '.join(t[i:e+1])+' ] '+' '.join(t[e+1:e+18]))
    save(out/'abd-frames.csv',rows)
    if detail:save(out/'abd-repeats.csv',detail)
    private.mkdir(exist_ok=True)
    (private/'abd.txt').write_text('\n'.join(texts)+'\n')
    print(len(rows),len(detail),Counter((z['conjunction'],z['unit'])for z in rows))
    print(Counter((u['mode'],u['status'])for u in detail))
    print('three', [(u['id'],u['work'],u['mode']) for u in detail if u['three']][:22])
if __name__=='__main__':main(*map(Path,sys.argv[1:]))
