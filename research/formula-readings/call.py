"""A literal test of the greeting and last call in Q 10:10. See call-plan.md.
python3 -B call.py RAW OUT PRIVATE
"""
from collections import Counter
from pathlib import Path
from math import comb
import json,sys
from hashlib import sha256
from food import books,norm,write

OPEN='سبحانك اللهم'.split()
END='الحمد لله رب العالمين'.split()
PEACE={w+al+a+tail for w in ('و','') for al in ('ال','')for a,tail in
       [('سلام',''),('سلام','هم'),('تحية',''),('تحيت','هم')] if not (al and tail)}

def one(x,y):
    if abs(len(x)-len(y))>1:return False
    if len(x)==len(y):return sum(a!=b for a,b in zip(x,y))==1
    if len(x)>len(y):x,y=y,x
    return any(y[:i]+y[i+1:]==x for i in range(len(y)))

def closing(t):
    exact=t[-4:]==END
    near=[k for k in (3,4,5)if k<=len(t) and one(t[-k:],END)]
    extra=[i for i in range(1,5)if t[-4-i:-i]==END]
    return exact,near,extra

def inside(t):
    greeting=[i for i,w in enumerate(t)if w in PEACE]
    call=[i for i in range(max(0,len(t)-4),len(t)-1)
          if t[i]in ('اخر','واخر')and t[i+1].startswith('دعوا')]
    return greeting,call

def tests():
    assert one(END,END[:-1])
    assert one(END,['والحمد',*END[1:]])
    assert not one(END,END)
    assert closing(END+['امين'])==(False,[5],[1])
    assert inside('اخر دعواهم ان'.split())==([],[0])
    assert inside('تحيتهم فيها سلام'.split())==([0,2],[])
    assert not inside('سلامة فيها يااهل'.split())[0]
    assert inside('واخر دعواهم ان قل ما'.split())==([],[])
    assert norm('وَتَحِيَّتُهُم')in PEACE

def comparison(rows,name):
    a,b=[[r for r in rows if r['group']==g] for g in 'AB']
    m,n=len(a),len(b)
    i,j=sum(r['exact']for r in a),sum(r['exact']for r in b)
    ok=m*n>0
    p=sum(comb(m,x)*comb(n,i+j-x)for x in range(i,min(m,i+j)+1))/comb(m+n,i+j)
    return dict(scope=name,A=m,A_closes=i,B=n,B_closes=j,higher=int(i*n>j*m)if ok else '',
                fisher_greater=p if ok else '',marked=sum(r['marked']for r in rows))

def main(raw,out,private):
    tests()
    rows=[];snips=[];seen={}
    for pin,t,pos in books(raw):
        if not pin.startswith('BH') or t[:1]!=OPEN[:1]:continue
        a=t[:2]==OPEN
        group='A' if a else 'B'
        k=2 if a else 1
        exact,sizes,early=closing(t[k:])
        middle=t[k:-4] if exact else t[k:]
        greetings,calls=inside(middle)
        def loc(j):return '.'.join(map(str,pos[j]))
        def at(ids):return ' '.join(loc(i+k)for i in ids)
        tag=sha256(' '.join(t).encode()).hexdigest()
        seen.setdefault(tag,pin)
        close_at=loc(-4)if exact else ''
        near_at=at([len(t)-k-j for j in sizes])if not exact else ''
        early_at=at([len(t)-k-4-j for j in early]) if not exact else ''
        rows.append(dict(work=pin,group=group,words=len(t),first_equal=seen[tag],
                         exact=int(exact),start=close_at,one_edit=near_at,
                         before_end=early_at,greeting=at(greetings),call=at(calls)if exact else '',
                         marked=int(exact and bool(greetings or calls))))
        if exact or sizes or early:snips.append([pin,group,' '.join(t[:9]),' '.join(t[-18:])])
    print('review',len(snips))
    assert len(rows)>0
    summary=[comparison(rows,'all'),comparison([r for r in rows if r['work']==r['first_equal']],'distinct')]
    print(*summary,sep='\n')
    write(out/'call-counts.csv',summary)
    write(out/'call-sites.csv',rows)
    (private/'call-check.json').write_text(json.dumps(snips,ensure_ascii=False,indent=2))

if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
