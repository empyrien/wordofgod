"""Check committed forecasts. The complete table includes abstentions."""
from forecast import cli,saved
from windows import HERE, json, quran, Counter, defaultdict, corpus, sk, GROUP
from math import comb


def tail(n,w):
    return sum(comb(n,i) for i in range(w,n+1))/2**n


def rotate(rows):
    dist={0:1}
    actual=0
    for r in rows:
        t=r['hits']
        actual+=3*t[1]-sum(t)
        nxt=Counter()
        for i in t:
            for x,n in dist.items():nxt[x+3*i-sum(t)]+=n
        dist=nxt
    return sum(v for x,v in dist.items() if x>=actual)/sum(dist.values())


def hit(rows):
    return dict(n=len(rows),**{m:sum(r[m]==r['answer'] for r in rows)
                for m in ('source','change','common','nearby')})


def score(rows):
    result={}
    for s in ('inside','after','between'):
        v=[r for r in rows if r['shape']==s]
        pool=[r for r in v if (all(r['picks']) if s=='between' else r['change'] is not None)]
        keep=[]
        used=set()
        for r in pool:
            keys={('pin',r['group']),('surah',r['ref'][0])}
            if s!='between':keys.add(('input',r['source']))
            if not keys & used:
                keep.append(r)
                used.update(keys)
                r['in_test']=True
        if s=='between':
            p=rotate(keep)
            result[s]=dict(eligible=len(pool),test_n=len(keep),hits=[r['hits'] for r in pool])
        else:
            wins=sum(r['change']==r['answer'] for r in keep)
            losses=sum(r['source']==r['answer'] for r in keep)
            p=tail(wins+losses,wins)
            result[s]=dict(all_first=hit(v),issued=hit(pool),restricted=hit(keep),
                    changed=hit([r for r in pool if sk(r['answer'])!=sk(r['source'])]),
                    new_frame=hit([r for r in pool if r['frame_training']==0]))
        result[s].update(p=p,corrected=min(1,3*p))
    return result


def main(f,path):
    q=quran(path)
    rows=json.loads((HERE/'forecasts.json').read_text())['rows']
    ix=defaultdict(list)
    for r in rows:ix[r['pin']].append(r)
    for k,w,p in corpus(f,False):
        if k not in ix:continue
        for r in ix.pop(k):
            i=r['word']-1
            assert p[i]==r['para'] and r['group']==GROUP[k]
            if r['shape']=='between':
                r['hits']=[int(x in w[i:r['end']]) for x in r['picks']]
            else:
                src=q[tuple(r['ref'])]
                j=r['position']-1
                offsets=[-2,-1,1,2] if r['shape']=='inside' else [-4,-3,-2,-1]
                assert src[j]==r['source'] and all(sk(w[i+o])==sk(src[j+o]) for o in offsets)
                r['answer']=w[i]
    assert not ix
    out=score(rows)
    checks=[dict(row=n,**{x:r[x] for x in ('answer','hits','in_test') if x in r})
            for n,r in enumerate(rows,1)]
    return dict(summary=out,checks=checks)


if __name__=='__main__':
    assert tail(2,2)==.25 and tail(0,0)==1 and rotate([{'hits':[0,1,0]}])==1/3
    a=cli()
    result=main(a.collection,a.quran)
    print(json.dumps(result['summary'],ensure_ascii=False))
    saved('scores.json',result,a.create)
