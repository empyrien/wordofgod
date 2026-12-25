"""Bound the longest possible run over every admissible placement of cuts.

No word is reordered. There is no ranking of meanings.
"""
from itertools import accumulate,combinations,product
from pathlib import Path
from math import comb
import sys,json
import test as study

HERE=Path(__file__).resolve().parent


def bounds(words,ring,ends,limit,span):
    n,m=len(words),len(ring)
    assert ends[-1]==n and 1<=span<=m<=n
    windows=m-span+1
    # Per possible endpoint: number of ways, best run ending here,
    # and max hits so far in each fixed window, optimized separately.
    table={0:(1,0,[0]*windows)}
    longest=0
    for j,letter in enumerate(ring):
        wanted=ends[j]
        future={}
        lo=max(j+1,wanted-limit) if j<m-1 else n
        hi=min(n-m+j+1,wanted+limit)
        for end in range(lo,hi+1):
            ways=run=0
            scores=[0]*windows
            for beg,(count,length,prior) in table.items():
                if beg>=end:
                    continue
                ways+=count
                ok=(letter is None or letter in words[beg:end])
                if ok:
                    run=max(run,length+1)
                for k,good in enumerate(prior):
                    scores[k]=max(scores[k],good+int(ok and k<=j<k+span))
            if ways:
                future[end]=ways,run,scores
                # Every partial path can extend. The original cuts are strictly
                # increasing with the same tolerance; we leave one per sector.
                longest=max(longest,run)
        table=future
    paths,_,each=table[n]
    return {'partitions':paths,'longest':longest,'missing':span-max(each),
            'missing_per_start':[span-v for v in each]}


def independent(words,ring):
    # Earliest available hit leaves the most room for later required hits.
    best=0
    for i in range(len(ring)):
        pos=i
        for j in range(i,len(ring)):
            stop=len(words)-(len(ring)-j-1)
            while pos<stop and ring[j] is not None and words[pos]!=ring[j]:
                pos+=1
            if pos==stop:
                break
            best=max(best,j-i+1)
            pos+=1
    return best


def brute(words,ring,ends,limit,span):
    n,m=len(words),len(ring)
    count=run=0
    missing=[span]*(m-span+1)
    for cuts in combinations(range(1,n),m-1):
        if any(abs(a-b)>limit for a,b in zip(ends,cuts)):
            continue
        count+=1
        hits=[]
        streak=lo=0
        for target,hi in zip(ring,cuts+(n,)):
            hits.append(target is None or any(words[i]==target for i in range(lo,hi)))
            streak=streak+1 if hits[-1] else 0
            run=max(streak,run)
            lo=hi
        for k,v in enumerate(missing):
            missing[k]=min(v,span-sum(hits[k:k+span]))
    return dict(partitions=count,longest=run,missing=min(missing),missing_per_start=missing)


def tests():
    cases=0
    for letters in product('ab',repeat=5):
        for pattern in product(('a','b',None),repeat=3):
            for limit in (0,1,5):
                for cuts in ((1,2,5),(2,4,5)):
                    t=bounds(letters,pattern,cuts,limit,2)
                    assert t==brute(letters,pattern,cuts,limit,2)
                    if limit==5:
                        assert t['longest']==independent(letters,pattern)
                    cases+=1
    return cases


def evaluate(raw,out):
    check=tests()
    saved=json.loads((HERE/'summary.json').read_text())
    assert study.digest(raw/'forms.tsv')==saved['sha256']['forms.tsv']
    assert study.digest(HERE/'initial.tsv')==saved['sha256']['initial.tsv']
    with (raw/'forms.tsv').open() as f:
        rows=[s.rstrip('\n').split('\t') for s in f if s.startswith(study.WORK+'\t')]
    tokens=study.paragraph(rows,'5')
    places=json.loads((HERE.parent/'alignments/results/placements.json').read_text())['sectors']
    parse=study.read_parse(HERE/'initial.tsv',len(tokens))
    sectors,_=study.read_sectors(places,tokens,parse)
    initials=[w[2] for row in sectors for w in row]
    ends=tuple(accumulate(map(len,sectors)))
    assert len(initials)==77
    ways=comb(76,18)
    data={}
    for code in ('8','9','10'):
        _,letters,flags=study.read_ring(rows,code,places)
        by=data[code]={}
        for mode in ('written','optimistic'):
            seq=[None if (mode=='optimistic' and flag) else letter
                 for letter,flag in zip(letters,flags)]
            record=by[mode]={}
            for label,radius in [('guided',0),('one',1),('two',2),('all',77)]:
                record[label]=bounds(initials,seq,ends,radius,8)
            assert record['all']['partitions']==ways
            assert record['all']['longest']==independent(initials,seq)
            if mode=='written':
                actual=saved['all_letters']['rings'][code]['turns'][0]['run_length']
                assert record['guided']['longest']==actual
            print(code,mode,[(k,v['longest'],v['missing']) for k,v in record.items()])
    result=dict(synthetic_checks=check,unrestricted_partitions=ways,unit_boundaries=ends,rings=data)
    with out.open('x') as f:
        json.dump(result,f,indent=2)
        f.write('\n')


if __name__=='__main__':
    evaluate(*map(Path,sys.argv[1:]))
