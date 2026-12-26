"""Compare selections in related copies. Never take a majority spelling.
python3 -B copies.py PREP OUT
"""
from audit import value,RESEARCH,t,Path,sys,csv,Counter
from two import private_text
from math import comb
from functools import cache

C=RESEARCH/'numbered-copies'
S=(5,9,19,95,361)
SEP=('as_is','split','join')
V=cache(value)


def read(p):
    with p.open(encoding='utf8') as f:return list(csv.DictReader(f))


def save(p,rows):
    with p.open('w',newline='',encoding='utf8') as f:
        w=csv.DictWriter(f,fieldnames=list(rows[0]),lineterminator='\n')
        w.writeheader()
        w.writerows(rows)


def divide(w,how):
    if how=='as_is':return w
    if how=='split':
        return [y for x in w for y in (('و',x[1:]) if x.startswith('و') and len(x)>=3 else (x,))]
    assert how=='join'
    v=iter(w)
    return [x+next(v,'') if x=='و' else x for x in v]


def groups(prep):
    with (prep/'witnesses.tsv').open() as f:
        w=next(private_text(l.split('\t')[2]).split() for l in f if l.startswith('84\t'))
    assert len(w)==85492
    units={r['unit']:r for r in read(C/'data/part-one-boundaries.csv')+read(C/'boundaries.csv')}
    for i,row in enumerate(read(C/'data/part-one-triples.csv')):
        body=[units[row[k]] for k in ('first','second','later')]
        adj=int(i>0 and all(row[k]=='1' for k in ('step1','step2','step3')))
        info=dict(group=i+1,unit=row['later'],secure=int(row['secure']),adj=adj)
        info.update({'page'+str(i):r['body_page'] for i,r in enumerate(body,1)})
        yield info,[w[int(u['start']):int(u['end'])] for u in body]


def assess(info,ws):
    lengths={'n'+str(i):len(w) for i,w in enumerate(ws,1)}
    def make(rule,positions,texts,marker=False):
        words=[w[i] if i is not None else None for w,i in zip(texts,positions)]
        complete=int(None not in words)
        same=int(complete and len(set(words))==1)
        pos={'w'+str(i):(p+1 if p is not None else '') for i,p in enumerate(positions,1)}
        tag=''
        next_agree=''
        if marker and complete:
            tag=int(len({w[i-1] for w,i in zip(texts,positions)})==1)
            if all(i+1<len(w) for i,w in zip(positions,texts)):
                next_agree=int(len({w[i+1] for w,i in zip(texts,positions)})==1)
        return dict(**info,**lengths,rule=rule,**pos,available=sum(w is not None for w in words),
                    complete=complete,same=same,same_place=int(complete and len(set(positions))==1),
                    marker_same=tag,following_same=next_agree)

    for label in ('prep',90,*S):
        hit=lambda x: x in t.PREP if label=='prep' else V(x)==label
        positions=[next((i+1 for i,x in enumerate(w[:-1]) if hit(x)),None) for w in ws]
        yield make('after_'+str(label),positions,ws,True)
    for end in (False,True):
        direction='last' if end else 'first'
        get=lambda p,w: (len(w)-p if end else p-1) if len(w)>=p else None
        for step in sorted({*range(1,20),*range(19,96,19),*S}):
            yield make(direction+'_'+str(step),[get(step,w) for w in ws],ws)
        cs=[''.join(w) for w in ws]
        yield make('letter_'+direction,[get(19,c) for c in cs],cs)


def summary(records):
    s=[];paired=[];multiples=[]
    by={(r['mode'],r['unit'],r['rule']):r for r in records}
    rules=list(dict.fromkeys(r['rule'] for r in records))
    for mode in SEP:
        for strict in (0,1):
            common=dict(mode=mode,secure=strict)
            part=[r for r in records if r['mode']==mode and r['secure']>=strict]
            for k in rules:
                v=[r for r in part if r['rule']==k]
                ok=[r for r in v if r['complete']]
                follow=[r for r in ok if r['following_same']!='']
                edges=[(a,b) for a,b in zip(v,v[1:]) if b['group']==a['group']+1
                       and b['adj'] and a['complete'] and b['complete']]
                s.append(dict(**common,rule=k,items=len(v),none=sum(r['available']==0 for r in v),
                       covered=len(ok),agree=sum(r['same'] for r in ok),
                       same_place=sum(r['same_place'] for r in ok),
                       markers=sum(r['marker_same']==1 for r in ok),next_n=len(follow),
                       next_agree=sum(r['following_same'] for r in follow),
                       pairs=len(edges),pairs_agree=sum(a['same']*b['same'] for a,b in edges)))
            a=[r for r in part if r['rule']=='after_prep' and r['complete']]
            tally=Counter()
            for x in a:
                y=by[mode,x['unit'],'first_19']
                if y['complete']:tally[x['same'],y['same']]+=1
            n=tally.total()
            good,bad=tally[1,0],tally[0,1]
            tail=sum(comb(good+bad,i) for i in range(good,good+bad+1))/2**(good+bad)
            paired.append(dict(**common,n=n,both=tally[1,1],marker_only=good,position_only=bad,
                    neither=tally[0,0],gain=(good-bad)/n if n else 0,p=tail,
                    met=int(n>=20 and (good-bad)/n>=.15 and tail<=.05)))

            for direction in ('first','last'):
                for last in [r for r in part if r['rule']==direction+'_95' and r['complete']]:
                    scores=[by[mode,last['unit'],direction+'_'+str(j*19)]['same'] for j in range(1,6)]
                    multiples.append(dict(**common,unit=last['unit'],end=direction,success=sum(scores),
                         all_same=int(all(scores)),first_miss='' if all(scores) else scores.index(0)+1))
    return s,paired,multiples


def run(prep,out):
    assert divide('و و دار'.split(),'join')==['وو','دار']
    assert divide(['وعد','هو'],'split')==['و','عد','هو']
    assert V('من')==V('في')==90
    rows=[];items=list(groups(prep))
    assert len(items)==73 and sum(r['adj'] for r,v in items)==62
    assert sum(r['secure'] for r,v in items)==51
    for mode in SEP:
        for meta,blocks in items:
            ws=[divide(w,mode) for w in blocks]
            assert all(''.join(u)==''.join(v) for u,v in zip(ws,blocks))
            rows.extend(assess(dict(mode=mode,**meta),ws))
    s,paired,multiples=summary(rows)
    for k,data in [('outcomes',rows),('summary',s),('paired',paired),('steps',multiples)]:
        save(out/('copies-'+k+'.csv'),data)
    for r in paired: print(r)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
