"""Read numbered page turns in the first sequence of each digital companion.
python3 -B page_order.py PREP PUBLIC PRIVATE deck|run
"""
from pathlib import Path
from hashlib import sha256
import re,sys,random,csv
from collections import Counter,defaultdict
from heading import num,read,write,letters,paras
import numpy as np

SEED=271277
Q='''Read the six short fragments of Persian and Arabic from one historical work. No other context is available. Endings A B C each continue with exactly one of the beginnings 1 2 3. Each beginning is used once. Determine the most likely assignment by meaning and grammar. Give each join, why, confidence and any defensible competing assignment. Do not edit the text, add connecting words or use any external source. Spaces follow the initial transcription and the spelling has been mechanically simplified.'''


def parts(path):
    # One slot per numbered occurrence, even when no word survives.
    result=[]
    for k,line in enumerate(paras(path)):
        t=num(line)
        z=re.match(r'^\s*(?:\[\s*(\d+)\s*\]|[*\s]*ص\s*(\d+)[*\s]*)',t)
        if z:
            result.append((int(z[1] or z[2]),k,[]))
            t=t[z.end():]
        if result:result[-1][2].extend(w for v in t.split() if (w:=letters(v)))
    return result


def hit(a,b):
    return max((len(s),i,j,s) for i in range(min(3,len(a))+1) for j in range(min(3,len(b))+1)
               if (s:=''.join(a[len(a)-i:]))==''.join(b[:j]))


def deck(pos,output,private):
    page={}
    for p,k,w in pos:page.setdefault(p,w)
    ends=[];starts=[];rows=[]
    for a,b in [(9,14),(13,16),(15,10)]:
        n,i,j,s=hit(page[a],page[b])
        assert n>0
        ends.append((a,page[a][-18-i:-i]))
        starts.append((b,page[b][:18]))
        rows.append(dict(end=a,begin=b,letters=n,words_end=i,words_start=j,removed=s))
    r=random.Random(SEED)
    r.shuffle(ends);r.shuffle(starts)
    out=[Q,'']
    for label,(number,words) in zip('ABC123',ends+starts):
        assert len(words)==18
        q=label+'   '+' '.join(words)
        out.append(q)
        for row in rows:
            if row['end']==number:row['end_label']=label
            if row['begin']==number:row['begin_label']=label
    body='\n'.join(out)+'\n'
    (private/'page-task.txt').write_text(body)
    write(output/'page-key.csv',rows)
    # Descriptive only. The first sequence ends at 22. These edges inspired the test.
    turns=[(i,p,k,x,y) for i,((p,k,x),(n,j,y)) in enumerate(zip(pos,pos[1:]))
           if i<21 and p%2==1 and n==p+1]
    comparisons=[]
    for _,p,k,x,_ in turns:
        for _,q,_,_,y in turns:
            v,i,j,_=hit(x,y)
            comparisons.append(dict(end=p,begin=q+1,letters=v,tail=i,prefix=j))
    write(output/'page-pilot.csv',comparisons)
    found=list(cycles(local(turns)))
    print('pilot',found)
    print(sha256(body.encode()).hexdigest())


def eligible(pos):
    first={}
    for i,(p,k,w) in enumerate(pos):first.setdefault(p,i)
    for i,((p,k,x),(n,j,y)) in enumerate(zip(pos,pos[1:])):
        if p>=23 and n==p+1 and min(len(x),len(y))>=30 and first[p]==i and first[n]==i+1:
            yield i,p,k,x,y


def lookup(turns):
    return np.array([[hit(a[-3:],b[:3])[0] for _,_,_,_,b in turns] for _,_,_,a,_ in turns],dtype=int)


def score(matrix):
    high=matrix.max(axis=-1,keepdims=True)
    return ((matrix==high)&(high>=4)&((matrix==high).sum(axis=-1,keepdims=True)==1)).astype(np.int8)


def significance(mat,randomizer):
    flags=score(mat)
    actual=int(flags.trace(axis1=1,axis2=2).sum())
    total=np.zeros(9999,dtype=np.int32)
    # Generate an independent uniform permutation in each block and each trial.
    for m in flags:
        if m.any():
            ix=randomizer.random((9999,10)).argsort(axis=1)
            total+=m[np.arange(10),ix].sum(axis=1).astype(np.int32)
    return actual,int((total>=actual).sum()),round(float(total.mean()),4),total


