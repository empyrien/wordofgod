"""Check quantity without revealing the readings. Keep every selection in order.
python3 -B asked_yield.py RAW AQDAS_XHTML OUT
"""
import sys,csv
from pathlib import Path
from hashlib import sha256
from functools import lru_cache
from statistics import median
from collections import Counter
import asked_shift as method
RESEARCH=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(RESEARCH/'voices-in-letters'))
from panel import corpus,brackets,fold,read
sys.path.insert(0,str(RESEARCH/'abjad-weights'))
from questions import read_questions
sys.path.insert(0,str(RESEARCH/'book-pointers'))
from score import value,normalize


def write(file,rows):
    with file.open('w',newline='')as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader();w.writerows(rows)


@lru_cache(maxsize=200000)
def pair(token):
    w=normalize(token)
    return w,value(w) if w and ' 'not in w else None


def exchanges(raw,book):
    for z in read_questions(book):
        a=normalize(z.question).split();b=normalize(z.answer).split()
        yield ('formal',f'Q{z.id:03}',z.id,'fa',[(i+1,str(i+1),w)for i,w in enumerate(a)],
               [(i+1,str(i+1),w)for i,w in enumerate(b)])
    best={}
    for m in read(raw/'records.csv'):
        h=m['pin']
        if h[:2]not in ('BH','BB'):continue
        t=h[:2],m['family']
        k=-int(m['words']),h
        best[t]=min(best.get(t,k),k)
    use={h for n,h in best.values()}
    for h,fam,lang,where,pp in corpus(raw):
        if h not in use:continue
        w=[s for g in pp for s in g]
        seq=[fold(s)for s in w]
        ranges=brackets(seq)
        if not ranges:continue
        locs=[f'{p}.{j+1}'for p,g in zip(where,pp)for j in range(len(g))]
        def part(I):return [(i+1,locs[i],w[i])for i in I]
        for j,z in enumerate(ranges,1):
            if not z or not all(z):continue
            a,b=z;panel=h[:2]
            yield panel,h,j,lang,part(a),part(b)
            if len(a)>=50 and len(b)>=200:
                yield panel+'50',h,j,lang,part(a[-50:]),part(b[:200])


def make(raw,book):
    for panel,h,j,lang,a,b in exchanges(raw,book):
        x=[pair(t[-1])for t in a];y=[pair(t[-1])for t in b]
        failed=sum(not n for w,n in x+y)
        ix=method.extract(x,y) if not failed else []
        assert sorted(set(ix))==ix
        text=[y[i][0]for i in ix]
        asked={n for w,n in x}
        digits=[y[i][1]for i in ix]
        record=dict(panel=panel,pin=h,id=j,lang=lang,left=a[0][1],right=a[-1][1],
             start=b[0][1],end=b[-1][1],question=len(x),answer=len(y),invalid=failed,n=len(ix),
             distinct=len(set(text)),article=sum(n-31 in asked for n in digits),
             suffix=sum(n+10 in asked for n in digits),touch=sum(t+1==s for t,s in zip(ix,ix[1:])),
             sha256=sha256(' '.join(text).encode()).hexdigest(),positions=' '.join(b[i][1]for i in ix))
        yield record,x,y,ix


def run(raw,book,out):
    method._test()
    print(sha256(book.read_bytes()).hexdigest())
    rows=[r for r,*_ in make(raw,book)]
    write(out/'asked-yield.csv',rows)
    totals=[]
    for panel in ['formal','BB','BH','BB50','BH50']:
        group=[r for r in rows if r['panel']==panel]
        keep=[r for r in group if not r['invalid']]
        def mid(k):return median(q[k]for q in keep)if keep else 0
        r=dict(panel=panel,pairs=len(group),usable=len(keep),works=len(set(q['pin']for q in keep)),
               q=mid('question'),a=mid('answer'),words=mid('n'),distinct=mid('distinct'),
               short=sum(q['n']<12 for q in keep),long=sum(q['n']>=12 for q in keep),
               maximum=max((q['n']for q in keep),default=0),qualifies=int(len(keep)>=12 and mid('n')>=12))
        print(r,flush=True);totals.append(r)
    write(out/'asked-yield-size.csv',totals)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
