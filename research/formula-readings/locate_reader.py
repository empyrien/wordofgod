"""Prepare the no-mark test for local reading. python3 -B locate_reader.py RAW OUT [PRIVATE]"""
from clause_reader import sys,Path,read,letters,write,random,choose


def blind(raw):
    used={r['pin']for r,*_ in choose(raw)}
    lg={r['PIN']:r['Language']for r in read(raw/'catalog.csv')}
    bank={};target=[]
    for s in (raw/'forms.tsv').open():
        if not s.startswith('BH'):continue
        h,p,*w=s.split()
        if h=='BH09524' and p in ('2','3'):
            if p=='3':cut=len(target)+4
            target.extend(w)
        elif h not in used and h not in bank and lg[h]=='Ara' and len(w)>=51:
            bank[h]=int(p),w
    rnd=random.Random(61324)
    start=rnd.choice([j for j in range(len(target)-39)if 7<=cut-j<=33])
    items=[('BH09524',2,start+1,'parallel',cut-start,target[start:start+40])]
    for i,h in enumerate(rnd.sample(sorted(bank),23)):
        p,w=bank[h];remove=i<11
        n=51 if remove else 40
        j=rnd.randrange(len(w)-n+1)
        k=rnd.randrange(7,34)if remove else ''
        items.append((h,p,j+1,'removed' if remove else 'untouched',k,w[j:j+n]))
    rnd.shuffle(items)
    for i,(h,p,a,kind,k,w) in enumerate(items,1):
        v=[letters(s)for s in w]
        assert all(v)
        m=dict(item='L%02d'%i,pin=h,p=p,start=a,kind=kind,cut=k)
        given=v[:k]+v[k+11:]if kind=='removed'else v
        assert len(given)==40
        if kind=='parallel':assert given[k-1:k+1]==['افرحن','عن']
        yield m,given,v[k:k+11]if kind=='removed'else []


if __name__=='__main__':
    data=list(blind(Path(sys.argv[1])))
    write(Path(sys.argv[2])/'page-locate.csv',[m for m,*_ in data])
    if len(sys.argv)>3:
        with Path(sys.argv[3]).open('x')as f:
            for m,w,_ in data:print(m['item'],*w,file=f)
