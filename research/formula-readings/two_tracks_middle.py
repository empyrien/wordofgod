"""Middle word calibration. No original text written inside the repository.
python3 -B two_tracks_middle.py RAW OUT PRIVATE [deck|rank|judge]
"""
import sys, random
from collections import Counter,defaultdict
from functools import lru_cache
from itertools import permutations
from math import fsum
from two_tracks_transfer import read,write,digest,inputs,Path,alternate,learn

ORDER=['pairs','middle','natural']
QUESTION="""Independent reading of Arabic-script literary fragments from public historical works or permutations of them. For each line, can the words, in their exact order, convey a connected thought or a connected fragment? Ignore missing vowel marks, variant alif/hamza spellings and simplified letters. A cut at either end is possible. Do not add, delete, or reorder words in the interior. Use C for connected prose or a normal, grammatical formula, D for broken/disordered, U for genuinely uncertain. Mark an apparent formula, name-list or recognized quotation F, all others P. Decide one case at a time on its own merits, no quota. Exactly one row per item e.g. M01|C|P|short gloss or reason, in English under 12 words per reason. No summary, no tools, no extra rows."""


def identify(r,kind):
    return digest('27146.'+r['panel']+'.'+r['pin']+'.'+r['p']+'.'+kind)


def select(runs):
    used=set();all_rows=[]
    for a in ['BB','BH']:
        group=[r for r in runs if r['panel']==a and r['arm']=='bond'and r['seen']=='0']
        queue={(k,n):sorted([r for r in group if r[k]=='exact'and int(r['n'])==n],
                             key=lambda r:identify(r,k))for k in ORDER for n in range(8,17)}
        prev=0;count=0
        while True:
            for n in range(8,17):
                triple=[]; trial=used.copy()
                for k in ORDER:
                    r=next((r for r in queue[k,n] if r['digest']not in trial),None)
                    if r is None:break
                    triple.append((r,k));trial.add(r['digest'])
                if len(triple)==3:
                    used=trial;count+=1
                    all_rows.extend((r,k,f'{a}{count:02}')for r,k in triple)
                if count==16:break
            if prev==count or count==16:break
            prev=count
    return sorted(all_rows,key=lambda t:digest('shuffle.'+identify(t[0],t[1])))


def decks(raw,out,work,runs):
    rows=select(runs)
    wanted={(r['donor'],r['dp'])for r,k,g in rows}
    from two_tracks_test import normalize
    words={}
    with (raw/'forms.tsv').open()as f:
        for line in f:
            if line[:2]not in ('BB','BH'):continue
            h,p,*s=line.split()
            if (h,p)in wanted:words[h,p]=[normalize(t)for t in s]
    deck=[];index=[]
    for i,(r,k,g)in enumerate(rows):
        h,p=r['pin'],r['p']
        y=words[r['donor'],r['dp']]
        assert r['digest']==digest(' '.join(y))
        text=' '.join(alternate(h,p,y)[k])
        m=f'M{i+1:02}'
        deck.append(m+' '+text)
        index.append(dict(item=m,group=g,panel=r['panel'],pin=h,p=p,donor=r['donor'],dp=r['dp'],
                          kind=k,n=r['n'],digest=digest(text)))
    assert len(index)==len(set(x['digest']for x in index))
    write(out/'two-middle-deck.csv',index)
    print('deck',Counter((r['panel'],r['kind'])for r in index),flush=True)
    for i in range(0,len(deck),16):
        (work/f'panel{i//16+1}.txt').write_text(QUESTION+'\n\n'+'\n'.join(deck[i:i+16])+'\n')


def ranker(train):
    lp,_=learn(train)
    @lru_cache(maxsize=240000)
    def gram(a,b,c):return round(lp([a,b,c])*1e7)

    def value(seq):
        return sum(gram(a,b,c) for a,b,c in zip(seq,seq[1:],seq[2:]))

    @lru_cache(maxsize=10000)
    def rank(s):
        mid=s[2:-2];score=value(s)
        rng=random.Random(int(digest('27147.'+' '.join(s)),16))
        if len(mid)<=6:
            perms=permutations(mid)
            hit=n=0
        else:
            perms=(tuple(rng.sample(mid,len(mid)))for i in range(999))
            hit=n=1
        for t in perms:
            n+=1
            hit+=value(s[:2]+t+s[-2:])>=score
        return score,hit,n,int(20*hit<=n)
    return rank


def one(raw,panel,runs):
    train,donors,hosts,counts=inputs(raw,panel)
    rank=ranker(train)
    words={(h,p):y for h,p,y in donors}
    rows=[]
    for r in runs:
        if r['panel']!=panel:continue
        h,p=r['pin'],r['p']
        y=words[r['donor'],r['dp']]
        assert r['digest']==digest(' '.join(y))
        for kind,v in alternate(h,p,y).items():
            if r[kind]!='exact':continue
            score,hit,n,passed=rank(tuple(v))
            rows.append(dict(panel=panel,arm=r['arm'],pin=h,p=p,kind=kind,donor=r['donor'],
                             dp=r['dp'],seen=r['seen'],n=len(y),digest=digest(' '.join(v)),
                             score=score,hit=hit,orders=n,passed=passed))
    return rows


def summarize(rows,deck=False):
    out=[]
    for a in ['BB','BH']:
        for arm in (['deck'] if deck else ['uniform','bond']):
            q=[r for r in rows if r['panel']==a and (deck or r['arm']==arm)]
            t=dict(panel=a,arm=arm)
            kinds=(['natural','middle','pairs']if deck else ['natural','shuffled','middle','pairs'])
            for k in kinds:
                eligible=[r for r in q if r['kind']==k]
                t[k+'_before']=len(eligible)
                t[k+'_after']=sum(int(r['passed'])for r in eligible)
                t[k+'_distinct']=len(set(r['digest']for r in eligible if int(r['passed'])))
            n=t['natural_after']
            t['qualifies']=int((2*n>=t['natural_before'] if deck else n>=59)
                               and all(n>10*t[k+'_after']for k in kinds[1:]))
            print(t,flush=True);out.append(t)
    return out


def run(raw,out,work,which='deck'):
    runs=read(out/'two-transfer-runs.csv')
    if which=='deck':
        decks(raw,out,work,runs);return
    deck=read(out/'two-middle-deck.csv')
    if which=='rank':
        rows=one(raw,'BB',runs)+one(raw,'BH',runs)
        write(out/'two-middle-scores.csv',rows)
        write(out/'two-middle-summary.csv',summarize(rows))
        matched={(r['pin'],r['p'],r['kind']):r for r in rows if r['arm']=='bond'}
        for r in deck:
            m=matched[r['pin'],r['p'],r['kind']]
            assert r['digest']==m['digest']
            r['passed']=m['passed']
        write(out/'two-middle-rank.csv',summarize(deck,True))
    elif which=='judge':
        labels=read(out/'two-middle-blind.csv')
        assert Counter(r['item']for r in labels)==Counter(r['item']for r in deck)
        look={r['item']:r for r in labels}
        for r in deck:
            m=look[r['item']]
            assert m['label']in ('C','U','D') and m['type']in ('P','F')
            r['passed']=int(m['label']=='C')
        write(out/'two-middle-judge.csv',summarize(deck,True))
    else:raise ValueError(which)


if __name__=='__main__':run(*map(Path,sys.argv[1:4]),*sys.argv[4:])
