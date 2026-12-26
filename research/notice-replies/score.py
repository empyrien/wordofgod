"""Test descriptions against whole-file candidates. The ranking function receives only feature vectors.
python3 -B score.py RAW EXAMPLES NEW_OUTPUT
"""
from examples import HERE,SKIP,sys,read,Counter,U,csv,json,Path,defaultdict
from math import comb
from random import Random
sys.path.insert(0,str(HERE.parent/'letter-packet'))
from requests_test import vocabulary
import agreement

VOCAB=vocabulary()


def window_masks(words):
    # For every right endpoint, include all still-active categories.
    # Maximal masks suffice because adding a class cannot hurt the score.
    last={}
    masks={0}
    for i,w in enumerate(words):
        if w not in VOCAB:continue
        last[VOCAB[w]]=i
        masks.add(sum(1<<(q-1) for q,j in last.items() if j>i-256))
    keep=[]
    for m in sorted(masks,key=lambda m:(-bin(m).count('1'),m)):
        if not any((z&m)==m for z in keep):keep.append(m)
    return tuple(keep)


def request(query):
    return sum(1<<(g-1) for g in {VOCAB[w] for w in query if w in VOCAB})


def overlap(q,v):
    return max(bin(q&m).count('1') for m in v)


def check():
    rng=Random('notice26')
    w=list(VOCAB)[:6]+'عفو غفران ثبات عنايت فضل صبر استقامة'.split()+['other']*22
    assert overlap(request(['عفو','صبر']),window_masks(['عفو']+['x']*254+['صبر']))==2
    assert overlap(request(['عفو','صبر']),window_masks(['عفو']+['x']*255+['صبر']))==1
    for i in range(40):
        q=rng.choices(w,k=60)
        seq=rng.choices(w,k=rng.randint(60,584))
        assert max(len({VOCAB[t] for t in q if t in VOCAB} &
                       {VOCAB[t] for t in seq[j:j+256] if t in VOCAB})
                   for j in range(max(1,len(seq)-255)))==overlap(request(q),window_masks(seq))
    assert result([1,2,0,1],0)==(1,2,2.5,4,0.5,1)
    assert result([5,5,5],2)==(0,3,2,3,0.5,3)
    agreement.check()


def language(w):
    return sum(bool(any(x in t for x in 'پچژگ') or t.startswith('مي')) for t in w)


def result(scores,index):
    score=scores[index]
    tie=scores.count(score)
    better=sum(s>score for s in scores)
    rank=better+(tie+1)/2
    n=len(scores)
    # Fraction of the other contenders beaten by the target, with half for ties.
    wins=(n-rank)/(n-1) if n>1 else .5
    return better,tie,rank,n,wins,scores.count(max(scores))


def paired(rows):
    plus=sum(d[0]>d[1] for d in rows)
    minus=sum(d[0]<d[1] for d in rows)
    n=plus+minus
    avg=lambda k:round(sum(d[k] for d in rows)/len(rows),7) if rows else None
    return dict(before=avg(0),after=avg(1),wins=plus,losses=minus,ties=len(rows)-n,
        unique_top=sum(d[2] for d in rows),top_percent=sum(d[3] for d in rows),
        p=sum(comb(n,i) for i in range(plus,n+1))/2**n if n>=10 else None)


def shuffle_test(panel,queries,totals,vectors):
    from random import Random
    rng=Random('agreement26'+panel)
    ranks={}
    for query in set(queries):
        scores=[agreement.score(query,v) for v in vectors]
        dist=Counter(scores)
        top={}
        seen=0
        for score in sorted(dist,reverse=True):
            top[score]=seen
            seen+=dist[score]
        values=[]
        for target,excluded in totals:
            s=scores[target]
            b,t,k=top[s],dist[s],len(scores)
            if excluded is not None:
                b-=scores[excluded]>s
                t-=scores[excluded]==s
                k-=1
            values.append((k-b-(t+1)/2)/(k-1))
        ranks[query]=values
    def stat(qs):
        return sum(ranks[q][i] for i,q in enumerate(qs))/len(qs)
    actual=stat(queries)
    order=list(queries)
    matches=0
    mean=0
    for _ in range(10000):
        rng.shuffle(order)
        val=stat(order)
        matches+=val>=actual-1e-12
        mean+=val
    return dict(n=len(queries),mean=round(actual,7),null_mean=round(mean/10000,7),
                at_least_as_high=matches,p=(matches+1)/10001)


