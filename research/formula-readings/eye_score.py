"""Compare frozen location calls with controls and aligned readings. No training.
python3 -B eye_score.py OUT
"""
from eye_deck import read,write,Counter,Path,sys,defaultdict
from math import fsum


def tail(probs,count):
    f=[1.]
    for t in probs:
        f=[x*(1-t)+y*t for x,y in zip(f+[0.],[0.]+f)]
    return min(1.,fsum(f[count:]))


def run(out):
    cases=read(out/'eye-deck.csv')
    marks=read(out/'eye-answers.csv')
    names=('first','second')
    assert Counter((r['team'],r['item'])for r in marks)==Counter((t,r['item'])for t in names for r in cases)
    after={(r['team'],r['item']):int(r['after'])for r in marks}
    priors=defaultdict(set)
    for d in read(out/'eye-differences.csv'):
        if int(d['eligible']):priors[d['pin']].add(int(d['after']))
    rows=[];stats=[]
    for r in cases:
        item,h,kind,n=r['item'],r['pin'],r['kind'],int(r['n'])
        a,b=[after[t,item]for t in names]
        joint=a if a and b and abs(a-b)<=2 else 0
        goal=priors[h]if kind=='test'else {int(r['cut'])}if kind=='omit'else set()
        def dist(i):return min((abs(k-i)for k in goal),default=n)
        near=sum(dist(i)<=2 for i in range(4,n-3))
        for t,i in zip((*names,'joint'),(a,b,joint)):
            assert not i or 4<=i<=n-4
            rows.append(dict(team=t,item=item,kind=kind,pin=h,p=r['p'],n=n,sites=len(goal),
                  opportunities=n-7,favorable=near,after=i,exact=int(i>0 and i in goal),
                  hit=int(i>0 and dist(i)<=2),both=int(a*b>0),apart=abs(a-b)if a*b else ''))
    for t in (*names,'joint'):
        for k in ('omit','intact','test'):
            items=[r for r in rows if r['kind']==k and r['team']==t]
            active=[r for r in items if r['after']]
            probs=[r['favorable']/r['opportunities']for r in active]
            hits=sum(r['hit']for r in active)
            s=dict(team=t,panel=k,n=len(items),with_site=sum(bool(r['sites'])for r in items),
                   calls=len(active),both=sum(r['both']for r in items),
                   exact=sum(r['exact']for r in active),hit=hits,expected=round(fsum(probs),8),
                   tail=tail(probs,hits)if any(probs)else '')
            stats.append(s);print(t,k,s['calls'],s['exact'],s['hit'],s['tail'])
    write(out/'eye-locations.csv',rows)
    write(out/'eye-summary.csv',stats)


if __name__=='__main__':
    assert abs(tail([.5,.5,.5],2)-.5)<1e-12
    run(Path(sys.argv[1]))
