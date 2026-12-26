"""Read only prescribed Arabic body positions. No reordering or repairs.
python3 -B strands.py RAW OFFICIAL_XHTML OUTPUT [PRIVATE_READINGS]
"""
from collections import Counter,defaultdict
from itertools import groupby
from pathlib import Path
import sys

from weights import parse_source,read_parts,read,write
from neighbors import orders
from gather_sites import letters
from score import ABJAD


def select(tokens,rule):
    if rule=='after19':
        return [j for j,w in enumerate(tokens[:-1],1) if sum(ABJAD[c] for c in w)==19]
    k=len(tokens)-1 if rule=='last' else int(rule)-1
    return [k] if k<len(tokens) else []


def triples(t):
    return list(zip(t,t[1:],t[2:]))


def best(flags):
    return max((len(list(g))+2 for v,g in groupby(flags) if v),default=0)


def main(raw,xhtml,out,local=None):
    ar=read_parts(parse_source('hidden_words',xhtml))['ar']
    forms={p+1:b for p,(a,b) in enumerate(ar)}
    by=orders(out)
    streams={}
    coords=[]
    needed=set()
    for name,ids in by.items():
        for rule in ('1','last','5','9','19','95','361','after19'):
            items=[(i,j) for i in ids for j in select(forms[i],rule)]
            for n,(i,j) in enumerate(items,1):
                coords.append(dict(witness=name,rule=rule,out=n,saying=i,body_word=j+1))
            text=[letters(forms[i][j]) for i,j in items]
            streams[name,rule]=text
            needed.update(triples(text))
    fam={r['pin']:r['family'] for r in read(raw/'records.csv')}
    by_author={k:defaultdict(set) for k in ['BH','BB']}
    corpora=defaultdict(set)
    # A reference trigram must be within one paragraph and outside the
    # family of the Arabic source. Shared references count once per family.
    for line in (raw/'forms.tsv').open():
        if line[:2] not in by_author:continue
        pin,n,*w=line.split()
        family=fam[pin]
        if family==fam['BH00386']:continue
        corpora[pin[:2]].add(family)
        seq=[s for t in w if (s:=letters(t))]
        for tri in triples(seq):
            if tri in needed:by_author[pin[:2]][tri].add(family)
    counters=Counter()
    results=[]
    for (name,rule),s in streams.items():
        r=dict(witness=name,rule=rule,words=len(s),triples=max(0,len(s)-2))
        for author,index in by_author.items():
            freq=[len(index[t]) for t in triples(s)]
            r[author+'_families']=len(corpora[author])
            for threshold in (1,2):
                flags=[f>=threshold for f in freq]
                key=author+str(threshold)
                r[key+'_hits']=sum(flags)
                r[key+'_longest']=best(flags)
                counters[key]+=int(best(flags)>=12)
        results.append(r)
    assert best([])==0 and best([0,1,1,0,1,1,1,0])==5
    print('Strands reaching twelve supported words',counters)
    for tag,rows in [('strands',results),('strand-positions',coords)]:
        write(out/(tag+'.csv'),' '.join(rows[0]),rows)
    if local:local.write_text('\n'.join(f"{n} {r} "+' '.join(s) for (n,r),s in streams.items())+'\n')


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
