"""Keep pairs intact in the comparison. Test fresh 12-word stretches as well.
python3 -B two_tracks_pairs.py RAW OUT
"""
import random,sys
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import permutations
import numpy as np
from two_tracks_transfer import read,write,digest,inputs,Path,alternate,learn
from two_tracks_test import corpus,rearrange
from two_tracks_middle import ranker


@lru_cache(maxsize=6)
def orders(n):
    assert 4<=n<=8
    return np.array(list(permutations(range(n))),dtype=np.int16)


def pair_ranker(train):
    lp,_=learn(train)

    @lru_cache(maxsize=240000)
    def gram(a,b,c):return round(lp([a,b,c])*1e7)

    @lru_cache(maxsize=10000)
    def rank(w):
        n=len(w)//2
        pair=[w[i:i+2]for i in range(0,2*n,2)]
        # Each transition between fixed pairs adds precisely two trigrams.
        v=np.array([[gram(a,b,c)+gram(b,c,d)for c,d in pair]for a,b in pair],dtype=np.int64)
        end=np.array([gram(a,b,w[-1]) if len(w)%2 else 0 for a,b in pair],dtype=np.int64)
        p=orders(n)
        scores=np.sum(v[p[:,:-1],p[:,1:]],axis=1)+end[p[:,-1]]
        assert scores[0]==sum(gram(a,b,c)for a,b,c in zip(w,w[1:],w[2:]))
        hits=int(np.sum(scores>=scores[0]))
        return int(scores[0]),hits,len(p),int(hits*20<=len(p))
    return rank


def transfer(raw,out):
    base=read(out/'two-middle-scores.csv')
    deck={(x['panel'],x['pin'],x['p'],x['kind']):x['item']for x in read(out/'two-middle-deck.csv')}
    for panel in ('BB','BH'):
        train,donors,_,_=inputs(raw,panel)
        rank=pair_ranker(train)
        words={(h,p):y for h,p,y in donors}
        for r in base:
            if r['panel']!=panel:continue
            h,p,k=r['pin'],r['p'],r['kind']
            y=words[r['donor'],r['dp']]
            z=alternate(h,p,y)[k]
            assert digest(' '.join(z))==r['digest']
            score,hit,n,ok=rank(tuple(z))
            assert int(r['score'])==score
            m=int(r['passed'])
            yield dict(panel=panel,arm=r['arm'],pin=h,p=p,kind=k,
                       item=deck.get((panel,h,p,k),'') if r['arm']=='bond'else '',
                       hit=hit,orders=n,middle=m,pair=ok,both=m*ok)
        del rank


def pick(h,role):
    return random.Random(int(digest(f'{h}.{role}.27148'),16))


def fresh(raw):
    for panel,lang in [('BB','ar'),('BH','ar'),('BH','fa')]:
        if lang=='fa':
            train,_,hosts,tally=corpus(raw,lang)
            # The first interface uses split 4. The transfer study uses split 3.
            from two_tracks_test import normalize,vocab
            use=vocab(raw)
            wanted={m['pin']for m in read(raw/'records.csv')if m['pin']in use and
                     m['lang']=='fa' and m['panel']=='BH' and m['split']=='3'}
            hosts=[]
            with (raw/'forms.tsv').open()as f:
                for l in f:
                    if l[:7]not in wanted:continue
                    h,p,*u=l.split()
                    if not 18<=len(u)<=120:continue
                    w=list(map(normalize,u))
                    if all(w):hosts.append((h,p,w))
        else:
            train,donors,hosts,_=inputs(raw,panel)
            assert {h for h,p,w in donors}.isdisjoint(h for h,p,w in hosts)
        stamp={digest(' '.join(x))for x in train}
        mid=ranker(train);pair=pair_ranker(train)
        cases=defaultdict(list)
        for h,p,w in sorted(hosts):cases[h].append((p,w))
        print(panel,lang,len(cases),flush=True)
        for h in sorted(cases):
            p,w=pick(h,'par').choice(cases[h])
            start=pick(h,'word').randrange(len(w)-11)
            y=w[start:start+12]
            alts={'natural':y,'shuffled':rearrange(y,pick(h,'shuffled')),
                  'middle':y[:2]+rearrange(y[2:-2],pick(h,'middle'))+y[-2:]}
            for b,k in [(2,'pairs'),(3,'triples')]:
                alts[k]=sum(rearrange([y[i:i+b]for i in range(0,12,b)],pick(h,k)),[])
            for k,q in alts.items():
                assert Counter(y)==Counter(q)
                a,b,c,m=mid(tuple(q));d,e,f,t=pair(tuple(q))
                assert a==d
                yield dict(panel=panel+'-'+lang,arm='fresh',pin=h,p=p,first=start+1,last=start+12,kind=k,
                    seen=int(digest(' '.join(w))in stamp),same=int(k!='natural' and q==y),
                    sha256=digest(' '.join(q)),mid_hit=b,mid_n=c,pair_hit=e,pair_n=f,middle=m,pair=t,both=m*t)
        del mid,pair


def tab(rows,is_fresh=False):
    split=defaultdict(list)
    for r in rows:
        split[r['panel'],r['arm']].append(r)
        if r.get('item'):split[r['panel'],'deck'].append(r)
    results=[]
    for (g,arm),items in sorted(split.items()):
        for measure in ('middle','pair','both'):
            values=dict(panel=g,arm=arm,method=measure)
            for k in ['natural','shuffled','middle','pairs','triples']:
                d=[r for r in items if r['kind']==k and not r.get('same',0)]
                values[k+'_n']=len(d)
                values[k]=sum(r[measure]for r in d)
            k=values['natural']
            passed=(k>=59 if not is_fresh and arm!='deck'else 2*k>=values['natural_n'])
            for name in ['shuffled','middle','pairs','triples']:
                if not values[name+'_n']:continue
                # In the transfer, counts before the first selection stage are balanced.
                if is_fresh:passed&=k*values[name+'_n']>=10*values[name]*values['natural_n']
                elif arm=='deck':passed&=k>=10*values[name]
                else:passed&=k>10*values[name]
            values['qualifies']=int(passed)
            if measure=='both':print(values,flush=True)
            results.append(values)
    return results


def run(raw,out):
    t=list(transfer(raw,out))
    write(out/'two-pair-scores.csv',t)
    f=list(fresh(raw))
    write(out/'two-pair-fresh.csv',f)
    write(out/'two-pair-summary.csv',tab(t)+tab(f,True))


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
