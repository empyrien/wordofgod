"""Find mentions of two names and near copies of the Fatḥ address.
python3 -B two.py RAW PREP OUTPUT [PRIVATE_NOTES]
Positions in the prepared record or volume start at one. The companion is
a transcript, not a reading of the photograph. No quotation in public output.
"""
from bisect import bisect_right
from collections import Counter,defaultdict
from pathlib import Path
import re,sys
from context import fold,read,write
from refrains import private_text
from twins import seeds,lookup
from descriptions import records

PRE='[وف]?(?:[بكل]?(?:ال)?|لل)'
A=re.compile(PRE+'احمد'+'[ا]?')
K=re.compile(PRE+'كليم'+'[ا]?')
OPEN=fold('تالله يا فتح ما كان اصل الامر كما سمعوا العباد و ما اطلع بذلك الا نفسان')
RADIUS=120


def corpora(raw,prep):
    for h,row in records(raw):
        yield 'inventory',h,[w for _,_,w in row],[(p,i) for p,i,_ in row]
    for line in (prep/'witnesses.tsv').open():
        v,_,t=line.split('\t')
        yield 'companion',v,private_text(t).split(),None


def pairs(words):
    # Sensitivity cases are two specific discrepancies known before this count.
    a=[(i,'direct') for i,s in enumerate(words) if A.fullmatch(s)]
    a.extend((i,'split') for i,s in enumerate(words[:-1]) if s=='با' and words[i+1]=='حمد')
    k=[(i,'direct') for i,s in enumerate(words) if K.fullmatch(s)]
    k.extend((i,'confusable') for i,s in enumerate(words) if s=='بالعليم')
    for i,kind1 in sorted(a):
        for j,kind2 in sorted(k):
            if 0<abs(i-j)<=RADIUS:
                yield i,j,kind1,kind2


def main(raw,prep,out,private=None):
    assert list(pairs('باحمد و الثاني الذي سمي بالكليم'.split()))==[(0,5,'direct','direct')]
    assert not list(pairs(['احمد']+['و']*120+['كليم']))
    assert len(list(pairs(['للكليم']+['و']*119+['فاحمد'])))==1
    data,names,near=[],[],[]
    sizes=Counter()
    k=len(OPEN)*16//100
    pieces=seeds(OPEN,k)
    notes=private.open('w') if private else None
    for src,h,w,pos in corpora(raw,prep):
        sizes[src]+=1
        s=''.join(w)
        d=min(lookup(OPEN,pieces,s,k),default=k+1)
        if d<=k:
            near.append(dict(source=src,id=h,letters=len(OPEN),limit=k,edits=d,exact=s.count(OPEN)))
        for i,j,a,b in pairs(w):
            u,v=sorted((i,j))
            strict=int(a==b=='direct')
            p,t=pos[i] if pos else ('','')
            q,z=pos[j] if pos else ('','')
            data.append(dict(source=src,id=h,strict=strict,order='AK' if i<j else 'KA',
                             ahmad=i+1,kalim=j+1,dist=v-u,reading_a=a,reading_k=b,
                             a_par=p,a_word=t,k_par=q,k_word=z))
            if notes:
                print(h,i+1,j+1,'+'.join([a,b]),' '.join(w[max(0,u-19):v+21]),file=notes)
    if notes:notes.close()
    out.mkdir(exist_ok=True,parents=True)
    write(out/'two.csv','source id strict order ahmad kalim dist reading_a reading_k a_par a_word k_par k_word',data)
    write(out/'address.csv','source id letters limit edits exact',near)
    print(sizes,len(near),'addresses')
    print(Counter((r['source'],r['strict'],r['order']) for r in data))


if __name__=='__main__':
    main(*map(Path,sys.argv[1:]))