def main(raw,src,out):
    check()
    rec,_,words=read(raw)
    items=[r for r in csv.DictReader((src/'inclusions.csv').open()) if r['decision']=='kept']
    sets=defaultdict(list)
    for p,w in sorted(words.items()):
        if rec[p]['family']!=SKIP and len(w)>=60:
            sets[''.join(w)].append(p)
    groups=list(sets.values())
    group={p:i for i,names in enumerate(groups) for p in names}
    seq=[words[r[0]] for r in groups]
    counts=[(len(w),language(w)) for w in seq]
    mainvec=[window_masks(w) for w in seq]
    secondary=[agreement.answer(w) for w in seq]
    rows=[]
    details=defaultdict(list)
    features=[]
    seen=set()
    shuffles=defaultdict(list)
    for example in items:
        host,hidden=example['report'],example['block']
        assert example['family'] not in seen
        seen.add(example['family'])
        i,j=int(example['left']),int(example['right'])
        h=words[host]
        assert min(i,len(h)-j)>=60
        universe=[k for k,g in enumerate(groups) if g!=[host]]
        # If another record exactly equals the whole host retain it as an ordinary alternative.
        sides=[h[i-60:i],h[j:j+60]]
        assert all(len(w)==60 for w in sides)
        for model,describe,score,vec in [('petitions',request,overlap,mainvec),
                                          ('grammar',agreement.notice,agreement.score,secondary)]:
            queries=[describe(side) for side in sides]
            predictions=[[score(query,vec[k]) for k in universe] for query in queries]
            # No expected item, extra catalogue fields, names or coordinates passed to score().
            actual=group[hidden]
            pos=universe.index(actual)
            if model=='grammar':
                excluded=group[host] if groups[group[host]]==[host] else None
                shuffles[example['panel']].append((queries[0],(actual,excluded)))
            n,r=counts[actual]
            near=[i for i,k in enumerate(universe)
                  for m,t in [counts[k]] if 80*n<=100*m<=120*n and 10*abs(r*m-t*n)<=m*n]
            subset=near.index(pos)
            for pool in ['all','matched']:
                two=[]
                for tag,scores in zip(['before','after'],predictions):
                    if pool=='matched':
                        scores=[scores[k] for k in near]
                        location=subset
                    else:location=pos
                    stats=result(scores,location)
                    better,ties,rank,size,wins,leaders=stats
                    rows.append([model,example['panel'],pool,host,hidden,tag,
                                 scores[location],better,ties,rank,size,round(wins,8),leaders])
                    two.append([wins,int(rank==1),int(rank*100<=size)])
                details[example['panel'],model,pool].append([two[0][0],two[1][0],two[0][1],two[0][2]])
            features.append([host,hidden,model,*[str(x) for x in queries]])
    summary={':'.join(k):paired(v) for k,v in sorted(details.items())}
    out.mkdir()
    U.write(out,'ranks.csv','model panel pool report answer side score better tied rank size fraction_beaten top_tie',rows)
    U.write(out,'features.csv','report answer model before after',features)
    diag={p:shuffle_test(p,*zip(*r),secondary) for p,r in shuffles.items()}
    for p,vals in diag.items():assert vals['mean']==summary[p+':grammar:all']['before']
    data=dict(permutations=diag,all_candidates=len(groups),controls='passed',trial_summary=summary)
    (out/'summary.json').write_text(json.dumps(data,indent=2)+'\n')
    print({k:v for k,v in summary.items() if k.endswith('all')})


if __name__=='__main__':
    if not __debug__:raise ValueError('Run without -O')
    main(*(Path(p) for p in sys.argv[1:]))
