"""Predict variants from out-of-family Arabic/Persian letter sequences.
python3 -B forecast.py RAW PREP OUT
"""
from copies import C,groups,Path,sys,Counter,read,save
from audit import RESEARCH
from test_roles import fold
from collections import defaultdict
from math import log
import re,json
HERE=Path(__file__).resolve().parent
SRC=HERE/'data'


def cases(prep):
    # Use the full match table as well as the top inventory match. Families
    # matching either 634 or 646 are not new observations of the same Tablet.
    inv={r['unit']:r for r in read(C/'data/inventory.csv')}
    selected={r['unit']:r for r in read(SRC/'branches-choices.csv')}
    book={r['unit']:w for r,w in groups(prep)}
    sites={}
    for r in read(SRC/'branches-sites.csv'):
        u=r['unit']
        if (r['k']=='12' and int(inv[u]['companion_strong']) and
            r['pair']!='-' and 1<=int(r['edited'])<=60 and
            max(int(r['n'+k]) for k in '123')<=100):
            if u not in sites or int(sites[u]['edited'])<int(r['edited']):sites[u]=r
    for u,r in selected.items():
        if u in sites:assert r['c1']==sites[u]['c1'],u
        sites[u]=r
    db={}
    for u in book:
        if u not in sites:continue
        r=sites[u]
        anchors=[]
        for i in '123':
            y=''.join(book[u][int(i)-1])
            a=int(r['c'+i]);b=a+int(r['n'+i])
            anchors.append((y[a-12:a],y[a:b],y[b:b+12]))
        assert len({(a,z) for a,b,z in anchors})==1
        left,_,right=anchors[0]
        assert len(left)==len(right)==12
        vals=[v for a,v,z in anchors]
        assert len(set(vals))==2
        mid=Counter(vals).most_common()
        pair,single=mid[0][0],mid[1][0]
        db[u]=dict(unit=u,pin=inv[u]['PI_match'],mask=r['pair'],cost=int(r['edited']),
              marked=int(u in selected),external=int(inv[u]['companion_strong']),
              left=left,right=right,pair=pair,single=single)
    exclude={r['id'] for r in read(C/'data/alignments.csv') if r['unit'] in book
              and r['source']=='PI' and r['substantial']=='1'}
    exclude.update(inv[u]['PI_match'] for u in book)
    return db,exclude

def samples(a,v,b,d):
    orient=lambda z:z if d==1 else z[::-1]
    prefix,target=(a+v,b) if d==1 else ((v+b)[::-1],a[::-1])
    for x in target:
        yield [(orient(prefix[-j:]),orient(prefix[-j:]+x)) for j in range(8,-1,-1)]
        prefix+=x


class Counts:
    def __init__(self,needed):
        # Build a trie of required substrings. Include every overlapping match.
        self.root={}
        for term in needed:
            node=self.root
            for z in term:node=node.setdefault(z,{})
            node[None]=term
        self.counts=Counter()
        self.chars=set()
        self.ends={1:Counter(),-1:Counter()}
    def add(self,s):
        self.chars.update(s)
        for k in range(1,min(len(s),8)+1):
            self.ends[1][s[-k:]]+=1;self.ends[-1][s[:k]]+=1
        for i in range(len(s)):
            node=self.root
            for c in s[i:i+9]:
                node=node.get(c)
                if node is None:break
                if None in node:self.counts[node[None]]+=1
        self.counts['']+=len(s)

    def score(self,a,v,b,d):
        s=0.0
        for obs in samples(a,v,b,d):
            for history,pair in obs:
                n=self.counts[history]-self.ends[d][history]
                if n>=10 or not history:break
            s+=log((1+self.counts[pair])/(len(self.chars)+n))
        return s/12


def train(db,skip,raw):
    needed={t for r in db.values() for d in (1,-1) for key in ('pair','single')
            for slots in samples(r['left'],r[key],r['right'],d) for p in slots for t in p}
    trie=Counts(needed)
    fam={r['pin']:r['family'] for r in read(raw/'records.csv')}
    exclude={fam[h] for h in skip if h in fam}
    patterns=[re.compile(r['left']+'.{0,100}'+r['right']) for r in db.values()]
    stats=Counter(excluded_families=len(exclude),locations=len(db))
    with (raw/'forms.tsv').open() as f:
        for line in f:
            if not line.startswith('BH'):continue
            h,p,*w=line.split()
            if fam[h] in exclude:continue
            txt=''.join(fold(y) for y in w)
            if any(z.search(txt) for z in patterns):
                stats['both_flanks']+=1;continue
            trie.add(txt)
            stats['paragraphs']+=1
            stats['letters']+=len(txt)
    stats['alphabet']=len(trie.chars)
    return trie,stats

def predict(raw,prep,out):
    check=Counts(['a','aba','ba','ababa','ab'])
    check.add('ababa')
    assert check.counts['aba']==2 and check.counts['a']==3
    assert check.counts['aba']-check.ends[-1]['aba']==1
    db,skip=cases(prep)
    model,stats=train(db,skip,raw)
    print(dict(stats))
    rows=[]
    for u,r in db.items():
        info={k:r[k] for k in ('unit','pin','mask','cost','marked','external')}
        vals={}
        for key in ('pair','single'):
            for d,side in [(1,'right'),(-1,'left')]:
                vals[key+'_'+side]=model.score(r['left'],r[key],r['right'],d)
        delta=sum(vals['pair_'+k]-vals['single_'+k] for k in ('left','right'))/2
        ord3='pair' if '3' in info['mask'] else 'single'
        guess='abstain' if abs(delta)<=1e-9 else 'pair' if delta>0 else 'single'
        rows.append(dict(**info,**{k:round(v,10) for k,v in vals.items()},delta=round(delta,10),
                   forecast=guess,third=ord3))
        print(u,r['mask'],r['cost'],guess,ord3)
    save(out/'outside-predictions.csv',rows)
    (out/'outside-training.json').write_text(json.dumps(stats,indent=2,sort_keys=True)+'\n')


if __name__=='__main__':predict(*map(Path,sys.argv[1:]))
