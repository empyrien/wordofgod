"""Treat four triples as indivisible. Recreate every earlier reading without showing it.
python3 -B two_tracks_triples.py RAW OUT PRIVATE [deck|judge]
"""
from two_tracks_pairs import (Path,sys,read,write,corpus,inputs,learn,
                              pick,permutations,digest,defaultdict,rearrange)
from two_tracks_test import normalize
from two_tracks_middle import QUESTION
from functools import lru_cache
from collections import Counter


def selection(base):
    selected=[];used=set()
    for g in sorted({r['panel']for r in base}):
        group=[r for r in base if r['panel']==g and int(r['both'])]
        groups=[lambda k:k not in ('natural','triples'),lambda k:k=='triples',lambda k:k=='natural']
        pool=sorted(group,key=lambda r:digest('27150'+r['sha256']+r['pin']+r['kind']))
        n=10
        while n:
            found=[];attempt=used.copy()
            for rule in groups:
                subset=[]
                for r in pool:
                    if r['pin']in attempt or not rule(r['kind']):continue
                    subset.append(r);attempt.add(r['pin'])
                    if len(subset)==n:break
                found+=subset
            if len(found)==3*n:
                used=attempt;selected+=found;break
            n-=1
    selected.sort(key=lambda r:digest(r['pin']+r['sha256']+'27150'))
    return {(r['pin'],r['kind']):f'T{i+1:02}'for i,r in enumerate(selected)}


def panels(raw,out,local):
    base=read(out/'two-pair-fresh.csv')
    select=selection(base)
    assert len(select)==len({h for h,k in select})
    want={(r['pin'],r['p'])for r in base}
    bodies={}
    with (raw/'forms.tsv').open()as f:
        for l in f:
            if l[:2]not in ('BH','BB'):continue
            h,p,*q=l.split()
            if (h,p)in want:bodies[h,p]=list(map(normalize,q))
    deck=[];rows=[]
    for panel,lang in [('BB','ar'),('BH','ar'),('BH','fa')]:
        train=(corpus(raw,lang)if lang=='fa'else inputs(raw,panel))[0]
        lp,_=learn(train)
        @lru_cache(maxsize=170000)
        def triple(x,y,z):return round(lp([x,y,z])*1e7)
        def score(w):return sum(triple(a,b,c)for a,b,c in zip(w,w[1:],w[2:]))
        for r in base:
            if r['panel']!=panel+'-'+lang:continue
            h,p,k=r['pin'],r['p'],r['kind']
            y=bodies[h,p][int(r['first'])-1:int(r['last'])]
            if k=='natural':w=y
            elif k=='middle':w=y[:2]+rearrange(y[2:-2],pick(h,k))+y[-2:]
            else:
                b={'pairs':2,'triples':3,'shuffled':1}[k]
                w=sum(rearrange([y[j:j+b]for j in range(0,len(y),b)],pick(h,k)),[])
            assert len(w)==12 and digest(' '.join(w))==r['sha256']
            s=score(w)
            hit=sum(score(sum(z,[]))>=s for z in permutations([w[i:i+3]for i in range(0,12,3)]))
            item=select.get((h,k),'')
            if item:deck.append(item+' '+' '.join(w))
            assert 1<=hit<=24
            rows.append(dict(panel=r['panel'],pin=h,kind=k,item=item,both=r['both'],
                             hit=hit,passed=int(hit==1 and r['both']=='1')))
        del lp,_,train
    assert len(deck)==len(select)
    write(out/'two-triple-scores.csv',rows)
    write(out/'two-triple-summary.csv',summary(rows,False))
    print('deck size',len(deck))
    for i in range(0,len(deck),15):
        (local/f'bloc{i//15+1}.txt').write_text(QUESTION.replace('M01','T01')+
                 '\n\n'+'\n'.join(sorted(deck)[i:i+15])+'\n')


def summary(rows,blind):
    result=[]
    for panel in sorted({r['panel']for r in rows}):
        subset=[r for r in rows if r['panel']==panel]
        if blind:
            for r in subset:
                if r['kind']not in ('natural','triples'):r['kind']='other'
        for metric in (['passed','read','agree']if blind else ['passed']):
            t=dict(panel=panel,metric=metric)
            sets=['natural','triples']+(['other']if blind else ['shuffled','middle','pairs'])
            for kind in sets:
                c=[r for r in subset if r['kind']==kind]
                t[kind+'_n']=len(c);t[kind]=sum(int(r[metric])for r in c)
            t['pass']=int(t['natural']*2>=t['natural_n']and
                  all(t['natural']*t[k+'_n']>=10*t[k]*t['natural_n']for k in sets[1:]))
            result.append(t);print(t)
    return result


def run(raw,out,local,which='deck'):
    if which=='deck':return panels(raw,out,local)
    assert which=='judge'
    lab=read(out/'two-triple-blind.csv')
    deck=[x for x in read(out/'two-triple-scores.csv')if x['item']]
    assert Counter(r['item']for r in lab)==Counter(r['item']for r in deck)
    labels={r['item']:r['label']for r in lab}
    for r in deck:
        r['read']=int(labels[r['item']]=='C')
        r['agree']=r['read']*int(r['passed'])
    write(out/'two-triple-judge.csv',summary(deck,True))


if __name__=='__main__':run(*map(Path,sys.argv[1:4]),*sys.argv[4:])
