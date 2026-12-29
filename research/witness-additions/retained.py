"""Test local cohesion of preserved directed joins. Conditional on fixed assignments.
python3 -B retained.py RAW SCAN_DIR XHTML HIDDEN_OUT PACKET_OUT DEST
"""
from collections import Counter
from itertools import combinations
from math import comb, log
from pathlib import Path
import sys
from counsel import segments, transitions
from gather_sites import HERE, read, write, doc_words
from weights import read_parts, parse_source, similarities, np
from shared_addresses import words

FEATURES=['lexical','abjad','end_lexical','end_abjad','phrase']


def phrase(a,b):
    # Match contiguous whole tokens. The divine name may occur internally.
    for i,w in enumerate(a):
        if w=='الله':continue
        for j,z in enumerate(b):
            if w!=z:continue
            n=0
            for k,(x,y) in enumerate(zip(a[i:],b[j:])):
                if x!=y:break
                n+=len(x)
                if k>=1 and n>=8 and x!='الله':return 1
    return 0


def features(bodies):
    def trim(a):return {x for x in a if len(x)>=4 and x!='الله'}
    count=Counter(w for a in bodies.values() for w in trim(a))
    weights={w:1+log((len(bodies)+1)/(1+n)) for w,n in count.items()}
    def calc(i,j):
        a,b=bodies[i],bodies[j]
        full=similarities(trim(a),trim(b),weights)
        end=similarities(trim(a[-8:]),trim(b[:8]),weights)
        return dict(lexical=full['lexical'],abjad=full['abjad'],
                    end_lexical=end['lexical'],end_abjad=end['abjad'],phrase=phrase(a,b))
    return calc


def tails(scores,labels,rng):
    x=np.array(scores)
    yes=np.array(labels,dtype=bool)
    n,k=len(x),int(sum(yes))
    assert 0<k<n
    combs=comb(n,k)
    if combs<=500000:
        samples=np.array(list(combinations(range(n),k)),dtype=np.int16)
        offset=0
    else:
        samples=rng.random((99999,n)).argsort(axis=1)[:,:k]
        offset=1
    obs=x[yes].sum(axis=0)
    ge=(x[samples].sum(axis=1)>=obs-1e-12).sum(axis=0)
    for a,key in enumerate(FEATURES):
        good,bad=x[yes,a].mean(),x[~yes,a].mean()
        yield dict(total=n,kept=k,measure=key,kept_mean=round(float(good),9),
                   broken_mean=round(float(bad),9),difference=round(float(good-bad),9),
                   method='sample' if offset else 'exact',draws=len(samples),at_least=int(ge[a]),
                   p=float((ge[a]+offset)/(len(samples)+offset)))


def evaluate(specs,rng,links):
    result=[]
    for study,source,other,bodies in specs:
        f=features(bodies)
        target=transitions(other)
        one,two=Counter(source),Counter(other)
        labels,scores=[],[]
        for i,j in zip(source,source[1:]):
            if min(one[i],one[j],two[i],two[j])<1:continue
            if study!='counsel-forward' and max(one[i],one[j],two[i],two[j])!=1:continue
            kept=int((i,j) in target)
            data=f(i,j)
            links.append(dict(study=study,left=i,right=j,kept=kept,
                              **{k:round(v,10) for k,v in data.items()}))
            labels.append(kept)
            scores.append([data[k] for k in FEATURES])
        for r in tails(scores,labels,rng):
            result.append(dict(study=study,**r))
    high=0
    for i,r in enumerate(sorted(result,key=lambda r:r['p'])):
        high=max(high,min(1.,r['p']*(len(result)-i)))
        r['holm']=round(high,9)
        r['p']=round(r['p'],9)
    return result


def main(raw,scan,xhtml,hidden,packet,dest):
    assert phrase(['الف','ذکر','والعلم'],['ذکر','والعلم'])==1
    assert phrase(['الله','والعلم'],['الله','والعلم'])==0
    assert phrase(['قبل','ذکر','والعلم'],['قبل','ب','ذکر','بعلم'])==0
    rng=np.random.default_rng(981478)
    dest.mkdir(exist_ok=True)
    _,ps=segments(raw)
    b={i:words(' '.join(x)) for i,x in ps.items()}
    hand=[int(r['unit']) for r in read(HERE/'counsel-hand.csv')]
    links=[]
    local=[('counsel-forward',list(b),hand,b),('counsel-reverse',hand,list(b),b)]
    tests=evaluate(local,rng,links)
    ar=read_parts(parse_source('hidden_words',xhtml))['ar']
    aa={i:w for i,(_,w) in enumerate(ar,1)}
    transfers=[]
    for name in ['INBA36','Columbia']:
        ranked=[(int(r[name]),int(r['item'])) for r in read(hidden/'ranks.csv') if r[name]]
        transfers.append((name,list(aa),[i for k,i in sorted(ranked)],aa))
    path=next(Path(r['docx']) for r in read(scan/'prep/witness-manifest.tsv') if r['witness']=='19')
    w=list(doc_words(path))
    units=read(packet/'units.csv')
    a={int(r['item']):words(' '.join(w[int(r['start']):int(r['end'])]))
       for r in units if r['source']=='19'}
    seq=[int(r['item']) for r in sorted([r for r in units if r['source']=='41'],
                                     key=lambda r:int(r['place']))]
    assert list(a)==list(range(1,21)) and len(seq)==19
    transfers.append(('addresses',list(a),seq,a))
    tests.extend(evaluate(transfers,rng,links))
    write(dest/'retention.csv','study left right kept '+' '.join(FEATURES),links)
    write(dest/'enrichment.csv',
          'study total kept measure kept_mean broken_mean difference method draws at_least p holm',tests)


if __name__=='__main__':main(*(Path(s) for s in sys.argv[1:]))
