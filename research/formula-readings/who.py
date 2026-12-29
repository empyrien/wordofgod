"""Describe the ambiguity of a written abjad sum and its two parts.
python3 -B who.py RAW OUT
Coordinates are one-based in uncorrected, space-delimited paragraphs.
"""
from unspaced import read,write,clean,digest
import sys
from itertools import product
from functools import lru_cache
from pathlib import Path
from collections import Counter

sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'epistle-context'))
from typed import letters

# Same convention as numbered_score. Importing it loads a second module called context.
VALUES=dict(zip('ابجدهوزحطيكلمنسعفصقرشتثخذضظغ',
                [*range(1,10),*range(10,100,10),*range(100,1001,100)]))
VALUES.update({'ة':5,'ء':0,'پ':2,'چ':3,'ژ':7,'گ':20})


def total(w):
    return sum(VALUES[c]for c in letters(w))


NAME=('سيد','حسين')
A,B=74,128
WHOLE=A+B
PAIRS=[(A,B),(B,A)]
RELATIONS={
    'ask': ('فلتسئلن',),
    'will': ('مراد الله',),
    'of_will':('من مراد الله',),
    'ask_will': ('فلتسئلن','مراد الله'),
    'ask_wide_will':('لتسئل','مراد الله'),
    'writer_will':('يكتب','ايات','مراد الله'),
    'vahid_will':('واحد الاول','مراد الله'),
    'first_ask':('واحد الاول','لتسئل'),
    'ask_lord_number':('لتسئل','عدد الرب'),
}
@lru_cache(maxsize=256000)
def token(t):
    x=letters(t)
    return x,total(x) if x else -1


def run(raw,out):
    assert sum(VALUES[x]for x in 'جمال')==74
    assert list(map(total,NAME))==[74,128]
    assert total('رب')==total('علي محمد')==total('سيد حسين')==202
    assert token('سَیِّد')==('سيد',74)
    sys.path.insert(0,str(Path(__file__).resolve().parents[1]/'blind'))
    from predict import COMPONENTS
    assert 'سيد' not in COMPONENTS and len(COMPONENTS)==44
    prior=[]
    for arm,D in [('existing',COMPONENTS),('title_admitted',COMPONENTS+['سيد'])]:
        for u,v in product(D,D):
            if total(u+v)!=WHOLE:continue
            prior.append(dict(rule=arm,types=len(D),first=u,second=v,a=total(u),b=total(v),
                              equal=int((total(u),total(v))==(A,B)),name=int((u,v)==NAME)))
    write(out/'who-prior.csv',prior)
    assert total('عليا')+total('نبيل')==203 and total('علي')+total('نبيل')==202
    assert total('الرب')==233
    works={r['pin']:r for r in read(raw/'records.csv')}
    loc=[];summary=[];links=[];counts=[];types=[]
    probes={k:[clean(s)for s in v]for k,v in RELATIONS.items()}
    for prefix in ('BB','BH','AB'):
        n=0;paragraphs=0;edges=0;docs=set();none=0
        c=Counter();sub=Counter();w202=Counter();p202=Counter()
        oname=Counter()
        matches={q:set()for q in probes};loci=Counter()
        with (raw/'forms.tsv').open()as f:
            for l in f:
                if l[:2]!=prefix:continue
                h,p,*w=l.split()
                if not w:continue
                fam=works[h]['family']
                docs.add(h)
                paragraphs+=1;n+=len(w)
                x=[token(t)for t in w]
                prev=-1;last=''
                for i,(s,v) in enumerate(x,1):
                    if v<0:none+=1
                    if v==WHOLE:w202[s]+=1
                    if prev>=0 and v>=0:
                        edges+=1
                        if prev+v==WHOLE:
                            p202[last,s]+=1
                            if (prev,v) in PAIRS:
                                k=(prev,v);c[k]+=1
                                sub[k,last,s]+=1
                                equal=int(((last,s) if prev==A else (s,last))==NAME)
                                oname[k]+=equal
                                loc.append(dict(pin=h,p=p,first=i-1,family=fam,
                                    a=prev,b=v,name=equal,sha256=digest(last+' '+s)))
                    prev=v;last=s
                text=''.join(clean(t)for t in w) if prefix=='BB' else ''
                if prefix=='BB':
                    for key,pieces in probes.items():
                        if all(t in text for t in pieces):
                            matches[key].add(h);loci[key]+=1
                            links.append(dict(pin=h,p=p,query=key))
        for a,b in PAIRS:
            items=[r for r in loc if r['pin'][:2]==prefix and r['a']==a]
            count=sum(k==(a,b) for k,_,_ in sub)
            assert sum(q['name']for q in items)==oname[a,b] and len(items)==c[a,b]
            summary.append(dict(panel=prefix,records=len(docs),paragraphs=paragraphs,
                 words=n,dropped=none,adjacent=edges,single202=sum(w202.values()),
                 single_types=len(w202),pair202=sum(p202.values()),pair_types=len(p202),
                 a=a,b=b,found=c[a,b],types=count,name=oname[a,b],
                 records_hit=len({r['pin']for r in items}),families_hit=len({r['family']for r in items})))
            for (k,x,y),multiplicity in sorted(sub.items()):
                if k==(a,b):
                    types.append(dict(panel=prefix,a=a,b=b,n=multiplicity,
                        name=int((x,y)==(NAME if a==A else NAME[::-1])),sha256=digest(x+' '+y)))
        if prefix=='BB':
            counts=[dict(query=key,paragraphs=loci[key],works=len(matches[key]))for key in probes]
        print(prefix,summary[-2:])
        print(sub.most_common(10))
    write(out/'who-locations.csv',loc)
    write(out/'who-types.csv',types)
    write(out/'who-summary.csv',summary)
    write(out/'who-relations.csv',links)
    write(out/'who-counts.csv',counts)
    print(counts)


if __name__=='__main__':run(*map(Path,sys.argv[1:]))
