"""Reveal the names in saved candidate spans. python3 -B page_ids.py OUT"""
from page_gaps import Path,sys,json,gzip,SOURCE,np,write,runs
from itertools import groupby
import csv


def check(out):
    books=json.load(gzip.open(SOURCE))['books']
    rows=[];pairs=[];refs=[]
    tags={s:j+1 for j,s in enumerate(sorted({s for b in books.values()for u,s in b if s}))}
    for width,prefix in [(1,'page-'),(3,'page-three-')]:
        for rank,row in enumerate(csv.DictReader((out/(prefix+'spans.csv')).open()),1):
            a,b=row['a'],row['b']
            x=books[a];y=books[b]
            if width==1:
                left,right=[np.array([tags.get(v,-k)for _,v in z])for k,z in enumerate([x,y],1)]
                hit=(left[:,None]==right[None,:])
                f,g,k,_=runs(np.where(hit,1,-9999))
                refs.append(dict(a=a,b=b,i=f+1 if k else '',j=g+1 if k else '',longest=k))
            n=int(row['entries'])
            head=dict(width=width,rank=rank,a=a,b=b,keep=row['keep'])
            seq=[]
            for off in range(n):
                i=int(row['i'])+off;j=int(row['j'])+off
                p,h=x[i-1];q,v=y[j-1]
                status='missing' if not h or not v else 'same' if h==v else 'differ'
                seq.append(status)
                if rank<=10 or row['keep']=='1':
                    pairs.append(dict(**head,i=i,j=j,p=p[0],q=q[0],left=h or '',right=v or '',status=status))
            long=max((len(list(g))for s,g in groupby(seq)if s=='same'),default=0)
            ok=seq.count('same');miss=seq.count('missing')
            rows.append(dict(**head,entries=n,same=ok,different=n-ok-miss,missing=miss,
                            longest=long,flag=int(long>=15 and 10*ok>=9*(n-miss))))
    write(out/'page-verified.csv',rows)
    write(out/'page-detail.csv',pairs)
    write(out/'page-available.csv',sorted(refs,key=lambda r:-r['longest']))
    for r in rows:
        if r['flag'] or r['rank']<=3:print(r)


if __name__=='__main__':check(Path(sys.argv[1]))
