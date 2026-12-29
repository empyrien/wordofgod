"""Use Claude Code's reader with the same de-spaced inputs and paired permutations as ribbon.py.
python3 -B beam.py RAW OUT pilot CACHE [quick]
"""
from pathlib import Path
import csv,sys,time,hashlib,json
from collections import defaultdict
import numpy as np
import claude_vertical as cv
from material import N,SIDES,material,report,ab,save,orders
from ribbon import ranked

def fold(s):return s.replace('ء','ا')
def learn(raw):
    paragraphs=[fold(t)for t in ab(raw)]
    corpus='|'.join(''.join(cv.words(t))for t in paragraphs)
    return cv.train(paragraphs),corpus
def unmarked(page,corpus):
    clean=[]
    for line in page:
        x=fold(line)
        assert cv.words(x)==[x] and len(x)==len(line)
        assert x[5:35]not in corpus
        clean.append(x)
    return clean

def identity_score(lm,bank):
    score,g,trace=cv.decode(lm,bank,range(17),True)
    sel=[int(t.prior[:,int(np.argmin(abs(cv.GRID-g)))].argmax())for t in bank]
    geo=[(int(t.s[p]),int(t.e[p]))for p,t in zip(sel,bank)]
    pred=[(x,y) for x,y,_,_ in trace]
    return score,g,pred,geo

def rerun(lm,bank,order,cache,score):
    """Continue only at the next complete shuffle in a private cache."""
    if not cache.is_file():cache.write_text('')
    done=[]
    with cache.open()as f:
        for j,line in enumerate(f):
            pos,x=line.split()
            assert j==int(pos) and j<len(order)
            done.append(float(x))
    with cache.open('a')as f:
        for j,item in enumerate(order[len(done):],len(done)):
            v=cv.decode(lm,bank,item)
            done.append(v)
            f.write(f'{j} {v}'+chr(10))
            if j%50==0:f.flush()
            if j%500==0:print(cache.name[:11],j,flush=True)
    assert done[0]==score and len(done)==len(order)
    return np.array(done)

def calibrate():
    # Both sides' inner edges on the two development pages approach 30 percent.
    # Spaces are absent. A joined letter in the alphabet need not actually be
    # connected to the following one if they stand in separate words.
    cv.GRID=np.array([0.30])
    cv.CUT=0.5
    cv.WMAX=9

def run(raw,out,part,temp,quick=False):
    if quick!='initial':calibrate()
    else:assert part=='pilot'
    pages,gold,_=material(part)
    temp.mkdir(exist_ok=True,parents=True);out.mkdir(exist_ok=True,parents=True)
    lm,corpus=learn(raw)
    print(len(lm[0])//cv.A,'states',flush=True)
    sums=defaultdict(list);stats=[];places=[]
    sources=hashlib.sha256()
    for f in ['material.py','claude_vertical.py','beam.py']:
        sources.update((Path(__file__).resolve().parent/f).read_bytes())
    sources.update(corpus.encode())
    sources.update(repr((cv.GRID.tolist(),cv.WMAX,cv.CUT,np.__version__)).encode())
    for n,page in pages.items():
        order=orders(n)
        lines=unmarked(page,corpus)
        for side,name in enumerate(SIDES):
            t=time.perf_counter()
            bank=cv.prepare(lm,lines,['right','left'][side])
            score,g,pred,geo=identity_score(lm,bank)
            start,stop=time.perf_counter(),3 if quick else len(order)
            for code,sel in [('induced-geometry',geo),('beam',pred)]:
                row=report(n,part,code,side,page,gold[n],sel)
                places.append(dict(row,depth=round(g,2),candidates=sum(len(q.s)for q in bank)))
            print(n,name,'geometry and beam',*(r['exact']for r in places[-2:]),'depth',round(g,2),
                  'candidates',places[-1]['candidates'],'prep',round(start-t,3),flush=True)
            save(out/f'{part}-beam-positions.csv',places)
            digest=sources.copy()
            digest.update(json.dumps(lines).encode());digest.update(order[:stop].tobytes())
            dest=temp/(str(n)+'-'+str(side)+'-'+digest.hexdigest()+'.txt')
            vals=rerun(lm,bank,order[:stop],dest,score)
            print(n,name,round((time.perf_counter()-start)/stop,4),'seconds per order',flush=True)
            if quick:continue
            sums[name].append(vals);sums['both'].append(vals)
            stats.extend(ranked(vals,part,n,name,'beam'))
    if not quick:
        for name,arr in sorted(sums.items()):stats.extend(ranked(np.sum(arr,axis=0),part,'pooled',name,'beam'))
        save(out/f'{part}-beam-order.csv',stats)

if __name__=='__main__':
    run(Path(sys.argv[1]),Path(sys.argv[2]),sys.argv[3],Path(sys.argv[4]),sys.argv[5]if len(sys.argv)>5 else False)
