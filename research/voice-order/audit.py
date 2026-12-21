"""Sensitivity checks on already studied material. See audit-plan.md."""
from collections import Counter, defaultdict
from math import fsum, log
from pathlib import Path
from statistics import median
import json
import sys

sys.dont_write_bytecode=True
import order
import verify
import transition as tr
import gaps


def log_probs(counts):
    v=len(set().union(*counts))+1
    return [{x:log((c[x]+1)/(sum(c.values())+v)) for x in set(c)|{None}} for c in counts]


def value(p,x):
    return p.get(x,p[None])


def distinct(section):
    seen=set()
    out=[]
    for tup in section:
        if tup[1] not in seen:
            out.append(tup)
            seen.add(tup[1])
    return out


def rescored(train,bags,groups,variant):
    exclude=set()
    if variant=='unique':
        train=[[distinct(sec) for sec in d] for d in train]
    if variant in ('new_words','unique_new_words'):
        exclude={w for d in train for sec in d for _,w in sec}
    counts=[Counter(w[-1] for d in train for _,w in d[j]) for j in range(4)]
    probs=log_probs(counts)
    medians=[median(len(d[j]) for d in train) for j in range(4)]
    silence=variant.removeprefix('mute_') if variant.startswith('mute_') else ''
    if variant=='mnemonic':
        def score(k,sec):
            return sum(w[-1]=='نكهه'[k] for _,w in sec)/len(sec)
    elif variant=='length':
        def score(k,sec):
            return -abs(len(sec)-medians[k])
    else:
        def score(k,sec):
            return fsum(value(probs[k],w[-1]) if w[-1] not in silence else 0
                        for _,w in sec)/len(sec)
    rows=[]
    omitted=[]
    for marker,blocks in sorted(bags.items()):
        if min(map(len,blocks))<3:
            continue
        b=[[(p,w) for p,w in sec if w not in exclude] for sec in blocks]
        if variant in ('unique','unique_new_words'):
            b=list(map(distinct,b))
        if variant=='trim':
            b=[sec[1:-1] for sec in b]
        if min(map(len,b))==0:
            omitted.append(marker)
            continue
        mat=[[score(k,sec) for k in range(4)] for sec in b]
        rows.append(order.both(mat)|dict(vahid=groups[marker],marker=marker))
    out={'omitted':omitted}
    for name,pair in [('full',False),('last_pair',True)]:
        r=order.summarize(rows,pair)
        out[name]={k:r[k] for k in ('gates','hits','null_mean','tied')}
        out[name]['correct']=[g['marker'] for g in rows if g[name]['best']==['1234']]
    return out


def first_three(bags,groups,logp):
    result={}
    for label in ('trained','signs'):
        rows=[]
        votes=defaultdict(Counter)
        for marker,blocks in sorted(bags.items()):
            if min(map(len,blocks[:2]))<3:
                continue
            def measure(x):
                if label=='signs':
                    return (x=='ن')-(x=='ك')
                return value(logp[0],x)-value(logp[1],x)
            letters=[''.join(w[-1] for _,w in b[:3]) for b in blocks[:2]]
            a,b=[fsum(measure(x) for x in l) for l in letters]
            decision='1234' if a>b+order.EPS else '2134' if b>a+order.EPS else 'tie'
            votes[groups[marker]][decision]+=1
            rows.append(dict(marker=marker,letters=letters,difference=round(a-b,10),decision=decision))
        hits,num,den=verify.probability(votes,['1234','2134'])
        result[label]=dict(n=len(rows),exact=hits,ties=sum(c['tie'] for c in votes.values()),
                           numerator=num,denominator=den,rows=rows)
    return result


def clean(raw,logp):
    names=order.study('names')
    old=raw[3958]
    assert old.endswith('الثاثى فى الثانى بسم الله الأسبق الأسبق')
    raw[3958]=old[:old.index('الثاثى فى الثانى بسم الله الأسبق الأسبق')].strip()
    assert raw[3958].endswith('حاسبين')
    rows=[]
    for unit in names.segment(raw):
        if unit['marker'] in (3469,3709,3945):
            result=gaps.cut(order.features(names,unit['sections'][0]),logp,0)
            rows.append(dict(marker=unit['marker'],**result))
    assert len(rows)==3
    return rows


