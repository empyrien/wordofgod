"""Continuation and rivals at frozen positions. python3 -B cue_rivals.py RAW PREP OUT"""
from cue import read,write,volumes,offered,sys,Path,letters,defaultdict
import random
from bisect import bisect_right
from itertools import accumulate
from fractions import Fraction

def prefix(a,b):
    """Edit distance with no free prefix. Select earliest optimal endpoint."""
    assert a
    pe=defaultdict(int)
    for i,x in enumerate(a):pe[x]|=1<<i
    last=1<<(len(a)-1)
    pv,mv,d=-1,0,len(a)
    best,end=d,0
    for j,y in enumerate(b,1):
        x=pe[y]|mv
        z=(((pe[y]&pv)+pv)^pv)|pe[y]
        hp=mv|~(z|pv);hm=pv&z
        d+=int(bool(hp&last))-int(bool(hm&last))
        if d<best:best,end=d,j
        hp=(hp<<1)|1
        pv=(hm<<1)|~(x|hp)
        mv=hp&x
    return best,end


def reference(a,b):
    row=list(range(len(b)+1))
    for i,x in enumerate(a,1):
        r=[i]
        for j,y in enumerate(b,1):
            r.append(min(row[j]+1,r[-1]+1,row[j-1]+int(x!=y)))
        row=r
    return min(row),row.index(min(row))


def check():
    r=random.Random(6294)
    for n in [1,2,7,11,31,32,63,64,65,130,723]:
        s=''.join(r.choices('abcde',k=n))
        for b in [s,'',s[3:],s[:2]+'x'+s[2:],'x'+s+s[:2],''.join(r.choices('abcde',k=n+11))]:
            assert prefix(s,b)==reference(s,b)


def others(raw,length):
    rival={}
    for row in (raw/'forms.tsv').open():
        if not row.startswith('BH'):continue
        h,p,*w=row.split()
        if not w or letters(w[0])not in ('الهي','اللهم'):continue
        body=letters(''.join(w))
        if 3*length<=4*len(body)<=5*length:
            rival[f'{h}-{int(p)}']=[v for x in w if (v:=letters(x))]
    return rival


def scores(choices,truth,doc,cut,skip):
    text=''.join(s for p,i,s in doc)
    ends=list(accumulate(len(s)for p,i,s in doc))
    a=cut+len(''.join(choices[truth][:skip]))
    rows=[]
    for k,w in choices.items():
        body=''.join(w[skip:])
        d,z=prefix(body,text[a:a+len(body)*6//5+12])
        if k==truth:
            assert reference(body,text[a:a+len(body)*6//5+12])==(d,z)
        p,paragraph,_=doc[bisect_right(ends,a+z-1)]
        rows.append(dict(item=k,letters=len(body),edits=d,sim=round(1-d/len(body),6),
                         reached=int(d*5<=len(body)),last=p,paragraph=paragraph,begin=a,end=a+z))
    loss=lambda v:Fraction(v['edits'],v['letters'])
    rows.sort(key=loss)
    for r in rows:r['rank_through']=sum(loss(v)<=loss(r)for v in rows)
    return rows


def run(raw,prep,out):
    check()
    _,bank=offered(raw)
    assert list(bank)==['BH00009-33']
    truth='BH00009-34'
    choices=others(raw,723)
    assert choices[truth]==bank['BH00009-33'][1]
    loc={(int(r['volume']),r['zone']):int(r['end'])for r in read(out/'page-cue-positions.csv')if int(r['gate'])}
    assert len(loc)==4
    report=[];matches=[]
    for v,zone,doc in volumes(prep):
        for skip in (0,2):
            group=scores(choices,truth,doc,loc[v,zone],skip)
            row=next(r for r in group if r['item']==truth)
            alt=next(r for r in group if r['item']!=truth)
            q=dict(volume=v,zone=zone,skip=skip)
            data=dict(**q,comparison=len(choices),**row,best_alt=alt['item'],
                      alt_sim=alt['sim'],over70=sum(r['edits']*10<=3*r['letters']for r in group))
            report.append(data)
            matches.extend(dict(**q,**r)for r in group)
            print(v,zone,skip,len(choices),row['rank_through'],row['sim'],row['last'],alt['item'],alt['sim'])
    write(out/'page-cue-proof.csv',report)
    write(out/'page-cue-rivals.csv',matches)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
