"""Read only after committing predictions.json. Token locations are one-based."""
from predict_pairs import *
def unpack(x):
    return bare(x) or x
def joined(w):
    for i,t in enumerate(w):
        p=after(w,i+1)
        if p:yield [unpack(t),unpack(p[0])]
def score(w,r,c):
    pin,n,k,i,context,num,indices,guess=r
    diagnostic=False
    if k in ('A','A0'):
        assert (w[i-1] in (context[-1],'ال'+context[-1]))
        options=list(joined(w[i:i+35]))
        diagnostic=guess in options
        actual=options[0] if options else []
    elif k=='B':
        actual=[]
        for _ in range(2):
            p=frame(w,i,num[0])
            if not p:break
            actual.append(p[0]);i=p[1]+1
    else:
        actual=[bare(w[i-1]),bare(after(w,i)[0])]
        assert sorted(map(val,actual))==num
    a,b=guess
    return (actual,guess==actual,guess[::-1]==actual,diagnostic,
            sorted(guess,key=val)==actual,sorted(guess,key=lambda x:-c[x])==actual)
def evaluate(f,d,reserve=False):
    db=read(f)
    batch=defaultdict(list)
    for ix,r in enumerate(d['predictions']):batch[tuple(r[:2])].append((ix,r))
    marks=[];counts=defaultdict(Counter);types=defaultdict(lambda:defaultdict(Counter))
    for pin,n,w in eligible(db,reserve):
        for ix,r in batch.pop((pin,n),[]):
            k=r[2]
            actual,hit,rev,anywhere,small,freq=score(w,r,db[2])
            marks.append([ix,actual,*map(int,(hit,rev,anywhere,small,freq))])
            c=counts[k]
            c.update(dict(total=1,hit=hit,reverse=rev,loose=anywhere,small=small,frequency=freq,empty=len(actual)<2,first=bool(actual and actual[0]==r[-1][0])))
            t=types[k][tuple(r[-1])]
            t.update(dict(hit=hit,rev=rev,n=1))
    assert not batch and len(marks)==len(d['predictions'])
    for k,ts in types.items():
        c=counts[k]
        c.update(dict(guesses=len(ts),types_hit=sum(t['hit']>0 for t in ts.values()),types_reverse=sum(t['rev']>0 for t in ts.values()),
                      majority=sum(t['hit']>t['rev'] for t in ts.values()),minority=sum(t['hit']<t['rev'] for t in ts.values())))
    return dict(counts={k:dict(c) for k,c in counts.items()},marks=sorted(marks))
if __name__=='__main__':
    d=json.loads((HERE/'predictions.json').read_text())
    outcome=evaluate(Path(sys.argv[1]),d)
    print(outcome['counts'])
    for k in ('A','A0','B','C=','C'):
        cases=[(d['predictions'][i],actual) for i,actual,*_ in outcome['marks'] if d['predictions'][i][2]==k]
        print(k,'first',cases[0])
        print('exact', [r for r,actual in cases if r[-1]==actual][:3])
    archive(HERE/'outcome.json',outcome)