def matched(rows,mode):
    matched_rows=[r for r in rows if r['matched']]
    ans=tr.summary(matched_rows,mode)
    nullrank=[]
    nulltop=[]
    for r in matched_rows:
        a=tr.ranks(r['changes'][mode])
        indices=[p['index']-3 for p in matched_rows if p['n']==r['n']]
        assert len(set(indices))>=2
        nullrank.append(sum(a[i] for i in indices)/(2*(len(a)-1)*len(indices)))
        nulltop.append(indices.count(a.index(max(a)))/len(indices) if a.count(max(a))==1 else 0)
    return ans|dict(exact_null_mean=fsum(nullrank)/len(matched_rows),expected_unique_top=fsum(nulltop))


def baha(collection,logp):
    data=json.loads((order.HERE/'locations.json').read_text(encoding='utf-8'))['Ara']
    wanted={r['pin']:r for r in data}
    assert len(wanted)==len(data)
    marked={}
    for pin,meta,b in tr.BHA.inventory.records(collection,'BH'):
        if pin not in wanted:
            continue
        r=wanted[pin]
        paras=tr.BHA.inventory.paragraphs(b)
        flags=[tr.cue(tr.BHA.fold(paras[i-1]).split()) is not None for i in r['positions']]
        assert flags.index(True)==r['index']
        marked[pin]=[i for i,yes in zip(r['positions'],flags) if yes]
        for feature in ('end','k_only','no_k'):
            vals=[tr.llr(logp,x) if feature=='end' or ((x=='ك')==(feature=='k_only')) else 0
                  for x in r['letters']]
            if feature in r['changes']:
                assert all(abs(a-b)<1e-10 for a,b in zip(r['changes'][feature],tr.change(vals)))
            r['changes'][feature]=tr.change(vals)
            r['changes'][feature+'_muted']=tr.change([0 if cue else v for v,cue in zip(vals,flags)])
    assert set(marked)==set(wanted)
    return {m+s:matched(data,m+s) for m in ('end','k_only','no_k') for s in ('','_muted')} | {
            'all_cue_paragraphs':dict(sorted(marked.items()))}


def main(collection):
    counts,bags,groups=verify.ending_data()
    train=[[[] for _ in range(4)] for _ in range(12)]
    for r in verify.load('five','endings'):
        j=int(r['section'])
        if j<=4:
            train[int(r['day'])-1][j-1].append((int(r['paragraph']),r['last_word']))
    models=['unaltered','mnemonic','mute_نكه','mute_نك','mute_نه','mute_كه','unique',
            'new_words','unique_new_words','trim','length']
    changed={k:rescored(train,bags,groups,k) for k in models}
    for k,r in changed.items():
        print(k,len(r['omitted']),*((r[t]['hits'],r[t]['tied']) for t in ('full','last_pair')))
    assert (changed['unaltered']['full']['hits'],changed['unaltered']['last_pair']['hits'])==(36,42)
    assert changed['mnemonic']['full']['tied']==56
    logp=log_probs(counts)
    cleaned=clean(order.study('names').load(collection),logp)
    first=first_three(bags,groups,logp)
    bh=baha(collection,logp)
    print('cleaned',[(r['marker'],r['next_paragraph']) for r in cleaned])
    print('first two',[(k,v['exact'],v['n'],v['ties']) for k,v in first.items()])
    for k,r in bh.items():
        if 'mean_rank' in r:
            print(k,r['n'],round(r['mean_rank'],4),round(r['exact_null_mean'],4),
                  r['top'],round(r['expected_unique_top'],2))
    out=dict(score_changes=changed,first_two=first,clean=cleaned,arabic=bh)
    (order.HERE/'audit.json').write_text(json.dumps(out,ensure_ascii=False,indent=2)+'\n',encoding='utf-8')


if __name__=='__main__':
    main(Path(sys.argv[1]))
