"""Check the next five hundred words in the four identified antecedents.
python3 -B intellect.py OLDER_TSV OUT
"""
from six_prophets import Path,sys,fold,write,defaultdict,re

START={'SK002':(78,240),'SK003':(119,300),'SK024':(83,127),'SK058':(44,645)}
KEYS={'qaim':'قا[يئ]م|قائم|قايم','intellect':'عقل','prophecy':'نب[يو]|انبي',
      'last_day':'قيام[ةه]|بعث|نشور','imam':'امام|ا[ئي]م[ةه]'}


def inspect(source):
    rr=defaultdict(list)
    for line in source.open():
        h,i,*w=line.split()
        if h in START:
            rr[h].extend([(int(i),n,fold(t))for n,t in enumerate(w,1)])
    results=[]
    for h,where in START.items():
        seq=rr[h]
        p=next(i+1 for i,(a,b,w) in enumerate(seq)if (a,b)==where)
        assert len(seq)>=p+500
        for first,n,part in [(p-100,100,'seen'),(p,500,'next')]:
            portion=seq[first:first+n]
            hits={k:[ix for ix,(_,_,w)in enumerate(portion,1) if re.search(pattern,w)]
                  for k,pattern in KEYS.items()}
            close=[(i,j)for i in hits['qaim'] for j in hits['intellect']if abs(i-j)<=50]
            loc=lambda j:'%d.%d'%portion[j][:2]
            results.append(dict(work=h,part=part,start=loc(0),end=loc(-1),
                      **{k:' '.join(map(str,r)) for k,r in hits.items()},
                      pairs=' '.join('%d-%d'%z for z in close)))
    return results


if __name__=='__main__':
    rows=inspect(Path(sys.argv[1]))
    write(Path(sys.argv[2])/'intellect.csv',' '.join(rows[0]),rows)
    for r in rows:print(r)
