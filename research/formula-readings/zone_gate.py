"""Check an implicit letter reader on three explicit Bábí works first.
PYTHONHASHSEED=47 python3 -B zone_gate.py RAW OUTPUT
"""
from measure import primary,write,sys,Path
import zones as z
import numpy as np
import re,os
from functools import lru_cache

REPS=999
TGT=('BB00256','BB00201','BB00057')
PARSER=z.NAME
NONE=re.compile('(?!)')


def mask(ps,full):
    total=missing=0;out=[]
    for p,w in ps:
        marks=[j for j in range(len(w)-1) if w[j]=='حرف']
        total+=len(marks)
        missing+=sum(PARSER.match(z.fold(w[i+1])) is None for i in marks)
        if full:
            cut={t for i in marks for t in (i,i+1)}
            w=[x for i,x in enumerate(w) if i not in cut]
        out.append((p,w))
    return out,total,missing


def reference(raw):
    rep={};works={}
    for h,f,l,ps in primary(raw):
        if h[:2]!='BB':continue
        words=z.opening(ps)[1]
        if len(words)>rep.get(f,(0,))[0]:
            rep[f]=(len(words),h,l,z.code(words[:40]),z.code(words[len(words)//2:][:40]))
        if h in TGT:works[h]=f,l,ps
    assert all(rep[f][1]==h for h,(f,l,_) in works.items())
    @lru_cache(None)
    def foils(kind,l,n):
        return np.unique(np.array([r[kind][:n] for r in rep.values()
            if r[2]==l and len(r[kind])>=n],np.int8),axis=0)
    return works,foils


def compare(h,lang,ps,foils,mode):
    t,marks,miss=mask(ps,mode=='full')
    head=z.opening(t)[0]
    z.NAME=NONE if mode=='show' else PARSER
    Z=z.evidence(t,len(head))
    z.NAME=PARSER
    own=z.code(head)
    assert own==z.code(z.LEX[0].split())
    scores=[];rows=[]
    for name,kind,key in [('opening',3,own)]+[('phrase'+str(i+1),4,z.code(q.split())) for i,q in enumerate(z.LEX)]:
        assert z.LO<=len(key)<=len(Z)
        rivals=foils(kind,lang,len(key))
        choices=int((rivals!=key).any(1).sum())
        assert choices>=50
        r=z.score(Z,key,rivals,REPS)
        scores.append(r)
        rows.append(dict(work=h,mode=mode,atom_count=len(Z),references=marks,
              first_mask_misses=miss,key=name,n=len(key),rivals=choices,
              score=round(float(r[0]),8),tail=round(float(np.mean(r>=r[0])),6)))
    excess=np.max(scores,axis=0)
    for r,s in zip(rows,scores):
        r['tail_max']=round(float(np.mean(excess>=s[0])),6)
    print(h,mode,marks,miss,len(Z),max(rows,key=lambda r:r['score'])['key'],rows[0]['tail'],rows[0]['tail_max'])
    return rows


def compare_rows(ps,mode):
    masked,_,_=mask(ps,mode=='full')
    key=np.array(z.code(z.opening(ps)[0]))
    assert len(key)==19
    nat=[]
    for n,(p,w) in enumerate(masked[1:20]):
        assert p==n+2
        words=[z.fold(w) for w in w if mode=='show'or not PARSER.match(z.fold(w))]
        nat.append([sum(z.ABC[i] in s for s in words)for i in key])
    matrix=np.array(nat)
    result=[]
    for i in range(19):
        j=(np.arange(19)+i)%19
        result.append(dict(mode=mode,shift=i,words=int(matrix[np.arange(19),j].sum())))
    score=result[0]['words']
    print(mode,'shifts',score, sum(r['words']>=score for r in result),max(r['words']for r in result))
    return result


def run(raw,out):
    assert os.environ.get('PYTHONHASHSEED')=='47'
    works,foils=reference(raw)
    measures=[];rot=[];passed=[]
    for h in TGT:
        _,l,ps=works[h]
        for mode in ('standard','full','show'):
            rows=compare(h,l,ps,foils,mode)
            measures.extend(rows)
            if h==TGT[0]:
                if mode!='show':passed.append(rows[0]['tail_max']<=.01)
                rot.extend(compare_rows(ps,mode))
    print('proceed',all(passed))
    write(out/'zone-foils.csv',measures)
    write(out/'zone-rotations.csv',rot)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