def local(turns):
    result=[]
    for i,p,k,x,y in turns:
        expected=hit(x,y)[0]
        if expected>=4:continue
        others=[(hit(x,b),z,h) for h,z,l,a,b in turns
                if 0<abs(z-p)<=6 and abs(h-i)==abs(z-p) and z%2==p%2]
        if not others:continue
        others.sort(reverse=True)
        (v,tail,beg,s),z,h=others[0]
        if v>=5 and (len(others)==1 or v>others[1][0][0]):
            result.append(dict(end=p,listed=p+1,matched=z+1,ordinary=expected,letters=v,
                               suffix=tail,prefix=beg,signature=sha256(s.encode()).hexdigest()))
    return result


def cycles(proposals):
    route={r['end']:r['matched']-1 for r in proposals}
    for a in sorted(route):
        chain=[a]
        z=route[a]
        while z in route and z not in chain:
            chain.append(z)
            z=route[z]
        if z!=a or min(chain)!=a:continue
        # Test one cycle at a time, bounding it by its first and last affected turn.
        lo,hi=min(chain),max(chain)
        seq=[];i=lo
        while lo<=i<=hi and i not in seq:
            seq.append(i)
            i=(route[i] if i in chain else i)+1
        yield chain,int(i==hi+1 and len(seq)==hi-lo+1),seq


def run(prep,out,private,mode):
    all_stats=[];all_rows=[];all_local=[];all_cycle=[]
    totals=np.zeros(9999,dtype=np.int32)
    for m in read(prep/'witness-manifest.tsv','\t'):
        v=int(m['witness'])
        if mode=='deck' and v!=77:continue
        path=Path(m['docx'])
        assert sha256(path.read_bytes()).hexdigest()==m['sha256']
        pp=parts(path)
        if mode=='deck':
            deck(pp,out,private)
            return
        assert mode=='run'
        for parity in [0,1]:
            turns=[t for t in eligible(pp) if t[1]%2==parity]
            n=10*(len(turns)//10)
            if n:
                groups=[turns[i:i+10] for i in range(0,n,10)]
                mats=np.array([lookup(t) for t in groups])
                rgen=np.random.default_rng(SEED+100*v+parity)
                observed,ge,mean,distr=significance(mats,rgen)
                totals+=distr
                for g,(tt,mm) in enumerate(zip(groups,mats)):
                    for j,(_,p,k,_,_) in enumerate(tt):
                        all_rows.append(dict(volume=v,parity=parity,batch=g,end=p,
                            paragraph=k,actual=int(mm[j,j]),best=int(max(np.delete(mm[j],j))),
                            detected=int(score(mm)[j,j])))
            else:observed=0;ge=9999;mean=0
            passed=int(n>=30 and observed*2>=n)
            all_stats.append(dict(volume=v,parity=parity,eligible=len(turns),n=n,unique=observed,
                frac=round(observed/n,5) if n else '',mean=mean,ge=ge,p=(ge+1)/10000,passed=passed))
            if passed:
                alt=local(turns)
                all_local.extend(dict(volume=v,parity=parity,**t) for t in alt)
                for path,ok,seq in cycles(alt):
                    all_cycle.append(dict(volume=v,parity=parity,links=' '.join(map(str,path)),valid=ok,
                        reading=' '.join(map(str,seq))))
    write(out/'page-order.csv',all_stats)
    write(out/'page-turns.csv',all_rows)
    for name,rows,header in [
        ('flags',all_local,'volume,parity,end,listed,matched,ordinary,letters,suffix,prefix,signature'),
        ('cycles',all_cycle,'volume,parity,links,valid,reading')]:
        file=out/('page-'+name+'.csv')
        if rows:write(file,rows)
        else:file.write_text(header+'\n')
    write(out/'page-pooled.csv',[dict(n=len(all_rows),recovered=sum(t['unique'] for t in all_stats),
        mean=round(float(totals.mean()),6),
        ge=int((totals>=sum(t['unique'] for t in all_stats)).sum()),trials=len(totals))])
    real=sum(t['unique'] for t in all_stats)
    print('n, real, mean, ge',len(all_rows),real,totals.mean(),int((totals>=real).sum()))
    print('passed',[(r['volume'],r['parity']) for r in all_stats if r['passed']])
    print('flags',len(all_local),'cycles',len(all_cycle),sum(z['valid'] for z in all_cycle))


if __name__=='__main__':
    assert hit(['a','bc'],['ab','c'])[:3]==(3,2,2)
    assert hit(['ab'],['abc'])[0]==0
    assert list(cycles([dict(end=i,matched=j+1) for i,j in [(9,13),(13,15),(15,9)]]))==[
        ([9,13,15],1,[9,14,15,10,11,12,13])]
    assert list(cycles([dict(end=1,matched=4),dict(end=3,matched=2)]))[0][1]==0
    run(*map(Path,sys.argv[1:4]),sys.argv[4])
