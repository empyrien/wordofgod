"""Does the sound of an explicit letter anticipate the cadence?
python3 -B ha.py RAW OUTPUT [PRIVATE_CONTEXT]
"""
from pathlib import Path
from collections import defaultdict,Counter
from bisect import bisect_right
from fractions import Fraction
from math import lcm
from itertools import product
from random import Random
import sys
from springs import fold,write
from descriptions import records

NAMES='الف باء تاء ثاء جيم حاء خاء دال ذال راء زاء زاي سين شين صاد ضاد طاء ظاء عين غين فاء قاف كاف لام ميم نون هاء واو ياء'.split()
SOUNDS={a+b:b.removesuffix('ء')[-2:] for a in ('','ال')for b in NAMES}
CUES={a+b:b for a in ('','و','ف') for b in 'يا ايها حرف اذكر ذكر'.split()}
PRIMARY=('BH','BB')
SEED=2543
REPS=9999


def sites(row):
    w=[t for _,_,t in row]
    ep=[i for i,(p,*_) in enumerate(row) if i+1==len(w) or row[i+1][0]!=p]
    for i,token in enumerate(w):
        if not i or token not in SOUNDS or w[i-1] not in CUES:continue
        z=SOUNDS[token]
        e=bisect_right(ep,i)
        start=e-int(ep[e-1]==i)
        par=len(ep)-e>=3 and start>=3
        word=i>=100 and len(w)-i>100
        # When the cue is the last word its own location is not an outcome.
        ends=[w[j].endswith(z) for j in ep]
        yield dict(p=row[i][0],i=row[i][1],at=i+1,term=token,before=CUES[w[i-1]],tail=z,
                   w_left=sum(t.endswith(z) for t in w[i-100:i]) if word else '',
                   w_right=sum(t.endswith(z) for t in w[i+1:i+101]) if word else '',
                   p_left=sum(ends[start-3:start]) if par else '',
                   p_right=sum(ends[e:e+3]) if par else '')


def score(rows,letter,count,author):
    R=defaultdict(list)
    for r in rows:
        if not r['id'].startswith(author) or r[letter+'_left']=='':continue
        R[r['id']].append((int(r[letter+'_left']),int(r[letter+'_right'])))
    keys=sorted(R)
    n=len(keys)
    before=[Fraction(sum(a for a,b in R[k]),len(R[k])) for k in keys]
    after=[Fraction(sum(b for a,b in R[k]),len(R[k])) for k in keys]
    change=[b-a for a,b in zip(before,after)]
    up=sum(x>0 for x in change)
    down=sum(x<0 for x in change)
    den=lcm(*(q.denominator for q in change))
    vals=[int(x*den) for x in change]
    obs=sum(vals)
    exact=n<14
    if exact:
        total=2**n
        hits=sum(sum(x*y for x,y in zip(v,vals))>=obs for v in product([-1,1],repeat=n))
    else:
        total=REPS+1
        gen=Random(SEED)
        hits=1+sum(sum(x if gen.getrandbits(1) else -x for x in vals)>=obs for _ in range(REPS))
    return dict(author=author,unit=letter,per=count,sites=sum(map(len,R.values())),records=n,
                up=up,down=down,tie=n-up-down,
                left=float(sum(before)/n) if n else '',right=float(sum(after)/n) if n else '',
                exact=int(exact),exceed=hits,trials=total,tail=hits/total if n else '')


def main(raw,out,private=None):
    assert len(NAMES)==29 and SOUNDS['الهاء']=='ها' and SOUNDS['الف']=='لف' and 'ها' not in SOUNDS
    mock=[(p,i+1,t) for p in range(1,8) for i,t in enumerate(
        ['ق']*34+(['ذكر','الهاء','نغماتها'] if p==4 else ['قولها']))]
    r,=sites(mock)
    assert r['p_right']==3==r['p_left'] and r['w_right']==3 and r['w_left']==2,r
    rows=[]
    counts=Counter()
    f=private.open('w') if private else None
    for h,line in records(raw):
        counts[h[:2]]+=1
        if h=='BH00076':continue
        for a in sites(line):
            num=len(rows)+1
            rows.append(dict(n=num,id=h,**a))
            if f:
                i=a['at']-1
                print(num,h,a['p'],*('['+t+']' if i==j else t for j,(_,_,t) in
                      enumerate(line) if i-7<=j<=i+11),file=f)
    if f:f.close()
    out.mkdir(exist_ok=True,parents=True)
    write(out/'ha.csv',' '.join(rows[0]),rows)
    result=[score(rows,k,n,a) for a in PRIMARY for k,n in [('w',100),('p',3)]]
    write(out/'ha-transfer.csv',' '.join(result[0]),result)
    print(counts,'including BH00076',len(rows),'sites excluding BH00076')
    for r in result:print(r)


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
