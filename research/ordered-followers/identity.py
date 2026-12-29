"""Compare the two candidate identifications without redistributing texts.
python3 -B identity.py PREP OUT [BASE LATEST]
"""
from pathlib import Path
import sys,json
from fractions import Fraction
from hashlib import sha256
R=Path(__file__).resolve().parents[1]
sys.path.insert(0,str(R/'numbered-copies'))
from census import corpus,save
from part_one import distance

# (ms. item, page, inclusive start, exclusive end, words to omit in second comparison)
SITES=[(155,143,26292,26423,15),(488,490,103212,103429,13)]
PAIRS={'BH07134':15,'BH03854':13}


def compare(x,y):
    d=distance(x,y)
    return Fraction(1)-Fraction(d,max(len(x),len(y))),d


def full(x,m):
    # No smaller score can be among the first two. The two marked
    # alternatives are retained even if they fail the length bound.
    best=[]
    for h,y in sorted(m.items(),key=lambda r:(abs(len(x)-len(r[1])),r[0])):
        longest=max(len(x),len(y))
        if h not in PAIRS and len(best)>=2:
            if Fraction(min(len(x),len(y)),longest)<best[1][0]:continue
        s,d=compare(x,y)
        best.append((s,h,d))
        best.sort(key=lambda pair:(-pair[0],pair[1]))
        best=best[:2]+[z for z in best[2:] if z[1] in PAIRS]
    return best


def check_editions(base,latest):
    folder=R/'long-additions'
    sys.path.insert(0,str(folder))
    from current import dataset,inv
    hashes=json.loads((folder/'current/hashes.json').read_text())
    for name,target in hashes.items():
        assert sha256((latest/name).read_bytes()).hexdigest()==target
    a,_,metadata=dataset(base,False)
    b,_,catalog=dataset(latest,True)
    for h in PAIRS:
        assert a[h]==b[h] and metadata[h]==catalog[h]
    print('Both records identical in both snapshots.')


def main(prep,out,*releases):
    assert distance('abc','bcd')==2
    assert [r[1] for r in full('abc',dict(x='xxabc',z='a',y='ab'))]==['y','x']
    src=next(w for h,w in corpus(prep,'witnesses') if h=='51')
    m={};cut={}
    for h,ws in corpus(prep,'records'):
        m[h]=''.join(ws)
        if h in PAIRS:cut[h]=''.join(ws[PAIRS[h]:])
    assert len(m)==23211 and set(cut)==set(PAIRS)
    assert len({m[h][:-len(cut[h])][-30:] for h in PAIRS})==1
    rows=[]
    for item,page,a,b,n in SITES:
        body=src[a:b]
        assert ''.join(body[n-9:n])==''.join(src[SITES[0][2]+6:SITES[0][2]+15])
        for omit,table in [(0,m),(n,cut)]:
            x=''.join(body[omit:])
            best=full(x,table)
            for rank,(s,h,d) in enumerate(best,1):
                row=dict(item=item,page=page,start=a,stop=b,drop=omit,sources=len(table),
                    place=rank if rank<=2 else 'comparison',pin=h,ms_letters=len(x),
                    pi_letters=len(table[h]),edits=d,similarity=round(float(s),6))
                rows.append(row)
                print(item,omit,row['place'],h,len(x),len(table[h]),d,row['similarity'])
    save(out/'identity.csv',rows)
    if releases:check_editions(*releases)


if __name__=='__main__':main(*map(Path,sys.argv[1:]))
