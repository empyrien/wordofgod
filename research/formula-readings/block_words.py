"""Does the local wording support an arrangement of the Book of the Spirit?
python3 -B block_words.py RAW OOL17_PDF OUT
"""
from red import Path,sys,RUNS,parts,inventory,Counter,write
from itertools import permutations
import numpy as np
from math import fsum

REFS={'inventory':'ABCDEFGH','print':'GACEBDFH'}
paths=[''.join(s)+'H' for s in permutations('ABCDEFG')]


def trigrams(s):
    return Counter(s[i:i+3]for i in range(len(s)-2))


def presence(query,rows):
    return np.array([[z in r for z in query]for r in rows],dtype=np.float64)


def edge(left,right,groups,a,b,strict):
    # The proposed connection is the last unit of a to the first of b.
    i=max(z for z,k in enumerate(groups)if k==a)
    j=groups.index(b)
    lt,rt=left[i],right[j]
    N=len(groups)
    keep=lambda z:groups[z]not in (a,b) if strict else z not in (i,j)
    ids=[z for z in range(N)if keep(z)]
    ix={z:k for k,z in enumerate(ids)}
    starts=[ix[z]for z in ids if z==0 or groups[z-1]!=groups[z]]
    ends=[ix[z]for z in ids if z==N-1 or groups[z]!=groups[z+1]]
    adj=[ix[z]for z in ids if z+1 in ix and groups[z+1]==groups[z]]
    # Removing a unit never creates new adjacencies.
    A=presence(lt,[left[z]for z in ids]);B=presence(rt,[right[z]for z in ids])
    yes=A[adj].T@B[np.asarray(adj)+1]
    # All ordered distinct pairs excluding internal adjacencies and every
    # potential junction, including within-block end to start.
    no=np.outer(A.sum(axis=0),B.sum(axis=0))-A.T@B-yes-A[ends].T@B[starts]
    assert yes.min()>=0 and no.min()>=0
    train=len(adj)
    other=len(ids)*(len(ids)-1)-len(ends)*len(starts)-train
    weights=np.outer(list(lt.values()),list(rt.values()))
    hit=int(weights[yes>0].sum());miss=int(weights[no>0].sum());total=int(weights.sum())
    return dict(edge=a+b,n_train=train,n_other=other,pairs=total,recur=hit,
                elsewhere=miss,score=(hit-miss)/total)


def grade(scores):
    assert len(scores)==49
    values={p:fsum(scores[x+y]for x,y in zip(p,p[1:]))for p in paths}
    for name,path in REFS.items():
        v=values[path]
        ahead=sum(k>v+1e-12 for k in values.values())
        tied=sum(abs(k-v)<=1e-12 for k in values.values())
        yield dict(test=name,order=path,score=v,better=ahead,ties=tied,
                   rank=ahead+1,rank_through=ahead+tied,
                   tail=(ahead+tied)/len(values),best=max(values.values()))


def run(raw,older,out):
    pi=inventory(raw);pr=parts(older)
    groups=[];source={k:[]for k in REFS}
    for a,(first,last,printed)in RUNS.items():
        for z in range(last-first+1):
            groups.append(a)
            source['inventory'].append(pi[first+z-1][2])
            source['print'].append(pr[printed+z-1]['body'])
    assert len(groups)==264 and len(paths)==5040
    scores=[];ranks=[]
    for name,text in source.items():
        for n in [20,120]:
            right=[trigrams(x[:n])for x in text]
            for use_end in [0,1]:
                left=[trigrams(x[-n:])for x in text]if use_end else right
                for strict in [0,1]:
                    info=dict(source=name,length=n,left='end'if use_end else 'start',exclude='blocks'if strict else 'units')
                    rows=[edge(left,right,groups,a,b,strict)for a in 'ABCDEFG'for b in RUNS if b!=a]
                    scores.extend(dict(**info,**r)for r in rows)
                    z=list(grade({r['edge']:r['score']for r in rows}))
                    ranks.extend(dict(**info,**r)for r in z)
                    print(name,n,info['left'],info['exclude'],*(r['rank']for r in z),flush=True)
    write(out/'red-edge-words.csv',scores)
    write(out/'red-path-words.csv',ranks)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
